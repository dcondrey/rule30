from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from band_240_shared_tail import CERTIFICATE, encode, verify
from relay_noncrossing import compile_program
from verify import numbered_rows
from zero_suffix import DRIVE


class Band240SharedTailTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.directory = TemporaryDirectory(prefix="rule30-band-240-test-")
        cls.addClassCleanup(cls.directory.cleanup)
        cls.checker = Path(cls.directory.name) / "checker"
        compile_program("check_band_240_shared_tail.c", cls.checker)
        cls.tree = json.loads(CERTIFICATE.read_text())

    def test_complete_shared_tail_certificate_excludes_the_240_class(self) -> None:
        result = verify(self.tree, self.checker)
        self.assertEqual(result["graphs"], 11)
        self.assertEqual(result["checked_cones"], 657152)
        self.assertEqual(result["maximum_observation_width"], 49)
        self.assertEqual(result["row_bound"], 38745)
        self.assertEqual(result["kill_switches"][0]["class_membership_rows"], [9, 11])
        self.assertEqual(result["kill_switches"][1]["class_membership_rows"], [])

    def test_omitting_a_cyclic_bag_is_rejected(self) -> None:
        altered = deepcopy(self.tree)
        altered["children"].pop()
        with self.assertRaisesRegex(AssertionError, "cycle"):
            verify(altered, self.checker)

    def test_wrong_ancestry_and_duplicate_words_are_rejected(self) -> None:
        for defect in ("ancestry", "duplicate"):
            altered = deepcopy(self.tree)
            if defect == "ancestry":
                altered["children"][0]["parent_width"] += 4
            else:
                altered["children"][0]["parent"][1] = altered["children"][0]["parent"][0]
            result = subprocess.run([str(self.checker)], input=encode(altered), capture_output=True)
            self.assertNotEqual(result.returncode, 0, defect)

    def test_core_nine_keeps_its_complete_remote_exterior(self) -> None:
        histories = []
        for initial in (1154, 1154 + (1 << 200)):
            rows = tuple(sum(bit << j for j, bit in enumerate(row))
                         for time, row in enumerate(numbered_rows(initial, 88, DRIVE))
                         if time % 4 == 0)
            self.assertEqual(tuple(row.bit_length() for row in rows),
                             tuple(initial.bit_length() + 4 * k for k in range(23)))
            histories.append(tuple(row & ((1 << 49) - 1) for row in rows))
        self.assertEqual(histories[0], histories[1])


if __name__ == "__main__":
    unittest.main()
