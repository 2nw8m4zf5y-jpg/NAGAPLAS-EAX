"""Exact tests for the finite rational coupled EPC reference solver."""
import unittest
from fractions import Fraction as F

from adr006_epc_active_piece_oracle import enumerate_active_pieces
from adr006_epc_coupled_reference_solver import (
    BASE_INFEASIBLE,
    EMPTY_PAIR_BYPASS,
    FEASIBLE,
    NOT_CERTIFIED,
    STRICT_INFEASIBLE,
    solve_coupled_reference,
)


class CoupledReferenceSolverTests(unittest.TestCase):
    def test_empty_pair_set_bypasses_optimizer(self):
        result = solve_coupled_reference((), (), {})
        self.assertEqual(result["status"], EMPTY_PAIR_BYPASS)

    def test_missing_nonparticipant_station_input_is_not_certified(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        pairs = (("a", "b", pieces), ("b", "a", pieces))
        result = solve_coupled_reference(
            pairs, (("a", "u", F(1)), ("b", "v", F(1))), {"v": F(0)}
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "EPC_NONPARTICIPANT_STATION_INPUT_MISSING")
        self.assertEqual(result["missing_station_ids"], ["u"])

    def test_antiparallel_pair_with_fixed_external_station_has_exact_delta(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        pairs = (("a", "b", pieces), ("b", "a", pieces))
        result = solve_coupled_reference(
            pairs,
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(3, 4), "v": F(0)},
        )
        self.assertEqual(result["status"], FEASIBLE)
        self.assertEqual(result["delta"], F(1, 4))
        self.assertEqual(result["station_values"], {
            "a": F(1, 4), "b": F(1, 4), "u": F(3, 4), "v": F(0)
        })
        self.assertEqual(result["assignment_count"], 1)

    def test_station_id_cannot_collide_with_internal_delta_slot(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        result = solve_coupled_reference(
            (("__delta__", "b", pieces), ("b", "__delta__", pieces)),
            (("__delta__", "u", F(1)), ("b", "v", F(1))),
            {"u": F(3, 4), "v": F(0)},
        )
        self.assertEqual(result["status"], FEASIBLE)
        self.assertEqual(result["delta"], F(1, 4))
        self.assertEqual(result["pair_station_values"]["__delta__"], F(1, 4))

    def test_empty_nonparticipant_set_needs_no_external_input(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        result = solve_coupled_reference(
            (("a", "b", pieces), ("b", "a", pieces)),
            (("a", "b", F(1)),),
            {},
        )
        self.assertEqual(result["status"], FEASIBLE)
        self.assertEqual(result["delta"], F(1, 2))
        self.assertEqual(result["nonparticipant_ids"], ())

    def test_nonparticipant_pair_over_edge_length_is_infeasible(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        pairs = (("a", "b", pieces), ("b", "a", pieces))
        edges = (("a", "u", F(1)), ("b", "v", F(1)), ("x", "y", F(1)))
        result = solve_coupled_reference(
            pairs, edges, {"u": F(0), "v": F(0), "x": F(3, 4), "y": F(1, 2)}
        )
        self.assertEqual(result["status"], BASE_INFEASIBLE)
        self.assertEqual(result["reason"], "FIXED_NONPARTICIPANT_STATIONS_EXCEED_EDGE_LENGTH")

    def test_external_station_exceeding_participant_edge_is_base_infeasible(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        result = solve_coupled_reference(
            (("a", "b", pieces), ("b", "a", pieces)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(5, 4), "v": F(0)},
        )
        self.assertEqual(result["status"], BASE_INFEASIBLE)
        self.assertEqual(result["reason"], "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH")

    def test_fixed_inputs_with_zero_maximum_are_strictly_infeasible(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        pairs = (("a", "b", pieces), ("b", "a", pieces))
        result = solve_coupled_reference(
            pairs,
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(1), "v": F(0)},
        )
        self.assertEqual(result["status"], STRICT_INFEASIBLE)
        self.assertEqual(result["reason"], "MAXIMUM_SLACK_NOT_POSITIVE")
        self.assertEqual(result["delta"], F(0))

    def test_float_external_station_input_is_not_certified(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        result = solve_coupled_reference(
            (("a", "b", pieces), ("b", "a", pieces)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": 0.75, "v": F(0)},
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)

    def test_incomplete_piece_cover_returns_not_certified(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        broken = (type(pieces[0])(F(0), F(1, 2), pieces[0].intercept, pieces[0].slope, pieces[0].active_basis),)
        result = solve_coupled_reference(
            (("a", "b", broken), ("b", "a", pieces)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "PAIRWISE_PIECES_DO_NOT_COVER_STATION_DOMAIN")

    def test_multi_piece_cartesian_assignments_are_exhausted(self):
        c, sigma = F(493, 565), F(276, 565)
        hir, hil, hjr, hjl = F(3, 97), F(2, 27), F(3, 100), F(1, 71)
        forward = enumerate_active_pieces(c, sigma, hir, hil, hjr, hjl, F(1))
        reverse = enumerate_active_pieces(c, -sigma, hjr, hjl, hir, hil, F(1))
        self.assertEqual(len(forward), 2)
        self.assertEqual(len(reverse), 3)
        result = solve_coupled_reference(
            (("a", "b", forward), ("b", "a", reverse)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
        )
        self.assertEqual(result["assignment_count"], 6)
        self.assertGreater(result["feasible_assignments"], 0)
        self.assertEqual(result["status"], FEASIBLE)

    def test_shared_station_multi_pair_constraints_have_exact_common_slack(self):
        h = F(1, 4)
        def pair(i, j, c, sigma):
            return (i, j, enumerate_active_pieces(c, sigma, h, h, h, h, F(1)))

        pairs = (
            pair("a", "b", F(0), F(1)),
            pair("b", "a", F(0), F(-1)),
            pair("a", "c", F(-1), F(0)),
            pair("c", "a", F(-1), F(0)),
            pair("b", "c", F(0), F(1)),
            pair("c", "b", F(0), F(-1)),
        )
        edges = (("a", "u", F(1)), ("b", "v", F(1)), ("c", "w", F(1)))
        result = solve_coupled_reference(
            pairs, edges, {"u": h, "v": h, "w": h}
        )
        self.assertEqual(result["status"], FEASIBLE)
        self.assertEqual(result["delta"], F(1, 2))
        self.assertEqual(result["pair_station_values"], {
            "a": F(3, 4), "b": F(3, 4), "c": F(3, 4)
        })
        self.assertEqual(result["assignment_count"], 1)

    def test_assignment_limit_returns_not_certified(self):
        c, sigma = F(493, 565), F(276, 565)
        forward = enumerate_active_pieces(c, sigma, F(3, 97), F(2, 27), F(3, 100), F(1, 71), F(1))
        reverse = enumerate_active_pieces(c, -sigma, F(3, 100), F(1, 71), F(3, 97), F(2, 27), F(1))
        result = solve_coupled_reference(
            (("a", "b", forward), ("b", "a", reverse)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
            max_assignments=1,
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "REFERENCE_ASSIGNMENT_LIMIT")

    def test_vertex_combination_limit_returns_not_certified(self):
        c, sigma = F(493, 565), F(276, 565)
        forward = enumerate_active_pieces(c, sigma, F(3, 97), F(2, 27), F(3, 100), F(1, 71), F(1))
        reverse = enumerate_active_pieces(c, -sigma, F(3, 100), F(1, 71), F(3, 97), F(2, 27), F(1))
        result = solve_coupled_reference(
            (("a", "b", forward), ("b", "a", reverse)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
            max_combinations=1,
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "REFERENCE_VERTEX_ENUMERATION_LIMIT")


if __name__ == "__main__":
    unittest.main()
