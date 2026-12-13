"""Exact rational counterexample for unpaired endpoint station scope.

This is a finite research fixture, not a production coupled EPC solver.
"""
from fractions import Fraction
from itertools import combinations

NOT_CERTIFIED = "NOT CERTIFIED"
MISSING_INPUT_REASON = "EPC_NONPARTICIPANT_STATION_INPUT_MISSING"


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


def max_pairwise_slack_with_free_unpaired_station():
    """Counterfactual LP: u is incorrectly free; the other endpoint v=0.

    Pair participants are a,b. The opposite-end station u on edge 1 is free;
    the opposite-end station v on edge 2 is fixed externally at zero. This
    quantifies the error caused by omitting the external input contract for u.
    """
    z = Fraction(0)
    one = Fraction(1)
    constraints = [
        ((-one, z, z, z), z),       # a >= 0
        ((z, -one, z, z), z),       # b >= 0
        ((z, z, -one, z), z),       # u >= 0
        ((z, z, z, -one), z),       # delta >= 0
        ((-one, z, z, one), z),     # a >= delta (f_12 = 0)
        ((z, -one, z, one), z),     # b >= delta (f_21 = 0)
        ((one, z, one, z), one),    # edge ownership: a + u <= 1
        ((z, one, z, z), one),      # edge ownership: b + v <= 1, fixed v=0
    ]
    return exact_lp_maximum(4, constraints, (z, z, z, one))


def max_pairwise_slack_with_fixed_unpaired_station(unpaired_station):
    """Exact LP with fixed u and fixed v=0 supplied as external inputs."""
    z = Fraction(0)
    one = Fraction(1)
    fixed_u = Fraction(unpaired_station)
    constraints = [
        ((-one, z, z), z),
        ((z, -one, z), z),
        ((z, z, -one), z),
        ((-one, z, one), z),
        ((z, -one, one), z),
        ((one, z, z), one - fixed_u),
        ((z, one, z), one),  # second edge has externally fixed v=0
    ]
    return exact_lp_maximum(3, constraints, (z, z, one))


def solve_scoped_example(unpaired_station):
    """Apply the Rev 2.4 input gate before attempting the coupled LP."""
    if unpaired_station is None:
        return {
            "status": NOT_CERTIFIED,
            "reason": MISSING_INPUT_REASON,
        }
    optimum, point = max_pairwise_slack_with_fixed_unpaired_station(unpaired_station)
    return {
        "status": "FEASIBLE" if optimum > 0 else "STRICT_SUFFICIENT_SYSTEM_INFEASIBLE",
        "delta": optimum,
        "point": point,
    }
