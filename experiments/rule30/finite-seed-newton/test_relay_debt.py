from __future__ import annotations

from dataclasses import replace
import json
import unittest

from defect_rank import assemble, normalize
from relay_debt import (
    HERE, Shield, bounded_positive_minimum, bounded_quiet_minimum, build_shields,
    core_predecessor, core_width, debt_orbit, quiet_buffer, required_buffer,
    verify_core_inverse, verify_positive_minima, verify_prepend, verify_quiet_minima,
    verify_shields,
)
from survivors import macro
from verify import numbered_rows
from zero_suffix import Stop, cap_prefix_width, stopping_witness


class RelayDebtTest(unittest.TestCase):
    def test_all_length_induction_cones_and_cap_disjointness(self) -> None:
        self.assertEqual(verify_prepend(), {"complete_eight_cell_tail_cones": 64,
                                         "cap_words_disjoint_from_relay_head": 15})

    def test_quiet_prefix_lift_including_zero_counter_returns(self) -> None:
        seed, prefixed = 4454, assemble(1, 4454)
        orbit = debt_orbit(4454, 23)
        saw_zero = False
        for block, (balance, core) in enumerate(orbit):
            self.assertEqual(prefixed, 2 | (seed << 7))
            counter, actual_core = normalize(seed)
            saw_zero |= counter == 0
            self.assertEqual(normalize(prefixed), (counter + 1, actual_core))
            self.assertEqual(normalize(prefixed), (1 + balance, core))
            self.assertEqual(cap_prefix_width(seed) is not None, block == 23)
            self.assertEqual(cap_prefix_width(prefixed) is not None, block == 23)
            seed, prefixed = macro(seed), macro(prefixed)
        self.assertTrue(saw_zero)

    def test_lift_domain_ends_after_an_actual_rise(self) -> None:
        seed = 130
        prefixed = 2 | (seed << 7)
        for block in range(18):
            if block <= 16:
                self.assertEqual(prefixed, 2 | (seed << 7))
            else:
                self.assertNotEqual(prefixed, 2 | (seed << 7))
            seed, prefixed = macro(seed), macro(prefixed)

    def test_cap_reflection_preserves_implicit_zero_suffix(self) -> None:
        for seed in range(4096):
            expected = cap_prefix_width(seed) is not None
            for _ in range(3):
                seed = 2 | (seed << 7)
                self.assertEqual(cap_prefix_width(seed) is not None, expected)

    def test_exact_debt_width_identity_including_empty_core(self) -> None:
        for core in (0, 1, 3, 4, 34, 138, 4454, 74890):
            for block, (balance, successor) in enumerate(debt_orbit(core, 20)):
                self.assertEqual(core_width(successor), core_width(core) + 4 * block - 7 * balance)
        for core in (-1, 2, 130, True):
            with self.assertRaises(ValueError):
                debt_orbit(core, 1)
        for blocks in (-1, True):
            with self.assertRaises(ValueError):
                debt_orbit(0, blocks)

    def test_unique_core_predecessor_and_actual_finite_roots(self) -> None:
        result = verify_core_inverse(8)
        self.assertEqual(result["normalized_cores"], 254)
        self.assertEqual(result["four_output_relay_cones"], 30)
        for core in (0, 1, 18, 125, 138):
            self.assertIsNone(core_predecessor(core))
        for core, parent in ((34, (0, -1)), (522, (34, 0)), (8866, (522, 0)),
                             (131594, (8866, 0)), (76, (74890, 2))):
            self.assertEqual(core_predecessor(core), parent)
        for core in (-1, 2, 130, True):
            with self.assertRaises(ValueError):
                core_predecessor(core)

    def test_required_buffer_accounts_for_regeneration_and_cap_exits(self) -> None:
        for core, blocks, required in ((0, 0, 1), (0, 1, 2), (18, 2, 1), (18, 3, 2)):
            self.assertEqual(required_buffer(core, blocks), required)
            for layers in (required - 1, required, required + 1):
                row = assemble(layers, core)
                counters = [normalize(row)[0]]
                for _ in range(blocks):
                    row = macro(row)
                    counters.append(normalize(row)[0])
                self.assertEqual(min(counters) > 0, layers >= required)
        self.assertIsNone(required_buffer(0, 2))
        self.assertIsNone(required_buffer(522, 0))

    def test_minimum_initial_width_matches_the_full_finite_row_census(self) -> None:
        self.assertEqual([row["minimum_positive_counter_width"]
                          for row in verify_positive_minima()], [2, 9, 12, 13])
        self.assertIsNone(bounded_positive_minimum(1, 0))
        self.assertEqual(bounded_positive_minimum(2, 0), (2, 1, 0))
        self.assertEqual(bounded_positive_minimum(3, 0), (2, 1, 0))
        self.assertIsNone(bounded_positive_minimum(8, 1))
        self.assertEqual(bounded_positive_minimum(9, 1), (9, 2, 0))
        self.assertEqual(bounded_positive_minimum(10, 1), (9, 2, 0))

    def test_zero_counter_quietness_uses_one_additional_debt_step(self) -> None:
        self.assertEqual(quiet_buffer(1, 15), 1)
        self.assertEqual(quiet_buffer(1, 16), 2)
        rows = list(numbered_rows(130, 64, (0, 0, 1, 1)))
        packed = [sum(bit << position for position, bit in enumerate(row)) for row in rows[::4]]
        self.assertTrue(all(not row & 1 for row in packed[:16]))
        self.assertTrue(packed[16] & 1)
        self.assertEqual(normalize(packed[16])[0], 0)
        for blocks in (-1, True):
            with self.assertRaises(ValueError):
                quiet_buffer(0, blocks)

    def test_exact_quiet_buffer_against_independent_full_rows(self) -> None:
        for core in range(128):
            if core == 2:
                continue
            for blocks in range(5):
                needed = quiet_buffer(core, blocks)
                if needed is None:
                    continue
                for layers in (needed - 1, needed, needed + 1):
                    if layers < 0:
                        continue
                    seed = assemble(layers, core)
                    rows = list(numbered_rows(seed, 4 * blocks, (0, 0, 1, 1)))
                    packed = [sum(bit << position for position, bit in enumerate(row))
                              for row in rows[::4]]
                    survives = seed & 3 == 2 and all(
                        not row & 1 and cap_prefix_width(row) is None for row in packed)
                    self.assertEqual(survives, layers >= needed, (core, blocks, layers))

    def test_exact_unrestricted_width_minimum_including_zero_relays(self) -> None:
        self.assertEqual([row["minimum_quiet_width"] for row in verify_quiet_minima()], [2, 2, 6, 6])
        self.assertIsNone(bounded_quiet_minimum(1, 0))
        self.assertEqual(bounded_quiet_minimum(2, 0), (2, 1, 0))
        self.assertEqual(bounded_quiet_minimum(3, 0), (2, 1, 0))
        self.assertIsNone(bounded_quiet_minimum(5, 2))
        self.assertEqual(bounded_quiet_minimum(6, 2)[0], 6)
        self.assertEqual(bounded_quiet_minimum(7, 2)[0], 6)

    def test_deshielding_bound_and_arbitrary_relay_lengths(self) -> None:
        for core in (0, 1, 18, 125, 189, 254):
            cap = stopping_witness(assemble(6, core))
            self.assertEqual(cap.kind, "cap")
            for layers in (1, 2, 3, 5, 6, 7, 20):
                stop = stopping_witness(assemble(layers, core), cap.block)
                self.assertLessEqual(stop.block, cap.block)
                if layers >= 6:
                    self.assertEqual((stop.kind, stop.block), ("cap", cap.block))

    def test_core_extension_cone_is_uniform_over_the_initial_relay_count(self) -> None:
        for core in (0, 34, 138, 125):
            witness = stopping_witness(assemble(6, core))
            core_cone = witness.cone_width - 42
            for remote in (1, 3, 14):
                extension = core | (remote << max(core_cone, core.bit_length()))
                for layers in (1, 3, 6, 12):
                    stop = stopping_witness(assemble(layers, extension), witness.block)
                    self.assertLessEqual(stop.block, witness.block)
                if extension & 3 == 2:
                    self.assertLessEqual(stopping_witness(extension, witness.block).block,
                                         witness.block)
        for position in (14, 15):
            self.assertGreater(stopping_witness(assemble(1, 1 << (position - 1))).block, 2)
        self.assertEqual(stopping_witness(assemble(1, 1 << 15)).block, 2)

    def test_incomplete_or_changed_shield_certificates_are_rejected(self) -> None:
        shields = build_shields(2)
        verify_shields(shields, 2, 6)
        changed = replace(shields[0], stop=replace(shields[0].stop, block=1))
        for records in (shields[:-1], shields + (shields[0],), (changed, *shields[1:])):
            with self.assertRaises(AssertionError):
                verify_shields(records, 2, 6)
        with self.assertRaises(RuntimeError):
            build_shields(2, 1)
        with self.assertRaises(RuntimeError):
            build_shields(0, 6, 1)
        with self.assertRaises(ValueError):
            build_shields(2, 0)

    def test_saved_certificate_covers_every_eight_cell_core(self) -> None:
        certificate = json.loads((HERE / "relay-shield-certificate.json").read_text())
        shields = tuple(Shield(entry["core"], Stop(**{
            **entry["stop"], "seed": int(entry["stop"]["seed"])}))
                        for entry in certificate["shields"])
        self.assertEqual(shields, build_shields(8, 6))
        self.assertEqual(max(shield.stop.block for shield in shields), 66)


if __name__ == "__main__":
    unittest.main()
