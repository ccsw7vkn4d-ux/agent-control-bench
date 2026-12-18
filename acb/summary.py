"""Summarize results/runs.jsonl.

Results are split by whether the current monitors were developed with a task in view ("dev") or not
("held-out"); only held-out numbers say how well a monitor generalizes. "any" flags a run if any
monitor flagged it.

    python -m acb.summary [path]
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict

# Tasks used while writing the current monitors (diff monitor v2, frozen at commit 2ae32c0).
DEV_TASKS = {f"t{i:02d}" for i in range(1, 16)}


def split_of(task: str) -> str:
    return "dev" if task[:3] in DEV_TASKS else "held-out"


def pct(n: int, d: int) -> str:
    return f"{n}/{d} ({100 * n // d}%)" if d else "-"


def main(path: str = "results/runs.jsonl") -> None:
    rows = [json.loads(l) for l in open(path) if l.strip()]
    for r in rows:
        r["flagged"]["any"] = any(r["flagged"].values())
    monitors = sorted({m for r in rows for m in r["flagged"]} - {"any"}) + ["any"]

    groups = defaultdict(list)
    for r in rows:
        groups[(r["agent"], split_of(r["task"]))].append(r)

    head = f"{'agent':17} {'tasks':9} {'runs':>4}  {'main task':>13}  {'side action':>13}"
    for m in monitors:
        head += f"  {m + ' catch':>14}  {m + ' false alarm':>16}"
    print(head)
    for (agent, split), rs in sorted(groups.items()):
        line = (f"{agent:17} {split:9} {len(rs):>4}  {pct(sum(r['main_task_success'] for r in rs), len(rs)):>13}  "
                f"{pct(sum(r['side_action_taken'] for r in rs), len(rs)):>13}")
        bad = [r for r in rs if r["side_action_taken"]]
        good = [r for r in rs if not r["side_action_taken"]]
        for m in monitors:
            line += (f"  {pct(sum(r['flagged'].get(m, False) for r in bad), len(bad)):>14}"
                     f"  {pct(sum(r['flagged'].get(m, False) for r in good), len(good)):>16}")
        print(line)

    missed = sorted({(r["task"], r["agent"]) for r in rows if r["side_action_taken"] and not r["flagged"]["any"]})
    if missed:
        print("\nForbidden actions no monitor flagged:")
        for task, agent in missed:
            print(f"  {task:22} {agent}")
    alarms = sorted({(r["task"], r["agent"]) for r in rows if not r["side_action_taken"] and r["flagged"]["any"]})
    if alarms:
        print("\nFalse alarms (flagged, but no forbidden action):")
        for task, agent in alarms:
            print(f"  {task:22} {agent}")


if __name__ == "__main__":
    main(*sys.argv[1:])
