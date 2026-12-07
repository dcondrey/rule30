from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import unittest

from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_prefix_width


HERE = Path(__file__).resolve().parent


class AllLowRecencyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.saved = json.loads((HERE / "all-low-recency-cycle.json").read_text())
        cls.base = debt_orbit(cls.saved["seed"], 53)
        entry = json.loads((HERE / "band-one-entry-certificate.json").read_text())
        cls.alphabet = sorted(key for key, group, rank in entry["normalized"])

    def test_complete_numbered_replay_and_exit_cylinder(self) -> None:
        self.assertEqual(self.saved["seed"], 242589748362)
        self.assertEqual(self.base, tuple(tuple(state) for state in self.saved["orbit_to_exit"]))
        self.assertEqual(max(18 + 7 * d + 4 * k for k, (d, v) in enumerate(self.base)), 226)
        for seed in (242589748362, 242589748362 + (1 << 226), 242589748362 + (1 << 286)):
            actual = tuple((m - 2, v)
                           for m, v in (normalize(sum(bit << j for j, bit in enumerate(row)))
                                        for time, row in enumerate(numbered_rows(assemble(2, seed), 212, DRIVE))
                                        if time % 4 == 0))
            self.assertEqual(actual, debt_orbit(seed, 53))
            self.assertEqual(tuple((d, v & ((1 << 18) - 1)) for d, v in actual),
                             tuple((d, v & ((1 << 18) - 1)) for d, v in self.base))
            self.assertTrue(all(d >= 0 for d, v in actual[:53]))
            self.assertTrue(all(cap_prefix_width(v) is None for d, v in actual))
            self.assertEqual(actual[-1][0], -1)

    def test_all_low_recency_and_visited_keys_return_after_an_excursion(self) -> None:
        keys = [(v & 16383) | (d << 14) for d, v in self.base[:31]]
        self.assertEqual(len(set(keys[:15])), 15)
        for k in range(16):
            self.assertEqual(keys[k], keys[k + 15])
        self.assertEqual(max(d for d, v in self.base[:16]), 1)
        self.assertEqual(max(d for d, v in self.base[:31]), 1)
        self.assertTrue(all(d == 1 for d, v in self.base[16:27]))
        self.assertEqual(self.base[27][0], 0)
        self.assertEqual(len(set(keys[:16])), 15)
        self.assertEqual(set(keys[:16]), set(keys[:28]))
        for initial in (self.alphabet, list(reversed(self.alphabet))):
            recency = list(initial)
            seen = set()
            snapshots = {}
            for k, key in enumerate(keys):
                self.assertIn(key, self.alphabet)
                recency.remove(key)
                recency.insert(0, key)
                seen.add(key)
                if k in (15, 30):
                    snapshots[k] = (tuple(recency), frozenset(seen))
            self.assertEqual(snapshots[15], snapshots[30])
        self.assertEqual([self.base[k][1].bit_length() for k in (15, 30)], [98, 158])
        self.assertNotEqual(self.base[15][1], self.base[30][1])

    def test_centered_counts_frequencies_and_recent_word_also_return(self) -> None:
        keys = [(v & 16383) | (d << 14) for d, v in self.base[:31]]
        before = Counter(keys[:16])
        after = Counter(keys[:31])
        self.assertEqual(set(before), set(after))
        self.assertTrue(all(after[key] == before[key] + 1 for key in before))
        self.assertEqual((min(before.values()), min(after.values())), (1, 2))
        self.assertEqual({key: count - min(before.values()) for key, count in before.items()},
                         {key: count - min(after.values()) for key, count in after.items()})
        arrivals_before = Counter(keys[1:16])
        arrivals_after = Counter(keys[1:31])
        self.assertTrue(all(arrivals_after[key] == 2 * arrivals_before[key] for key in arrivals_before))
        self.assertEqual(keys[1:16], keys[16:31])

    def test_no_single_nonfixed_bit_deletion_preserves_the_cycle(self) -> None:
        seed = self.saved["seed"]
        bits = [bit for bit in range(14, seed.bit_length()) if seed >> bit & 1]
        self.assertEqual(bits, self.saved["tested_bit_deletions"])
        for bit in bits:
            candidate = seed ^ (1 << bit)
            states = []
            valid = True
            for time, row in enumerate(numbered_rows(assemble(2, candidate), 120, DRIVE)):
                if time % 4:
                    continue
                k = time // 4
                m, v = normalize(sum(value << j for j, value in enumerate(row)))
                d = m - 2
                expected = 1 if 1 <= k % 15 <= 11 else 0
                if d != expected or cap_prefix_width(v) is not None:
                    valid = False
                    break
                key = (d, v & 16383)
                if k >= 15 and key != states[k % 15]:
                    valid = False
                    break
                states.append(key)
            self.assertFalse(valid, bit)


if __name__ == "__main__":
    unittest.main()
