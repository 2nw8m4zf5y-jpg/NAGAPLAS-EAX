"""Exact-rational primal/dual and Farkas certificate construction.

The routines operate on a bounded rational LP written as A*x <= b.
They emit JSON-safe rational pairs (decimal numerator/denominator strings).
This module is a research proof artifact, not a production solver.
"""
from fractions import Fraction
from itertools import combinations


def _q(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("certificate arithmetic requires exact integers or Fractions")
    return Fraction(value)


def encode_rational(value):
    value = _q(value)
    return [str(value.numerator), str(value.denominator)]


def encode_constraints(inequalities):
    return [
        {
            "coefficients": [encode_rational(value) for value in row],
            "bound": encode_rational(bound),
        }
        for row, bound in inequalities
    ]


def _dot(left, right):
    return sum((a * b for a, b in zip(left, right)), Fraction(0))


def _solve_square(matrix, rhs):
    n = len(rhs)
    a = [[_q(value) for value in row] + [_q(rhs[i])]
         for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if a[r][col] != 0), None)
        if pivot is None:
            return None
        a[col], a[pivot] = a[pivot], a[col]
        divisor = a[col][col]
        a[col] = [v / divisor for v in a[col]]
        for r in range(n):
            if r == col:
                continue
            factor = a[r][col]
            if factor:
                a[r] = [a[r][j] - factor * a[col][j]
                        for j in range(n + 1)]
    return tuple(a[i][-1] for i in range(n))


def _solve_rectangular_unique(matrix, rhs, variable_count):
    """Solve M*x=b only when the exact solution is unique and consistent."""
    rows = len(rhs)
    a = [[_q(value) for value in matrix[i]] + [_q(rhs[i])]
         for i in range(rows)]
    pivot_row = 0
    pivot_columns = []
    for col in range(variable_count):
        pivot = next((r for r in range(pivot_row, rows)
                      if a[r][col] != 0), None)
        if pivot is None:
            return None
        a[pivot_row], a[pivot] = a[pivot], a[pivot_row]
        divisor = a[pivot_row][col]
        a[pivot_row] = [v / divisor for v in a[pivot_row]]
        for r in range(rows):
            if r == pivot_row:
                continue
            factor = a[r][col]
            if factor:
                a[r] = [a[r][j] - factor * a[pivot_row][j]
                        for j in range(variable_count + 1)]
        pivot_columns.append(col)
        pivot_row += 1
        if pivot_row == rows:
            break
    for r in range(rows):
        if all(a[r][c] == 0 for c in range(variable_count)) and a[r][-1] != 0:
            return None
    if len(pivot_columns) != variable_count:
        return None
    result = [Fraction(0)] * variable_count
    for r, col in enumerate(pivot_columns):
        result[col] = a[r][-1]
    return tuple(result)


def build_dual_certificate(inequalities, objective, primal_point,
                           max_combinations=250000):
    """Find y>=0 with A^T*y=c, supported only on active primal rows."""
    objective = tuple(_q(v) for v in objective)
    primal_point = tuple(_q(v) for v in primal_point)
    variable_count = len(objective)
    if len(primal_point) != variable_count:
        return None, "DUAL_INPUT_DIMENSION_MISMATCH"
    active = [
        index for index, (row, bound) in enumerate(inequalities)
        if _dot(row, primal_point) == _q(bound)
    ]
    attempts = 0
    for support_size in range(1, min(variable_count, len(active)) + 1):
        for support in combinations(active, support_size):
            for coordinates in combinations(range(variable_count), support_size):
                attempts += 1
                if attempts > max_combinations:
                    return None, "DUAL_CERTIFICATE_SEARCH_LIMIT"
                matrix = [
                    [inequalities[index][0][coordinate] for index in support]
                    for coordinate in coordinates
                ]
                rhs = [objective[coordinate] for coordinate in coordinates]
                multipliers = _solve_square(matrix, rhs)
                if multipliers is None or any(value < 0 for value in multipliers):
                    continue
                total = [Fraction(0)] * variable_count
                for index, multiplier in zip(support, multipliers):
                    for coordinate, coefficient in enumerate(inequalities[index][0]):
                        total[coordinate] += multiplier * coefficient
                if tuple(total) != objective:
                    continue
                dual_value = sum(
                    (multiplier * _q(inequalities[index][1])
                     for index, multiplier in zip(support, multipliers)),
                    Fraction(0),
                )
                primal_value = _dot(objective, primal_point)
                if dual_value != primal_value:
                    continue
                return {
                    "kind": "DUAL_OPTIMALITY",
                    "multipliers": [
                        {"constraint_index": index, "value": encode_rational(value)}
                        for index, value in zip(support, multipliers) if value
                    ],
                    "objective_value": encode_rational(dual_value),
                }, None
    return None, "DUAL_CERTIFICATE_NOT_FOUND"


def build_farkas_certificate(inequalities, variable_count,
                             max_combinations=250000):
    """Find y>=0 with A^T*y=0 and b^T*y=-1 for an infeasible LP."""
    count = len(inequalities)
    attempts = 0
    for support_size in range(1, min(variable_count + 1, count) + 1):
        for support in combinations(range(count), support_size):
            attempts += 1
            if attempts > max_combinations:
                return None, "FARKAS_CERTIFICATE_SEARCH_LIMIT"
            matrix = [
                [inequalities[index][0][coordinate] for index in support]
                for coordinate in range(variable_count)
            ]
            matrix.append([inequalities[index][1] for index in support])
            rhs = [Fraction(0)] * variable_count + [Fraction(-1)]
            multipliers = _solve_rectangular_unique(matrix, rhs, support_size)
            if multipliers is None or any(value < 0 for value in multipliers):
                continue
            vector_sum = [Fraction(0)] * variable_count
            bound_sum = Fraction(0)
            for index, multiplier in zip(support, multipliers):
                for coordinate, coefficient in enumerate(inequalities[index][0]):
                    vector_sum[coordinate] += multiplier * coefficient
                bound_sum += multiplier * _q(inequalities[index][1])
            if any(vector_sum) or bound_sum != -1:
                continue
            return {
                "kind": "FARKAS_INFEASIBILITY",
                "multipliers": [
                    {"constraint_index": index, "value": encode_rational(value)}
                    for index, value in zip(support, multipliers) if value
                ],
                "normalization": encode_rational(bound_sum),
            }, None
    return None, "FARKAS_CERTIFICATE_NOT_FOUND"
