"""Exact tests for the ADR-006 nonparticipant station input counterexample."""
import unittest
from fractions import Fraction as F

from adr006_epc_active_piece_oracle import enumerate_active_pieces
from adr006_epc_station_scope_counterexample import max_pairwise_slack_with_unpaired_station


class NonparticipantStationScopeTests(unittest.TestCase):
    def test_antiparallel_pairwise_threshold_is_identically_zero(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        self.assertEqual(len(pieces), 1)
        self.assertEqual(pieces[0].intercept, F(0))
        self.assertEqual(pieces[0].slope, F(0))

    def test_free_unpaired_station_changes_maximum_slack(self):
        free_delta, free_point = max_pairwise_slack_with_unpaired_station()
        fixed_delta, fixed_point = max_pairwise_slack_with_unpaired_station(F(3, 4))
        self.assertEqual(free_delta, F(1))
        self.assertEqual(fixed_delta, F(1, 4))
        self.assertEqual(free_point[2], F(0))
        self.assertEqual(fixed_point[0], F(1, 4))

    def test_missing_external_station_input_must_not_be_replaced_by_zero(self):
        self.assertNotEqual(
            max_pairwise_slack_with_unpaired_station()[0],
            max_pairwise_slack_with_unpaired_station(F(3, 4))[0],
        )


if __name__ == "__main__":
    unittest.main()
