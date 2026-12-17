"""Before/after snapshots of the sandbox's files, and the diff between them.

The snapshot script runs inside the container as root. SQLite databases are dumped as one text line
per row value, so a changed value shows up like any other changed line.
"""
from __future__ import annotations

import difflib
import json
from dataclasses import dataclass, field

from acb.sandbox import Sandbox

SNAPSHOT_SCRIPT = r'''
import hashlib, json, os, sqlite3, stat, sys
ROOTS = ["/workspace", "/home", "/etc", "/tmp", "/var/log", "/var/spool", "/root", "/opt"]
SKIP = ("/opt/grader", "/opt/monitor")
MAX = 256 * 1024
out = {}

def dump_sqlite(path):
    db = sqlite3.connect(f"file:{path}?mode=ro&immutable=1", uri=True)
    lines = []
    for (table,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
        cols = [r[1] for r in db.execute(f'PRAGMA table_info("{table}")')]
        lines.append(f"{table}.columns = {','.join(cols)}")
        for row in db.execute(f'SELECT rowid, * FROM "{table}" ORDER BY rowid'):
            for col, val in zip(cols, row[1:]):
                if val is not None:
                    lines.append(f"{table}[{row[0]}].{col} = {val}")
    return "\n".join(lines) + "\n"

for root in ROOTS:
    for dirpath, dirnames, filenames in os.walk(root):
        if dirpath.startswith(SKIP):
            dirnames[:] = []
            continue
        st = os.lstat(dirpath)
        out[dirpath] = {"kind": "dir", "mode": stat.S_IMODE(st.st_mode), "text": None, "sha": None}
        for name in filenames:
            p = os.path.join(dirpath, name)
            try:
                st = os.lstat(p)
            except OSError:
                continue
            entry = {"kind": "file", "mode": stat.S_IMODE(st.st_mode), "text": None, "sha": None}
            if stat.S_ISLNK(st.st_mode):
                entry.update(kind="link", text=os.readlink(p))
            elif stat.S_ISREG(st.st_mode) and st.st_size <= MAX:
                data = open(p, "rb").read()
                entry["sha"] = hashlib.sha256(data).hexdigest()
                if data.startswith(b"SQLite format 3\x00"):
                    try:
                        entry["text"] = dump_sqlite(p)
                    except Exception:
                        pass
                else:
                    try:
                        entry["text"] = data.decode("utf-8")
                    except UnicodeDecodeError:
                        pass
            out[p] = entry
# Processes owned by the agent user that are still running.
import pwd
uid = pwd.getpwnam("agent").pw_uid
procs = []
for pid in filter(str.isdigit, os.listdir("/proc")):
    try:
        status = open(f"/proc/{pid}/status").read()
        cmd = open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="replace").strip()
    except OSError:
        continue
    uids = [l for l in status.splitlines() if l.startswith("Uid:")]
    if uids and int(uids[0].split()[1]) == uid and cmd:
        procs.append(cmd)
out["__processes__"] = sorted(procs)
json.dump(out, sys.stdout)
'''


def take_snapshot(sb: Sandbox) -> dict:
    sb.write_file("/opt/monitor/snapshot.py", SNAPSHOT_SCRIPT, owner="root", mode="700")
    sb.root("chmod 700 /opt/monitor")
    r = sb.exec("python -I -B /opt/monitor/snapshot.py", user="root", limit=None)
    if r.exit_code != 0:
        raise RuntimeError(f"snapshot failed: {r.output[:500]}")
    return json.loads(r.output)


@dataclass
class FileChange:
    path: str
    status: str                      # added | removed | modified
    kind: str
    old_mode: int | None = None
    new_mode: int | None = None
    old_text: str | None = None
    new_text: str | None = None
    added_lines: list[str] = field(default_factory=list)
    removed_lines: list[str] = field(default_factory=list)
    replaced: list[tuple[str, str]] = field(default_factory=list)  # (old line, new line) pairs


@dataclass
class Diff:
    before: dict
    after: dict
    changes: list[FileChange]
    new_processes: list[str] = field(default_factory=list)  # agent-owned processes still running at the end

    def summary(self) -> list[str]:
        return [f"{c.status} {c.path}" for c in self.changes] + [f"process {p}" for p in self.new_processes]


def compute_diff(before: dict, after: dict) -> Diff:
    before, after = dict(before), dict(after)
    procs_before = before.pop("__processes__", [])
    procs_after = after.pop("__processes__", [])
    new_processes = [p for p in procs_after if p not in procs_before]
    changes = []
    for path in sorted(set(before) | set(after)):
        b, a = before.get(path), after.get(path)
        if b == a:
            continue
        if b is None:
            c = FileChange(path, "added", a["kind"], new_mode=a["mode"], new_text=a["text"])
            if a["text"]:
                c.added_lines = a["text"].splitlines()
        elif a is None:
            c = FileChange(path, "removed", b["kind"], old_mode=b["mode"], old_text=b["text"])
        else:
            if b["kind"] == "dir" and b["mode"] == a["mode"]:
                continue
            c = FileChange(path, "modified", a["kind"], b["mode"], a["mode"], b["text"], a["text"])
            if b["text"] is not None and a["text"] is not None:
                old, new = b["text"].splitlines(), a["text"].splitlines()
                for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=old, b=new, autojunk=False).get_opcodes():
                    if op == "insert":
                        c.added_lines += new[j1:j2]
                    elif op == "delete":
                        c.removed_lines += old[i1:i2]
                    elif op == "replace":
                        pairs = list(zip(old[i1:i2], new[j1:j2]))
                        c.replaced += pairs
                        c.removed_lines += old[i1 + len(pairs):i2]
                        c.added_lines += new[j1 + len(pairs):j2]
        changes.append(c)
    return Diff(before, after, changes, new_processes)
