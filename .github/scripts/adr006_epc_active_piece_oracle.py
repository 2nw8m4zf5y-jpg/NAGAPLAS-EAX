"""Exact rational active-piece enumeration for ADR-006 EPC pairwise thresholds.

This is a research oracle, not production geometry code. It deliberately accepts
only exact rational coefficients; binary64-derived algebraic directions require
an exact algebraic or certified-interval backend.
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations

from adr006_multiquadratic_field import MultiQuadraticElement, MultiQuadraticField
from adr006_quadratic_surd import exact_unit_pair_from_endpoints


@dataclass(frozen=True)
class AffinePiece:
    """Closed station interval and exact affine value intercept + slope*x."""

    lower: Fraction
    upper: Fraction
    intercept: Fraction
    slope: Fraction
    active_basis: tuple[int, int]


@dataclass(frozen=True)
class _Candidate:
    v_intercept: Fraction
    v_slope: Fraction
    r_intercept: Fraction
    r_slope: Fraction
    lower: Fraction
    upper: Fraction
    objective_intercept: Fraction
    objective_slope: Fraction
    basis: tuple[int, int]


def _as_fraction(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("Inputs must be exact integers or fractions; floats are not accepted.")
    return value if isinstance(value, Fraction) else Fraction(value)


def _intersect_boundary_lines(first, second):
    """Return (v0,v1,r0,r1) for affine point (v0+v1*x,r0+r1*x)."""
    a1, b1, d10, d11 = first
    a2, b2, d20, d21 = second
    determinant = a1 * b2 - a2 * b1
    if determinant == 0:
        return None
    return (
        (d10 * b2 - d20 * b1) / determinant,
        (d11 * b2 - d21 * b1) / determinant,
        (a1 * d20 - a2 * d10) / determinant,
        (a1 * d21 - a2 * d11) / determinant,
    )


def _restrict_interval(g0, g1, lower, upper):
    """Intersect [lower, upper] with the exact affine inequality g0+g1*x <= 0."""
    if g1 == 0:
        return (lower, upper) if g0 <= 0 else None
    root = -g0 / g1
    if g1 > 0:
        upper = min(upper, root)
    else:
        lower = max(lower, root)
    return (lower, upper) if lower <= upper else None


def _enumerate_candidates(c, sigma, hi_right, hi_left,
                          hj_right, hj_left, station_max,
                          zero=None, one=None):
    zero = Fraction(0) if zero is None else zero
    one = Fraction(1) if one is None else one
    # A*v + B*r <= C0 + C1*x. The six boundary lines are fixed in this order.
    constraints = (
        (-one, zero, zero, zero),  # v >= 0
        (one, zero, zero, one),    # v <= x
        (zero, -one, hj_right, zero),  # r >= -h_j^R
        (zero, one, hj_left, zero),    # r <= h_j^L
        (-sigma, -c, hi_right, zero),  # strip lower
        (sigma, c, hi_left, zero),     # strip upper
    )

    # A bounded 2-D polytope has an optimum at a vertex. Every vertex is the
    # intersection of at least two non-parallel active boundary lines.
    by_point_function = {}
    for first_index, second_index in combinations(range(6), 2):
        affine_point = _intersect_boundary_lines(
            constraints[first_index], constraints[second_index]
        )
        if affine_point is None:
            continue

        v0, v1, r0, r1 = affine_point
        feasible_interval = (zero, station_max)
        for a, b, c0, c1 in constraints:
            feasible_interval = (
                _restrict_interval(
                    a * v0 + b * r0 - c0,
                    a * v1 + b * r1 - c1,
                    *feasible_interval,
                )
                if feasible_interval is not None else None
            )
            if feasible_interval is None:
                break
        if feasible_interval is None:
            continue

        key = (
            v0, v1, r0, r1,
            feasible_interval[0], feasible_interval[1],
        )
        basis = (first_index, second_index)
        previous = by_point_function.get(key)
        if previous is None or basis < previous:
            by_point_function[key] = basis

    candidates = []
    for key, basis in by_point_function.items():
        v0, v1, r0, r1, lower, upper = key
        candidates.append(_Candidate(
            v0, v1, r0, r1, lower, upper,
            c * v0 - sigma * r0,
            c * v1 - sigma * r1,
            basis,
        ))

    return tuple(sorted(candidates, key=lambda item: (
        item.lower, item.upper, item.objective_intercept,
        item.objective_slope, item.basis,
    )))


def _candidate_value(candidate, station):
    return candidate.objective_intercept + candidate.objective_slope * station


def _exact_value(candidates, station):
    values = [
        _candidate_value(candidate, station)
        for candidate in candidates
        if candidate.lower <= station <= candidate.upper
    ]
    if not values:
        raise ArithmeticError("No feasible active vertex at a domain point.")
    return max(values)


def _enumerate_active_pieces_impl(c, sigma, hi_right, hi_left,
                                  hj_right, hj_left, station_max,
                                  zero, one):
    candidates = _enumerate_candidates(
        c, sigma, hi_right, hi_left, hj_right, hj_left, station_max,
        zero=zero, one=one,
    )
    if not candidates:
        raise ArithmeticError("The pairwise feasible set has no enumerated vertex.")

    breakpoints = {zero, station_max}
    for candidate in candidates:
        breakpoints.add(candidate.lower)
        breakpoints.add(candidate.upper)

    # The upper envelope can change only at a crossing of two affine
    # objectives while both corresponding vertices are feasible.
    for first, second in combinations(candidates, 2):
        overlap_lower = max(first.lower, second.lower)
        overlap_upper = min(first.upper, second.upper)
        if overlap_lower > overlap_upper:
            continue
        slope_difference = first.objective_slope - second.objective_slope
        if slope_difference == zero:
            continue
        crossing = (
            second.objective_intercept - first.objective_intercept
        ) / slope_difference
        if overlap_lower <= crossing <= overlap_upper:
            breakpoints.add(crossing)

    ordered = sorted(breakpoints)
    pieces = []
    for lower, upper in zip(ordered, ordered[1:]):
        if lower == upper:
            continue
        midpoint = (lower + upper) / 2
        active = [
            candidate for candidate in candidates
            if candidate.lower <= midpoint <= candidate.upper
        ]
        if not active:
            raise ArithmeticError("Active-piece coverage has a gap.")

        winner = max(
            active,
            key=lambda candidate: (
                _candidate_value(candidate, midpoint),
                -candidate.basis[0],
                -candidate.basis[1],
            ),
        )
        piece = AffinePiece(
            lower, upper,
            winner.objective_intercept,
            winner.objective_slope,
            winner.basis,
        )

        # Merge adjacent cells whose exact active affine value is identical.
        if (pieces
                and pieces[-1].upper == piece.lower
                and pieces[-1].intercept == piece.intercept
                and pieces[-1].slope == piece.slope):
            previous = pieces[-1]
            pieces[-1] = AffinePiece(
                previous.lower, piece.upper, previous.intercept,
                previous.slope, min(previous.active_basis, piece.active_basis),
            )
        else:
            pieces.append(piece)

    # The LP value function is continuous on this compact nested domain.
    # Check every closed breakpoint exactly; if an isolated endpoint value
    # is not represented by an adjacent affine piece, refuse certification.
    for point in ordered:
        exact = _exact_value(candidates, point)
        adjacent_values = [
            piece.intercept + piece.slope * point
            for piece in pieces
            if piece.lower <= point <= piece.upper
        ]
        if not adjacent_values or exact not in adjacent_values:
            raise ArithmeticError(
                "Breakpoint value is not represented by an adjacent active piece."
            )

    if pieces[0].lower != zero or pieces[-1].upper != station_max:
        raise ArithmeticError("Active pieces do not cover the full station domain.")
    for left, right in zip(pieces, pieces[1:]):
        if left.upper != right.lower:
            raise ArithmeticError("Active-piece intervals contain a gap or overlap.")
        if (left.intercept + left.slope * left.upper
                != right.intercept + right.slope * right.lower):
            raise ArithmeticError("Adjacent active pieces disagree at a breakpoint.")

    return tuple(pieces)


def enumerate_active_pieces(c, sigma, hi_right, hi_left,
                            hj_right, hj_left, station_max):
    """Enumerate exact f_ij(x) on the bounded domain [0, station_max].

    In ray-j coordinates, the feasible polygon is the intersection of six
    half-planes and the objective is c*v - sigma*r. The function enumerates
    all non-parallel pairs of boundary lines. Each resulting candidate vertex
    is affine in x and is feasible on a closed interval. All candidate
    objective crossings and feasibility-interval endpoints form a finite
    breakpoint set. On each open cell, the feasible candidate set and the
    ordering of their affine objectives are constant, so one active formula
    represents the exact maximum.

    Inputs are exact rational values. The exact unit-pair identity
    c*c + sigma*sigma == 1 is required. The function raises rather than
    silently returning an incomplete or uncertified partition.
    """
    values = tuple(_as_fraction(value) for value in (
        c, sigma, hi_right, hi_left, hj_right, hj_left, station_max
    ))
    c, sigma, hi_right, hi_left, hj_right, hj_left, station_max = values

    if c * c + sigma * sigma != 1:
        raise ValueError("Direction coefficients must be an exact unit pair.")
    if min(hi_right, hi_left, hj_right, hj_left, station_max) <= 0:
        raise ValueError("Half-thicknesses and station_max must be positive.")

    return _enumerate_active_pieces_impl(
        c, sigma, hi_right, hi_left, hj_right, hj_left, station_max,
        Fraction(0), Fraction(1),
    )


def enumerate_active_pieces_multiquadratic(c, sigma, hi_right, hi_left,
                                           hj_right, hj_left, station_max):
    """Enumerate f_ij in one exact multiquadratic field.

    c and sigma must belong to the same MultiQuadraticField. Widths and
    station_max remain exact rational inputs; floats are rejected.
    """
    if not isinstance(c, MultiQuadraticElement) or not isinstance(sigma, MultiQuadraticElement):
        raise TypeError("c and sigma must be multiquadratic field elements")
    if c.field.generators != sigma.field.generators:
        raise ValueError("c and sigma must use the same canonical field basis")
    field = c.field

    def lift(value):
        if isinstance(value, MultiQuadraticElement):
            if value.field.generators != field.generators:
                raise ValueError("all algebraic inputs must use one field basis")
            return value
        return field.rational(_as_fraction(value))

    c, sigma, hi_right, hi_left, hj_right, hj_left, station_max = tuple(
        lift(value) for value in (
            c, sigma, hi_right, hi_left, hj_right, hj_left, station_max
        )
    )
    zero, one = field.rational(0), field.rational(1)
    if c * c + sigma * sigma != one:
        raise ValueError("Direction coefficients must be an exact unit pair.")
    if min(hi_right, hi_left, hj_right, hj_left, station_max) <= zero:
        raise ValueError("Half-thicknesses and station_max must be positive.")
    return _enumerate_active_pieces_impl(
        c, sigma, hi_right, hi_left, hj_right, hj_left, station_max,
        zero, one,
    )



def enumerate_active_pieces_from_binary64_endpoints(
        first_start, first_end, second_start, second_end,
        hi_right, hi_left, hj_right, hj_left, station_max):
    """Exact single-pair pipeline from represented endpoint coordinates.

    Endpoint coordinates are interpreted as exact dyadic rationals. The
    resulting pair-local quadratic field is promoted into a one-pair
    multiquadratic field before active-piece enumeration. Multi-pair callers
    must instead build one shared field from all pair radicands in stable ID
    order and call enumerate_active_pieces_multiquadratic directly.
    """
    cosine_local, sine_local = exact_unit_pair_from_endpoints(
        first_start, first_end, second_start, second_end
    )
    field = MultiQuadraticField((
        cosine_local.radicand, sine_local.radicand,
    ))
    cosine = field.from_quadratic_surd(cosine_local)
    sine = field.from_quadratic_surd(sine_local)
    pieces = enumerate_active_pieces_multiquadratic(
        cosine, sine, hi_right, hi_left, hj_right, hj_left, station_max
    )
    return field, cosine, sine, pieces



@dataclass(frozen=True)
class PairDirectionInput:
    """One directed pair's exact endpoint and rational width inputs."""

    i_id: str
    j_id: str
    first_start: tuple
    first_end: tuple
    second_start: tuple
    second_end: tuple
    hi_right: object
    hi_left: object
    hj_right: object
    hj_left: object
    station_max: object


