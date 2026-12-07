import unittest

from pysat.solvers import Cadical153

from source21_ordinal_cover import BASE, build, fixture, require_failure


class Source21OrdinalCoverTest(unittest.TestCase):
    def test_least_present_bit_excludes_the_head_failure_fixture(self):
        encoding, least = build()
        checked = fixture(encoding, least)
        values = checked["unit_values"]
        self.assertEqual([values["None"], values["1"], values["3"]], [1, 1, 0])
        self.assertEqual([values[str(bit)] for bit in (2, 4, 5, 6)], [1, 1, 1, 1])
        require_failure(encoding, least)
        fixed = [literal if BASE >> j & 1 else -literal for j, literal in enumerate(encoding.initial)]
        with Cadical153(bootstrap_with=encoding.clauses) as solver:
            self.assertFalse(solver.solve(assumptions=fixed))


if __name__ == "__main__":
    unittest.main()
