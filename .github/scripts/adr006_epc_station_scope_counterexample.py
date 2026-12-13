"""Exact rational counterexample for unpaired endpoint station scope.

This is a finite research fixture, not a production coupled EPC solver.
"""
from fractions import Fraction
from itertools import combinations


def _solve_square(matrix, rhs):
    n = len(rhs)
    augmented = [list(row) + [rhs[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if augmented[r][col] != 0), None)
        if pivot is None:
            return None
        augmented[col], augmented[pivot] = augmented[pivot], augmented[col]
        divisor = augmented[col][col]
        augmented[col] = [value / divisor for value in augmented[col]]
        for row in range(n):
            if row == col:
                continue
            factor = augmented[row][col]
            if factor:
                augmented[row] = [
                    augmented[row][j] - factor * augmented[col][j]
                    for j in range(n + 1)
                ]
    return tuple(augmented[i][-1] for i in range(n))


def exact_lp_maximum(variable_count, inequalities, objective):
    """Maximize objective*x subject to A*x <= b by exact vertex enumeration."""
    best = None
    for active in combinations(range(len(inequalities)), variable_count):
        matrix = [inequalities[i][0] for i in active]
        rhs = [inequalities[i][1] for i in active]
        point = _solve_square(matrix, rhs)
        if point is None:
            continue
        if all(
            sum(coefficient * value for coefficient, value in zip(row, point)) <= bound
            for row, bound in inequalities
        ):
            value = sum(coefficient * coordinate for coefficient, coordinate in zip(objective, point))
            if best is None or value > best[0]:
                best = (value, point)
    if best is None:
        raise ValueError("The bounded rational LP has no feasible vertex.")
    return best


def max_pairwise_slack_with_unpaired_station(unpaired_station=None):
    """Two opposite rays have f_12=f_21=0; one edge also owns station u.

    Pair participants are a,b. The other endpoint station u is either fixed
    externally or incorrectly left free in the LP. A second edge has its
    nonparticipant endpoint fixed at zero, leaving b <= 1.
    """
    z = Fraction(0)
    one = Fraction(1)
    if unpaired_station is None:
        constraints = [
            ((-one, z, z, z), z),
            ((z, -one, z, z), z),
            ((z, z, -one, z), z),
            ((z, z, z, -one), z),
            ((-one, z, z, one), z),
            ((z, -one, z, one), z),
            ((one, z, one, z), one),
            ((z, one, z, z), one),
        ]
        return exact_lp_maximum(4, constraints, (z, z, z, one))

    fixed = Fraction(unpaired_station)
    constraints = [
        ((-one, z, z), z),
        ((z, -one, z), z),
        ((z, z, -one), z),
        ((-one, z, one), z),
        ((z, -one, one), z),
        ((one, z, z), one - fixed),
        ((z, one, z), one),
    ]
    return exact_lp_maximum(3, constraints, (z, z, one))
