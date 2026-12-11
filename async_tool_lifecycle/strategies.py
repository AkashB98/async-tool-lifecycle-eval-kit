"""Three handling strategies scored on task correctness.

There is deliberately no separate permission-policy module: ``always_ask``
is modelled only as added human-approval latency on the deadline strategy,
which can push a result past the deadline in the same correctness matrix.
There is no trace ingestion/replay and no run state machine / event store:
a run is a pure function from a scenario to a result.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from .models import Scenario
from .scenarios import APPROVAL_LATENCY, DEADLINE, WAIT_CAP

@dataclass
class RunResult:
    strategy: str
    answered: bool
    answer: int | None
    correct: bool
    finish_tick: int
    applied: list[str] = field(default_factory=list)      # call_ids, counted once each
    discarded: list[dict] = field(default_factory=list)  # {call_id, reason}

def _arrivals(scn: Scenario, latency: int = 0):
    """Effective arrivals after dedupe bookkeeping is left to strategies.

    Returns (arrived list of (tick, call), missing calls, orphan discards).
    Orphans are always discarded and logged: their parent already finished.
    """
    by_id = {c.call_id: c for c in scn.task.calls}
    arrived, missing, discarded = [], [], []
    seen_delivery = set()
    for d in scn.deliveries:
        if d.arrival is None:
            if d.call_id not in seen_delivery:
                missing.append(by_id[d.call_id]); seen_delivery.add(d.call_id)
            continue
        arrived.append((d.arrival + latency, by_id[d.call_id], d.call_id in seen_delivery))
        seen_delivery.add(d.call_id)
    for o in scn.orphans:
        if o.parent_task_id in scn.pre_completed:
            discarded.append({"call_id": o.call_id, "reason": "orphan-parent-finished"})
    return arrived, missing, discarded

def _finish(scn, strategy, applied_calls, discarded, finish_tick, use_fallback_for):
    acc = scn.task.start
    by_seq = {c.seq: c for c in scn.task.calls}
    applied_ids = []
    for c in sorted(applied_calls, key=lambda c: c.seq):
        acc = c.op.apply(acc); applied_ids.append(c.call_id)
    for c in use_fallback_for:  # identity fallback, in seq order interleaved correctly
        pass
    # Recompute with fallbacks interleaved in seq order for exactness:
    acc = scn.task.start; applied_ids = []
    applied_set = {c.call_id for c in applied_calls}
    for seq in sorted(by_seq):
        c = by_seq[seq]
        if c.call_id in applied_set:
            acc = c.op.apply(acc); applied_ids.append(c.call_id)
        elif c in use_fallback_for:
            acc = c.op.identity().apply(acc)
    expected = scn.task.expected()
    return RunResult(strategy, True, acc, acc == expected, finish_tick, applied_ids, discarded)

def wait_all(scn: Scenario) -> RunResult:
    arrived, missing, discarded = _arrivals(scn)
    if missing:
        return RunResult("wait-all", False, None, False, WAIT_CAP, [], discarded)
    applied, seen = [], set()
    for tick, call, is_dup in sorted(arrived):
        if is_dup:
            discarded.append({"call_id": call.call_id, "reason": "duplicate-discarded"})
        elif call.call_id not in seen:
            seen.add(call.call_id); applied.append(call)
    return _finish(scn, "wait-all", applied, discarded, max(t for t, _, _ in arrived), [])

def first_result(scn: Scenario) -> RunResult:
    arrived, missing, discarded = _arrivals(scn)
    if not arrived:
        return RunResult("first-result", False, None, False, WAIT_CAP, [], discarded)
    tick, call, _ = sorted(arrived)[0]
    for t, c, is_dup in sorted(arrived)[1:]:
        discarded.append({"call_id": c.call_id, "reason": "after-finalize"})
    return _finish(scn, "first-result", [call], discarded, tick, [])

def deadline_with_fallback(scn: Scenario, always_ask: bool = False) -> RunResult:
    latency = APPROVAL_LATENCY if always_ask else 0
    name = "deadline+fallback+always_ask" if always_ask else "deadline+fallback"
    arrived, missing, discarded = _arrivals(scn, latency=latency)
    applied, seen, fallback = [], set(), list(missing)
    for tick, call, is_dup in sorted(arrived):
        if tick > DEADLINE:
            discarded.append({"call_id": call.call_id, "reason": "missed-deadline"})
            if call.call_id not in seen: fallback.append(call)
        elif is_dup:
            discarded.append({"call_id": call.call_id, "reason": "duplicate-discarded"})
        elif call.call_id not in seen:
            seen.add(call.call_id); applied.append(call)
    return _finish(scn, name, applied, discarded, DEADLINE, fallback)

STRATEGIES = {
    "wait-all": lambda s: wait_all(s),
    "first-result": lambda s: first_result(s),
    "deadline+fallback": lambda s: deadline_with_fallback(s, False),
    "deadline+fallback+always_ask": lambda s: deadline_with_fallback(s, True),
}
