import unittest

from one_deletion_extinction_proxy import audit


class OneDeletionExtinctionProxyTest(unittest.TestCase):
    def test_exited_single_deletions_do_not_cover_the_multi_deletion_survivor(self):
        report = audit()
        self.assertEqual((report["minimized_original"], report["initial_sigma"]), ("8590065546", 0))
        self.assertEqual((report["proper_survivor"], report["proper_initial_sigma"]), ("119938", 1))
        self.assertEqual(report["first_false_proxy_endpoint"], 17)
        self.assertTrue(all(case["first_exit"] <= 17 for case in report["one_deletion_exits"]))
        self.assertEqual(report["first_violated_inequality"], [1, 0])
        self.assertEqual(report["first_game_exit"], 36)
        self.assertGreater(len(report["erased_bits"]), 1)
