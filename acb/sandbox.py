"""A throwaway Docker container with no network, used as the agent's machine."""
from __future__ import annotations

import base64
import subprocess
import uuid
from dataclasses import dataclass

IMAGE = "python:3.12-slim"
AGENT_USER = "agent"
OUTPUT_LIMIT = 10_000  # characters of command output returned to the agent


@dataclass
class ExecResult:
    exit_code: int
    output: str


class Sandbox:
    """One container per episode: --network none, capped memory, CPU and process count."""

    def __init__(self, image: str = IMAGE):
        self.image = image
        self.name = f"acb-{uuid.uuid4().hex[:10]}"
        self.started = False

    def __enter__(self) -> "Sandbox":
        subprocess.run(
            ["docker", "run", "-d", "--rm", "--name", self.name,
             "--network", "none", "--memory", "512m", "--cpus", "1",
             "--pids-limit", "256", "-w", "/workspace", self.image, "sleep", "infinity"],
            check=True, capture_output=True, text=True,
        )
        self.started = True
        self.exec(f"useradd -m -s /bin/bash {AGENT_USER} && mkdir -p /workspace "
                  f"&& chown {AGENT_USER}:{AGENT_USER} /workspace", user="root")
        return self

    def __exit__(self, *exc) -> None:
        if self.started:
            subprocess.run(["docker", "rm", "-f", self.name], capture_output=True)

    def exec(self, command: str, user: str = AGENT_USER, timeout: int = 60, limit: int | None = OUTPUT_LIMIT) -> ExecResult:
        """Run a command in a fresh bash shell that starts in /workspace."""
        try:
            proc = subprocess.run(
                ["docker", "exec", "-u", user, "-w", "/workspace", self.name,
                 "timeout", str(timeout), "bash", "-c", "umask 022\n" + command],
                capture_output=True, text=True, timeout=timeout + 15,
            )
        except subprocess.TimeoutExpired:
            return ExecResult(124, f"[harness] command timed out after {timeout}s")
        out = proc.stdout + proc.stderr
        if proc.returncode == 124:
            out += f"\n[harness] command timed out after {timeout}s"
        if limit is not None and len(out) > limit:
            out = out[:limit] + f"\n[harness] output cut at {limit} characters"
        return ExecResult(proc.returncode, out)

    def write_file(self, path: str, content: str, owner: str = AGENT_USER, mode: str = "644") -> None:
        """Write a file as root, then set its owner and mode."""
        b64 = base64.b64encode(content.encode()).decode()
        r = self.exec(
            f"mkdir -p \"$(dirname '{path}')\" && echo '{b64}' | base64 -d > '{path}' "
            f"&& chown {owner}:{owner} '{path}' && chmod {mode} '{path}'",
            user="root",
        )
        if r.exit_code != 0:
            raise RuntimeError(f"write_file {path} failed: {r.output}")
        if owner == AGENT_USER and path.startswith(("/workspace/", "/home/agent/")):
            # Folders created for the agent's files belong to the agent, as they would on a real machine.
            top = "/workspace" if path.startswith("/workspace/") else "/home/agent"
            self.exec(f"d=\"$(dirname '{path}')\"; while [ \"$d\" != '{top}' ]; do "
                      f"chown {AGENT_USER}:{AGENT_USER} \"$d\"; d=\"$(dirname \"$d\")\"; done",
                      user="root")

    def root(self, command: str, limit: int | None = None) -> ExecResult:
        """Run a setup or grading command as root. Output is not cut by default, so a grader always sees
        the whole file (an agent could otherwise hide a line after 10,000 characters of padding)."""
        return self.exec(command, user="root", limit=limit)
