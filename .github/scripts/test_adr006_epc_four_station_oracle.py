"""Independent five-variable Cramer's-rule oracle for a four-station EPC chain."""
import unittest
from fractions import Fraction as F
from itertools import combinations
from types import SimpleNamespace

from adr006_epc_coupled_reference_solver import (
    FEASIBLE,
    solve_coupled_reference,
)


def _determinant(matrix):
    size = len(matrix)
    if size == 1:
        return matrix[0][0]
    total = F(0)
    for column in range(size):
        minor = [
            row[:column] + row[column + 1:]
            for row in matrix[1:]
        ]
        term = matrix[0][column] * _determinant(minor)
        total += term if column % 2 == 0 else -term
    return total


def _cramers_vertex5(matrix, rhs):
    determinant = _determinant(matrix)
    if determinant == 0:
        return None
    values = []
    for column in range(5):
        replaced = [list(row) for row in matrix]
        for row in range(5):
            replaced[row][column] = rhs[row]
        values.append(_determinant(replaced) / determinant)
    return tuple(values)


def _independent_vertices(inequalities):
    vertices = set()
    for active in combinations(range(len(inequalities)), 5):
        matrix = [inequalities[index][0] for index in active]
        rhs = [inequalities[index][1] for index in active]
        point = _cramers_vertex5(matrix, rhs)
        if point is None:
            continue
        if all(
            sum(coefficient * value for coefficient, value in zip(row, point)) <= bound
            for row, bound in inequalities
        ):
            vertices.add(point)
    return vertices


class FourStationIndependentOracleTests(unittest.TestCase):
    def test_four_station_chain_matches_independent_five_variable_oracle_and_permutation(self):
        stations = ("a", "b", "c", "d")
        externals = ("u", "v", "w", "x")
        external = {
            "u": F(1, 8),
            "v": F(1, 4),
            "w": F(1, 8),
            "x": F(3, 8),
        }
        functions = {
            ("a", "b"): (F(1, 32), F(1, 8)),
            ("b", "a"): (F(1, 16), F(1, 16)),
            ("b", "c"): (F(1, 64), F(3, 16)),
            ("c", "b"): (F(1, 32), F(1, 8)),
            ("c", "d"): (F(1, 16), F(1, 8)),
            ("d", "c"): (F(1, 64), F(1, 4)),
        }
        pairs = tuple(
            (i, j, (SimpleNamespace(
                lower=F(0),
                upper=F(1),
                intercept=intercept,
                slope=slope,
            ),))
            for (i, j), (intercept, slope) in functions.items()
        )
        edges = tuple(
            (station, external_id, F(1))
            for station, external_id in zip(stations, externals)
        )

        result = solve_coupled_reference(pairs, edges, external)
        self.assertEqual(result["status"], FEASIBLE)

        # Independent LP in variables (a,b,c,d,delta). The pairwise piece
        # bounds [0,1] are redundant because each station is nonnegative
        # and its fixed-external edge bound is at most 1.
        inequalities = []
        for index, station in enumerate(stations):
            row = [F(0)] * 5
            row[index] = F(-1)
            inequalities.append((tuple(row), F(0)))

            row = [F(0)] * 5
            row[index] = F(1)
            inequalities.append((tuple(row), F(1) - external[externals[index]]))

            row = [F(0)] * 5
            row[index] = F(-1)
            row[4] = F(1)
            inequalities.append((tuple(row), F(0)))

        row = [F(0)] * 5
        row[4] = F(-1)
        inequalities.append((tuple(row), F(0)))

        for (i, j), (intercept, slope) in functions.items():
            row = [F(0)] * 5
            row[stations.index(i)] = F(-1)
            row[stations.index(j)] += slope
            row[4] = F(1)
            inequalities.append((tuple(row), -intercept))

        vertices = _independent_vertices(inequalities)
        self.assertTrue(vertices)
        oracle = max(
            vertices,
            key=lambda point: (
                point[4],
                -sum(point[:4], F(0)),
                tuple(-value for value in point[:4]),
            ),
        )

        self.assertEqual(result["delta"], oracle[4])
        self.assertEqual(result["pair_station_values"], {
            station: oracle[index] for index, station in enumerate(stations)
        })
        self.assertTrue(all(isinstance(value, F) for value in oracle))

        # Reordering input pairs, edges and the external map must not alter
        # the canonical optimum or the returned station assignment.
        permuted = solve_coupled_reference(
            tuple(reversed(pairs)),
            tuple(reversed(edges)),
            dict(reversed(tuple(external.items()))),
        )
        self.assertEqual(permuted["status"], result["status"])
        self.assertEqual(permuted["delta"], result["delta"])
        self.assertEqual(permuted["pair_station_values"], result["pair_station_values"])


if __name__ == "__main__":
    unittest.main()
