import unittest

from relay_hole_capture import audit


class RelayHoleCaptureTest(unittest.TestCase):
    def test_the_fixed_probe_shield_exposes_a_fifteen_cell_capture_cylinder(self):
        report = audit()
        self.assertEqual(report["first_X"], 2)
        self.assertEqual(report["unit_sources"], [])
        self.assertEqual(report["signed_initial_guard"], 15)
        self.assertEqual(report["initial_prefix"], 256)
        self.assertEqual(report["debt_record"], [0] + [-1] * 22)
        self.assertEqual(report["physical_stop"]["initial_guard"], 176)
        self.assertEqual(report["physical_stop"]["explicit_stop_width"], 168)


if __name__ == "__main__":
    unittest.main()
