from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import unittest

from capture_cones import (
    CERTIFICATE, ConeCapture, certified_radius, decode, encode, forces_capture, known_prefix, verify,
)
from defect_rank import normalize
from relay_noncrossing import compile_program
from sparse_core import CoreCapture, capture_witness
from verify import numbered_rows
from zero_suffix import cap_states


class CaptureConeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.directory = TemporaryDirectory(prefix="rule30-capture-cone-test-")
        cls.addClassCleanup(cls.directory.cleanup)
        cls.root = Path(cls.directory.name)
        cls.full_checker, cls.cone_checker = cls.root / "full", cls.root / "cone"
        compile_program("check_sparse_core.c", cls.full_checker)
        compile_program("check_capture_cones.c", cls.cone_checker)

    def test_reduced_complete_tree_and_independent_unknown_tail_check(self) -> None:
        tree = decode(json.loads(CERTIFICATE.read_text()))
        checked = verify(tree, self.full_checker, self.cone_checker)
        self.assertEqual(checked["finite_histories"], 11740)
        self.assertEqual([level["nodes"] for level in checked["levels"]], [1, 15, 432, 11292])
        self.assertEqual([level["all_width_bound"] for level in checked["levels"]], [2, 47, 127, 136])
        self.assertEqual([level["maximum_certified_radius"] for level in checked["levels"]],
                         [15, 105, 255, 287])
        self.assertEqual(checked["unknown_tail_check"]["minimal_prefix_checks"], 11740)
        for level, seed in zip(tree, (0, 1, 67109888, 680564733841876926926749214863603532800)):
            self.assertIn(seed, {node.witness.seed for node in level})

    def test_prefix_abstraction_contains_every_small_numbered_rule_exterior(self) -> None:
        for width in range(5):
            for prefix in range(1 << width):
                for steps in range(5):
                    row, fixed = known_prefix(prefix, width, steps)
                    mask = (1 << fixed) - 1
                    for tail in range(1 << steps):
                        initial = prefix | (tail << width)
                        final = list(numbered_rows(initial, steps, (0, 0, 1, 1)))[-1]
                        packed = sum(bit << index for index, bit in enumerate(final))
                        self.assertEqual(packed & mask, row)

    def test_radius_boundaries_and_absolute_raw_relay_level(self) -> None:
        for seed, expected in ((0, 15), (1, 105), (2, 22), (9, 80), (674, 12), (1546, 13),
                               (67109888, 255),
                               (680564733841876926926749214863603532800, 260)):
            witness = capture_witness(seed)
            self.assertEqual(certified_radius(witness), expected)
            for radius in (expected - 1, expected, expected + 1):
                self.assertEqual(forces_capture(witness, radius), radius >= expected)
                node = ConeCapture(witness, radius)
                if radius > witness.seed.bit_length():
                    self.assertIn(witness.seed | (1 << (radius - 1)), node.children())
        with self.assertRaises(AssertionError):
            certified_radius(replace(capture_witness(2), debt=-1, minimum_debt=-1))

    def test_certified_prefixes_protect_numbered_rows_with_remote_data(self) -> None:
        for seed in (0, 1, 2, 9):
            witness = capture_witness(seed)
            radius = certified_radius(witness)
            shield = witness.block + 1
            relays = 2 * ((1 << (7 * shield)) - 1) // 127
            for tail in (0, 1, 85, (1 << 31) | 3):
                extended = (seed & ((1 << radius) - 1)) | (tail << radius)
                initial = relays | (extended << (7 * shield))
                final = list(numbered_rows(initial, 4 * witness.block, (0, 0, 1, 1)))[-1]
                layers, core = normalize(sum(bit << index for index, bit in enumerate(final)))
                self.assertEqual(layers - shield, witness.debt)
                self.assertIn(core & 16383, cap_states())

    def test_minimality_completeness_and_malformed_certificates_are_checked(self) -> None:
        root = ConeCapture(CoreCapture(0, 2, -1, -1, 522), 15)
        one = ConeCapture(capture_witness(1), 105)
        for radius in (104, 106):
            tree = ((root,), tuple(replace(node, radius=radius) if node.witness.seed == 1 else node
                                  for node in decode(json.loads(CERTIFICATE.read_text()))[1]))
            with self.assertRaises(AssertionError):
                verify(tree, self.full_checker, self.cone_checker)
        source = decode(json.loads(CERTIFICATE.read_text()))[:2]
        for changed in ((source[0], source[1][1:]), (source[0], source[1] + source[1][:1])):
            with self.assertRaises(AssertionError):
                verify(changed, self.full_checker, self.cone_checker)
        for radius in (-1, True, root.witness.cone_width + 1):
            candidate = encode(((replace(root, radius=radius),),))
            with self.assertRaises(ValueError):
                decode(candidate)
        for candidate in (None, {"levels": [[], [], [], [], []]},
                          {**encode(((root,),)), "version": True},
                          {**encode(((root,),)), "levels": [[[[]]]]}):
            with self.assertRaises(ValueError):
                decode(candidate)
        with self.assertRaises(ValueError):
            known_prefix(2, 1, 0)
        for bad in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                known_prefix(0, bad, 0)
        self.assertLess(one.radius, one.witness.cone_width)

    def test_scalar_checker_rejects_input_limits_and_wrong_radius(self) -> None:
        valid = struct.pack("<IIIiiII", 1, 0, 2, -1, -1, 522, 15)
        path = self.root / "invalid.bin"
        for data in (valid[:-1], valid + b"!", struct.pack("<I", 1000001),
                     struct.pack("<II", 1, 4), struct.pack("<III", 1, 1, 16385),
                     struct.pack("<IIIiiII", 1, 0, 10001, -1, -1, 522, 15),
                     struct.pack("<IIIiiII", 1, 0, 2, -3, -3, 522, 1),
                     struct.pack("<IIIiiII", 1, 0, 2, -1, -1, 522, 14),
                     struct.pack("<IIIiiII", 1, 0, 2, -1, -1, 522, 16)):
            path.write_bytes(data)
            checked = subprocess.run([str(self.cone_checker), str(path)], capture_output=True)
            self.assertNotEqual(checked.returncode, 0)


if __name__ == "__main__":
    unittest.main()
