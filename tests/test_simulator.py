import unittest
from async_tool_lifecycle.scenarios import all_scenarios
from async_tool_lifecycle.simulator import run_matrix

def cell(scn, strat):
    m = run_matrix()
    return next(r for r in m["scenarios"] if r["scenario"] == scn)["cells"][strat]

class TestAnomalies(unittest.TestCase):
    def test_order_genuinely_changes_answer(self):
        # Arrival order (mul first) gives 220; declared order gives 240.
        naive = (100 * 2) + 20
        self.assertNotEqual(naive, 240)
        self.assertTrue(cell("out-of-order-dependent", "wait-all")["correct"])
        self.assertEqual(cell("out-of-order-dependent", "wait-all")["answer"], 240)
    def test_late_result_wait_all_still_correct(self):
        self.assertTrue(cell("late-result", "wait-all")["correct"])
        self.assertFalse(cell("late-result", "deadline+fallback")["correct"])
    def test_never_arriving_wait_all_unanswered(self):
        c = cell("never-arriving-result", "wait-all")
        self.assertFalse(c["answered"]); self.assertIsNone(c["answer"]); self.assertFalse(c["correct"])
    def test_never_arriving_deadline_answers_but_wrong(self):
        c = cell("never-arriving-result", "deadline+fallback")
        self.assertTrue(c["answered"]); self.assertEqual(c["answer"], 120); self.assertFalse(c["correct"])
    def test_orphan_discarded_and_logged(self):
        c = cell("orphaned-result", "wait-all")
        self.assertTrue(any(d["reason"] == "orphan-parent-finished" for d in c["discarded"]))
        self.assertEqual(c["answer"], 240)
    def test_duplicate_is_idempotent_counted_once(self):
        for strat in ("wait-all", "deadline+fallback"):
            c = cell("duplicate-result", strat)
            self.assertEqual(c["applied"].count("t-dup-c0"), 1)
            self.assertEqual(c["answer"], 240); self.assertTrue(c["correct"])
            self.assertTrue(any(d["reason"] == "duplicate-discarded" for d in c["discarded"]))
    def test_combined_duplicate_and_out_of_order(self):
        c = cell("duplicate-and-out-of-order", "wait-all")
        self.assertEqual(c["answer"], 66); self.assertTrue(c["correct"])
        self.assertEqual(c["applied"].count("t-mix-c1"), 1)
    def test_first_result_is_fast_but_usually_wrong(self):
        c = cell("clean-in-order", "first-result")
        self.assertEqual(c["finish_tick"], 1); self.assertFalse(c["correct"])
    def test_matrix_shape(self):
        m = run_matrix(); self.assertEqual(m["scenario_count"], len(all_scenarios()))
        self.assertEqual(len(m["totals"]), 4)
