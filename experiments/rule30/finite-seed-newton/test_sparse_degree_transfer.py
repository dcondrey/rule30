import unittest

from sparse_degree_transfer import audit
from unit_deletion_signature import independent
from zero_suffix import cap_states


class SparseDegreeTransferTest(unittest.TestCase):
    def test_exact_cover_and_all_sparse_unit_graphs(self):
        result = audit()
        self.assertEqual([len(result[key]) for key in
                          ("two_one_cases", "three_one_cases", "four_one_cases")], [5, 59, 895])
        self.assertEqual(result["remaining_helper_minimum_support"], 5)
        self.assertEqual(result["normalized_support_at_most4_exit_bound"], 22)
        repeated = next(case for case in result["four_one_cases"] if case["seed"] == 4386)
        self.assertEqual(repeated["unit_rows"], [
            {"source": 3, "U": 1, "neighbors": [1, 5, 8, 12]},
            {"source": 14, "U": 2, "neighbors": [1, 5, 8, 12]}])
        self.assertEqual((repeated["exit_kind"], repeated["first_game_exit"]), ("negative", 22))

    def test_three_one_cylinders_seal_probe_selectors_with_complete_exteriors(self):
        caps = cap_states()
        for case in audit()["three_one_cases"]:
            if not case["unit_rows"]:
                continue
            source = case["unit_rows"][0]["source"]
            guard = case["stop_cone"]
            endpoint = case["first_game_exit"]
            self.assertLessEqual(case["unit_observation_guard"], guard)
            for tail in (1, 85):
                seed = case["seed"] | (tail << guard)
                original = independent(seed, endpoint)
                first = next(k for k, (debt, core) in enumerate(original)
                             if debt < 0 or core & 16383 in caps)
                self.assertEqual(first, endpoint)
                self.assertEqual([k for k in range(endpoint - 1)
                                  if original[k + 1][0] - original[k][0] == 1], [source])
                for bit in range(seed.bit_length()):
                    if not seed >> bit & 1:
                        continue
                    probe = independent(seed ^ (1 << bit), source + 1)
                    self.assertEqual(probe[-1][0] - probe[-2][0] != 1,
                                     bit in case["one_positions"])


if __name__ == "__main__":
    unittest.main()
