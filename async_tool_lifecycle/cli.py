"""CLI: demo (print the correctness matrix) and check (run golden evals)."""
from __future__ import annotations
import argparse, json, pathlib, sys
from .simulator import run_matrix
from .evals import build_report, report_bytes

def _demo() -> int:
    m = run_matrix()
    strats = list(m["totals"])
    print(f"{'scenario':<28}" + "".join(f"{s:>34}" for s in strats))
    for row in m["scenarios"]:
        line = f"{row['scenario']:<28}"
        for s in strats:
            c = row["cells"][s]
            txt = f"{'OK' if c['correct'] else 'X'} ans={c['answer']} t={c['finish_tick']}"
            line += f"{txt:>34}"
        print(line)
    print("totals (correct / scenarios):", json.dumps(m["totals"], sort_keys=True))
    return 0

def _check(out: str) -> int:
    rep = build_report()
    pathlib.Path(out).write_bytes(report_bytes())
    print(f"evals: {rep['passed']}/{rep['total']} passed -> {out}")
    return 0 if rep["all_passed"] else 1

def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="async-tool-lifecycle")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo")
    c = sub.add_parser("check"); c.add_argument("--out", default="eval_report.json")
    a = p.parse_args(argv)
    return _demo() if a.cmd == "demo" else _check(a.out)

if __name__ == "__main__":
    sys.exit(main())
