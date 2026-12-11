"""Seeded simulator: runs every strategy over every scenario -> matrix."""
from __future__ import annotations
from .scenarios import all_scenarios
from .strategies import STRATEGIES

def run_matrix(seed: int = 42) -> dict:
    rows = []
    for scn in all_scenarios():
        cells = {}
        for name, fn in STRATEGIES.items():
            r = fn(scn)
            cells[name] = {
                "answered": r.answered, "answer": r.answer, "correct": r.correct,
                "finish_tick": r.finish_tick, "applied": r.applied,
                "discarded": sorted(r.discarded, key=lambda d: (d["call_id"], d["reason"])),
            }
        rows.append({"scenario": scn.name, "anomaly": scn.anomaly,
                     "expected": scn.task.expected(), "cells": cells})
    totals = {name: sum(1 for row in rows if row["cells"][name]["correct"])
              for name in STRATEGIES}
    return {"seed": seed, "scenarios": rows, "totals": totals,
            "scenario_count": len(rows)}
