from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import unittest

from defect_rank import assemble, normalize
from relay_noncrossing import compile_program
from sparse_core import (
    CERTIFICATE, MAX_POSITION, CoreCapture, build_tree, capture_witness, children,
    decode, encode, verify_tree,
)
from verify import numbered_rows
from zero_suffix import cap_states


class SparseCoreTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.directory = TemporaryDirectory(prefix="rule30-sparse-core-test-")
        cls.addClassCleanup(cls.directory.cleanup)
        cls.root = Path(cls.directory.name)
        cls.checker = cls.root / "checker"
        compile_program("check_sparse_core.c", cls.checker)

    def test_complete_saved_initial_core_induction(self) -> None:
        tree = decode(json.loads(CERTIFICATE.read_text()))
        checked = verify_tree(tree, self.checker)
        self.assertEqual(checked["finite_histories"], 42158)
        self.assertEqual([r["nodes"] for r in checked["levels"]], [1, 15, 760, 41382])
        self.assertEqual([r["all_width_bound"] for r in checked["levels"]], [2, 47, 127, 136])
        self.assertEqual([r["maximum_initial_cone"] for r in checked["levels"]],
                         [15, 174, 466, 502])
        self.assertEqual(build_tree(1), tree[:2])

    def test_sharp_cores_and_reused_resource_against_complete_numbered_rows(self) -> None:
        for seed, stop in ((0, 2), (1, 47), (9, 34), (67109888, 127),
                           (680564733841876926926749214863603532800, 136)):
            witness = capture_witness(seed, stop)
            self.assertEqual(witness.block, stop)
            shield = 1 - min(0, witness.minimum_debt)
            layers, core = normalize(seed)
            initial = assemble(shield + layers, core)
            minimum = layers
            previous_debt = layers
            restorations = []
            zero_run = maximum_zero_run = 0
            for time, row in enumerate(numbered_rows(initial, 4 * stop, (0, 0, 1, 1))):
                if time % 4:
                    continue
                packed = sum(bit << index for index, bit in enumerate(row))
                current_layers, current_core = normalize(packed)
                minimum = min(minimum, current_layers - shield)
                debt = current_layers - shield
                if time:
                    change = debt - previous_debt
                    zero_run = zero_run + 1 if change == 0 else 0
                    maximum_zero_run = max(maximum_zero_run, zero_run)
                    if change > 0:
                        restorations.append((time // 4 - 1, previous_debt, debt))
                previous_debt = debt
                self.assertGreater(current_layers, 0)
                self.assertFalse(packed & 1)
                self.assertEqual(current_core & 16383 in cap_states(), time == 4 * stop)
            self.assertEqual(current_layers - shield, witness.debt)
            self.assertEqual(minimum, witness.minimum_debt)
            self.assertEqual(current_core & 16383, witness.cap)
            if seed == 1:
                self.assertEqual(restorations, [(20, -2, -1), (33, -3, -2), (44, -4, -3)])
                self.assertEqual(maximum_zero_run, 15)
            if seed == 9:
                repeated = [event[0] for event in restorations if event[1:] == (-1, 0)]
                self.assertEqual(repeated, [6, 21])

    def test_raw_relay_truncations_keep_the_absolute_cap_cone(self) -> None:
        empty, relay = capture_witness(0), capture_witness(2)
        self.assertEqual(empty, CoreCapture(0, 2, -1, -1, 522))
        self.assertEqual(relay, CoreCapture(2, 2, 0, 0, 522))
        self.assertEqual((empty.cone_width, relay.cone_width), (15, 22))
        self.assertEqual(children(empty), tuple(1 << index for index in range(15)))
        self.assertIn(2 | (1 << 6), children(relay))
        self.assertIn(2 | (1 << 21), children(relay))
        for witness in (empty, relay):
            for site in (witness.cone_width - 1, witness.cone_width, witness.cone_width + 1):
                seed = witness.seed | (1 << (site - 1))
                self.assertEqual(seed in children(witness), site <= witness.cone_width)

    def test_remote_initial_ones_cannot_remove_the_witness(self) -> None:
        for seed in (0, 1, 2, 522, 67109888):
            witness = capture_witness(seed)
            boundary = max(seed.bit_length(), witness.cone_width)
            for tail in (1, 85, (1 << 127) | 3):
                extended = seed | (tail << boundary)
                self.assertLessEqual(capture_witness(extended, witness.block).block, witness.block)

    def test_budget_exhaustion_and_exact_stop_boundary(self) -> None:
        for limit in (126, 127, 128):
            if limit < 127:
                with self.assertRaises(RuntimeError):
                    capture_witness(67109888, limit)
            else:
                self.assertEqual(capture_witness(67109888, limit).block, 127)
        self.assertEqual(capture_witness(522, 0).block, 0)
        for bad in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                capture_witness(bad)
            with self.assertRaises(ValueError):
                build_tree(bad)
        with self.assertRaises(ValueError):
            build_tree(4)

    def test_missing_duplicate_and_changed_witnesses_are_rejected(self) -> None:
        tree = build_tree(1)
        for altered in ((tree[0], tree[1][1:]), (tree[0], tree[1] + tree[1][:1])):
            with self.assertRaises(AssertionError):
                verify_tree(altered, self.checker)
        root = tree[0][0]
        for changed in (replace(root, block=3), replace(root, debt=0),
                        replace(root, minimum_debt=-2), replace(root, cap=674)):
            with self.assertRaises(AssertionError):
                verify_tree(((changed,),), self.checker)

    def test_certificate_types_positions_and_checker_input_limits(self) -> None:
        certificate = encode(build_tree(1))
        for key, value in (("version", True), ("max_initial_ones", 4), ("levels", [])):
            with self.assertRaises(ValueError):
                decode({**certificate, key: value})
        for site in (0, True, MAX_POSITION + 1):
            bad = {**certificate, "levels": [certificate["levels"][0], [[[site], 2, 0, -1, 522]]]}
            with self.assertRaises(ValueError):
                decode(bad)
        for site in (MAX_POSITION - 1, MAX_POSITION):
            candidate = {**certificate, "levels": [certificate["levels"][0],
                                                   [[[site], 2, -1, -1, 522]]]}
            self.assertEqual(decode(candidate)[1][0].seed.bit_length(), site)
        oversized_cone = {"version": 1, "max_initial_ones": 0,
                          "levels": [[[[], 10000, 20000, 0, 522]]]}
        with self.assertRaises(ValueError):
            decode(oversized_cone)
        valid = struct.pack("<II IiiI", 1, 0, 2, -1, -1, 522)
        path = self.root / "invalid.bin"
        for data in (valid[:-1], valid + b"!", struct.pack("<I", 1000001), struct.pack("<II", 1, 4),
                     struct.pack("<III", 1, 1, MAX_POSITION + 1)):
            path.write_bytes(data)
            checked = subprocess.run([str(self.checker), str(path)], capture_output=True)
            self.assertNotEqual(checked.returncode, 0)


if __name__ == "__main__":
    unittest.main()
