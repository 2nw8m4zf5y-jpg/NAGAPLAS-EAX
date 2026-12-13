"""Exact tests for multiquadratic compositum arithmetic and sign."""
import unittest
from fractions import Fraction as F

from adr006_multiquadratic_field import (
    AlgebraicResourceLimitError,
    MultiQuadraticField,
)
from adr006_quadratic_surd import QuadraticSurd


class MultiQuadraticFieldTests(unittest.TestCase):
    def test_dependent_square_classes_reduce_without_factorization(self):
        field = MultiQuadraticField((2, 3, 6, 8, 9, F(3, 2)))
        self.assertEqual(field.generators, (F(2), F(3)))
        root2 = field.sqrt(2)
        root3 = field.sqrt(3)
        self.assertEqual(root2 * root3, field.sqrt(6))
        self.assertEqual(field.sqrt(8), 2 * root2)
        self.assertEqual(field.sqrt(9), 3)
        self.assertEqual(field.sqrt(F(3, 2)), root3 / root2)

    def test_independent_radicands_generate_expected_degree(self):
        field = MultiQuadraticField((2, 3, 5))
        self.assertEqual(field.generators, (F(2), F(3), F(5)))
        self.assertEqual(field.degree, 8)

    def test_exact_recursive_sign_for_three_independent_radicals(self):
        field = MultiQuadraticField((2, 3, 5, 6, 10, 15, 30))
        root2, root3, root5 = field.sqrt(2), field.sqrt(3), field.sqrt(5)
        root6 = field.sqrt(6)
        self.assertEqual((root2 + root3 - root6).sign(), 1)
        self.assertEqual((root2 + root3 - 3).sign(), 1)
        self.assertEqual((root2 + root3 - F(16, 5)).sign(), -1)
        self.assertEqual((root2 + root3 + root5).sign(), 1)

    def test_exact_zero_and_equality_of_radical_identities(self):
        field = MultiQuadraticField((2, 3, 6))
        root2, root3 = field.sqrt(2), field.sqrt(3)
        self.assertEqual(root2 * root2, 2)
        self.assertEqual(root2 * root3 - field.sqrt(6), 0)
        self.assertEqual((root2 * root3 - field.sqrt(6)).sign(), 0)

    def test_inverse_and_rational_division_are_exact(self):
        field = MultiQuadraticField((2,))
        root2 = field.sqrt(2)
        value = 1 + root2
        inverse = 1 / value
        self.assertEqual(inverse, -1 + root2)
        self.assertEqual(value * inverse, 1)
        self.assertEqual((F(3, 2) / value) * value, F(3, 2))

    def test_addition_and_multiplication_are_closed(self):
        field = MultiQuadraticField((2, 3))
        root2, root3 = field.sqrt(2), field.sqrt(3)
        value = (root2 + root3) * (root2 - root3)
        self.assertEqual(value, -1)
        self.assertEqual((root2 + root3) - root2, root3)

    def test_pair_local_quadratic_surd_converts_to_compositum(self):
        field = MultiQuadraticField((2, 3))
        local = QuadraticSurd(F(1, 5), F(2, 7), F(2))
        converted = field.from_quadratic_surd(local)
        expected = F(1, 5) + F(2, 7) * field.sqrt(2)
        self.assertEqual(converted, expected)

    def test_distinct_field_bases_are_not_silently_combined(self):
        first = MultiQuadraticField((2,))
        second = MultiQuadraticField((3,))
        with self.assertRaises(ValueError):
            _ = first.sqrt(2) + second.sqrt(3)

    def test_cross_field_nonrational_equality_is_not_silently_false(self):
        first, second = MultiQuadraticField((2,)), MultiQuadraticField((3,))
        self.assertEqual(first.rational(2), second.rational(2))
        with self.assertRaises(ValueError):
            _ = first.sqrt(2) == second.sqrt(3)

    def test_degree_cap_fails_closed(self):
        with self.assertRaises(AlgebraicResourceLimitError):
            MultiQuadraticField((2, 3), max_generators=1)

    def test_invalid_radicands_are_rejected(self):
        with self.assertRaises(ValueError):
            MultiQuadraticField((0,))
        with self.assertRaises(ValueError):
            MultiQuadraticField((-2,))
        with self.assertRaises(TypeError):
            MultiQuadraticField((True,))

    def test_zero_inverse_is_rejected(self):
        field = MultiQuadraticField((2, 3))
        zero = field.rational(0)
        with self.assertRaises(ZeroDivisionError):
            zero.inverse()
        with self.assertRaises(ZeroDivisionError):
            _ = field.rational(1) / zero


if __name__ == "__main__":
    unittest.main()
