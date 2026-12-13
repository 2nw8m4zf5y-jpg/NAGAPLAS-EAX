"""Tests for exact multiquadratic active-piece enumeration."""
import unittest
from fractions import Fraction as F

from adr006_epc_active_piece_oracle import (
    _enumerate_candidates,
    _exact_value,
    enumerate_active_pieces,
    enumerate_active_pieces_multiquadratic,
    enumerate_active_pieces_from_binary64_endpoints,
)
from adr006_multiquadratic_field import MultiQuadraticField, MultiQuadraticElement


class ActivePieceMultiquadraticTests(unittest.TestCase):
    def test_rational_field_matches_existing_fraction_oracle(self):
        field = MultiQuadraticField((625,))
        c, sigma = field.rational(F(3, 5)), field.rational(F(4, 5))
        args = (F(1, 3), F(2, 5), F(1, 4), F(1, 6), F(1))
        rational = enumerate_active_pieces(F(3, 5), F(4, 5), *args)
        algebraic = enumerate_active_pieces_multiquadratic(c, sigma, *args)
        self.assertEqual(len(rational), len(algebraic))
        for expected, actual in zip(rational, algebraic):
            self.assertEqual(actual.lower, expected.lower)
            self.assertEqual(actual.upper, expected.upper)
            self.assertEqual(actual.intercept, expected.intercept)
            self.assertEqual(actual.slope, expected.slope)
            self.assertEqual(actual.active_basis, expected.active_basis)

    def test_irrational_direction_generates_exact_closed_piece_cover(self):
        field = MultiQuadraticField((2,))
        c = field.sqrt(2) / 2
        sigma = -field.sqrt(2) / 2
        widths = (F(1, 3), F(2, 5), F(1, 4), F(1, 6), F(1))
        pieces = enumerate_active_pieces_multiquadratic(
            c, sigma, *widths
        )
        zero, one = field.rational(0), field.rational(1)
        self.assertEqual(pieces[0].lower, zero)
        self.assertEqual(pieces[-1].upper, one)
        self.assertTrue(all(isinstance(piece.lower, MultiQuadraticElement)
                            for piece in pieces))
        self.assertTrue(all(isinstance(piece.intercept, MultiQuadraticElement)
                            for piece in pieces))
        for left, right in zip(pieces, pieces[1:]):
            self.assertEqual(left.upper, right.lower)
            self.assertEqual(left.intercept + left.slope * left.upper,
                             right.intercept + right.slope * right.lower)

    def test_algebraic_piece_values_match_all_candidate_maxima_at_samples(self):
        field = MultiQuadraticField((2,))
        c = field.sqrt(2) / 2
        sigma = -field.sqrt(2) / 2
        hi_r, hi_l, hj_r, hj_l, station_max = (
            F(1, 3), F(2, 5), F(1, 4), F(1, 6), F(1)
        )
        zero, one = field.rational(0), field.rational(1)
        candidates = _enumerate_candidates(
            c, sigma, field.rational(hi_r), field.rational(hi_l),
            field.rational(hj_r), field.rational(hj_l), one,
            zero=zero, one=one,
        )
        pieces = enumerate_active_pieces_multiquadratic(
            c, sigma, hi_r, hi_l, hj_r, hj_l, station_max
        )
        for sample in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1)):
            x = field.rational(sample)
            expected = _exact_value(candidates, x)
            represented = [
                piece.intercept + piece.slope * x
                for piece in pieces if piece.lower <= x <= piece.upper
            ]
            self.assertIn(expected, represented)

    def test_end_to_end_binary64_endpoint_to_algebraic_active_pieces(self):
        field, cosine, sine, pieces = enumerate_active_pieces_from_binary64_endpoints(
            (0.0, 0.0), (1.0, 1.0),
            (0.0, 0.0), (1.0, 0.0),
            F(1, 3), F(2, 5), F(1, 4), F(1, 6), F(1),
        )
        self.assertEqual((cosine * cosine + sine * sine), field.rational(1))
        self.assertEqual(pieces[0].lower, field.rational(0))
        self.assertEqual(pieces[-1].upper, field.rational(1))
        self.assertTrue(all(isinstance(piece.slope, MultiQuadraticElement)
                            for piece in pieces))

    def test_exact_unit_identity_is_required(self):
        field = MultiQuadraticField((2,))
        with self.assertRaises(ValueError):
            enumerate_active_pieces_multiquadratic(
                field.sqrt(2) / 2, field.rational(0),
                F(1), F(1), F(1), F(1), F(1),
            )

    def test_mixed_field_directions_are_rejected(self):
        first, second = MultiQuadraticField((2,)), MultiQuadraticField((3,))
        with self.assertRaises(ValueError):
            enumerate_active_pieces_multiquadratic(
                first.sqrt(2) / 2, second.sqrt(3) / 2,
                F(1), F(1), F(1), F(1), F(1),
            )

    def test_floating_width_is_rejected(self):
        field = MultiQuadraticField((2,))
        with self.assertRaises(TypeError):
            enumerate_active_pieces_multiquadratic(
                field.sqrt(2) / 2, -field.sqrt(2) / 2,
                0.5, F(1), F(1), F(1), F(1),
            )

    def test_nonpositive_width_is_rejected(self):
        field = MultiQuadraticField((2,))
        with self.assertRaises(ValueError):
            enumerate_active_pieces_multiquadratic(
                field.sqrt(2) / 2, -field.sqrt(2) / 2,
                F(0), F(1), F(1), F(1), F(1),
            )


if __name__ == "__main__":
    unittest.main()
