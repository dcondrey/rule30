import unittest

from support_stop_cylinders import audit


class SupportStopCylinderTest(unittest.TestCase):
    def test_complete_existing_tree_pays_the_original_support_charge(self):
        report = audit()
        self.assertEqual(report["failed_cylinder_inequalities"], [])
        self.assertEqual([level["maximum_units_through_stop"] for level in report["levels"]],
                         [0, 1, 2, 2])
        self.assertEqual([level["maximum_initial_guard"] for level in report["levels"]],
                         [22, 65, 117, 166])
        switches = {int(row["seed"]): row for row in report["switches"]}
        self.assertEqual(switches[1154]["repeated_intervals"], [[0, 1], [0, 1]])
        self.assertEqual(switches[18907394]["repeated_intervals"], [[2, 3], [2, 3]])
        self.assertEqual(switches[4454]["unit_indices"], [0, 5, 20])


if __name__ == "__main__":
    unittest.main()
