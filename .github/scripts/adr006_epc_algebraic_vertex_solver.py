"""Exact multiquadratic LP constraint assembly and vertex enumeration.

This research primitive consumes pairwise active pieces in one shared field,
enumerates every finite active-piece assignment and exact algebraic LP vertex.
It deliberately does NOT issue FEASIBLE/INFEASIBLE: algebraic primal/dual and
Farkas proof objects plus an independent verifier are separate required gates.
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from math import comb, prod

from adr006_multiquadratic_field import MultiQuadraticElement

NOT_CERTIFIED = "NOT CERTIFIED"
MISSING_INPUT_REASON = "EPC_NONPARTICIPANT_STATION_INPUT_MISSING"


def _q(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("edge lengths and external stations must be exact integers or Fractions")
    return Fraction(value)


def _lift(value, field):
    if isinstance(value, MultiQuadraticElement):
        if value.field.generators != field.generators:
            raise ValueError("all algebraic LP values must use one shared field basis")
        return value
    return field.rational(_q(value))


def _encode_rational(value):
    value = _q(value)
    return [str(value.numerator), str(value.denominator)]


def _encode_element(value):
    if not isinstance(value, MultiQuadraticElement):
        raise TypeError("expected a multiquadratic field element")
    return {
        "coefficients": [_encode_rational(coefficient)
                         for coefficient in value.coefficients]
    }


def _dot(left, right, zero):
    total = zero
    for a, b in zip(left, right):
        total = total + a * b
    return total


def _solve_square(matrix, rhs, zero):
    """Gauss-Jordan elimination over one exact ordered multiquadratic field."""
    n = len(rhs)
    augmented = [[value for value in row] + [rhs[i]]
                 for i, row in enumerate(matrix)]
    for column in range(n):
        pivot = next((row for row in range(column, n)
                      if augmented[row][column] != zero), None)
        if pivot is None:
            return None
        augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
        divisor = augmented[column][column]
        augmented[column] = [value / divisor for value in augmented[column]]
        for row in range(n):
            if row == column:
                continue
            factor = augmented[row][column]
            if factor != zero:
                augmented[row] = [
                    augmented[row][index] - factor * augmented[column][index]
                    for index in range(n + 1)
                ]
    return tuple(augmented[index][-1] for index in range(n))


def _enumerate_vertices(variable_count, inequalities, max_combinations, zero):
    count = comb(len(inequalities), variable_count)
    if count > max_combinations:
        raise OverflowError("ALGEBRAIC_REFERENCE_VERTEX_ENUMERATION_LIMIT")
    vertices = set()
    for active in combinations(range(len(inequalities)), variable_count):
        point = _solve_square(
            [inequalities[index][0] for index in active],
            [inequalities[index][1] for index in active],
            zero,
        )
        if point is None:
            continue
        if all(_dot(row, point, zero) <= bound
               for row, bound in inequalities):
            vertices.add(point)
    return vertices


@dataclass(frozen=True)
class _Piece:
    lower: MultiQuadraticElement
    upper: MultiQuadraticElement
    intercept: MultiQuadraticElement
    slope: MultiQuadraticElement


def _normalize_piece_cover(pieces, station_length, field):
    if not pieces:
        return "EMPTY_PAIRWISE_PIECE_LIST", ()
    try:
        normalized = tuple(_Piece(
            _lift(piece.lower, field),
            _lift(piece.upper, field),
            _lift(piece.intercept, field),
            _lift(piece.slope, field),
        ) for piece in pieces)
    except (AttributeError, TypeError, ValueError):
        return "INVALID_OR_MIXED_FIELD_PAIRWISE_PIECE", ()
    ordered = tuple(sorted(
        normalized,
        key=lambda piece: (
            piece.lower, piece.upper, piece.slope, piece.intercept
        ),
    ))
    zero = field.rational(0)
    length = field.rational(station_length)
    if ordered[0].lower != zero or ordered[-1].upper != length:
        return "PAIRWISE_PIECES_DO_NOT_COVER_STATION_DOMAIN", ()
    for piece in ordered:
        if (piece.lower > piece.upper or piece.lower < zero
                or piece.upper > length or piece.slope < zero):
            return "INVALID_PAIRWISE_PIECE_INTERVAL_OR_SLOPE", ()
        if (piece.intercept + piece.slope * piece.lower < zero
                or piece.intercept + piece.slope * piece.upper < zero):
            return "PAIRWISE_FUNCTION_NEGATIVE", ()
    for left, right in zip(ordered, ordered[1:]):
        if left.upper != right.lower:
            return "PAIRWISE_PIECE_GAP_OR_OVERLAP", ()
        if (left.intercept + left.slope * left.upper
                != right.intercept + right.slope * right.lower):
            return "PAIRWISE_PIECE_DISCONTINUITY", ()
    return None, ordered


def solve_coupled_algebraic_vertex_reference(
        pair_results, edges, external_stations,
        max_assignments=10000, max_combinations=250000,
        max_total_combinations=250000):
    """Enumerate exact algebraic LP vertices but fail closed pending certificates.

    pair_results maps (i_id, j_id) to a PairwiseAlgebraicResult. Both
    orientations are mandatory and every piece must use one shared field.
    edges contain (a_id, b_id, exact_length). external_stations contains exact
    rational fixed values for every endpoint in I_E minus I_P. No default or
    inferred station value is permitted. max_assignments bounds the Cartesian
    piece assignments, max_combinations bounds bases per assignment, and
    max_total_combinations bounds the aggregate assignment-times-basis work.

    The common-slack LP is assembled and enumerated over the ordered field K.
    The returned candidate is diagnostic only. This function always returns
    NOT CERTIFIED until algebraic primal/dual/Farkas certificates and a
    separate verifier are implemented.
    """
    try:
        pair_results = dict(pair_results or {})
        edges = tuple(edges or ())
        external_stations = dict(external_stations or {})
    except (TypeError, ValueError):
        return {"status": NOT_CERTIFIED, "reason": "INVALID_SOLVER_INPUT_CONTAINER"}

    if not pair_results:
        return {"status": NOT_CERTIFIED, "reason": "EMPTY_PAIR_SET_MUST_USE_BYPASS"}
    if not edges:
        return {"status": NOT_CERTIFIED, "reason": "EDGE_OWNERSHIP_DOMAIN_MISSING"}
    if (not isinstance(max_assignments, int) or isinstance(max_assignments, bool)
            or max_assignments <= 0):
        return {"status": NOT_CERTIFIED, "reason": "INVALID_ASSIGNMENT_LIMIT"}
    if (not isinstance(max_combinations, int) or isinstance(max_combinations, bool)
            or max_combinations <= 0):
        return {"status": NOT_CERTIFIED, "reason": "INVALID_VERTEX_LIMIT"}
    if (not isinstance(max_total_combinations, int)
            or isinstance(max_total_combinations, bool)
            or max_total_combinations <= 0):
        return {"status": NOT_CERTIFIED, "reason": "INVALID_TOTAL_VERTEX_LIMIT"}

    try:
        first_result = next(iter(pair_results.values()))
        if not isinstance(first_result.cosine, MultiQuadraticElement):
            return {"status": NOT_CERTIFIED, "reason": "PAIR_RESULT_FIELD_MISSING"}
        field = first_result.cosine.field
        zero, one = field.rational(0), field.rational(1)

        normalized_edges = []
        station_edge = {}
        edge_ids = set()
        for a, b, raw_length in edges:
            if (not isinstance(a, str) or not a or not isinstance(b, str)
                    or not b or a == b):
                return {"status": NOT_CERTIFIED, "reason": "INVALID_STATION_ID"}
            length = _q(raw_length)
            if length <= 0 or frozenset((a, b)) in edge_ids:
                return {"status": NOT_CERTIFIED, "reason": "INVALID_EDGE_OWNERSHIP_INPUT"}
            edge_ids.add(frozenset((a, b)))
            for station in (a, b):
                if station in station_edge:
                    return {"status": NOT_CERTIFIED, "reason": "STATION_ID_NOT_UNIQUE_TO_EDGE"}
                station_edge[station] = length
            normalized_edges.append((a, b, length))

        pair_map = {}
        participants = set()
        for raw_pair, result in pair_results.items():
            if (not isinstance(raw_pair, tuple) or len(raw_pair) != 2
                    or any(not isinstance(value, str) or not value
                           for value in raw_pair)):
                return {"status": NOT_CERTIFIED, "reason": "INVALID_DIRECTED_PAIR_ID"}
            i_id, j_id = raw_pair
            if i_id == j_id:
                return {"status": NOT_CERTIFIED, "reason": "INVALID_DIRECTED_PAIR_ID"}
            if (not isinstance(result.cosine, MultiQuadraticElement)
                    or not isinstance(result.sine, MultiQuadraticElement)
                    or result.cosine.field.generators != field.generators
                    or result.sine.field.generators != field.generators):
                return {"status": NOT_CERTIFIED, "reason": "MIXED_OR_MISSING_SHARED_FIELD"}
            if result.cosine * result.cosine + result.sine * result.sine != one:
                return {"status": NOT_CERTIFIED, "reason": "NON_UNIT_PAIR_DIRECTION"}
            pair_map[(i_id, j_id)] = tuple(result.pieces)
            participants.update((i_id, j_id))

        if any((j_id, i_id) not in pair_map for i_id, j_id in pair_map):
            return {"status": NOT_CERTIFIED, "reason": "MISSING_REVERSE_DIRECTED_PAIR"}
        for i_id, j_id in pair_map:
            forward = pair_results[(i_id, j_id)]
            reverse = pair_results[(j_id, i_id)]
            if (forward.cosine != reverse.cosine
                    or forward.sine != -reverse.sine):
                return {"status": NOT_CERTIFIED, "reason": "REVERSE_DIRECTION_INCONSISTENT"}

        edge_stations = set(station_edge)
        if not participants.issubset(edge_stations):
            return {"status": NOT_CERTIFIED, "reason": "PAIR_STATION_MISSING_FROM_EDGE_DOMAIN"}
        nonparticipants = edge_stations - participants
        missing = sorted(nonparticipants - set(external_stations))
        extra = sorted(set(external_stations) - nonparticipants)
        if missing:
            return {
                "status": NOT_CERTIFIED,
                "reason": MISSING_INPUT_REASON,
                "missing_station_ids": missing,
            }
        if extra:
            return {
                "status": NOT_CERTIFIED,
                "reason": "UNEXPECTED_EXTERNAL_STATION_INPUT",
                "extra_station_ids": extra,
            }
        fixed_external = {
            station: _q(value) for station, value in external_stations.items()
        }
        if any(value < 0 for value in fixed_external.values()):
            return {"status": NOT_CERTIFIED, "reason": "NEGATIVE_EXTERNAL_STATION_INPUT"}

        for (i_id, j_id), pieces in tuple(pair_map.items()):
            problem, normalized = _normalize_piece_cover(
                pieces, station_edge[j_id], field
            )
            if problem:
                return {
                    "status": NOT_CERTIFIED,
                    "reason": problem,
                    "pair": (i_id, j_id),
                }
            pair_map[(i_id, j_id)] = normalized

        station_ids = tuple(sorted(participants))
        station_index = {
            station: index for index, station in enumerate(station_ids)
        }
        variable_count = len(station_ids) + 1
        delta_index = len(station_ids)

        base = []

        def add(coefficients, bound, delta_coefficient=0):
            row = [zero] * variable_count
            for station, coefficient in coefficients.items():
                row[station_index[station]] = (
                    row[station_index[station]] + _lift(coefficient, field)
                )
            row[delta_index] = (
                row[delta_index] + _lift(delta_coefficient, field)
            )
            base.append((tuple(row), _lift(bound, field)))

        for station in station_ids:
            add({station: -1}, 0)
        add({}, 0, delta_coefficient=-1)
        for station in station_ids:
            add({station: -1}, 0, delta_coefficient=1)

        for a, b, length in normalized_edges:
            a_in, b_in = a in participants, b in participants
            if a_in and b_in:
                add({a: 1, b: 1}, length)
            elif a_in:
                if fixed_external[b] > length:
                    return {
                        "status": NOT_CERTIFIED,
                        "reason": "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH",
                    }
                add({a: 1}, length - fixed_external[b])
            elif b_in:
                if fixed_external[a] > length:
                    return {
                        "status": NOT_CERTIFIED,
                        "reason": "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH",
                    }
                add({b: 1}, length - fixed_external[a])
            elif fixed_external[a] + fixed_external[b] > length:
                return {
                    "status": NOT_CERTIFIED,
                    "reason": "FIXED_NONPARTICIPANT_STATIONS_EXCEED_EDGE_LENGTH",
                }

        ordered_pairs = tuple(sorted(pair_map))
        assignment_count = prod(len(pair_map[pair]) for pair in ordered_pairs)
        if assignment_count > max_assignments:
            return {
                "status": NOT_CERTIFIED,
                "reason": "ALGEBRAIC_REFERENCE_ASSIGNMENT_LIMIT",
                "assignment_count": assignment_count,
            }
        candidate_bases_per_assignment = comb(
            len(base) + 3 * len(ordered_pairs), variable_count
        )
        if candidate_bases_per_assignment > max_combinations:
            return {
                "status": NOT_CERTIFIED,
                "reason": "ALGEBRAIC_REFERENCE_VERTEX_ENUMERATION_LIMIT",
                "assignment_count": assignment_count,
                "candidate_bases_per_assignment": candidate_bases_per_assignment,
            }
        total_candidate_bases = assignment_count * candidate_bases_per_assignment
        if total_candidate_bases > max_total_combinations:
            return {
                "status": NOT_CERTIFIED,
                "reason": "ALGEBRAIC_REFERENCE_TOTAL_VERTEX_ENUMERATION_LIMIT",
                "assignment_count": assignment_count,
                "candidate_bases_per_assignment": candidate_bases_per_assignment,
                "total_candidate_bases": total_candidate_bases,
                "max_total_combinations": max_total_combinations,
            }

        best_key = None
        best = None
        feasible_assignments = 0
        vertices_checked = 0
        unresolved_assignments = []
        piece_products = product(
            *(range(len(pair_map[pair])) for pair in ordered_pairs)
        )

        for assignment_index, piece_indices in enumerate(piece_products):
            constraints = list(base)
            for pair, piece_index in zip(ordered_pairs, piece_indices):
                i_id, j_id = pair
                piece = pair_map[pair][piece_index]
                lower_row = [zero] * variable_count
                lower_row[station_index[j_id]] = -one
                constraints.append((tuple(lower_row), -piece.lower))
                upper_row = [zero] * variable_count
                upper_row[station_index[j_id]] = one
                constraints.append((tuple(upper_row), piece.upper))
                slack_row = [zero] * variable_count
                slack_row[station_index[i_id]] = -one
                slack_row[station_index[j_id]] = (
                    slack_row[station_index[j_id]] + piece.slope
                )
                slack_row[delta_index] = one
                constraints.append((tuple(slack_row), -piece.intercept))

            vertices = _enumerate_vertices(
                variable_count, constraints, max_combinations, zero
            )
            vertices_checked += len(vertices)
            if not vertices:
                # Without an algebraic Farkas witness this assignment cannot
                # be called infeasible and cannot be omitted from a proof.
                unresolved_assignments.append(assignment_index)
                continue

            feasible_assignments += 1
            for point in vertices:
                station_values = {
                    station: point[station_index[station]]
                    for station in station_ids
                }
                delta = point[delta_index]
                total_trim = sum(
                    (station_values[station] for station in station_ids), zero
                )
                lex_vector = tuple(station_values[station] for station in station_ids)
                key = (
                    delta,
                    -total_trim,
                    tuple(-value for value in lex_vector),
                    -assignment_index,
                )
                if best_key is None or key > best_key:
                    best_key = key
                    combined = dict(fixed_external)
                    combined.update(station_values)
                    best = {
                        "delta": delta,
                        "station_values": combined,
                        "pair_station_values": station_values,
                        "selected_piece_indices": {
                            pair: index
                            for pair, index in zip(ordered_pairs, piece_indices)
                        },
                        "assignment_index": assignment_index,
                        "primal_point": tuple(point),
                    }

        if best is None:
            return {
                "status": NOT_CERTIFIED,
                "reason": "NO_ALGEBRAIC_VERTEX_CANDIDATE_WITHOUT_FARKAS_CERTIFICATE",
                "assignment_count": assignment_count,
                "feasible_assignments": feasible_assignments,
                "vertices_checked": vertices_checked,
                "unresolved_assignment_indices": unresolved_assignments,
            }

        candidate_status = (
            "POSITIVE_SLACK_CANDIDATE" if best["delta"] > zero
            else "NONPOSITIVE_SLACK_CANDIDATE"
        )
        reason = (
            "ALGEBRAIC_FARKAS_CERTIFICATE_NOT_IMPLEMENTED"
            if unresolved_assignments
            else "ALGEBRAIC_PRIMAL_DUAL_CERTIFICATE_NOT_IMPLEMENTED"
        )
        encoded_candidate = {
            "assignment_index": best["assignment_index"],
            "delta": _encode_element(best["delta"]),
            "station_values": {
                station: (
                    _encode_rational(value)
                    if isinstance(value, Fraction)
                    else _encode_element(value)
                )
                for station, value in best["station_values"].items()
            },
            "pair_station_values": {
                station: _encode_element(value)
                for station, value in best["pair_station_values"].items()
            },
            "primal_point": [
                _encode_element(value) for value in best["primal_point"]
            ],
            "selected_piece_indices": [
                {"pair": list(pair), "piece_index": index}
                for pair, index in sorted(best["selected_piece_indices"].items())
            ],
        }
        return {
            "status": NOT_CERTIFIED,
            "reason": reason,
            "candidate_status": candidate_status,
            "field_generators": [
                _encode_rational(value) for value in field.generators
            ],
            "station_ids": list(station_ids),
            "pair_count": len(ordered_pairs),
            "nonparticipant_ids": sorted(nonparticipants),
            "assignment_count": assignment_count,
            "feasible_assignments": feasible_assignments,
            "vertices_checked": vertices_checked,
            "unresolved_assignment_indices": unresolved_assignments,
            "candidate": encoded_candidate,
        }
    except (AttributeError, TypeError, ValueError, ZeroDivisionError, OverflowError,
            ArithmeticError) as error:
        return {"status": NOT_CERTIFIED, "reason": str(error)}
