"""Independent exact verifier for coupled EPC LP certificate bundles.

This module deliberately does not import the research solver or its linear
algebra. It reconstructs each finite assignment LP from the caller's raw
pair, edge and fixed nonparticipant inputs, then checks primal/dual or Farkas
identities using Fraction arithmetic.
"""
from fractions import Fraction
from itertools import product
from math import prod


def _q(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("problem inputs must be exact integers or Fractions")
    return Fraction(value)


def _decode(value):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError("rational must be a [numerator, denominator] pair")
    if not all(isinstance(part, str) and part and
               (part.isdigit() or (part[0] == "-" and part[1:].isdigit()))
               for part in value):
        raise ValueError("rational pair must contain decimal integer strings")
    numerator, denominator = int(value[0]), int(value[1])
    if denominator <= 0:
        raise ValueError("rational denominator must be positive")
    result = Fraction(numerator, denominator)
    if [str(result.numerator), str(result.denominator)] != list(value):
        raise ValueError("rational pair must be reduced and canonical")
    return result


def _encode(value):
    value = Fraction(value)
    return [str(value.numerator), str(value.denominator)]


def _dot(left, right):
    return sum((a * b for a, b in zip(left, right)), Fraction(0))


def _normalize_problem(pairs, edges, external_stations):
    pairs = tuple(pairs or ())
    edges = tuple(edges or ())
    external_stations = dict(external_stations or {})
    if not pairs or not edges:
        raise ValueError("certificate verifier requires nonempty pairs and edges")

    station_edge = {}
    seen_edges = set()
    normalized_edges = []
    for a, b, raw_length in edges:
        if not isinstance(a, str) or not a or not isinstance(b, str) or not b or a == b:
            raise ValueError("invalid edge station IDs")
        length = _q(raw_length)
        if length <= 0 or frozenset((a, b)) in seen_edges:
            raise ValueError("invalid or duplicate edge")
        seen_edges.add(frozenset((a, b)))
        for station in (a, b):
            if station in station_edge:
                raise ValueError("station must belong to exactly one edge")
            station_edge[station] = length
        normalized_edges.append((a, b, length))

    pair_map = {}
    participants = set()
    for i, j, raw_pieces in pairs:
        if not isinstance(i, str) or not i or not isinstance(j, str) or not j or i == j:
            raise ValueError("invalid directed pair")
        if (i, j) in pair_map:
            raise ValueError("duplicate directed pair")
        pieces = []
        for raw in raw_pieces:
            lower, upper = _q(raw.lower), _q(raw.upper)
            intercept, slope = _q(raw.intercept), _q(raw.slope)
            pieces.append((lower, upper, intercept, slope))
        pieces.sort(key=lambda p: (p[0], p[1], p[3], p[2]))
        if not pieces:
            raise ValueError("empty pairwise piece list")
        length = station_edge.get(j)
        if length is None or pieces[0][0] != 0 or pieces[-1][1] != length:
            raise ValueError("piece domain does not match destination station")
        for piece in pieces:
            lo, hi, intercept, slope = piece
            if lo < 0 or hi < lo or hi > length or slope < 0:
                raise ValueError("invalid piece interval or slope")
            if intercept + slope * lo < 0 or intercept + slope * hi < 0:
                raise ValueError("piece function is negative")
        for left, right in zip(pieces, pieces[1:]):
            if left[1] != right[0]:
                raise ValueError("piece cover has gap or overlap beyond a shared endpoint")
            if left[2] + left[3] * left[1] != right[2] + right[3] * right[0]:
                raise ValueError("piece cover is discontinuous")
        pair_map[(i, j)] = tuple(pieces)
        participants.update((i, j))

    if any((j, i) not in pair_map for i, j in pair_map):
        raise ValueError("reverse directed pair missing")
    if not participants.issubset(station_edge):
        raise ValueError("pair participant missing from edge domain")
    nonparticipants = set(station_edge) - participants
    if set(external_stations) != nonparticipants:
        raise ValueError("external station set is incomplete or contains extras")
    fixed = {station: _q(value) for station, value in external_stations.items()}
    if any(value < 0 for value in fixed.values()):
        raise ValueError("negative external station")
    return (tuple(sorted(participants)), tuple(sorted(pair_map)),
            pair_map, tuple(normalized_edges), fixed, nonparticipants)


def _build_constraints(station_ids, ordered_pairs, pair_map, edges,
                       fixed_external, participants, piece_indices):
    station_index = {station: index for index, station in enumerate(station_ids)}
    variable_count = len(station_ids) + 1
    delta_index = len(station_ids)
    rows = []

    def add(coefficients, bound, delta_coefficient=0):
        row = [Fraction(0)] * variable_count
        for station, coefficient in coefficients.items():
            row[station_index[station]] += _q(coefficient)
        row[delta_index] += _q(delta_coefficient)
        rows.append((tuple(row), _q(bound)))

    for station in station_ids:
        add({station: -1}, 0)
    add({}, 0, delta_coefficient=-1)
    for station in station_ids:
        add({station: -1}, 0, delta_coefficient=1)

    for a, b, length in edges:
        a_in, b_in = a in participants, b in participants
        if a_in and b_in:
            add({a: 1, b: 1}, length)
        elif a_in:
            if fixed_external[b] > length:
                raise ValueError("fixed external station exceeds edge")
            add({a: 1}, length - fixed_external[b])
        elif b_in:
            if fixed_external[a] > length:
                raise ValueError("fixed external station exceeds edge")
            add({b: 1}, length - fixed_external[a])
        elif fixed_external[a] + fixed_external[b] > length:
            raise ValueError("fixed external stations exceed edge")

    selected = []
    for pair, piece_index in zip(ordered_pairs, piece_indices):
        pieces = pair_map[pair]
        if not isinstance(piece_index, int) or isinstance(piece_index, bool):
            raise ValueError("piece index must be an integer")
        if piece_index < 0 or piece_index >= len(pieces):
            raise ValueError("piece index out of range")
        piece = pieces[piece_index]
        selected.append(piece)
        i, j = pair
        lower, upper, intercept, slope = piece
        lower_row = [Fraction(0)] * variable_count
        lower_row[station_index[j]] = Fraction(-1)
        rows.append((tuple(lower_row), -lower))
        upper_row = [Fraction(0)] * variable_count
        upper_row[station_index[j]] = Fraction(1)
        rows.append((tuple(upper_row), upper))
        slack_row = [Fraction(0)] * variable_count
        slack_row[station_index[i]] = Fraction(-1)
        slack_row[station_index[j]] += slope
        slack_row[delta_index] = Fraction(1)
        rows.append((tuple(slack_row), -intercept))
    return rows


def _encoded_constraints(rows):
    return [
        {"coefficients": [_encode(value) for value in row],
         "bound": _encode(bound)}
        for row, bound in rows
    ]


def _verify_multipliers(rows, objective, entries, kind, expected_value=None):
    if not isinstance(entries, list) or not entries:
        return False
    seen = set()
    values = []
    for item in entries:
        if not isinstance(item, dict):
            return False
        index = item.get("constraint_index")
        if not isinstance(index, int) or isinstance(index, bool) or index < 0 or index >= len(rows):
            return False
        if index in seen:
            return False
        seen.add(index)
        value = _decode(item.get("value"))
        if value < 0:
            return False
        values.append((index, value))
    variable_count = len(objective)
    row_sum = [Fraction(0)] * variable_count
    bound_sum = Fraction(0)
    for index, value in values:
        row, bound = rows[index]
        for coordinate, coefficient in enumerate(row):
            row_sum[coordinate] += value * coefficient
        bound_sum += value * bound
    if kind == "DUAL_OPTIMALITY":
        return (tuple(row_sum) == tuple(objective) and
                expected_value is not None and bound_sum == expected_value)
    if kind == "FARKAS_INFEASIBILITY":
        return not any(row_sum) and bound_sum == -1
    return False


def verify_coupled_certificate(pairs, edges, external_stations, result):
    """Return True only if every finite piece assignment has a valid proof."""
    try:
        bundle = result["certificate_bundle"]
        if bundle.get("schema") != "nagaplas.epc-coupled-lp-certificate.v1":
            return False
        (station_ids, ordered_pairs, pair_map, normalized_edges,
         fixed_external, nonparticipants) = _normalize_problem(
            pairs, edges, external_stations
        )
        assignment_count = prod(len(pair_map[pair]) for pair in ordered_pairs)
        variable_count = len(station_ids) + 1
        objective = tuple(
            Fraction(1) if index == len(station_ids) else Fraction(0)
            for index in range(variable_count)
        )
        if type(bundle.get("variable_count")) is not int or bundle.get("variable_count") != variable_count:
            return False
        if bundle.get("station_ids") != list(station_ids):
            return False
        if bundle.get("objective_coefficients") != [_encode(v) for v in objective]:
            return False
        if type(bundle.get("assignment_count")) is not int or bundle.get("assignment_count") != assignment_count:
            return False
        records = bundle.get("assignments")
        if not isinstance(records, list) or len(records) != assignment_count:
            return False

        assignment_vectors = product(*(range(len(pair_map[pair])) for pair in ordered_pairs))
        assignment_values = []
        for expected_index, expected_piece_indices in enumerate(assignment_vectors):
            record = records[expected_index]
            if type(record.get("assignment_index")) is not int or record.get("assignment_index") != expected_index:
                return False
            raw_piece_indices = record.get("piece_indices")
            if (not isinstance(raw_piece_indices, list) or
                    any(type(value) is not int for value in raw_piece_indices) or
                    raw_piece_indices != list(expected_piece_indices)):
                return False
            rows = _build_constraints(
                station_ids, ordered_pairs, pair_map, normalized_edges,
                fixed_external, set(station_ids), expected_piece_indices
            )
            if record.get("constraints") != _encoded_constraints(rows):
                return False
            proof = record.get("certificate", {})
            status = record.get("status")
            if status == "INFEASIBLE":
                if proof.get("kind") != "FARKAS_INFEASIBILITY":
                    return False
                if not _verify_multipliers(rows, objective, proof.get("multipliers"),
                                           "FARKAS_INFEASIBILITY"):
                    return False
                if "primal_point" in record or "objective_value" in record:
                    return False
                assignment_values.append(None)
            elif status == "OPTIMAL":
                point_raw = record.get("primal_point")
                if not isinstance(point_raw, list) or len(point_raw) != variable_count:
                    return False
                point = tuple(_decode(value) for value in point_raw)
                if any(_dot(row, point) > bound for row, bound in rows):
                    return False
                objective_value = _decode(record.get("objective_value"))
                if _dot(objective, point) != objective_value:
                    return False
                if proof.get("kind") != "DUAL_OPTIMALITY":
                    return False
                if not _verify_multipliers(rows, objective, proof.get("multipliers"),
                                           "DUAL_OPTIMALITY", objective_value):
                    return False
                if _decode(proof.get("objective_value")) != objective_value:
                    return False
                assignment_values.append(objective_value)
            else:
                return False

        finite_values = [(value, index) for index, value in enumerate(assignment_values)
                         if value is not None]
        global_optimum = bundle.get("global_optimum")
        if not finite_values:
            return (global_optimum is None and
                    result.get("status") == "STRICT_SUFFICIENT_SYSTEM_INFEASIBLE")
        maximum = max(value for value, _ in finite_values)
        if not isinstance(global_optimum, dict):
            return False
        best_index = global_optimum.get("assignment_index")
        if type(best_index) is not int:
            return False
        if best_index < 0 or best_index >= assignment_count:
            return False
        if assignment_values[best_index] != maximum:
            return False
        point = tuple(_decode(value) for value in global_optimum.get("primal_point", []))
        if len(point) != variable_count or _dot(objective, point) != maximum:
            return False
        if records[best_index].get("primal_point") != global_optimum.get("primal_point"):
            return False
        if _decode(global_optimum.get("objective_value")) != maximum:
            return False
        if _q(result.get("delta")) != maximum:
            return False
        if result.get("assignment_index") != best_index:
            return False
        expected_status = "FEASIBLE" if maximum > 0 else "STRICT_SUFFICIENT_SYSTEM_INFEASIBLE"
        if result.get("status") != expected_status:
            return False
        return True
    except (KeyError, TypeError, ValueError, ZeroDivisionError, AttributeError):
        return False
