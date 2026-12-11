"""Deterministic, synthetic scenarios. All data is invented; no personal data.

Every scenario is a single task whose correct answer depends on applying
tool results in declared ``seq`` order. Arrival times are explicit ticks,
so runs are byte-stable. The simulator accepts a seed (recorded in the
report) but scenario definitions do not depend on randomness.
"""
from __future__ import annotations
from .models import Delivery, Op, Orphan, Scenario, Task, ToolCall

DEADLINE = 10
WAIT_CAP = 50
APPROVAL_LATENCY = 5  # ticks added by an always_ask human-approval step

def _task(tid, start, ops):
    return Task(tid, start, tuple(ToolCall(f"{tid}-c{i}", i, op) for i, op in enumerate(ops)))

def all_scenarios() -> list[Scenario]:
    A, M = Op, Op
    return [
        Scenario("clean-in-order", "none",
            _task("t-clean", 100, [Op("add", 20), Op("mul", 2)]),
            (Delivery("t-clean-c0", 1), Delivery("t-clean-c1", 3))),
        Scenario("late-result", "late",
            _task("t-late", 100, [Op("add", 20), Op("mul", 2)]),
            (Delivery("t-late-c0", 1), Delivery("t-late-c1", 25))),
        Scenario("duplicate-result", "duplicate",
            _task("t-dup", 100, [Op("add", 20), Op("mul", 2)]),
            (Delivery("t-dup-c0", 1), Delivery("t-dup-c0", 2), Delivery("t-dup-c1", 3))),
        Scenario("out-of-order-dependent", "out-of-order",
            _task("t-ooo", 100, [Op("add", 20), Op("mul", 2)]),
            (Delivery("t-ooo-c1", 1), Delivery("t-ooo-c0", 2))),
        Scenario("orphaned-result", "orphan",
            _task("t-orph", 100, [Op("add", 20), Op("mul", 2)]),
            (Delivery("t-orph-c0", 1), Delivery("t-orph-c1", 3)),
            orphans=(Orphan("legacy-task", "ghost-c0", Op("add", 999), 2),),
            pre_completed=("legacy-task",)),
        Scenario("never-arriving-result", "never-arrives",
            _task("t-never", 100, [Op("add", 20), Op("mul", 2)]),
            (Delivery("t-never-c0", 1), Delivery("t-never-c1", None))),
        Scenario("approval-latency-edge", "late-via-approval",
            _task("t-appr", 50, [Op("add", 10), Op("mul", 3)]),
            (Delivery("t-appr-c0", 2), Delivery("t-appr-c1", 8))),
        Scenario("duplicate-and-out-of-order", "duplicate+out-of-order",
            _task("t-mix", 10, [Op("add", 5), Op("add", 7), Op("mul", 3)]),
            (Delivery("t-mix-c2", 1), Delivery("t-mix-c1", 2),
             Delivery("t-mix-c1", 3), Delivery("t-mix-c0", 4))),
    ]
