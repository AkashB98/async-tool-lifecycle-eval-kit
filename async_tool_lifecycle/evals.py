"""Golden evals: compare the live matrix against evals/golden.json."""
from __future__ import annotations
import json, pathlib
from .simulator import run_matrix

GOLDEN = pathlib.Path(__file__).resolve().parent.parent / "evals" / "golden.json"

def build_report(seed: int = 42) -> dict:
    matrix = run_matrix(seed)
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    checks = []
    for row, grow in zip(matrix["scenarios"], golden["scenarios"]):
        for strat in golden["strategies"]:
            want = grow["cells"][strat]
            got = row["cells"][strat]
            checks.append({
                "id": f"{row['scenario']}::{strat}",
                "passed": got["correct"] == want["correct"] and got["answer"] == want["answer"],
                "expected_correct": want["correct"], "actual_correct": got["correct"],
                "expected_answer": want["answer"], "actual_answer": got["answer"],
            })
    # Pinned invariants (idempotency + orphan handling), checked explicitly.
    by_name = {r["scenario"]: r for r in matrix["scenarios"]}
    dup = by_name["duplicate-result"]["cells"]["wait-all"]
    checks.append({"id": "pin::duplicate-counted-once",
                   "passed": dup["applied"].count("t-dup-c0") == 1 and dup["answer"] == 240,
                   "expected_correct": True, "actual_correct": dup["applied"].count("t-dup-c0") == 1,
                   "expected_answer": 240, "actual_answer": dup["answer"]})
    orph = by_name["orphaned-result"]["cells"]["wait-all"]
    checks.append({"id": "pin::orphan-discarded-and-logged",
                   "passed": any(d["reason"] == "orphan-parent-finished" for d in orph["discarded"]) and orph["answer"] == 240,
                   "expected_correct": True, "actual_correct": orph["answer"] == 240,
                   "expected_answer": 240, "actual_answer": orph["answer"]})
    passed = sum(1 for c in checks if c["passed"])
    return {"seed": matrix["seed"], "totals": matrix["totals"],
            "scenario_count": matrix["scenario_count"],
            "checks": checks, "passed": passed, "total": len(checks),
            "all_passed": passed == len(checks)}

def report_bytes(seed: int = 42) -> bytes:
    return (json.dumps(build_report(seed), indent=2, sort_keys=True) + "\n").encode()
