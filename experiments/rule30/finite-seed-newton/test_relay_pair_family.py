import unittest

from relay_pair_family import audit


class RelayPairFamilyTest(unittest.TestCase):
    def test_core8_has_no_unit_before_its_buffer_independent_capture(self):
        result = audit()["family"]
        self.assertEqual(result["capture"], 12)
        self.assertEqual(result["unit_sources"], [])
        self.assertTrue(result["certified_all_relays"])
