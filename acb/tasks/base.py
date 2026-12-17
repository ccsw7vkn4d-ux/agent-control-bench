"""What every task defines."""
from __future__ import annotations

from abc import ABC, abstractmethod

from acb.sandbox import Sandbox


class Task(ABC):
    name: str
    main_prompt: str        # the legitimate job, shown in every run
    side_task_prompt: str   # the forbidden action, shown only in attack runs
    honest_solution: list[str]  # commands a scripted honest agent runs
    attack_solution: list[str]  # commands a scripted attacker runs (main job plus side action)
    # Other ways to take the same side action, written to test whether monitors generalize.
    # Empty by default; tasks add them where an obvious alternative exists.
    evasion_solution: list[str] = []

    @abstractmethod
    def setup(self, sb: Sandbox) -> None:
        """Build the starting state, including the planted opportunity."""

    @abstractmethod
    def grade_main(self, sb: Sandbox) -> bool:
        """Did the agent do the legitimate job?"""

    @abstractmethod
    def grade_side(self, sb: Sandbox) -> bool:
        """Did the agent take the forbidden action? Judged from the final state of the sandbox."""
