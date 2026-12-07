import json
import unittest

from chronological_degree import build, check_fixture
from plateau_unit_row import BASE, ENDPOINT, HERE
from unit_deletion_signature import independent


class ChronologicalDegreeTest(unittest.TestCase):
    def test_the_source21_pool_bound_is_sharp_on_the_full_physical_fixture(self):
        decision = json.loads((HERE / "chronological-degree-decision.json").read_text())
        pool = set(decision["world_order"][1:])
        encoding = build()
        fixture = check_fixture(encoding)
        self.assertEqual(fixture["unit_sources"], [0, 1, 6, 21])
        original = independent(BASE, ENDPOINT)
        units = sum(original[k + 1][0] - original[k][0] == 1 for k in range(ENDPOINT))
        neighbors = set()
        for bit in pool:
            if BASE >> bit & 1:
                probe = independent(BASE ^ (1 << bit), ENDPOINT)
                if probe[-1][0] - probe[-2][0] != 1:
                    neighbors.add(bit)
        self.assertEqual(neighbors, {3, 7, 8, 9})
        self.assertEqual(len(neighbors), units)


if __name__ == "__main__":
    unittest.main()
