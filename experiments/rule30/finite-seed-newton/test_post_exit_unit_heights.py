import unittest

from post_exit_unit_heights import audit


class PostExitUnitHeightsTest(unittest.TestCase):
    def test_height_memory_descends_on_complete_extinction_active_histories(self):
        report = audit()
        self.assertFalse(report["counter_found"])
        sequences = {case["row"]: case for case in report["unit_height_sequences"]}
        self.assertEqual(sequences["34900836610"]["unit_start_heights"], [3, 2, 1])
        self.assertEqual(sequences["4386"]["unit_start_heights"], [0])
        self.assertEqual(sequences["1154"]["unit_sources"], [21])
        for case in sequences.values():
            heights = case["unit_start_heights"]
            if heights:
                self.assertLessEqual(heights[0], case["debt_at_extinction"])
            for before, after in zip(heights, heights[1:]):
                self.assertLess(after, before)
