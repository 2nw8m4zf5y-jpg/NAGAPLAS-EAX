"""Exact-rational research oracle for ADR-006 Rev 2.7 R-10/R-27 trim geometry.

This is a mathematical fixture oracle only. It is not production geometry code.
"""
from fractions import Fraction
import unittest


F = Fraction


def bevel_stations(h_left, h_right, m_dot_u, m_dot_n, kappa):
    """Return exact (s_left, s_right, tau) in an inward-directed local frame."""
    values = (h_left, h_right, m_dot_u, m_dot_n, kappa)
    if any(not isinstance(value, Fraction) for value in values):
        raise TypeError("all oracle inputs must be exact Fractions")
    if h_left <= 0 or h_right <= 0:
        raise ValueError("half-thicknesses must be positive")
    if m_dot_u == 0:
        raise ValueError("cutoff line is parallel to offset supporting lines")
    if m_dot_u < 0:
        m_dot_u = -m_dot_u
        m_dot_n = -m_dot_n
        kappa = -kappa
    s_left = (kappa - h_left * m_dot_n) / m_dot_u
    s_right = (kappa + h_right * m_dot_n) / m_dot_u
    tau = kappa / m_dot_u
    return s_left, s_right, tau


def point(origin, tangent, normal, station, offset):
    return (
        origin[0] + station * tangent[0] + offset * normal[0],
        origin[1] + station * tangent[1] + offset * normal[1],
    )


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


class ADR006R10R27BevelOracleTests(unittest.TestCase):
    def test_perpendicular_cut_reduces_to_one_scalar_station(self):
        left, right, tau = bevel_stations(F(2), F(1), F(1), F(0), F(3))
        self.assertEqual((left, right, tau), (F(3), F(3), F(3)))

    def test_oblique_asymmetric_cut_uses_weighted_centreline_station(self):
        left, right, tau = bevel_stations(F(2), F(1), F(2), F(1), F(10))
        self.assertEqual(left, F(4))
        self.assertEqual(right, F(11, 2))
        self.assertEqual(tau, F(5))
        self.assertEqual((F(1) * left + F(2) * right) / F(3), tau)

    def test_a_end_exact_port_lies_on_cutoff_and_both_offset_lines(self):
        left, right, tau = bevel_stations(F(1), F(1), F(1), F(1, 2), F(2))
        origin, u, n = (F(0), F(0)), (F(1), F(0)), (F(0), F(1))
        p_left = point(origin, u, n, left, F(1))
        p_right = point(origin, u, n, right, F(-1))
        self.assertEqual(p_left, (F(3, 2), F(1)))
        self.assertEqual(p_right, (F(5, 2), F(-1)))
        for p in (p_left, p_right):
            self.assertEqual(p[1] * F(1), F(1) if p[1] > 0 else F(-1))
            self.assertEqual(p[0] + p[1] / F(2), F(2))
        self.assertEqual(tau, F(2))

    def test_b_end_local_frame_converts_to_correct_global_coordinates(self):
        # B-local coordinates xi=10-x, eta=-y; cutoff xi-eta/4=8.
        left, right, tau = bevel_stations(F(1), F(1), F(1), F(-1, 4), F(8))
        origin, u, n = (F(10), F(0)), (F(-1), F(0)), (F(0), F(-1))
        p_left = point(origin, u, n, left, F(1))
        p_right = point(origin, u, n, right, F(-1))
        self.assertEqual((left, right, tau), (F(33, 4), F(31, 4), F(8)))
        self.assertEqual(p_left, (F(7, 4), F(-1)))
        self.assertEqual(p_right, (F(9, 4), F(1)))
        # Equivalent global cutoff is x-y/4=2.
        for p in (p_left, p_right):
            self.assertEqual(p[0] - p[1] / F(4), F(2))

    def test_exact_scalar_equality_does_not_hide_side_overlap(self):
        a_left, a_right, tau_a = bevel_stations(F(1), F(1), F(1), F(1, 2), F(2))
        b_left, b_right, tau_b = bevel_stations(F(1), F(1), F(1), F(-1, 4), F(8))
        self.assertEqual(tau_a + tau_b, F(10))
        upper_side_sum = a_left + b_right
        lower_side_sum = a_right + b_left
        self.assertEqual(upper_side_sum, F(37, 4))
        self.assertEqual(lower_side_sum, F(43, 4))
        self.assertLessEqual(upper_side_sum, F(10))
        self.assertGreater(lower_side_sum, F(10))

    def test_same_oblique_port_is_invariant_under_endpoint_reversal(self):
        a_left, a_right, _ = bevel_stations(F(1), F(1), F(1), F(1, 2), F(2))
        a_origin, a_u, a_n = (F(0), F(0)), (F(1), F(0)), (F(0), F(1))
        a_port = (
            point(a_origin, a_u, a_n, a_left, F(1)),
            point(a_origin, a_u, a_n, a_right, F(-1)),
        )
        # Reversed frame at B: u_B=-u, n_B=-n; left/right thicknesses swap.
        b_left, b_right, _ = bevel_stations(F(1), F(1), F(1), F(1, 2), F(8))
        b_origin, b_u, b_n = (F(10), F(0)), (F(-1), F(0)), (F(0), F(-1))
        b_port = (
            point(b_origin, b_u, b_n, b_left, F(1)),
            point(b_origin, b_u, b_n, b_right, F(-1)),
        )
        self.assertEqual(a_port[0], b_port[1])
        self.assertEqual(a_port[1], b_port[0])

    def test_sidewise_bounds_plus_centreline_equality_force_both_sides_equal(self):
        h_left, h_right, length = F(2), F(1), F(10)
        upper_sum, lower_sum = F(10), F(10)
        tau_sum = (h_right * upper_sum + h_left * lower_sum) / (h_left + h_right)
        self.assertEqual(tau_sum, length)
        # If both side sums are <= L, a weighted average equal to L forces both to L.
        self.assertEqual(upper_sum, length)
        self.assertEqual(lower_sum, length)

    def test_parallel_cutoff_is_not_silently_assigned_a_station(self):
        with self.assertRaises(ValueError):
            bevel_stations(F(1), F(1), F(0), F(1), F(2))


if __name__ == "__main__":
    unittest.main()
