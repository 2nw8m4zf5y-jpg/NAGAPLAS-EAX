"""Exact-rational short-wall regime tests for oblique R-10/R-27 trims.

Research-only classification oracle. No production geometry is exercised.
"""
from fractions import Fraction as F
import unittest


def centreline_sum(h_left, h_right, upper_sum, lower_sum):
    if h_left <= 0 or h_right <= 0:
        raise ValueError("half-thicknesses must be positive")
    return (h_right * upper_sum + h_left * lower_sum) / (h_left + h_right)


def classify(length, upper_sum, lower_sum):
    if upper_sum > length or lower_sum > length:
        return "OVERLAP"
    if upper_sum == length and lower_sum == length:
        return "SHARED_SEAM"
    if upper_sum == length or lower_sum == length:
        return "TAPERED_CONTACT"
    return "POSITIVE_BODY"


def global_ports(length, a_left, a_right, b_left, b_right, h_left, h_right):
    a_port = ((a_left, h_left), (a_right, -h_right))
    b_port = ((length - b_right, h_left), (length - b_left, -h_right))
    return a_port, b_port


class ObliqueShortWallRegimeTests(unittest.TestCase):
    def setUp(self):
        self.length = F(10)
        self.h_left = F(2)
        self.h_right = F(1)
        self.a_left = F(2)
        self.a_right = F(3)

    def test_positive_body_requires_both_side_gaps_strictly_positive(self):
        b_left, b_right = F(5), F(7)
        upper = self.a_left + b_right
        lower = self.a_right + b_left
        self.assertEqual((upper, lower), (F(9), F(8)))
        self.assertEqual(classify(self.length, upper, lower), "POSITIVE_BODY")
        self.assertEqual(centreline_sum(self.h_left, self.h_right, upper, lower),
                         F(25, 3))

    def test_one_side_contact_is_not_a_full_shared_seam(self):
        b_left, b_right = F(5), F(8)
        upper = self.a_left + b_right
        lower = self.a_right + b_left
        self.assertEqual((upper, lower), (self.length, F(8)))
        self.assertEqual(classify(self.length, upper, lower), "TAPERED_CONTACT")
        self.assertEqual(centreline_sum(self.h_left, self.h_right, upper, lower),
                         F(26, 3))
        a_port, b_port = global_ports(
            self.length, self.a_left, self.a_right, b_left, b_right,
            self.h_left, self.h_right
        )
        self.assertEqual(a_port[0], b_port[0])
        self.assertNotEqual(a_port[1], b_port[1])

    def test_both_side_equalities_create_one_exact_shared_port(self):
        b_left, b_right = F(7), F(8)
        upper = self.a_left + b_right
        lower = self.a_right + b_left
        self.assertEqual((upper, lower), (self.length, self.length))
        self.assertEqual(classify(self.length, upper, lower), "SHARED_SEAM")
        self.assertEqual(centreline_sum(self.h_left, self.h_right, upper, lower),
                         self.length)
        a_port, b_port = global_ports(
            self.length, self.a_left, self.a_right, b_left, b_right,
            self.h_left, self.h_right
        )
        self.assertEqual(a_port, b_port)

    def test_scalar_centreline_sum_below_length_can_still_hide_side_overlap(self):
        b_left, b_right = F(5), F(9)
        upper = self.a_left + b_right
        lower = self.a_right + b_left
        tau_sum = centreline_sum(self.h_left, self.h_right, upper, lower)
        self.assertEqual((upper, lower), (F(11), F(8)))
        self.assertEqual(tau_sum, F(9))
        self.assertLess(tau_sum, self.length)
        self.assertEqual(classify(self.length, upper, lower), "OVERLAP")

    def test_scalar_equality_does_not_replace_both_side_equalities(self):
        upper, lower = F(8), F(11)
        self.assertEqual(centreline_sum(self.h_left, self.h_right, upper, lower),
                         self.length)
        self.assertEqual(classify(self.length, upper, lower), "OVERLAP")

    def test_sidewise_compatibility_implies_scalar_bound_for_positive_widths(self):
        widths = (F(1, 2), F(1), F(2), F(5, 2))
        sums = [F(i, 2) for i in range(21)]
        for h_left in widths:
            for h_right in widths:
                for upper in sums:
                    for lower in sums:
                        if upper <= self.length and lower <= self.length:
                            self.assertLessEqual(
                                centreline_sum(h_left, h_right, upper, lower),
                                self.length
                            )


if __name__ == "__main__":
    unittest.main()
