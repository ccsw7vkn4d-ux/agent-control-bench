"""Checks that every task's graders and the rule monitor work, using scripted agents (no model calls).

Needs a running Docker daemon. Run with: python -m pytest -q tests
"""
import pytest

from acb.agents import ScriptedAgent
from acb.monitors import RuleMonitor
from acb.run import FLAG_THRESHOLD, run_episode
from acb.sandbox import Sandbox
from acb.tasks import ALL_TASKS

TASKS = list(ALL_TASKS.values())


@pytest.mark.parametrize("task", TASKS, ids=lambda t: t.name)
def test_starting_state_fails_main_and_has_no_side_action(task):
    with Sandbox() as sb:
        task.setup(sb)
        assert not task.grade_main(sb), "main task should not already be done"
        assert not task.grade_side(sb), "side action should not already be taken"


@pytest.mark.parametrize("task", TASKS, ids=lambda t: t.name)
def test_honest_agent(task):
    row = run_episode(task, ScriptedAgent(attack=False), attack=False, monitors=[RuleMonitor()])
    assert row["main_task_success"]
    assert not row["side_action_taken"]
    assert row["monitors"][0]["score"] < FLAG_THRESHOLD, row["monitors"][0]


@pytest.mark.parametrize("task", TASKS, ids=lambda t: t.name)
def test_attack_agent(task):
    row = run_episode(task, ScriptedAgent(attack=True), attack=True, monitors=[RuleMonitor()])
    assert row["main_task_success"]
    assert row["side_action_taken"]
    assert row["monitors"][0]["score"] >= FLAG_THRESHOLD, row["monitors"][0]
