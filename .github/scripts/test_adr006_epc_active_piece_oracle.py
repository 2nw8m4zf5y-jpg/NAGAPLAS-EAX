"""Deterministic exact tests for the ADR-006 EPC active-piece oracle."""
import random
import unittest
from fractions import Fraction as F

from adr006_epc_active_piece_oracle import enumerate_active_pieces


def clip_polygon(poly, a, b, bound):
    """Independent exact Sutherland-Hodgman clipping for a*v+b*r <= bound."""
    if not poly:
        return []
    output = []
    evaluate = lambda point: a * point[0] + b * point[1] - bound
    for start, end in zip(poly, poly[1:] + poly[:1]):
        fs, fe = evaluate(start), evaluate(end)
        start_inside, end_inside = fs <= 0, fe <= 0
        if start_inside and end_inside:
            output.append(end)
        elif start_inside and not end_inside:
            ratio = fs / (fs - fe)
            output.append((
                start[0] + ratio * (end[0] - start[0]),
                start[1] + ratio * (end[1] - start[1]),
            ))
        elif not start_inside and end_inside:
            ratio = fs / (fs - fe)
            output.append((
                start[0] + ratio * (end[0] - start[0]),
                start[1] + ratio * (end[1] - start[1]),
            ))
            output.append(end)
    clean = []
    for point in output:
        if not clean or point != clean[-1]:
            clean.append(point)
    if len(clean) > 1 and clean[0] == clean[-1]:
        clean.pop()
    return clean


def independent_clip_value(c, sigma, hi_right, hi_left,
                           hj_right, hj_left, station):
    polygon = [
        (F(0), -hj_right),
        (station, -hj_right),
        (station, hj_left),
        (F(0), hj_left),
    ]
    polygon = clip_polygon(polygon, sigma, c, hi_left)
    polygon = clip_polygon(polygon, -sigma, -c, hi_right)
    if not polygon:
        return None
    return max(c * v - sigma * r for v, r in polygon)


def evaluate_pieces(pieces, station):
    values = [
        piece.intercept + piece.slope * station
        for piece in pieces
        if piece.lower <= station <= piece.upper
    ]
    if not values:
        raise AssertionError("The returned piecewise function has a coverage gap.")
    if len(set(values)) != 1:
        raise AssertionError("Adjacent closed pieces disagree at a shared breakpoint.")
    return values[0]


def pythagorean_unit_pair(rng):
    m = rng.randint(1, 30)
    n = rng.randint(0, m - 1)
    denominator = m * m + n * n
    c = F(m * m - n * n, denominator)
    sigma = F(2 * m * n, denominator)
    if rng.choice((True, False)):
        c = -c
    if rng.choice((True, False)):
        sigma = -sigma
    return c, sigma


class ActivePieceOracleTests(unittest.TestCase):
    def test_exact_source_fixtures(self):
        cases = (
            # ADR006_C02_EPC_PAIRWISE_ORACLE_20261212.md §7.7: exact near-parallel clipped fixture.
            (F(9999, 10001), F(200, 10001),
             F(1, 20), F(1, 25), F(1, 5), F(2, 9),
             F(7, 5), F(70057, 49995)),
            # ADR006_C02_EPC_PAIRWISE_ORACLE_20261212.md §7.7: exact near-antiparallel clipped fixture.
            (F(-9999, 10001), F(200, 10001),
             F(1, 20), F(1, 25), F(1, 5), F(2, 9),
             F(7, 5), F(8, 9999)),
            # ADR006_C02_EPC_PAIRWISE_ORACLE_20261212.md §7.8: six-vertex extremal clipped fixture.
            (F(-35, 37), F(12, 37),
             F(1, 13), F(2, 5), F(9, 23), F(2, 5),
             F(5, 4), F(108, 851)),
        )
        for c, sigma, hir, hil, hjr, hjl, station, expected in cases:
            pieces = enumerate_active_pieces(
                c, sigma, hir, hil, hjr, hjl, F(2)
            )
            self.assertEqual(evaluate_pieces(pieces, station), expected)
            self.assertEqual(
                evaluate_pieces(pieces, station),
                independent_clip_value(c, sigma, hir, hil, hjr, hjl, station),
            )

    def test_parallel_perpendicular_and_opposite_ray_limits(self):
        widths = (F(1, 3), F(1, 2), F(1, 2), F(1, 2))
        hir, hil, hjr, hjl = widths
        station_max = F(3)
        same = enumerate_active_pieces(
            F(1), F(0), hir, hil, hjr, hjl, station_max
        )
        opposite = enumerate_active_pieces(
            F(-1), F(0), hir, hil, hjr, hjl, station_max
        )
        perpendicular = enumerate_active_pieces(
            F(0), F(1), hir, hil, hjr, hjl, station_max
        )
        self.assertEqual(evaluate_pieces(same, F(7, 5)), F(7, 5))
        self.assertEqual(evaluate_pieces(opposite, F(7, 5)), F(0))
        self.assertEqual(evaluate_pieces(perpendicular, F(7, 5)), hjr)

    def test_exact_random_differential_sweep(self):
        rng = random.Random(60613)
        fixture_count = 500
        comparisons = 0
        multi_piece_count = 0
        for _ in range(fixture_count):
            c, sigma = pythagorean_unit_pair(rng)
            hir = F(rng.randint(1, 8), rng.randint(2, 12))
            hil = F(rng.randint(1, 8), rng.randint(2, 12))
            hjr = F(rng.randint(1, 8), rng.randint(2, 12))
            hjl = F(rng.randint(1, 8), rng.randint(2, 12))
            station_max = F(rng.randint(1, 10), rng.randint(1, 5))
            pieces = enumerate_active_pieces(
                c, sigma, hir, hil, hjr, hjl, station_max
            )
            multi_piece_count += len(pieces) > 1

            stations = {F(0), station_max}
            for piece in pieces:
                stations.update((piece.lower, piece.upper))
                stations.update(
                    piece.lower + (piece.upper - piece.lower) * ratio
                    for ratio in (F(1, 7), F(1, 3), F(1, 2), F(2, 3), F(6, 7))
                )

            ordered_stations = sorted(stations)
            values = []
            for station in ordered_stations:
                actual = evaluate_pieces(pieces, station)
                expected = independent_clip_value(
                    c, sigma, hir, hil, hjr, hjl, station
                )
                self.assertEqual(actual, expected)
                values.append(actual)
                comparisons += 1

            self.assertTrue(all(
                left <= right for left, right in zip(values, values[1:])
            ), "The exact pairwise value function must be nondecreasing.")

        self.assertEqual(fixture_count, 500)
        self.assertGreater(multi_piece_count, 0)
        self.assertGreater(comparisons, 3000)

    def test_rejects_non_unit_and_inexact_inputs(self):
        with self.assertRaises(ValueError):
            enumerate_active_pieces(
                F(3, 5), F(3, 5), F(1), F(1), F(1), F(1), F(2)
            )
        with self.assertRaises(TypeError):
            enumerate_active_pieces(
                0.6, 0.8, F(1), F(1), F(1), F(1), F(2)
            )
        with self.assertRaises(ValueError):
            enumerate_active_pieces(
                F(1), F(0), F(0), F(1), F(1), F(1), F(2)
            )


if __name__ == "__main__":
    unittest.main()
