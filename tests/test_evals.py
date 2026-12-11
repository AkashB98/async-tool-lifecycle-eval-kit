import unittest
from async_tool_lifecycle.evals import build_report, report_bytes

class TestEvals(unittest.TestCase):
    def test_all_golden_checks_pass(self):
        r = build_report(); self.assertTrue(r["all_passed"]); self.assertEqual(r["passed"], r["total"])
    def test_report_is_byte_stable(self):
        self.assertEqual(report_bytes(), report_bytes())
        self.assertEqual(report_bytes(), report_bytes())
    def test_pins_present(self):
        ids = [c["id"] for c in build_report()["checks"]]
        self.assertIn("pin::duplicate-counted-once", ids)
        self.assertIn("pin::orphan-discarded-and-logged", ids)
