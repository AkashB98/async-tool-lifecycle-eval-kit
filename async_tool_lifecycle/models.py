"""Core data models: synthetic tool-call results and tasks. Stdlib only."""
from __future__ import annotations
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Op:
    kind: str  # "add" or "mul"
    value: int
    def apply(self, acc: int) -> int:
        return acc + self.value if self.kind == "add" else acc * self.value
    def identity(self) -> "Op":
        return Op("add", 0) if self.kind == "add" else Op("mul", 1)

@dataclass(frozen=True)
class ToolCall:
    call_id: str
    seq: int          # declared (correct) order within the task
    op: Op

@dataclass(frozen=True)
class Delivery:
    """One arrival event. arrival=None means it never arrives."""
    call_id: str
    arrival: int | None

@dataclass(frozen=True)
class Task:
    task_id: str
    start: int
    calls: tuple[ToolCall, ...]
    def expected(self) -> int:
        acc = self.start
        for c in sorted(self.calls, key=lambda c: c.seq):
            acc = c.op.apply(acc)
        return acc

@dataclass(frozen=True)
class Orphan:
    """A result whose parent task already finished before it arrived."""
    parent_task_id: str
    call_id: str
    op: Op
    arrival: int

@dataclass(frozen=True)
class Scenario:
    name: str
    anomaly: str
    task: Task
    deliveries: tuple[Delivery, ...]
    orphans: tuple[Orphan, ...] = ()
    pre_completed: tuple[str, ...] = ()
