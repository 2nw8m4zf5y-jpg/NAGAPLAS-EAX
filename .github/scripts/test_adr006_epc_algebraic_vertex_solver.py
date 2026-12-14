"""Regression tests for exact multiquadratic coupled-LP vertex enumeration."""
import unittest
from fractions import Fraction as F
from types import SimpleNamespace

from adr006_epc_active_piece_oracle import (
    PairwiseAlgebraicResult,
    PairDirectionInput,
    enumerate_active_pieces_for_pair_set,
)
from adr006_epc_algebraic_vertex_solver import (
    NOT_CERTIFIED,
    solve_coupled_algebraic_vertex_reference,
)
from adr006_epc_coupled_reference_solver import solve_coupled_reference
from adr006_multiquadratic_field import MultiQuadraticField


def _pair_result(field, slope):
    zero, one = field.rational(0), field.rational(1)
    piece = SimpleNamespace(
        lower=zero, upper=one, intercept=zero, slope=slope
    )
    return PairwiseAlgebraicResult(
        cosine=one, sine=zero, pieces=(piece,)
    )


def _pair_input(i_id, j_id, first_end, second_end, reverse=False):
    widths = (F(1, 3), F(2, 5), F(1, 4), F(1, 6), F(1))
    if reverse:
        return PairDirectionInput(
            i_id, j_id, (0, 0), first_end, (0, 0), second_end,
            widths[2], widths[3], widths[0], widths[1], widths[4]
        )
    return PairDirectionInput(
        i_id, j_id, (0, 0), first_end, (0, 0), second_end, *widths
    )


