import unittest

from cellwise_deletion_product import audit, closure


class CellwiseDeletionProductTest(unittest.TestCase):
    def test_a_valid_source21_original_breaks_the_pointwise_or_relation(self):
        result = audit()
        self.assertEqual(result["source21_unit_indicators"], [1, 1, 0])
        self.assertEqual(result["first_violated_microstep"], 1)
        self.assertEqual(result["first_violated_cell"], 163)
        self.assertEqual(result["output_shape"], 3)
        self.assertEqual(result["original_stop"]["stop"], 24)

    def test_independent_neighbor_closure_leaves_no_three_world_restriction(self):
        self.assertEqual(closure({0, 5, 6, 7}), set(range(8)))


if __name__ == "__main__":
    unittest.main()
