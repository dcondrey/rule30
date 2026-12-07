from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from defect_rank import assemble, normalize
from first_fresh_key import CERTIFICATE, DEBTS, RUPChecker, check_proof, numbered_formula, renamed_formula, verify
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_prefix_width


class FirstFreshKeyTest(unittest.TestCase):
    def test_registered_prefix_has_a_checked_refutation(self) -> None:
        self.assertEqual(verify(), {"variables": 4221, "clauses": 32726, "checked_RUP_additions": 464})

    def test_unproved_premises_and_a_false_empty_clause_are_rejected(self) -> None:
        with TemporaryDirectory(prefix="rule30-false-refutation-") as directory:
            proof = Path(directory) / "false.drat"
            proof.write_text("i -1 0\n0\n")
            with self.assertRaisesRegex(AssertionError, "not RUP"):
                check_proof(1, [(1,)], proof)
        checker = RUPChecker(2, [(1, 2), (-1, 2)])
        self.assertTrue(checker.proves((2,)))
        checker.add((2,))
        self.assertFalse(checker.proves(()))
        self.assertFalse(checker.proves((1,)))

    def test_literal_map_must_preserve_every_variable(self) -> None:
        saved = json.loads(CERTIFICATE.read_text())
        changed = list(saved["literal_map"])
        changed[0] = changed[1]
        with self.assertRaisesRegex(AssertionError, "not bijective"):
            renamed_formula(changed)

    def test_complete_numbered_rows_realize_every_premise(self) -> None:
        saved = json.loads((CERTIFICATE.parent / "first-fresh-key-witness.json").read_text())
        seed = saved["seed"]
        variables, clauses = numbered_formula()
        values = [False] * (variables + 1)
        for j in range(62):
            values[j + 1] = bool(seed >> j & 1)
        variable = 62
        for time, row in enumerate(numbered_rows(seed, 48, DRIVE)):
            if not time:
                continue
            for position in range(62 + time):
                variable += 1
                values[variable] = bool(row[position]) if position < len(row) else False
        self.assertEqual(variable, variables - 7)
        failed = [index for index, clause in enumerate(clauses)
                  if not any(values[abs(literal)] == (literal > 0) for literal in clause)]
        self.assertEqual(failed, [len(clauses) - 1])
        states = debt_orbit(seed, 13)
        self.assertEqual(tuple(d for d, v in states[:13]), DEBTS)
        self.assertEqual(tuple(states[k][1] & 16383 for k in range(9, 13)),
                         (7138, 14922, 13858, 3210))
        earlier = [v & 31 for d, v in states[:13] if d == 1]
        self.assertNotIn(26, earlier)
        self.assertEqual((states[13][0], states[13][1] & 31), (1, 26))

    def test_3210_forces_one_restoration_and_residue_twenty_six(self) -> None:
        for exterior in range(16):
            seed = 3210 | (exterior << 14)
            last = list(numbered_rows(seed, 4, DRIVE))[-1]
            d, v = normalize(sum(bit << j for j, bit in enumerate(last)))
            self.assertEqual((d, v & 31), (1, 26), exterior)

    def test_local_residue_formulas_and_their_counterexamples(self) -> None:
        residues = set()
        for exterior in range(16):
            seed = 15754 | (exterior << 14)
            row = list(numbered_rows(seed, 4, DRIVE))[-1]
            d, v = normalize(sum(bit << j for j, bit in enumerate(row)))
            self.assertEqual(d, 1)
            residues.add(v & 31)
            if seed == 32138:
                self.assertEqual(v, 3894)
        self.assertEqual(residues, {6, 22})
        for exterior in range(64):
            seed = 26 | (exterior << 5)
            row = list(numbered_rows(seed, 4, DRIVE))[-1]
            self.assertEqual(normalize(sum(bit << j for j, bit in enumerate(row)))[0], 0)
        self.assertEqual(debt_orbit(26, 1), ((0, 26), (0, 418)))
        for seed in (26, 32138):
            self.assertEqual(seed & 3, 2)
            self.assertNotEqual(seed & 127, 2)
            self.assertIsNone(cap_prefix_width(seed))

    def test_prefix_witness_minimum_in_its_fixed_source_class(self) -> None:
        for exterior in range(3737):
            seed = 15754 + (exterior << 14)
            valid = True
            for time, row in enumerate(numbered_rows(seed, 48, DRIVE)):
                if time % 4:
                    continue
                block = time // 4
                physical = sum(bit << j for j, bit in enumerate(row))
                d, v = normalize(physical)
                if physical & 3 != 2 or d != DEBTS[block] or cap_prefix_width(v) is not None:
                    valid = False
                    break
                if block >= 9 and v & 16383 != (7138, 14922, 13858, 3210)[block - 9]:
                    valid = False
                    break
            self.assertEqual(valid, exterior == 3736, seed)

    def test_refuted_prefix_witness_and_its_exit_cylinder(self) -> None:
        saved = json.loads((CERTIFICATE.parent / "first-fresh-key-witness.json").read_text())
        seed = saved["seed"]
        end = saved["first_exit"]["block"]
        cone = saved["cylinder_bits"]
        base = debt_orbit(seed, end)
        self.assertEqual(base, tuple(tuple(state) for state in saved["orbit_to_exit"]))
        self.assertEqual(max(18 + 7 * d + 4 * k for k, (d, v) in enumerate(base)), cone)
        for value in (seed, seed + (1 << cone), seed + (1 << (cone + 60))):
            actual = tuple((m - 2, v)
                           for m, v in (normalize(sum(bit << j for j, bit in enumerate(row)))
                                        for time, row in enumerate(numbered_rows(assemble(2, value), 4 * end, DRIVE))
                                        if time % 4 == 0))
            self.assertEqual(actual, debt_orbit(value, end))
            self.assertEqual(tuple((d, v & ((1 << 18) - 1)) for d, v in actual),
                             tuple((d, v & ((1 << 18) - 1)) for d, v in base))
            self.assertTrue(all(d >= 0 and cap_prefix_width(v) is None for d, v in actual[:-1]))
            if saved["first_exit"]["kind"] == "X":
                self.assertEqual(cap_prefix_width(actual[-1][1]), 14)
                self.assertEqual(actual[-1][1] & 16383, saved["first_exit"]["cap"])
            else:
                self.assertEqual(actual[-1][0], -1)


if __name__ == "__main__":
    unittest.main()