class AlgebraicCoupledVertexTests(unittest.TestCase):
    def test_exact_algebraic_symmetric_lp_has_expected_vertex(self):
        field = MultiQuadraticField((F(2),))
        slope = field.sqrt(2) / 4
        pairs = {
            ("a", "b"): _pair_result(field, slope),
            ("b", "a"): _pair_result(field, slope),
        }
        result = solve_coupled_algebraic_vertex_reference(
            pairs,
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
        )
        self.assertEqual(result["status"], "FEASIBLE")
        self.assertEqual(
            result["certificate_verification"], "INDEPENDENT_VERIFIER_PASS"
        )
        self.assertEqual(result["candidate_status"], "POSITIVE_SLACK_CANDIDATE")
        self.assertEqual(result["field_generators"], [["2", "1"]])
        self.assertEqual(
            result["candidate"]["delta"]["coefficients"],
            [["1", "1"], ["-1", "4"]],
        )
        self.assertEqual(
            result["candidate"]["pair_station_values"]["a"]["coefficients"],
            [["1", "1"], ["0", "1"]],
        )
        self.assertEqual(
            result["candidate"]["pair_station_values"]["b"]["coefficients"],
            [["1", "1"], ["0", "1"]],
        )

    def test_rational_field_parity_for_same_finite_lp_shape(self):
        field = MultiQuadraticField(())
        slope = field.rational(F(1, 2))
        pairs = {
            ("a", "b"): _pair_result(field, slope),
            ("b", "a"): _pair_result(field, slope),
        }
        result = solve_coupled_algebraic_vertex_reference(
            pairs,
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
        )
        self.assertEqual(result["status"], "FEASIBLE")
        self.assertEqual(
            result["certificate_verification"], "INDEPENDENT_VERIFIER_PASS"
        )
        self.assertEqual(
            result["candidate"]["delta"]["coefficients"],
            [["1", "2"]],
        )
        rational_piece = SimpleNamespace(
            lower=F(0), upper=F(1), intercept=F(0), slope=F(1, 2)
        )
        rational_result = solve_coupled_reference(
            (
                ("a", "b", (rational_piece,)),
                ("b", "a", (rational_piece,)),
            ),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
        )
        encoded = result["candidate"]["delta"]["coefficients"][0]
        self.assertEqual(F(int(encoded[0]), int(encoded[1])),
                         rational_result["delta"])

    def test_two_independent_pair_radicals_share_one_lp_field(self):
        inputs = (
            _pair_input("A", "B", (1, 1), (1, 0)),
            _pair_input("B", "A", (1, 0), (1, 1), reverse=True),
            _pair_input("C", "D", (1, 1), (1, 2)),
            _pair_input("D", "C", (1, 2), (1, 1), reverse=True),
        )
        field, pair_results = enumerate_active_pieces_for_pair_set(inputs)
        self.assertEqual(field.generators, (F(2), F(10)))
        result = solve_coupled_algebraic_vertex_reference(
            pair_results,
            (
                ("A", "u", F(1)), ("B", "v", F(1)),
                ("C", "w", F(1)), ("D", "x", F(1)),
            ),
            {"u": F(0), "v": F(0), "w": F(0), "x": F(0)},
            max_total_combinations=1,
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(
            result["reason"],
            "ALGEBRAIC_REFERENCE_TOTAL_VERTEX_ENUMERATION_LIMIT",
        )
        self.assertGreater(result["candidate_bases_per_assignment"], 1)

    def test_invalid_total_vertex_limit_fails_closed(self):
        field = MultiQuadraticField(())
        slope = field.rational(F(1, 2))
        result = solve_coupled_algebraic_vertex_reference(
            {
                ("a", "b"): _pair_result(field, slope),
                ("b", "a"): _pair_result(field, slope),
            },
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
            max_total_combinations=True,
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "INVALID_TOTAL_VERTEX_LIMIT")

    def test_vertex_enumeration_cap_fails_closed(self):
        field = MultiQuadraticField((F(2),))
        slope = field.sqrt(2) / 4
        result = solve_coupled_algebraic_vertex_reference(
            {
                ("a", "b"): _pair_result(field, slope),
                ("b", "a"): _pair_result(field, slope),
            },
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
            max_combinations=1,
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(
            result["reason"],
            "ALGEBRAIC_REFERENCE_VERTEX_ENUMERATION_LIMIT",
        )

    def test_missing_nonparticipant_station_is_not_certified(self):
        field = MultiQuadraticField(())
        slope = field.rational(F(1, 2))
        result = solve_coupled_algebraic_vertex_reference(
            {
                ("a", "b"): _pair_result(field, slope),
                ("b", "a"): _pair_result(field, slope),
            },
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0)},
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(
            result["reason"],
            "EPC_NONPARTICIPANT_STATION_INPUT_MISSING",
        )

    def test_float_external_station_is_rejected(self):
        field = MultiQuadraticField(())
        slope = field.rational(F(1, 2))
        result = solve_coupled_algebraic_vertex_reference(
            {
                ("a", "b"): _pair_result(field, slope),
                ("b", "a"): _pair_result(field, slope),
            },
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": 0.0, "v": F(0)},
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertIn("exact integers or Fractions", result["reason"])

    def test_mixed_field_bases_are_rejected(self):
        field2 = MultiQuadraticField((F(2),))
        field3 = MultiQuadraticField((F(3),))
        pairs = {
            ("a", "b"): _pair_result(field2, field2.sqrt(2) / 4),
            ("b", "a"): _pair_result(field2, field2.sqrt(2) / 4),
            ("c", "d"): _pair_result(field3, field3.sqrt(3) / 4),
            ("d", "c"): _pair_result(field3, field3.sqrt(3) / 4),
        }
        result = solve_coupled_algebraic_vertex_reference(
            pairs,
            (
                ("a", "u", F(1)), ("b", "v", F(1)),
                ("c", "w", F(1)), ("d", "x", F(1)),
            ),
            {"u": F(0), "v": F(0), "w": F(0), "x": F(0)},
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "MIXED_OR_MISSING_SHARED_FIELD")


if __name__ == "__main__":
    unittest.main()
