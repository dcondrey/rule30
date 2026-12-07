import copy
import unittest

from exclusion_census import canonical, load_snapshot, summary, validate_snapshot


class CensusTests(unittest.TestCase):
    def test_rotations_and_repeated_periods_have_one_representative(self):
        self.assertEqual(canonical("11001100"), "0011")
        self.assertEqual(canonical("01100110"), "0011")
        with self.assertRaises(ValueError):
            canonical("1111")

    def test_overlap_between_groups_does_not_inflate_union(self):
        data = load_snapshot()
        before = summary(data["groups"])
        groups = copy.deepcopy(data["groups"])
        groups["duplicate_archive_list"] = groups["rup_tails"][:]
        after = summary(groups)
        self.assertEqual(before["unique_explicit_words"], after["unique_explicit_words"])
        self.assertEqual(before["single_run_open_pairs"], after["single_run_open_pairs"])

    def test_tampered_totals_are_rejected(self):
        data = load_snapshot()
        data["summary"]["single_run_open"] += 1
        with self.assertRaisesRegex(ValueError, "summary"):
            validate_snapshot(data)

    def test_noncanonical_or_duplicated_source_word_is_rejected(self):
        data = load_snapshot()
        data["groups"]["period_14"].append(data["groups"]["period_14"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate_snapshot(data)

    def test_missing_period_and_duplicate_trace_are_rejected(self):
        data = load_snapshot()
        del data["groups"]["period_17"]
        with self.assertRaisesRegex(ValueError, "group"):
            validate_snapshot(data)
        data = load_snapshot()
        data["compressed_trace_manifest"][1] = data["compressed_trace_manifest"][0]
        with self.assertRaisesRegex(ValueError, "duplicate compressed trace"):
            validate_snapshot(data)


if __name__ == "__main__":
    unittest.main()
