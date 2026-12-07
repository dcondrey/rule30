from __future__ import annotations

import json
from pathlib import Path
import random
import struct
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import relay_noncrossing
from defect_rank import core_step, normalize
from relay_debt import debt_orbit
from relay_noncrossing import (
    CERTIFICATE, compile_program, decode, encode, validate_constants, verify,
)
from relay_crossing_search import forced_prefixes
from verify import numbered_rows
from zero_suffix import cap_prefix_width


class RelayNoncrossingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.directory = TemporaryDirectory(prefix="rule30-noncrossing-test-")
        cls.addClassCleanup(cls.directory.cleanup)
        cls.root = Path(cls.directory.name)
        cls.checker = cls.root / "checker"
        compile_program("check_relay_noncrossing.c", cls.checker)

    def test_complete_closed_certificate_with_independent_numbered_gates(self) -> None:
        validate_constants()
        checked = verify(json.loads(CERTIFICATE.read_text()), self.checker)
        self.assertEqual(checked["states"], 195603)
        self.assertEqual(checked["checked_prefix_cones"], 13523007)
        self.assertEqual(checked["double_creation_prefixes"], 6)
        self.assertEqual(checked["same_level_double_creation_targets"], 0)
        self.assertGreater(checked["checked_zero_debt_targets"], 0)

    def test_unit_interval_repetition_is_outside_the_new_exclusion(self) -> None:
        orbit = debt_orbit(9, 22)
        for block in (6, 21):
            self.assertEqual((orbit[block][0], orbit[block + 1][0]), (-1, 0))
        self.assertFalse(any(after - before == 2
                             for (before, core), (after, successor) in zip(orbit, orbit[1:])))
        self.assertEqual(debt_orbit(74890, 1), ((0, 74890), (2, 76)))

    def test_double_creation_does_not_force_immediate_consumption(self) -> None:
        for seed in (262118, 262118 + (1 << 49)):
            rows = tuple(sum(bit << j for j, bit in enumerate(row))
                         for t, row in enumerate(numbered_rows(seed, 24, (0, 0, 1, 1)))
                         if t % 4 == 0)
            orbit = debt_orbit(seed, 6)
            self.assertEqual(tuple(normalize(row) for row in rows), orbit)
            self.assertEqual(tuple(d for d, v in orbit[:3]), (0, 2, 2))
            self.assertEqual(tuple(v & 16383 for d, v in orbit[:3]), (16358, 246, 4047))
            self.assertTrue(all(cap_prefix_width(v) is None for d, v in orbit[:6]))
            self.assertEqual(cap_prefix_width(orbit[6][1]), 14)
            self.assertEqual(orbit[6][0], 1)
            self.assertEqual(orbit[6][1] & 16383, 4618)

    def test_certificate_reproduces_from_the_complete_forward_constructor(self) -> None:
        producer = self.root / "producer"
        compile_program("relay_noncrossing.c", producer)
        raw = self.root / "produced.bin"
        subprocess.run([str(producer), str(raw)], check=True, capture_output=True)
        self.assertEqual(raw.read_bytes(), decode(json.loads(CERTIFICATE.read_text())))

    def test_incomplete_duplicate_and_forbidden_states_are_rejected(self) -> None:
        starts = forced_prefixes()
        initial = b"".join(struct.pack("<I", prefix | (1 << 18)) for prefix in starts)
        with self.assertRaises(AssertionError):
            verify(encode(initial), self.checker)
        with self.assertRaises(AssertionError):
            verify(encode(initial + initial[:4]), self.checker)
        for region in (0, 2):
            forbidden = struct.pack("<I", starts[0] | (region << 18))
            with self.assertRaises(AssertionError):
                verify(encode(forbidden + initial), self.checker)

    def test_payload_format_and_allocation_limits(self) -> None:
        certificate = json.loads(CERTIFICATE.read_text())
        for field, value in (("states", -1), ("states", True), ("states", 7 * (1 << 18) + 1),
                             ("prefix_width", 19), ("version", True), ("regions", []), ("data", "!")):
            with self.assertRaises(ValueError):
                decode({**certificate, field: value})
        with self.assertRaises(ValueError):
            decode({**certificate, "states": certificate["states"] - 1})
        with self.assertRaises(ValueError):
            encode(b"")

    def test_failed_import_preserves_an_existing_certificate(self) -> None:
        existing = self.root / "existing.json"
        existing.write_text("preserved certificate\n")
        raw = self.root / "incomplete.bin"
        raw.write_bytes(b"".join(struct.pack("<I", prefix | (1 << 18)) for prefix in forced_prefixes()))
        with patch.object(relay_noncrossing, "CERTIFICATE", existing), patch(
                "sys.argv", ["relay_noncrossing.py", "--raw", str(raw)]):
            with self.assertRaises(AssertionError):
                relay_noncrossing.main()
        self.assertEqual(existing.read_text(), "preserved certificate\n")

    def test_prefix_transition_cones_include_the_rightward_radius(self) -> None:
        rng = random.Random(20261015)
        examples = {change: core for core, change in ((0, -1), (66, 0), (562918, 1), (74890, 2))}
        for delta, seed in examples.items():
            prefix = seed & ((1 << 18) - 1)
            self.assertEqual(core_step(prefix)[0], delta)
            width = max(18, 18 + 7 * delta + 4)
            for _ in range(16):
                core = prefix | (rng.getrandbits(width - 18) << 18)
                extension = core | ((rng.getrandbits(64) | 1) << width)
                change, target = core_step(extension)
                self.assertEqual(change, delta)
                self.assertEqual(target & ((1 << 18) - 1), core_step(core)[1] & ((1 << 18) - 1))
                row = list(numbered_rows(2 | (extension << 7), 4, (0, 0, 1, 1)))[-1]
                packed = sum(bit << position for position, bit in enumerate(row))
                self.assertEqual((packed >> (7 * (delta + 1))) & ((1 << 18) - 1),
                                 target & ((1 << 18) - 1))


if __name__ == "__main__":
    unittest.main()
