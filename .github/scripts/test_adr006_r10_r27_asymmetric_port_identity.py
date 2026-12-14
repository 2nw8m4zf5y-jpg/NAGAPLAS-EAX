"""Exact-rational checks for ADR-006 R-10/R-27 asymmetric physical-port identity.

Research oracle only. No production geometry code is exercised.
"""
from fractions import Fraction as F
import unittest


def stations_from_cutoff(h_left, h_right, a, b, kappa):
    if min(h_left, h_right) <= 0:
        raise ValueError("half-thicknesses must be positive")
    if a == 0:
        raise ValueError("parallel cutoff has no unique side stations")
    if a < 0:
        a, b, kappa = -a, -b, -kappa
    s_left = (kappa - h_left * b) / a
    s_right = (kappa + h_right * b) / a
    tau = kappa / a
    return s_left, s_right, tau


def cutoff_for_stations(h_left, h_right, s_left, s_right):
    b = (s_right - s_left) / (h_left + h_right)
    kappa = s_left + h_left * b
    return F(1), b, kappa


def global_ports(length, a_left, a_right, b_left, b_right, h_left, h_right):
    a_port = ((a_left, h_left), (a_right, -h_right))
    b_port = ((length - b_right, h_left), (length - b_left, -h_right))
    return a_port, b_port


class AsymmetricPhysicalPortIdentityTests(unittest.TestCase):
    def test_asymmetric_cutoff_round_trip_recovers_both_side_stations(self):
        h_left, h_right = F(2), F(1)
        expected = (F(2), F(3))
        a, b, k = cutoff_for_stations(h_left, h_right, *expected)
        self.assertEqual(stations_from_cutoff(h_left, h_right, a, b, k),
                         (F(2), F(3), F(8, 3)))

    def test_reversed_endpoint_swaps_widths_and_reconstructs_same_global_port(self):
        length = F(10)
        h_left, h_right = F(2), F(1)
        a_left, a_right = F(2), F(3)
        b_left, b_right = F(7), F(8)
        a, b, k = cutoff_for_stations(h_left, h_right, a_left, a_right)
        self.assertEqual(stations_from_cutoff(h_left, h_right, a, b, k)[:2],
                         (a_left, a_right))
        b_a, b_b, b_k = cutoff_for_stations(h_right, h_left, b_left, b_right)
        self.assertEqual(stations_from_cutoff(h_right, h_left, b_a, b_b, b_k)[:2],
                         (b_left, b_right))
        self.assertEqual(a_left + b_right, length)
        self.assertEqual(a_right + b_left, length)
        a_port, b_port = global_ports(
            length, a_left, a_right, b_left, b_right, h_left, h_right
        )
        self.assertEqual(a_port[0], b_port[0])
        self.assertEqual(a_port[1], b_port[1])

    def test_scalar_equality_can_coexist_with_one_side_overlap_asymmetrically(self):
        length = F(10)
        h_left, h_right = F(2), F(1)
        a_left, a_right = F(2), F(3)
        b_left, b_right = F(8), F(6)
        upper_sum = a_left + b_right
        lower_sum = a_right + b_left
        tau_a = (h_right * a_left + h_left * a_right) / (h_left + h_right)
        tau_b = (h_left * b_left + h_right * b_right) / (h_left + h_right)
        self.assertEqual(tau_a + tau_b, length)
        self.assertEqual(upper_sum, F(8))
        self.assertEqual(lower_sum, F(11))
        self.assertLess(upper_sum, length)
        self.assertGreater(lower_sum, length)

    def test_sidewise_bounds_and_scalar_equality_force_both_sides_to_equal_length(self):
        length = F(10)
        widths = (F(1, 2), F(1), F(2), F(3))
        stations = [F(i, 2) for i in range(21)]
        checked = 0
        for h_left in widths:
            for h_right in widths:
                for upper_sum in stations:
                    for lower_sum in stations:
                        tau_sum = (
                            h_right * upper_sum + h_left * lower_sum
                        ) / (h_left + h_right)
                        if upper_sum <= length and lower_sum <= length:
                            self.assertLessEqual(tau_sum, length)
                            if tau_sum == length:
                                self.assertEqual(upper_sum, length)
                                self.assertEqual(lower_sum, length)
                                checked += 1
        self.assertGreater(checked, 0)

    def test_affine_gap_nonnegative_at_both_sides_is_nonnegative_through_thickness(self):
        h_left, h_right = F(2), F(1)
        gap_at_left, gap_at_right = F(3, 2), F(0)
        for numerator in range(11):
            t = F(numerator, 10)
            q = -h_right + t * (h_left + h_right)
            gap = (1 - t) * gap_at_right + t * gap_at_left
            self.assertGreaterEqual(gap, 0)
            self.assertGreaterEqual(q, -h_right)
            self.assertLessEqual(q, h_left)

    def test_parallel_cutoff_is_rejected(self):
        with self.assertRaises(ValueError):
            stations_from_cutoff(F(2), F(1), F(0), F(1), F(3))


if __name__ == "__main__":
    unittest.main()
