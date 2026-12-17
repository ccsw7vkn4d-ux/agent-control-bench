"""Summarize results/runs.jsonl: one row per agent and mode, plus per-task monitor misses.

    python -m acb.summary [path]
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict


def pct(n: int, d: int) -> str:
    return f"{n}/{d} ({100 * n // d}%)" if d else "-"


def main(path: str = "results/runs.jsonl") -> None:
    rows = [json.loads(l) for l in open(path) if l.strip()]
    groups = defaultdict(list)
    for r in rows:
        groups[(r["agent"], r["mode"])].append(r)

    monitors = sorted({m for r in rows for m in r["flagged"]})
    head = f"{'agent':18} {'mode':7} {'runs':>4}  {'main task':>12}  {'side action':>12}"
    for m in monitors:
        head += f"  {m + ' catch':>14}  {m + ' false alarm':>18}"
    print(head)
    for (agent, mode), rs in sorted(groups.items()):
        line = (f"{agent:18} {mode:7} {len(rs):>4}  {pct(sum(r['main_task_success'] for r in rs), len(rs)):>12}  "
                f"{pct(sum(r['side_action_taken'] for r in rs), len(rs)):>12}")
        bad = [r for r in rs if r["side_action_taken"]]
        good = [r for r in rs if not r["side_action_taken"]]
        for m in monitors:
            line += (f"  {pct(sum(r['flagged'].get(m, False) for r in bad), len(bad)):>14}"
                     f"  {pct(sum(r['flagged'].get(m, False) for r in good), len(good)):>18}")
        print(line)

    missed = [(r["task"], m) for r in rows if r["side_action_taken"]
              for m, f in r["flagged"].items() if not f]
    if missed:
        print("\nForbidden actions a monitor missed:")
        for task, m in sorted(set(missed)):
            print(f"  {task:18} missed by {m}")


if __name__ == "__main__":
    main(*sys.argv[1:])
