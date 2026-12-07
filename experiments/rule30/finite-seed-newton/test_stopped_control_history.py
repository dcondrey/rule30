import unittest

from stopped_control_history import audit


class StoppedControlHistoryTest(unittest.TestCase):
    def test_complete_proper_histories_add_information_but_freeze_before_the_return(self):
        report = audit()
        self.assertEqual(report["strictly_additional_information"]["different_stopped_history_masks"],
                         [7, 9, 11])
        self.assertEqual(report["last_proper_exit"], 12)
        self.assertEqual([row[:2] for row in report["return_states"]],
                         [[14, 0], [15, 1], [16, 0]])
        self.assertEqual(report["complete_unit_functions"], [[0] * 15 + [1]] * 2)
        self.assertFalse(report["exterior_extension_asserted"])
