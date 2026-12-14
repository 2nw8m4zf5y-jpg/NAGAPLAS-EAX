"""Exact tests for the finite rational coupled EPC reference solver."""
import unittest
from fractions import Fraction as F
from itertools import combinations
from random import Random
from types import SimpleNamespace

from adr006_epc_active_piece_oracle import enumerate_active_pieces
from adr006_epc_coupled_reference_solver import (
    BASE_INFEASIBLE,
    EMPTY_PAIR_BYPASS,
    FEASIBLE,
    NOT_CERTIFIED,
    STRICT_INFEASIBLE,
    solve_coupled_reference,
)


def _det3(matrix):
    return (
        matrix[0][0] * (matrix[1][1] * matrix[2][2] - matrix[1][2] * matrix[2][1])
        - matrix[0][1] * (matrix[1][0] * matrix[2][2] - matrix[1][2] * matrix[2][0])
        + matrix[0][2] * (matrix[1][0] * matrix[2][1] - matrix[1][1] * matrix[2][0])
    )


def _cramers_vertex(matrix, rhs):
    determinant = _det3(matrix)
    if determinant == 0:
        return None
    result = []
    for column in range(3):
        replaced = [list(row) for row in matrix]
        for row in range(3):
            replaced[row][column] = rhs[row]
        result.append(_det3(replaced) / determinant)
    return tuple(result)



def _det4(matrix):
    total = F(0)
    for column in range(4):
        minor = [row[:column] + row[column + 1:] for row in matrix[1:]]
        total += (F(-1) if column % 2 else F(1)) * matrix[0][column] * _det3(minor)
    return total


def _cramers_vertex4(matrix, rhs):
    determinant = _det4(matrix)
    if determinant == 0:
        return None
    result = []
    for column in range(4):
        replaced = [list(row) for row in matrix]
        for row in range(4):
            replaced[row][column] = rhs[row]
        result.append(_det4(replaced) / determinant)
    return tuple(result)


def _independent_four_variable_vertices(inequalities):
    vertices = set()
    for active in combinations(range(len(inequalities)), 4):
        matrix = [inequalities[index][0] for index in active]
        rhs = [inequalities[index][1] for index in active]
        point = _cramers_vertex4(matrix, rhs)
        if point is not None and all(
            sum(coefficient * value for coefficient, value in zip(row, point)) <= bound
            for row, bound in inequalities
        ):
            vertices.add(point)
    return vertices


def _independent_three_variable_vertices(inequalities):
    vertices = set()
    for active in combinations(range(len(inequalities)), 3):
        matrix = [inequalities[index][0] for index in active]
        rhs = [inequalities[index][1] for index in active]
        point = _cramers_vertex(matrix, rhs)
        if point is None:
            continue
        if all(
            sum(coefficient * value for coefficient, value in zip(row, point)) <= bound
            for row, bound in inequalities
        ):
            vertices.add(point)
    return vertices


