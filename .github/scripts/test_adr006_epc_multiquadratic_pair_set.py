"""Tests for one shared multiquadratic field across a directed pair set."""
import unittest
from fractions import Fraction as F

from adr006_epc_active_piece_oracle import (
    PairDirectionInput,
    enumerate_active_pieces_for_pair_set,
)
from adr006_multiquadratic_field import AlgebraicResourceLimitError


def pair(i_id, j_id, first_end, second_end, reverse=False):
    widths = (F(1, 3), F(2, 5), F(1, 4), F(1, 6), F(1))
    if reverse:
        return PairDirectionInput(
            i_id, j_id, (0, 0), first_end, (0, 0), second_end,
            widths[2], widths[3], widths[0], widths[1], widths[4]
        )
    return PairDirectionInput(
        i_id, j_id, (0, 0), first_end, (0, 0), second_end, *widths
    )


class MultiquadraticPairSetTests(unittest.TestCase):
    def test_two_independent_pair_radicals_share_one_field(self):
        inputs = (
            pair("A", "B", (1, 1), (1, 0)),
            pair("B", "A", (1, 0), (1, 1), reverse=True),
            pair("C", "D", (1, 1), (1, 2)),
            pair("D", "C", (1, 2), (1, 1), reverse=True),
        )
        field, results = enumerate_active_pieces_for_pair_set(inputs)
        self.assertEqual(field.generators, (F(2), F(10)))
        self.assertEqual(set(results), {("A", "B"), ("B", "A"),
                                        ("C", "D"), ("D", "C")})
        for result in results.values():
            self.assertEqual(result.cosine * result.cosine
                             + result.sine * result.sine, field.rational(1))
            self.assertTrue(all(piece.intercept.field.generators
                                == field.generators for piece in result.pieces))

    def test_reverse_pair_has_equal_cosine_and_opposite_sine(self):
        inputs = (
            pair("A", "B", (1, 1), (1, 0)),
            pair("B", "A", (1, 0), (1, 1), reverse=True),
        )
        field, results = enumerate_active_pieces_for_pair_set(inputs)
        forward, reverse = results[("A", "B")], results[("B", "A")]
        self.assertEqual(forward.cosine, reverse.cosine)
        self.assertEqual(forward.sine, -reverse.sine)

    def test_missing_reverse_direction_is_rejected(self):
        with self.assertRaises(ValueError):
            enumerate_active_pieces_for_pair_set((
                pair("A", "B", (1, 1), (1, 0)),
            ))

    def test_duplicate_directed_pair_is_rejected(self):
        item = pair("A", "B", (1, 1), (1, 0))
        reverse = pair("B", "A", (1, 0), (1, 1), reverse=True)
        with self.assertRaises(ValueError):
            enumerate_active_pieces_for_pair_set((item, item, reverse))

    def test_reverse_pair_half_thickness_mismatch_is_rejected(self):
        forward = pair("A", "B", (1, 1), (1, 0))
        reverse = PairDirectionInput(
            "B", "A", (0, 0), (1, 0), (0, 0), (1, 1),
            F(1, 3), F(1, 6), F(1, 3), F(2, 5), F(1)
        )
        with self.assertRaises(ValueError):
            enumerate_active_pieces_for_pair_set((forward, reverse))

    def test_degree_cap_exhaustion_is_fail_closed(self):
        inputs = (
            pair("A", "B", (1, 1), (1, 0)),
            pair("B", "A", (1, 0), (1, 1), reverse=True),
            pair("C", "D", (1, 1), (1, 2)),
            pair("D", "C", (1, 2), (1, 1), reverse=True),
        )
        with self.assertRaises(AlgebraicResourceLimitError):
            enumerate_active_pieces_for_pair_set(inputs, max_generators=1)

    def test_empty_pair_set_is_rejected(self):
        with self.assertRaises(ValueError):
            enumerate_active_pieces_for_pair_set(())

    def test_float_widths_are_rejected(self):
        item = PairDirectionInput(
            "A", "B", (0, 0), (1, 1), (0, 0), (1, 0),
            0.5, F(1), F(1), F(1), F(1)
        )
        reverse = PairDirectionInput(
            "B", "A", (0, 0), (1, 0), (0, 0), (1, 1),
            F(1), F(1), F(1), F(1), F(1)
        )
        with self.assertRaises(TypeError):
            enumerate_active_pieces_for_pair_set((item, reverse))


if __name__ == "__main__":
    unittest.main()
