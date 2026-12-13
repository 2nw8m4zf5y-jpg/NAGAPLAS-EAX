"""Exact rational coupled EPC reference solver for small finite fixtures.

This solver exhaustively enumerates every pairwise active-piece assignment and
all vertices of each bounded rational LP. It is intentionally a small-instance
research oracle, not a production or algebraic/binary64 solver.
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product, combinations
from math import comb, prod

from adr006_epc_lp_certificates import (
    build_dual_certificate,
    build_farkas_certificate,
    encode_constraints,
    encode_rational,
)

FEASIBLE = "FEASIBLE"
BASE_INFEASIBLE = "INFEASIBLE"
STRICT_INFEASIBLE = "STRICT_SUFFICIENT_SYSTEM_INFEASIBLE"
NOT_CERTIFIED = "NOT CERTIFIED"
EMPTY_PAIR_BYPASS = "BYPASS_EMPTY_PAIR_SET"
MISSING_INPUT_REASON = "EPC_NONPARTICIPANT_STATION_INPUT_MISSING"


def _fraction(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("All solver inputs must be exact integers or Fractions.")
    return value if isinstance(value, Fraction) else Fraction(value)


def _solve_square(matrix, rhs):
    n = len(rhs)
    # Normalize integer coefficients before division: Python int/int uses
    # binary float division, which would silently break exact-rational LP math.
    augmented = [
        [_fraction(value) for value in row] + [_fraction(rhs[i])]
        for i, row in enumerate(matrix)
    ]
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


def _enumerate_vertices(variable_count, inequalities, max_combinations):
    combination_count = comb(len(inequalities), variable_count)
    if combination_count > max_combinations:
        raise OverflowError("REFERENCE_VERTEX_ENUMERATION_LIMIT")
    vertices = set()
    for active in combinations(range(len(inequalities)), variable_count):
        point = _solve_square(
            [inequalities[i][0] for i in active],
            [inequalities[i][1] for i in active],
        )
        if point is None:
            continue
        if all(
            sum(a * x for a, x in zip(row, point)) <= bound
            for row, bound in inequalities
        ):
            vertices.add(point)
    return vertices


@dataclass(frozen=True)
class _Piece:
    lower: Fraction
    upper: Fraction
    intercept: Fraction
    slope: Fraction


def _piece_value(piece, x):
    return piece.intercept + piece.slope * x


def _normalize_piece_cover(pieces, station_length):
    if not pieces:
        return "EMPTY_PAIRWISE_PIECE_LIST", ()
    try:
        normalized = tuple(_Piece(
            _fraction(piece.lower), _fraction(piece.upper),
            _fraction(piece.intercept), _fraction(piece.slope),
        ) for piece in pieces)
    except (AttributeError, TypeError):
        return "INVALID_PAIRWISE_PIECE", ()
    ordered = tuple(sorted(normalized, key=lambda p: (p.lower, p.upper, p.slope, p.intercept)))
    if ordered[0].lower != 0 or ordered[-1].upper != station_length:
        return "PAIRWISE_PIECES_DO_NOT_COVER_STATION_DOMAIN", ()
    for piece in ordered:
        if piece.lower > piece.upper or piece.lower < 0 or piece.upper > station_length:
            return "INVALID_PAIRWISE_PIECE_INTERVAL", ()
        if piece.slope < 0:
            return "PAIRWISE_FUNCTION_NOT_NONDECREASING", ()
        if _piece_value(piece, piece.lower) < 0 or _piece_value(piece, piece.upper) < 0:
            return "PAIRWISE_FUNCTION_NEGATIVE", ()
    for left, right in zip(ordered, ordered[1:]):
        if left.upper != right.lower:
            return "PAIRWISE_PIECE_GAP_OR_OVERLAP", ()
        if _piece_value(left, left.upper) != _piece_value(right, right.lower):
            return "PAIRWISE_PIECE_DISCONTINUITY", ()
    return None, ordered


def solve_coupled_reference(pairs, edges, external_stations,
                            max_assignments=10000, max_combinations=250000,
                            max_certificate_combinations=250000):
    """Solve a small exact-rational coupled EPC instance.

    pairs: iterable of (i_id, j_id, tuple[AffinePiece, ...]); both directions
           of every unordered eligible pair are required.
    edges: iterable of (endpoint_a_id, endpoint_b_id, positive_length).
    external_stations: exact fixed values for every edge station not in I_P.

    Missing nonparticipant inputs, invalid piece coverage, non-rational values,
    or search caps return NOT CERTIFIED. Exhaustive empty/zero-slack results
    return STRICT_SUFFICIENT_SYSTEM_INFEASIBLE.
    """
    try:
        pairs = tuple(pairs or ())
        edges = tuple(edges or ())
        external_stations = dict(external_stations or {})
    except (TypeError, ValueError):
        return {"status": NOT_CERTIFIED, "reason": "INVALID_SOLVER_INPUT_CONTAINER"}
    if not pairs:
        return {"status": EMPTY_PAIR_BYPASS, "reason": "P_EMPTY", "assignment_count": 0}
    if not edges:
        return {"status": NOT_CERTIFIED, "reason": "EDGE_OWNERSHIP_DOMAIN_MISSING"}

    try:
        normalized_edges = []
        station_edge = {}
        edge_ids = set()
        for a, b, raw_length in edges:
            if not isinstance(a, str) or not a or not isinstance(b, str) or not b:
                return {"status": NOT_CERTIFIED, "reason": "INVALID_STATION_ID"}
            length = _fraction(raw_length)
            if a == b or length <= 0:
                return {"status": NOT_CERTIFIED, "reason": "INVALID_EDGE_OWNERSHIP_INPUT"}
            edge_key = frozenset((a, b))
            if edge_key in edge_ids:
                return {"status": NOT_CERTIFIED, "reason": "DUPLICATE_EDGE"}
            edge_ids.add(edge_key)
            for station in (a, b):
                if station in station_edge:
                    return {"status": NOT_CERTIFIED, "reason": "STATION_ID_NOT_UNIQUE_TO_EDGE"}
                station_edge[station] = length
            normalized_edges.append((a, b, length))

        pair_map = {}
        pair_participants = set()
        for i, j, raw_pieces in pairs:
            if not isinstance(i, str) or not i or not isinstance(j, str) or not j:
                return {"status": NOT_CERTIFIED, "reason": "INVALID_STATION_ID"}
            if i == j or (i, j) in pair_map:
                return {"status": NOT_CERTIFIED, "reason": "INVALID_OR_DUPLICATE_DIRECTED_PAIR"}
            pair_map[(i, j)] = tuple(raw_pieces)
            pair_participants.update((i, j))
        if any((j, i) not in pair_map for i, j in pair_map):
            return {"status": NOT_CERTIFIED, "reason": "MISSING_REVERSE_DIRECTED_PAIR"}

        edge_stations = set(station_edge)
        if not pair_participants.issubset(edge_stations):
            return {"status": NOT_CERTIFIED, "reason": "PAIR_STATION_MISSING_FROM_EDGE_DOMAIN"}
        nonparticipants = edge_stations - pair_participants
        missing = sorted(nonparticipants - set(external_stations))
        extra = sorted(set(external_stations) - nonparticipants)
        if missing:
            return {
                "status": NOT_CERTIFIED,
                "reason": MISSING_INPUT_REASON,
                "missing_station_ids": missing,
            }
        if extra:
            return {"status": NOT_CERTIFIED, "reason": "UNEXPECTED_EXTERNAL_STATION_INPUT", "extra_station_ids": extra}
        fixed_external = {station: _fraction(value) for station, value in external_stations.items()}
        if any(value < 0 for value in fixed_external.values()):
            return {"status": NOT_CERTIFIED, "reason": "NEGATIVE_EXTERNAL_STATION_INPUT"}

        for (i, j), pieces in tuple(pair_map.items()):
            problem, normalized = _normalize_piece_cover(pieces, station_edge[j])
            if problem:
                return {"status": NOT_CERTIFIED, "reason": problem, "pair": (i, j)}
            pair_map[(i, j)] = normalized

        station_ids = tuple(sorted(pair_participants))
        station_index = {station: index for index, station in enumerate(station_ids)}
        variable_count = len(station_ids) + 1
        delta_index = len(station_ids)

        base = []
        def add(coefficients, bound, delta_coefficient=0):
            row = [Fraction(0)] * variable_count
            for station, coefficient in coefficients.items():
                row[station_index[station]] += _fraction(coefficient)
            row[delta_index] += _fraction(delta_coefficient)
            base.append((tuple(row), _fraction(bound)))

        for station in station_ids:
            add({station: -1}, 0)
        add({}, 0, delta_coefficient=-1)
        # f_ij >= 0 implies delta <= tau_i. These redundant rows make the
        # boundedness premise explicit in the reference LP.
        for station in station_ids:
            add({station: -1}, 0, delta_coefficient=1)

        for a, b, length in normalized_edges:
            a_in, b_in = a in pair_participants, b in pair_participants
            if a_in and b_in:
                add({a: 1, b: 1}, length)
            elif a_in:
                if fixed_external[b] > length:
                    return {"status": BASE_INFEASIBLE, "reason": "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH"}
                add({a: 1}, length - fixed_external[b])
            elif b_in:
                if fixed_external[a] > length:
                    return {"status": BASE_INFEASIBLE, "reason": "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH"}
                add({b: 1}, length - fixed_external[a])
            elif fixed_external[a] + fixed_external[b] > length:
                return {
                    "status": BASE_INFEASIBLE,
                    "reason": "FIXED_NONPARTICIPANT_STATIONS_EXCEED_EDGE_LENGTH",
                    "assignment_count": 0,
                }

        ordered_pairs = tuple(sorted(pair_map))
        assignment_count = prod(len(pair_map[key]) for key in ordered_pairs)
        if assignment_count > max_assignments:
            return {"status": NOT_CERTIFIED, "reason": "REFERENCE_ASSIGNMENT_LIMIT", "assignment_count": assignment_count}

        best_key = None
        best = None
        assignment_certificates = []
        objective = tuple(Fraction(1) if index == delta_index else Fraction(0)
                          for index in range(variable_count))
        feasible_assignments = 0
        vertices_checked = 0
        piece_index_products = product(*(range(len(pair_map[key])) for key in ordered_pairs))
        for assignment_index, selected_piece_indices in enumerate(piece_index_products):
            selected_pieces = tuple(pair_map[key][index] for key, index in zip(ordered_pairs, selected_piece_indices))
            constraints = list(base)
            for (i, j), piece in zip(ordered_pairs, selected_pieces):
                lower_row = [Fraction(0)] * variable_count
                lower_row[station_index[j]] = -1
                constraints.append((tuple(lower_row), -piece.lower))
                upper_row = [Fraction(0)] * variable_count
                upper_row[station_index[j]] = 1
                constraints.append((tuple(upper_row), piece.upper))
                slack_row = [Fraction(0)] * variable_count
                slack_row[station_index[i]] = -1
                slack_row[station_index[j]] += piece.slope
                slack_row[delta_index] = 1
                constraints.append((tuple(slack_row), -piece.intercept))

            vertices = _enumerate_vertices(variable_count, constraints, max_combinations)
            vertices_checked += len(vertices)
            if not vertices:
                farkas, certificate_error = build_farkas_certificate(
                    constraints, variable_count, max_certificate_combinations
                )
                if farkas is None:
                    return {
                        "status": NOT_CERTIFIED,
                        "reason": certificate_error,
                        "assignment_index": assignment_index,
                        "assignment_count": assignment_count,
                    }
                assignment_certificates.append({
                    "assignment_index": assignment_index,
                    "piece_indices": list(selected_piece_indices),
                    "status": "INFEASIBLE",
                    "constraints": encode_constraints(constraints),
                    "certificate": farkas,
                })
                continue

            feasible_assignments += 1
            assignment_best = max(
                vertices,
                key=lambda point: (
                    point[delta_index],
                    -sum(point[:delta_index], Fraction(0)),
                    tuple(-value for value in point[:delta_index]),
                ),
            )
            dual, certificate_error = build_dual_certificate(
                constraints, objective, assignment_best,
                max_certificate_combinations,
            )
            if dual is None:
                return {
                    "status": NOT_CERTIFIED,
                    "reason": certificate_error,
                    "assignment_index": assignment_index,
                    "assignment_count": assignment_count,
                }
            assignment_certificates.append({
                "assignment_index": assignment_index,
                "piece_indices": list(selected_piece_indices),
                "status": "OPTIMAL",
                "constraints": encode_constraints(constraints),
                "primal_point": [encode_rational(value) for value in assignment_best],
                "objective_value": encode_rational(assignment_best[delta_index]),
                "certificate": dual,
            })

            for point in vertices:
                station_values = {station: point[station_index[station]] for station in station_ids}
                delta = point[delta_index]
                total_trim = sum(station_values.values(), Fraction(0))
                lex_vector = tuple(station_values[station] for station in station_ids)
                key = (delta, -total_trim, tuple(-value for value in lex_vector), -assignment_index)
                if best_key is None or key > best_key:
                    best_key = key
                    combined = dict(fixed_external)
                    combined.update(station_values)
                    best = {
                        "delta": delta,
                        "station_values": combined,
                        "pair_station_values": station_values,
                        "selected_piece_indices": {
                            pair: index for pair, index in zip(ordered_pairs, selected_piece_indices)
                        },
                        "assignment_index": assignment_index,
                        "primal_point": tuple(point),
                    }

    except (TypeError, ValueError, ZeroDivisionError, OverflowError) as error:
        return {"status": NOT_CERTIFIED, "reason": str(error)}

    certificate_bundle = {
        "schema": "nagaplas.epc-coupled-lp-certificate.v1",
        "variable_count": variable_count,
        "station_ids": list(station_ids),
        "objective_coefficients": [encode_rational(value) for value in objective],
        "assignment_count": assignment_count,
        "assignments": assignment_certificates,
        "global_optimum": None if best is None else {
            "assignment_index": best["assignment_index"],
            "primal_point": [encode_rational(value) for value in best["primal_point"]],
            "objective_value": encode_rational(best["delta"]),
        },
    }
    if best is None:
        return {
            "status": STRICT_INFEASIBLE,
            "reason": "ALL_FINITE_PIECE_ASSIGNMENTS_INFEASIBLE",
            "assignment_count": assignment_count,
            "feasible_assignments": feasible_assignments,
            "vertices_checked": vertices_checked,
            "certificate_bundle": certificate_bundle,
        }
    status = FEASIBLE if best["delta"] > 0 else STRICT_INFEASIBLE
    return {
        "status": status,
        "reason": "POSITIVE_CERTIFIED_RATIONAL_SLACK" if status == FEASIBLE else "MAXIMUM_SLACK_NOT_POSITIVE",
        **best,
        "pair_count": len(ordered_pairs),
        "pair_participant_ids": station_ids,
        "nonparticipant_ids": tuple(sorted(nonparticipants)),
        "assignment_count": assignment_count,
        "feasible_assignments": feasible_assignments,
        "vertices_checked": vertices_checked,
        "certificate_bundle": certificate_bundle,
    }