class CoupledReferenceSolverTests(unittest.TestCase):
    def test_empty_pair_set_bypasses_optimizer(self):
        result = solve_coupled_reference((), (), {})
        self.assertEqual(result["status"], EMPTY_PAIR_BYPASS)

    def test_missing_nonparticipant_station_input_is_not_certified(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        pairs = (("a", "b", pieces), ("b", "a", pieces))
        result = solve_coupled_reference(
            pairs, (("a", "u", F(1)), ("b", "v", F(1))), {"v": F(0)}
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "EPC_NONPARTICIPANT_STATION_INPUT_MISSING")
        self.assertEqual(result["missing_station_ids"], ["u"])

    def test_antiparallel_pair_with_fixed_external_station_has_exact_delta(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        pairs = (("a", "b", pieces), ("b", "a", pieces))
        result = solve_coupled_reference(
            pairs,
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(3, 4), "v": F(0)},
        )
        self.assertEqual(result["status"], FEASIBLE)
        self.assertEqual(result["delta"], F(1, 4))
        self.assertEqual(result["station_values"], {
            "a": F(1, 4), "b": F(1, 4), "u": F(3, 4), "v": F(0)
        })
        self.assertEqual(result["assignment_count"], 1)

    def test_station_id_cannot_collide_with_internal_delta_slot(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        result = solve_coupled_reference(
            (("__delta__", "b", pieces), ("b", "__delta__", pieces)),
            (("__delta__", "u", F(1)), ("b", "v", F(1))),
            {"u": F(3, 4), "v": F(0)},
        )
        self.assertEqual(result["status"], FEASIBLE)
        self.assertEqual(result["delta"], F(1, 4))
        self.assertEqual(result["pair_station_values"]["__delta__"], F(1, 4))

    def test_integer_constraint_rows_preserve_exact_fraction_optimum(self):
        pieces_ab = (SimpleNamespace(
            lower=F(0), upper=F(1), intercept=F(0), slope=F(1, 2)
        ),)
        pieces_ba = (SimpleNamespace(
            lower=F(0), upper=F(1), intercept=F(0), slope=F(3, 4)
        ),)
        result = solve_coupled_reference(
            (("a", "b", pieces_ab), ("b", "a", pieces_ba)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(3, 4)},
        )
        self.assertEqual(result["status"], FEASIBLE)
        self.assertEqual(result["delta"], F(5, 56))
        self.assertEqual(result["pair_station_values"], {
            "a": F(3, 14), "b": F(1, 4)
        })
        self.assertIsInstance(result["delta"], F)
        self.assertTrue(all(isinstance(value, F) for value in result["pair_station_values"].values()))

    def test_random_two_station_lp_matches_independent_cramers_oracle(self):
        rng = Random(20261213)
        for case_index in range(100):
            u = F(rng.randrange(0, 5), 4)
            v = F(rng.randrange(0, 5), 4)
            c_ab = F(rng.randrange(0, 5), 4)
            s_ab = F(rng.randrange(0, 5), 4)
            c_ba = F(rng.randrange(0, 5), 4)
            s_ba = F(rng.randrange(0, 5), 4)
            pieces_ab = (SimpleNamespace(
                lower=F(0), upper=F(1), intercept=c_ab, slope=s_ab
            ),)
            pieces_ba = (SimpleNamespace(
                lower=F(0), upper=F(1), intercept=c_ba, slope=s_ba
            ),)
            result = solve_coupled_reference(
                (("a", "b", pieces_ab), ("b", "a", pieces_ba)),
                (("a", "u", F(1)), ("b", "v", F(1))),
                {"u": u, "v": v},
            )
            inequalities = [
                ((F(-1), F(0), F(0)), F(0)),
                ((F(0), F(-1), F(0)), F(0)),
                ((F(0), F(0), F(-1)), F(0)),
                ((F(-1), F(0), F(1)), F(0)),
                ((F(0), F(-1), F(1)), F(0)),
                ((F(1), F(0), F(0)), F(1) - u),
                ((F(0), F(1), F(0)), F(1) - v),
                ((F(0), F(-1), F(0)), F(0)),
                ((F(0), F(1), F(0)), F(1)),
                ((F(-1), F(0), F(0)), F(0)),
                ((F(1), F(0), F(0)), F(1)),
                ((F(-1), s_ab, F(1)), -c_ab),
                ((s_ba, F(-1), F(1)), -c_ba),
            ]
            vertices = _independent_three_variable_vertices(inequalities)
            if not vertices:
                self.assertEqual(result["status"], STRICT_INFEASIBLE, case_index)
                self.assertEqual(result["feasible_assignments"], 0, case_index)
                continue
            oracle = max(
                vertices,
                key=lambda point: (point[2], -(point[0] + point[1]), -point[0], -point[1]),
            )
            expected_status = FEASIBLE if oracle[2] > 0 else STRICT_INFEASIBLE
            self.assertEqual(result["status"], expected_status, case_index)
            self.assertEqual(result["delta"], oracle[2], case_index)
            self.assertEqual(result["pair_station_values"], {
                "a": oracle[0], "b": oracle[1]
            }, case_index)
            self.assertIsInstance(result["delta"], F, case_index)
            self.assertTrue(all(
                isinstance(value, F) for value in result["pair_station_values"].values()
            ), case_index)

    def test_random_three_station_lp_matches_independent_cramers_oracle(self):
        rng = Random(20261214)
        station_ids = ("a", "b", "c")
        external_ids = ("u", "v", "w")
        for case_index in range(5):
            external = {
                external_id: F(rng.randrange(0, 5), 4)
                for external_id in external_ids
            }
            functions = {}
            pairs = []
            for i in station_ids:
                for j in station_ids:
                    if i == j:
                        continue
                    intercept = F(rng.randrange(0, 5), 4)
                    slope = F(rng.randrange(0, 5), 4)
                    functions[(i, j)] = (intercept, slope)
                    pairs.append((i, j, (SimpleNamespace(
                        lower=F(0), upper=F(1), intercept=intercept, slope=slope
                    ),)))
            edges = tuple(
                (station, external_id, F(1))
                for station, external_id in zip(station_ids, external_ids)
            )
            result = solve_coupled_reference(tuple(pairs), edges, external)

            # Independent 4D oracle: nonnegative station values, fixed edge
            # ownership, nonnegative delta, and all six directed pair inequalities.
            inequalities = []
            for index, station in enumerate(station_ids):
                row = [F(0)] * 4
                row[index] = F(-1)
                inequalities.append((tuple(row), F(0)))
                row = [F(0)] * 4
                row[index] = F(1)
                inequalities.append((tuple(row), F(1) - external[external_ids[index]]))
            row = [F(0)] * 4
            row[3] = F(-1)
            inequalities.append((tuple(row), F(0)))
            for (i, j), (intercept, slope) in functions.items():
                row = [F(0)] * 4
                row[station_ids.index(i)] = F(-1)
                row[station_ids.index(j)] += slope
                row[3] = F(1)
                inequalities.append((tuple(row), -intercept))

            vertices = _independent_four_variable_vertices(inequalities)
            if not vertices:
                self.assertEqual(result["status"], STRICT_INFEASIBLE, case_index)
                self.assertEqual(result["feasible_assignments"], 0, case_index)
                continue
            oracle = max(
                vertices,
                key=lambda point: (
                    point[3], -(point[0] + point[1] + point[2]),
                    -point[0], -point[1], -point[2]
                ),
            )
            expected_status = FEASIBLE if oracle[3] > 0 else STRICT_INFEASIBLE
            self.assertEqual(result["status"], expected_status, case_index)
            self.assertEqual(result["delta"], oracle[3], case_index)
            self.assertEqual(result["pair_station_values"], {
                station: oracle[index] for index, station in enumerate(station_ids)
            }, case_index)
            self.assertIsInstance(result["delta"], F, case_index)
            self.assertTrue(all(
                isinstance(value, F) for value in result["pair_station_values"].values()
            ), case_index)

    def test_empty_nonparticipant_set_needs_no_external_input(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        result = solve_coupled_reference(
            (("a", "b", pieces), ("b", "a", pieces)),
            (("a", "b", F(1)),),
            {},
        )
        self.assertEqual(result["status"], FEASIBLE)
        self.assertEqual(result["delta"], F(1, 2))
        self.assertEqual(result["nonparticipant_ids"], ())

    def test_nonparticipant_pair_over_edge_length_is_infeasible(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        pairs = (("a", "b", pieces), ("b", "a", pieces))
        edges = (("a", "u", F(1)), ("b", "v", F(1)), ("x", "y", F(1)))
        result = solve_coupled_reference(
            pairs, edges, {"u": F(0), "v": F(0), "x": F(3, 4), "y": F(1, 2)}
        )
        self.assertEqual(result["status"], BASE_INFEASIBLE)
        self.assertEqual(result["reason"], "FIXED_NONPARTICIPANT_STATIONS_EXCEED_EDGE_LENGTH")

    def test_external_station_exceeding_participant_edge_is_base_infeasible(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        result = solve_coupled_reference(
            (("a", "b", pieces), ("b", "a", pieces)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(5, 4), "v": F(0)},
        )
        self.assertEqual(result["status"], BASE_INFEASIBLE)
        self.assertEqual(result["reason"], "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH")

    def test_fixed_inputs_with_zero_maximum_are_strictly_infeasible(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        pairs = (("a", "b", pieces), ("b", "a", pieces))
        result = solve_coupled_reference(
            pairs,
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(1), "v": F(0)},
        )
        self.assertEqual(result["status"], STRICT_INFEASIBLE)
        self.assertEqual(result["reason"], "MAXIMUM_SLACK_NOT_POSITIVE")
        self.assertEqual(result["delta"], F(0))

    def test_float_external_station_input_is_not_certified(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        result = solve_coupled_reference(
            (("a", "b", pieces), ("b", "a", pieces)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": 0.75, "v": F(0)},
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)

    def test_incomplete_piece_cover_returns_not_certified(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        broken = (type(pieces[0])(F(0), F(1, 2), pieces[0].intercept, pieces[0].slope, pieces[0].active_basis),)
        result = solve_coupled_reference(
            (("a", "b", broken), ("b", "a", pieces)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "PAIRWISE_PIECES_DO_NOT_COVER_STATION_DOMAIN")

    def test_multi_piece_cartesian_assignments_are_exhausted(self):
        c, sigma = F(493, 565), F(276, 565)
        hir, hil, hjr, hjl = F(3, 97), F(2, 27), F(3, 100), F(1, 71)
        forward = enumerate_active_pieces(c, sigma, hir, hil, hjr, hjl, F(1))
        reverse = enumerate_active_pieces(c, -sigma, hjr, hjl, hir, hil, F(1))
        self.assertEqual(len(forward), 2)
        self.assertEqual(len(reverse), 3)
        result = solve_coupled_reference(
            (("a", "b", forward), ("b", "a", reverse)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
        )
        self.assertEqual(result["assignment_count"], 6)
        self.assertGreater(result["feasible_assignments"], 0)
        self.assertEqual(result["status"], FEASIBLE)

    def test_shared_station_multi_pair_constraints_have_exact_common_slack(self):
        h = F(1, 4)
        def pair(i, j, c, sigma):
            return (i, j, enumerate_active_pieces(c, sigma, h, h, h, h, F(1)))

        pairs = (
            pair("a", "b", F(0), F(1)),
            pair("b", "a", F(0), F(-1)),
            pair("a", "c", F(-1), F(0)),
            pair("c", "a", F(-1), F(0)),
            pair("b", "c", F(0), F(1)),
            pair("c", "b", F(0), F(-1)),
        )
        edges = (("a", "u", F(1)), ("b", "v", F(1)), ("c", "w", F(1)))
        result = solve_coupled_reference(
            pairs, edges, {"u": h, "v": h, "w": h}
        )
        self.assertEqual(result["status"], FEASIBLE)
        self.assertEqual(result["delta"], F(1, 2))
        self.assertEqual(result["pair_station_values"], {
            "a": F(3, 4), "b": F(3, 4), "c": F(3, 4)
        })
        self.assertEqual(result["assignment_count"], 1)

    def test_assignment_limit_returns_not_certified(self):
        c, sigma = F(493, 565), F(276, 565)
        forward = enumerate_active_pieces(c, sigma, F(3, 97), F(2, 27), F(3, 100), F(1, 71), F(1))
        reverse = enumerate_active_pieces(c, -sigma, F(3, 100), F(1, 71), F(3, 97), F(2, 27), F(1))
        result = solve_coupled_reference(
            (("a", "b", forward), ("b", "a", reverse)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
            max_assignments=1,
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "REFERENCE_ASSIGNMENT_LIMIT")

    def test_vertex_combination_limit_returns_not_certified(self):
        c, sigma = F(493, 565), F(276, 565)
        forward = enumerate_active_pieces(c, sigma, F(3, 97), F(2, 27), F(3, 100), F(1, 71), F(1))
        reverse = enumerate_active_pieces(c, -sigma, F(3, 100), F(1, 71), F(3, 97), F(2, 27), F(1))
        result = solve_coupled_reference(
            (("a", "b", forward), ("b", "a", reverse)),
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
            max_combinations=1,
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "REFERENCE_VERTEX_ENUMERATION_LIMIT")


if __name__ == "__main__":
    unittest.main()
