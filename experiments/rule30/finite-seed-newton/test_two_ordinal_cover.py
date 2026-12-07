import unittest

from two_ordinal_cover import build, fixtures


class TwoOrdinalCoverTest(unittest.TestCase):
    def test_selected_least_one_uses_the_same_input_as_all_seven_worlds(self):
        encoding, least = build()
        checked = fixtures(encoding, least)
        rows = {(row["seed"], row["selected_endpoint"]): row for row in checked}
        late = rows[4386, 15]
        self.assertEqual(late["least_nonhead_bit"], 5)
        values = late["selected_world_unit_values"]
        self.assertEqual([values[str(bit)] for bit in (2, 3, 4, 6)], [1, 1, 1, 1])
        self.assertEqual([values["None"], values["1"], values["5"]], [1, 0, 0])
        self.assertEqual(rows[4454, 21]["unit_count"], 3)
        self.assertEqual(rows[138, 1]["least_nonhead_bit"], 3)


if __name__ == "__main__":
    unittest.main()