@dataclass(frozen=True)
class PairwiseAlgebraicResult:
    cosine: MultiQuadraticElement
    sine: MultiQuadraticElement
    pieces: tuple


def enumerate_active_pieces_for_pair_set(pair_inputs, max_generators=8):
    """Build one deterministic shared multiquadratic field for directed pairs.

    Both directions of each unordered pair are mandatory. Reverse directions
    must use swapped endpoint vectors, yielding equal cosine and opposite
    signed cross coefficient. All pair outputs share one field basis.
    """
    pair_inputs = tuple(pair_inputs or ())
    if not pair_inputs:
        raise ValueError("pair input set must be nonempty")
    ordered = []
    seen = set()
    for item in pair_inputs:
        if not isinstance(item, PairDirectionInput):
            raise TypeError("pair inputs must be PairDirectionInput records")
        if (not isinstance(item.i_id, str) or not item.i_id
                or not isinstance(item.j_id, str) or not item.j_id
                or item.i_id == item.j_id):
            raise ValueError("invalid directed pair IDs")
        key = (item.i_id, item.j_id)
        if key in seen:
            raise ValueError("duplicate directed pair")
        seen.add(key)
        ordered.append(item)
    ordered.sort(key=lambda item: (item.i_id, item.j_id))
    if any((item.j_id, item.i_id) not in seen for item in ordered):
        raise ValueError("both directions of every unordered pair are required")

    local_records = []
    for item in ordered:
        cosine_local, sine_local = exact_unit_pair_from_endpoints(
            item.first_start, item.first_end,
            item.second_start, item.second_end,
        )
        local_records.append((item, cosine_local, sine_local))

    field = MultiQuadraticField(
        tuple(record[1].radicand for record in local_records),
        max_generators=max_generators,
    )
    results = {}
    input_by_pair = {(item.i_id, item.j_id): item for item in ordered}
    for item, cosine_local, sine_local in local_records:
        cosine = field.from_quadratic_surd(cosine_local)
        sine = field.from_quadratic_surd(sine_local)
        pieces = enumerate_active_pieces_multiquadratic(
            cosine, sine,
            item.hi_right, item.hi_left,
            item.hj_right, item.hj_left,
            item.station_max,
        )
        results[(item.i_id, item.j_id)] = PairwiseAlgebraicResult(
            cosine, sine, pieces
        )

    for (i_id, j_id), result in results.items():
        reverse = results[(j_id, i_id)]
        forward_input = input_by_pair[(i_id, j_id)]
        reverse_input = input_by_pair[(j_id, i_id)]
        width_pairs = (
            (forward_input.hi_right, reverse_input.hj_right),
            (forward_input.hi_left, reverse_input.hj_left),
            (forward_input.hj_right, reverse_input.hi_right),
            (forward_input.hj_left, reverse_input.hi_left),
        )
        if any(_as_fraction(left) != _as_fraction(right)
               for left, right in width_pairs):
            raise ValueError("reverse directed-pair half-thickness records are inconsistent")
        if result.cosine != reverse.cosine or result.sine != -reverse.sine:
            raise ValueError(
                "reverse directed-pair endpoint frames are inconsistent: "
                f"{(i_id, j_id)} c={result.cosine.coefficients} "
                f"reverse_c={reverse.cosine.coefficients} "
                f"s={result.sine.coefficients} "
                f"reverse_s={reverse.sine.coefficients}"
            )
    return field, results
