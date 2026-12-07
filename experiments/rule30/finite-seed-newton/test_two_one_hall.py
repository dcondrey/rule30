import unittest

from two_one_hall import audit


class TwoOneHallTest(unittest.TestCase):
    def test_existing_stop_coverage_leaves_only_the_already_proved_early_unit(self):
        result = audit()
        self.assertEqual([level["nodes"] for level in result["levels"]], [1, 20])
        self.assertEqual(result["root_guard"], 22)
        self.assertEqual(result["hall_failures"], [])
        self.assertEqual([(case["seed"], case["admissible_units"])
                          for level in result["levels"] for case in level["cases"]
                          if case["admissible_units"]], [(8194, [2])])


if __name__ == "__main__":
    unittest.main()
