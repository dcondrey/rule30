import unittest

from support_core_cylinders import audit


class SupportCoreCylinderTest(unittest.TestCase):
    def test_saved_capture_cylinders_pay_the_reflected_support_charge(self):
        report = audit()
        self.assertEqual(report["failed_cylinder_inequalities"], [])
        self.assertEqual([level["maximum_reflected_units_before_X"] for level in report["levels"]],
                         [0, 0, 1, 1])
        self.assertEqual([level["maximum_original_guard"] for level in report["levels"]],
                         [15, 174, 466, 502])
        self.assertEqual(sum(level["normalized_cylinders"] for level in report["levels"]), 41382)
        switches = {int(row["core"]): row for row in report["switches"]}
        self.assertEqual(switches[9]["repeated_relative_intervals"], [[-1, 0], [-1, 0]])
        self.assertEqual(switches[1]["shield"], 5)


if __name__ == "__main__":
    unittest.main()
