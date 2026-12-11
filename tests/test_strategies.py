import unittest
from async_tool_lifecycle.evals import build_report
from async_tool_lifecycle.simulator import run_matrix

class TestApprovalLatency(unittest.TestCase):
    def test_always_ask_causes_missed_deadline(self):
        m = run_matrix()
        row = next(r for r in m["scenarios"] if r["scenario"] == "approval-latency-edge")
        self.assertTrue(row["cells"]["deadline+fallback"]["correct"])
        self.assertFalse(row["cells"]["deadline+fallback+always_ask"]["correct"])
        self.assertTrue(any(d["reason"] == "missed-deadline"
                            for d in row["cells"]["deadline+fallback+always_ask"]["discarded"]))
    def test_always_ask_does_not_change_wait_all(self):
        m = run_matrix()
        row = next(r for r in m["scenarios"] if r["scenario"] == "approval-latency-edge")
        self.assertTrue(row["cells"]["wait-all"]["correct"])
    def test_totals_ordering(self):
        t = run_matrix()["totals"]
        self.assertGreater(t["wait-all"], t["first-result"])
        self.assertGreaterEqual(t["deadline+fallback"], t["deadline+fallback+always_ask"])
