"""Exact tests for pair-local quadratic-surd direction arithmetic."""
import unittest
from fractions import Fraction as F

from adr006_quadratic_surd import (
    QuadraticSurd,
    exact_unit_pair_from_endpoints,
)


class QuadraticSurdArithmeticTests(unittest.TestCase):
    def test_exact_sign_for_close_irrational_comparisons(self):
        below = QuadraticSurd(F(1), F(-1), F(2))
        above = QuadraticSurd(F(2), F(-1), F(2))
        self.assertEqual(below.sign(), -1)
        self.assertEqual(above.sign(), 1)
        self.assertEqual((below - below).sign(), 0)

    def test_add_subtract_and_rational_coercion(self):
        x = QuadraticSurd(F(1, 3), F(1, 2), F(2))
        y = x + F(2, 5)
        self.assertEqual(y.rational, F(11, 15))
        self.assertEqual((y - F(2, 5)).rational, F(1, 3))
        self.assertEqual((y - x).sign(), 1)

    def test_multiply_and_divide_same_quadratic_field(self):
        x = QuadraticSurd(F(1), F(1), F(2))
        inverse = QuadraticSurd(F(1), F(0), F(1)) / x
        product = x * inverse
        self.assertEqual(inverse.rational, F(-1))
        self.assertEqual(inverse.radical, F(1))
        self.assertEqual(product.radical, F(0))
        self.assertEqual(product.rational, F(1))
        self.assertEqual((F(1) / x).rational, F(-1))
        self.assertEqual((F(1) / x).radical, F(1))
        self.assertEqual((F(1) + x).rational, F(2))
        self.assertEqual((F(1) + x).radical, F(1))

    def test_rational_square_radicand_collapses(self):
        x = QuadraticSurd(F(1), F(2), F(9))
        self.assertEqual(x.radical, F(0))
        self.assertEqual(x.rational, F(7))

    def test_distinct_quadratic_fields_are_not_silently_combined(self):
        x = QuadraticSurd(F(0), F(1), F(2))
        y = QuadraticSurd(F(0), F(1), F(3))
        with self.assertRaises(ValueError):
            _ = x + y
        with self.assertRaises(ValueError):
            _ = x * y

    def test_exact_binary64_endpoints_preserve_unit_identity(self):
        cosine, sine = exact_unit_pair_from_endpoints(
            (0.0, 0.0), (1.0, 1.0),
            (0.0, 0.0), (1.0, 0.0),
        )
        self.assertEqual(cosine.radicand, F(2))
        self.assertEqual(cosine.radical, F(1, 2))
        self.assertEqual(sine.radical, F(-1, 2))
        self.assertEqual((cosine * cosine + sine * sine).rational, F(1))

    def test_exact_rational_direction_pair_collapses_to_rationals(self):
        cosine, sine = exact_unit_pair_from_endpoints(
            (0, 0), (3, 4), (0, 0), (4, 3)
        )
        self.assertEqual(cosine.rational, F(24, 25))
        self.assertEqual(sine.rational, F(-7, 25))
        self.assertEqual(cosine.radical, F(0))
        self.assertEqual(sine.radical, F(0))

    def test_subtraction_occurs_exactly_before_normalization(self):
        cosine, sine = exact_unit_pair_from_endpoints(
            (0.1, 0.2), (0.4, 0.6),
            (0.2, 0.1), (0.7, 0.5),
        )
        self.assertEqual((cosine * cosine + sine * sine).rational, F(1))

    def test_zero_length_direction_is_rejected(self):
        with self.assertRaises(ValueError):
            exact_unit_pair_from_endpoints((1.0, 1.0), (1.0, 1.0),
                                           (0.0, 0.0), (1.0, 0.0))

    def test_nonfinite_and_boolean_coordinates_are_rejected(self):
        with self.assertRaises(ValueError):
            exact_unit_pair_from_endpoints((0.0, 0.0), (float("inf"), 1.0),
                                           (0.0, 0.0), (1.0, 0.0))
        with self.assertRaises(TypeError):
            exact_unit_pair_from_endpoints((False, 0), (1, 1),
                                           (0, 0), (1, 0))

    def test_zero_denominator_is_rejected(self):
        with self.assertRaises(ZeroDivisionError):
            _ = QuadraticSurd(F(1), F(0), F(1)) / F(0)


if __name__ == "__main__":
    unittest.main()
