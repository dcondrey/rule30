import unittest

from historical_unit_buffer import audit


class HistoricalUnitBufferTest(unittest.TestCase):
    def test_critical_buffer_is_historical_without_becoming_an_initial_deletion(self):
        report = audit()
        case = next(p for p in report["cases"] if p["row"] == "147714")
        self.assertEqual(case["initial_sigma"], 2)
        self.assertEqual(case["critical_buffer"], 1)
        self.assertEqual(case["first_actual_zero"], 1)
        self.assertEqual(case["critical_raw_row"], "1154")
        self.assertFalse(case["critical_is_initial_submask"])
