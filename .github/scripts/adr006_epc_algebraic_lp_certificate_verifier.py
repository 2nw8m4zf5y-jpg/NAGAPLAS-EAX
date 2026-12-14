"""Independent exact verifier for multiquadratic coupled EPC LP certificates.

This module intentionally imports neither the research solver nor its field
implementation. It rebuilds the ordered multiquadratic field, reconstructs
every assignment LP from raw pair/edge inputs, and checks exact primal/dual
and Farkas identities using a separate Fraction-based arithmetic kernel.
"""
from fractions import Fraction
from functools import cmp_to_key
from itertools import combinations, product
from math import comb, isqrt, prod


def _q(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("expected exact integer or Fraction")
    return Fraction(value)


def _decode_q(raw):
    if not isinstance(raw, (list, tuple)) or len(raw) != 2:
        raise ValueError("invalid rational encoding")
    if any(not isinstance(x, str) or not x or
           not (x.isdigit() or (x.startswith("-") and x[1:].isdigit()))
           for x in raw):
        raise ValueError("rational components must be decimal integer strings")
    n, d = int(raw[0]), int(raw[1])
    if d <= 0:
        raise ValueError("rational denominator must be positive")
    value = Fraction(n, d)
    if [str(value.numerator), str(value.denominator)] != list(raw):
        raise ValueError("noncanonical rational encoding")
    return value


def _encode_q(value):
    value = Fraction(value)
    return [str(value.numerator), str(value.denominator)]


def _sqrt_q(value):
    value = Fraction(value)
    if value < 0:
        return None
    n, d = isqrt(value.numerator), isqrt(value.denominator)
    if n*n == value.numerator and d*d == value.denominator:
        return Fraction(n, d)
    return None


def _validate_generators(raw):
    if not isinstance(raw, list) or len(raw) > 8:
        raise ValueError("invalid or excessive field generator list")
    generators = tuple(_decode_q(x) for x in raw)
    for index, value in enumerate(generators):
        if value <= 0:
            raise ValueError("field generators must be positive")
        for mask in range(1 << index):
            denominator = Fraction(1)
            for bit, prior in enumerate(generators[:index]):
                if mask & (1 << bit):
                    denominator *= prior
            if _sqrt_q(value / denominator) is not None:
                raise ValueError("field generators are not independent square classes")
    return generators


def _zero(generators):
    return (Fraction(0),) * (1 << len(generators))


def _rational(value, generators):
    return (Fraction(value),) + (Fraction(0),) * ((1 << len(generators)) - 1)


def _add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def _neg(a):
    return tuple(-x for x in a)


def _sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def _mul(a, b, generators):
    degree = len(a)
    out = [Fraction(0)] * degree
    for lm, lv in enumerate(a):
        if not lv:
            continue
        for rm, rv in enumerate(b):
            if not rv:
                continue
            common = lm & rm
            factor = Fraction(1)
            bit = 0
            while common:
                if common & 1:
                    factor *= generators[bit]
                common >>= 1
                bit += 1
            out[lm ^ rm] += lv * rv * factor
    return tuple(out)


def _solve_rational_square(matrix, rhs):
    n = len(rhs)
    a = [[Fraction(x) for x in matrix[i]] + [Fraction(rhs[i])]
         for i in range(n)]
    if any(len(row) != n+1 for row in a):
        return None
    for col in range(n):
        pivot = next((r for r in range(col, n) if a[r][col]), None)
        if pivot is None:
            return None
        a[col], a[pivot] = a[pivot], a[col]
        divisor = a[col][col]
        a[col] = [x/divisor for x in a[col]]
        for row in range(n):
            if row == col:
                continue
            factor = a[row][col]
            if factor:
                a[row] = [a[row][j]-factor*a[col][j]
                          for j in range(n+1)]
    return tuple(a[i][-1] for i in range(n))


def _inverse(a, generators):
    degree = len(a)
    if not any(a):
        raise ZeroDivisionError("zero algebraic element")
    columns = []
    for index in range(degree):
        basis = [Fraction(0)] * degree
        basis[index] = Fraction(1)
        columns.append(_mul(a, tuple(basis), generators))
    matrix = [[columns[col][row] for col in range(degree)]
              for row in range(degree)]
    rhs = [Fraction(0)] * degree
    rhs[0] = Fraction(1)
    result = _solve_rational_square(matrix, rhs)
    if result is None:
        raise ArithmeticError("nonzero field element has singular multiplication map")
    return result


def _div(a, b, generators):
    if all(x == 0 for x in b):
        raise ZeroDivisionError("division by zero")
    if all(x == 0 for x in b[1:]):
        return tuple(x / b[0] for x in a)
    return _mul(a, _inverse(b, generators), generators)


def _sign(a, generators, depth=None):
    if depth is None:
        depth = len(generators)
    if depth == 0:
        return (a[0] > 0) - (a[0] < 0)
    half = 1 << (depth-1)
    aa, bb = a[:half], a[half:2*half]
    sa, sb = _sign(aa, generators, depth-1), _sign(bb, generators, depth-1)
    if sa == 0:
        return sb
    if sb == 0 or sa == sb:
        return sa
    full_a = tuple(aa) + (Fraction(0),) * (len(a)-half)
    full_b = tuple(bb) + (Fraction(0),) * (len(a)-half)
    comparison = _sub(
        _mul(full_a, full_a, generators),
        _mul(_mul(full_b, full_b, generators),
             _rational(generators[depth-1], generators), generators),
    )
    result = _sign(comparison[:half], generators, depth-1)
    return result if sa > 0 else -result


def _cmp(a, b, generators):
    return _sign(_sub(a, b), generators)


def _element_from_object(value, generators):
    field = getattr(value, "field", None)
    if field is None or tuple(getattr(field, "generators", ())) != generators:
        raise ValueError("pairwise element uses a different field basis")
    coefficients = getattr(value, "coefficients", None)
    if not isinstance(coefficients, tuple) or len(coefficients) != (1 << len(generators)):
        raise ValueError("invalid algebraic coefficient vector")
    return tuple(_q(x) for x in coefficients)


def _decode_element(raw, generators):
    if not isinstance(raw, dict) or set(raw) != {"coefficients"}:
        raise ValueError("invalid algebraic element encoding")
    coefficients = raw["coefficients"]
    if not isinstance(coefficients, list) or len(coefficients) != (1 << len(generators)):
        raise ValueError("wrong algebraic element degree")
    return tuple(_decode_q(x) for x in coefficients)


def _encode_element(value):
    return {"coefficients": [_encode_q(x) for x in value]}


def _input_element(value, generators):
    if hasattr(value, "coefficients") and hasattr(value, "field"):
        return _element_from_object(value, generators)
    return _rational(_q(value), generators)



def _station_id_key(value):
    """Canonical stable-ID ordering: strict UTF-8 bytes, without normalization."""
    if not isinstance(value, str) or not value:
        raise ValueError("INVALID_STATION_ID")
    try:
        return value.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise ValueError("INVALID_STATION_ID_UTF8") from error

def _normalize_inputs(pair_results, edges, external_stations, generators):
    pair_results = dict(pair_results or {})
    edges = tuple(edges or ())
    external_stations = dict(external_stations or {})
    if not pair_results or not edges:
        raise ValueError("nonempty pair and edge inputs are required")
    station_edge = {}
    seen_edges = set()
    normalized_edges = []
    for a, b, raw_length in edges:
        if a == b:
            raise ValueError("invalid edge station identifiers")
        _station_id_key(a)
        _station_id_key(b)
        length = _q(raw_length)
        key = frozenset((a, b))
        if length <= 0 or key in seen_edges:
            raise ValueError("invalid or duplicate edge")
        seen_edges.add(key)
        for station in (a, b):
            if station in station_edge:
                raise ValueError("station belongs to multiple edges")
            station_edge[station] = length
        normalized_edges.append((a, b, length))

    pairs = {}
    participants = set()
    for raw_key, result in pair_results.items():
        if not isinstance(raw_key, tuple) or len(raw_key) != 2:
            raise ValueError("invalid directed pair key")
        for station_id in raw_key:
            _station_id_key(station_id)
        i, j = raw_key
        if i == j or (i, j) in pairs:
            raise ValueError("invalid or duplicate directed pair")
        cosine = _element_from_object(result.cosine, generators)
        sine = _element_from_object(result.sine, generators)
        one = _rational(1, generators)
        if _add(_mul(cosine, cosine, generators),
                _mul(sine, sine, generators)) != one:
            raise ValueError("pair direction is not an exact unit vector")
        raw_pieces = tuple(result.pieces)
        pieces = []
        for raw in raw_pieces:
            pieces.append(tuple(_input_element(getattr(raw, name), generators)
                                for name in ("lower", "upper", "intercept", "slope")))
        if not pieces:
            raise ValueError("empty pairwise piece list")
        def compare_piece(left, right):
            for position in (0, 1, 3, 2):
                order = _cmp(left[position], right[position], generators)
                if order:
                    return order
            return 0
        pieces.sort(key=cmp_to_key(compare_piece))
        length = station_edge.get(j)
        zero = _zero(generators)
        if length is None or _cmp(pieces[0][0], zero, generators) != 0:
            raise ValueError("piece domain does not start at zero or edge is missing")
        if _cmp(pieces[-1][1], _rational(length, generators), generators) != 0:
            raise ValueError("piece domain does not end at edge length")
        for lo, hi, intercept, slope in pieces:
            if (_cmp(lo, hi, generators) > 0 or
                    _cmp(lo, zero, generators) < 0 or
                    _cmp(hi, _rational(length, generators), generators) > 0 or
                    _cmp(slope, zero, generators) < 0):
                raise ValueError("invalid piece interval or slope")
            if (_cmp(_add(intercept, _mul(slope, lo, generators)), zero, generators) < 0
                    or _cmp(_add(intercept, _mul(slope, hi, generators)), zero, generators) < 0):
                raise ValueError("piece function is negative")
        for left, right in zip(pieces, pieces[1:]):
            if _cmp(left[1], right[0], generators) != 0:
                raise ValueError("piece cover gap or overlap")
            if _add(left[2], _mul(left[3], left[1], generators)) != _add(
                    right[2], _mul(right[3], right[0], generators)):
                raise ValueError("piece cover is discontinuous")
        pairs[(i, j)] = {
            "cosine": cosine, "sine": sine, "pieces": tuple(pieces)
        }
        participants.update((i, j))

    for i, j in pairs:
        if (j, i) not in pairs:
            raise ValueError("reverse directed pair missing")
        if (pairs[(i, j)]["cosine"] != pairs[(j, i)]["cosine"] or
                pairs[(i, j)]["sine"] != _neg(pairs[(j, i)]["sine"])):
            raise ValueError("reverse direction mismatch")
    if not participants.issubset(station_edge):
        raise ValueError("pair participant missing from edge domain")
    nonparticipants = set(station_edge) - participants
    if set(external_stations) != nonparticipants:
        raise ValueError("external station set mismatch")
    fixed = {station: _q(value) for station, value in external_stations.items()}
    if any(value < 0 for value in fixed.values()):
        raise ValueError("negative external station")
    return (tuple(sorted(participants, key=_station_id_key)), tuple(sorted(pairs, key=lambda pair: (_station_id_key(pair[0]), _station_id_key(pair[1])))), pairs,
            tuple(normalized_edges), fixed, nonparticipants)


def _build_rows(station_ids, ordered_pairs, pair_map, edges,
                fixed_external, piece_indices, generators):
    zero = _zero(generators)
    one = _rational(1, generators)
    index = {station: i for i, station in enumerate(station_ids)}
    n = len(station_ids) + 1
    delta = n-1
    rows = []

    def add(coefficients, bound):
        row = [zero] * n
        for coordinate, value in coefficients.items():
            row[coordinate] = _add(row[coordinate], value)
        rows.append((tuple(row), bound))

    for station in station_ids:
        add({index[station]: _rational(-1, generators)}, zero)
    add({delta: _rational(-1, generators)}, zero)
    for station in station_ids:
        add({index[station]: _rational(-1, generators),
             delta: one}, zero)

    participants = set(station_ids)
    for a, b, length in edges:
        a_in, b_in = a in participants, b in participants
        if a_in and b_in:
            add({index[a]: one, index[b]: one},
                _rational(length, generators))
        elif a_in:
            if fixed_external[b] > length:
                raise ValueError("fixed external station exceeds edge")
            add({index[a]: one},
                _rational(length-fixed_external[b], generators))
        elif b_in:
            if fixed_external[a] > length:
                raise ValueError("fixed external station exceeds edge")
            add({index[b]: one},
                _rational(length-fixed_external[a], generators))
        elif fixed_external[a] + fixed_external[b] > length:
            raise ValueError("fixed external stations exceed edge")

    for pair, piece_index in zip(ordered_pairs, piece_indices):
        pieces = pair_map[pair]["pieces"]
        if type(piece_index) is not int or piece_index < 0 or piece_index >= len(pieces):
            raise ValueError("invalid piece index")
        lo, hi, intercept, slope = pieces[piece_index]
        i, j = pair
        add({index[j]: _rational(-1, generators)}, _neg(lo))
        add({index[j]: one}, hi)
        add({index[i]: _rational(-1, generators),
             index[j]: slope, delta: one}, _neg(intercept))
    return rows


def _dot(left, right, generators):
    total = _zero(generators)
    for a, b in zip(left, right):
        total = _add(total, _mul(a, b, generators))
    return total


def _verify_multipliers(rows, entries, generators, kind, objective=None,
                        objective_value=None):
    if not isinstance(entries, list) or not entries:
        return False
    n = len(rows[0][0])
    vector_sum = [_zero(generators) for _ in range(n)]
    bound_sum = _zero(generators)
    seen = set()
    for item in entries:
        if not isinstance(item, dict):
            return False
        index = item.get("constraint_index")
        if type(index) is not int or index < 0 or index >= len(rows) or index in seen:
            return False
        seen.add(index)
        value = _decode_element(item.get("value"), generators)
        if _sign(value, generators) < 0 or not any(value):
            return False
        row, bound = rows[index]
        for coordinate in range(n):
            vector_sum[coordinate] = _add(
                vector_sum[coordinate], _mul(value, row[coordinate], generators)
            )
        bound_sum = _add(bound_sum, _mul(value, bound, generators))
    if kind == "ALGEBRAIC_DUAL_OPTIMALITY":
        return (tuple(vector_sum) == tuple(objective) and
                bound_sum == objective_value)
    if kind == "ALGEBRAIC_FARKAS_INFEASIBILITY":
        return (all(not any(value) for value in vector_sum) and
                bound_sum == _rational(-1, generators))
    return False



def _append_equality(rows, coefficients, value):
    coefficients = tuple(coefficients)
    rows.append((coefficients, value))
    rows.append((tuple(_neg(item) for item in coefficients), _neg(value)))


def _verify_secondary_stage(rows, stage, objective, expected_objective,
                            generators):
    if not isinstance(stage, dict):
        return None
    point_raw = stage.get("primal_point")
    if not isinstance(point_raw, list) or len(point_raw) != len(objective):
        return None
    point = tuple(_decode_element(item, generators) for item in point_raw)
    if any(_cmp(_dot(row, point, generators), bound, generators) > 0
           for row, bound in rows):
        return None
    value = _decode_element(stage.get("value"), generators)
    if _dot(objective, point, generators) != value:
        return None
    dual = stage.get("dual_certificate")
    if not isinstance(dual, dict) or dual.get("kind") != "ALGEBRAIC_DUAL_OPTIMALITY":
        return None
    dual_value = _decode_element(dual.get("objective_value"), generators)
    if dual_value != _neg(value):
        return None
    if not _verify_multipliers(
            rows, dual.get("multipliers"), generators,
            "ALGEBRAIC_DUAL_OPTIMALITY", expected_objective, dual_value):
        return None
    return point, value


def _verify_secondary_lexicographic_bundle(
        secondary, primary_bundle, result, station_ids, ordered_pairs,
        pair_map, normalized_edges, fixed, assignment_values, primary_records,
        maximum, generators):
    if not isinstance(secondary, dict):
        return False
    if secondary.get("schema") != "nagaplas.epc-coupled-algebraic-lexicographic-certificate.v1":
        return False
    if secondary.get("field_generators") != primary_bundle.get("field_generators"):
        return False
    if secondary.get("station_ids") != list(station_ids):
        return False
    if _decode_element(secondary.get("primary_delta"), generators) != maximum:
        return False
    if secondary.get("assignment_tie_break") != (
            "LOWEST_ASSIGNMENT_INDEX_AFTER_IDENTICAL_COMPLETE_STATION_VECTOR"):
        return False

    primary_ties = [
        index for index, value in enumerate(assignment_values)
        if value is not None and value == maximum
    ]
    if (type(secondary.get("assignment_count")) is not int
            or secondary["assignment_count"] != len(primary_ties)):
        return False
    secondary_records = secondary.get("assignments")
    if not isinstance(secondary_records, list) or len(secondary_records) != len(primary_ties):
        return False
    by_index = {}
    record_indices = []
    for record in secondary_records:
        if not isinstance(record, dict):
            return False
        index = record.get("assignment_index")
        if type(index) is not int or index in by_index or index not in primary_ties:
            return False
        by_index[index] = record
        record_indices.append(index)
    if set(by_index) != set(primary_ties) or record_indices != sorted(primary_ties):
        return False

    n = len(station_ids) + 1
    zero = _zero(generators)
    one = _rational(1, generators)
    delta_index = len(station_ids)
    delta_coefficients = tuple(
        one if coordinate == delta_index else zero for coordinate in range(n)
    )
    total_trim_coefficients = tuple(
        one if coordinate < len(station_ids) else zero for coordinate in range(n)
    )
    station_coefficients = [
        tuple(one if coordinate == index else zero for coordinate in range(n))
        for index in range(len(station_ids))
    ]

    local_total_trim = {}
    expected_stage_counts = {index: 1 for index in primary_ties}
    final_points = {}
    for index in primary_ties:
        primary_record = primary_records[index]
        rows = _build_rows(
            station_ids, ordered_pairs, pair_map, normalized_edges, fixed,
            primary_record["piece_indices"], generators
        )
        _append_equality(rows, delta_coefficients, maximum)
        stages = by_index[index].get("stages")
        if not isinstance(stages, list) or not stages:
            return False
        first = stages[0]
        if first.get("objective") != "MIN_TOTAL_TRIM" or "station_id" in first:
            return False
        negative_total = tuple(_neg(value) for value in total_trim_coefficients)
        verified = _verify_secondary_stage(
            rows, first, total_trim_coefficients, negative_total, generators
        )
        if verified is None:
            return False
        point, value = verified
        local_total_trim[index] = value
        final_points[index] = point

    global_total_trim = min(local_total_trim.values(), key=cmp_to_key(
        lambda left, right: _cmp(left, right, generators)
    ))
    global_optimum = secondary.get("global_optimum")
    if not isinstance(global_optimum, dict):
        return False
    if _decode_element(global_optimum.get("delta"), generators) != maximum:
        return False
    if _decode_element(global_optimum.get("total_trim"), generators) != global_total_trim:
        return False

    active = [
        index for index in primary_ties
        if local_total_trim[index] == global_total_trim
    ]
    global_station_values = {}
    for coordinate, station_id in enumerate(station_ids):
        local_values = {}
        for index in active:
            primary_record = primary_records[index]
            rows = _build_rows(
                station_ids, ordered_pairs, pair_map, normalized_edges, fixed,
                primary_record["piece_indices"], generators
            )
            _append_equality(rows, delta_coefficients, maximum)
            _append_equality(rows, total_trim_coefficients, global_total_trim)
            for previous, previous_id in enumerate(station_ids[:coordinate]):
                _append_equality(
                    rows, station_coefficients[previous],
                    global_station_values[previous_id]
                )
            stages = by_index[index]["stages"]
            stage_position = coordinate + 1
            if len(stages) <= stage_position:
                return False
            stage = stages[stage_position]
            if (stage.get("objective") != "MIN_STATION"
                    or stage.get("station_id") != station_id):
                return False
            negative_station = tuple(
                _neg(value) for value in station_coefficients[coordinate]
            )
            verified = _verify_secondary_stage(
                rows, stage, station_coefficients[coordinate],
                negative_station, generators
            )
            if verified is None:
                return False
            point, value = verified
            local_values[index] = value
            final_points[index] = point
            expected_stage_counts[index] += 1

        global_value = min(local_values.values(), key=cmp_to_key(
            lambda left, right: _cmp(left, right, generators)
        ))
        global_station_values[station_id] = global_value
        active = [index for index in active if local_values[index] == global_value]

    for index in primary_ties:
        if len(by_index[index]["stages"]) != expected_stage_counts[index]:
            return False
    if not active:
        return False
    selected_index = min(active)
    if type(global_optimum.get("assignment_index")) is not int:
        return False
    if global_optimum["assignment_index"] != selected_index:
        return False
    encoded_global_stations = {
        station: _encode_element(value)
        for station, value in global_station_values.items()
    }
    if global_optimum.get("station_values") != encoded_global_stations:
        return False

    candidate = result.get("candidate")
    if not isinstance(candidate, dict) or candidate.get("assignment_index") != selected_index:
        return False
    expected_point = final_points[selected_index]
    expected_point_raw = [_encode_element(value) for value in expected_point]
    if candidate.get("primal_point") != expected_point_raw:
        return False
    if _decode_element(candidate.get("delta"), generators) != maximum:
        return False
    expected_pair_values = {
        station: _encode_element(expected_point[index])
        for index, station in enumerate(station_ids)
    }
    if candidate.get("pair_station_values") != expected_pair_values:
        return False
    expected_station_values = {
        station: _encode_q(value) for station, value in fixed.items()
    }
    expected_station_values.update(expected_pair_values)
    if candidate.get("station_values") != expected_station_values:
        return False
    return result.get("selection_semantics") == (
        "PRIMARY_DELTA_AND_SECONDARY_LEXICOGRAPHIC_CERTIFIED"
    )



def _verify_online_search_tree_certificate(
        tree, ordered_pairs, pair_map, assignment_records, station_ids,
        normalized_edges, fixed, generators, maximum,
        max_search_tree_nodes, max_total_relaxation_combinations,
        max_relaxation_depth, max_total_relaxation_certificate_combinations,
        max_combinations):
    """Independently verify online traversal, sparse leaves and prune coverage."""
    if not isinstance(tree, dict):
        return False
    if (type(max_search_tree_nodes) is not int or max_search_tree_nodes <= 0
            or type(max_total_relaxation_combinations) is not int
            or max_total_relaxation_combinations <= 0
            or type(max_total_relaxation_certificate_combinations) is not int
            or max_total_relaxation_certificate_combinations <= 0
            or type(max_combinations) is not int or max_combinations <= 0):
        return False

    piece_counts = [len(pair_map[pair]["pieces"]) for pair in ordered_pairs]
    assignment_count = prod(piece_counts)
    if tree.get("schema") != "nagaplas.epc-coupled-algebraic-search-tree.v3":
        return False
    if tree.get("pair_order") != [list(pair) for pair in ordered_pairs]:
        return False
    if tree.get("piece_counts") != piece_counts:
        return False
    if type(tree.get("assignment_count")) is not int or tree["assignment_count"] != assignment_count:
        return False
    if tree.get("pruning_policy") != "STRICT_PRIMARY_BOUND_OR_FARKAS":
        return False
    if tree.get("search_mode") != "ONLINE_DEPTH_FIRST_BRANCH_AND_BOUND":
        return False
    if type(tree.get("root_node")) is not int or tree["root_node"] != 0:
        return False
    if tree.get("max_search_tree_nodes") != max_search_tree_nodes:
        return False
    if tree.get("max_total_relaxation_combinations") != max_total_relaxation_combinations:
        return False
    if tree.get("max_total_relaxation_certificate_combinations") != max_total_relaxation_certificate_combinations:
        return False
    if (type(max_relaxation_depth) is not int or max_relaxation_depth <= 0
            or tree.get("relaxation_depth_limit") != max_relaxation_depth):
        return False

    attempts = tree.get("relaxation_certificate_attempts")
    if (type(attempts) is not int or attempts < 0
            or attempts > max_total_relaxation_certificate_combinations):
        return False

    nodes = tree.get("nodes")
    if (not isinstance(nodes, list) or not nodes
            or len(nodes) > max_search_tree_nodes):
        return False
    if type(tree.get("node_count")) is not int or tree["node_count"] != len(nodes):
        return False
    node_map = {}
    for node in nodes:
        if not isinstance(node, dict):
            return False
        node_id = node.get("node_id")
        if type(node_id) is not int or node_id < 0 or node_id in node_map:
            return False
        node_map[node_id] = node
    if set(node_map) != set(range(len(nodes))):
        return False

    record_map = {}
    prior_index = -1
    for record in assignment_records:
        if not isinstance(record, dict):
            return False
        index = record.get("assignment_index")
        if (type(index) is not int or index < 0 or index >= assignment_count
                or index <= prior_index or index in record_map):
            return False
        prior_index = index
        record_map[index] = record

    n = len(station_ids) + 1
    zero = _zero(generators)
    one = _rational(1, generators)
    objective = tuple(
        one if coordinate == n - 1 else zero for coordinate in range(n)
    )
    visited = set()
    leaf_indices = set()
    leaf_count = 0
    pruned_node_count = 0
    covered_assignment_count = 0
    relaxation_candidate_bases = 0
    assignment_candidate_bases = 0
    visit_order = 0
    leaf_visit_orders = {}
    incumbent_value = None
    stack = [(0, 0, [])]

    while stack:
        node_id, expected_depth, expected_prefix = stack.pop()
        if node_id in visited:
            return False
        node = node_map.get(node_id)
        if node is None:
            return False
        visited.add(node_id)
        if type(node.get("visit_order")) is not int or node["visit_order"] != visit_order:
            return False
        current_visit_order = visit_order
        visit_order += 1
        if type(node.get("depth")) is not int or node["depth"] != expected_depth:
            return False
        prefix = node.get("prefix_piece_indices")
        if (not isinstance(prefix, list) or prefix != expected_prefix
                or any(type(value) is not int or value < 0 for value in prefix)):
            return False

        if expected_depth == len(ordered_pairs):
            if (node.get("kind") != "LEAF" or "children" in node
                    or "relaxation_proof" in node
                    or "pair_index" in node or "pair" in node):
                return False
            assignment_index = node.get("assignment_index")
            if type(assignment_index) is not int:
                return False
            expected_index = 0
            for index, piece_index in enumerate(expected_prefix):
                if piece_index >= piece_counts[index]:
                    return False
                expected_index = expected_index * piece_counts[index] + piece_index
            if assignment_index != expected_index or assignment_index in leaf_indices:
                return False
            record = record_map.get(assignment_index)
            if (not isinstance(record, dict)
                    or record.get("assignment_index") != assignment_index
                    or record.get("piece_indices") != expected_prefix
                    or record.get("status") not in ("OPTIMAL", "INFEASIBLE")):
                return False
            leaf_rows = _build_rows(
                station_ids, ordered_pairs, pair_map, normalized_edges, fixed,
                expected_prefix, generators
            )
            assignment_bases = comb(len(leaf_rows), n)
            if assignment_bases > max_combinations:
                return False
            assignment_candidate_bases += assignment_bases
            leaf_indices.add(assignment_index)
            leaf_visit_orders[assignment_index] = current_visit_order
            if record["status"] == "OPTIMAL":
                value = _decode_element(
                    record["primal_certificate"].get("objective_value"), generators
                )
                if incumbent_value is None or _cmp(value, incumbent_value, generators) > 0:
                    incumbent_value = value
            leaf_count += 1
            covered_assignment_count += 1
            continue

        if (type(node.get("pair_index")) is not int
                or node["pair_index"] != expected_depth
                or node.get("pair") != list(ordered_pairs[expected_depth])):
            return False

        if expected_depth >= max_relaxation_depth:
            if node.get("kind") != "BRANCH" or "relaxation_proof" in node:
                return False
            rows = None
        else:
            rows = _build_rows(
                station_ids, ordered_pairs, pair_map, normalized_edges, fixed,
                expected_prefix, generators
            )
            candidate_bases = comb(len(rows), n)
            if candidate_bases > max_combinations:
                return False
            relaxation_candidate_bases += candidate_bases
            if relaxation_candidate_bases > max_total_relaxation_combinations:
                return False
            relaxation = node.get("relaxation_proof")
            if not isinstance(relaxation, dict):
                return False
            relaxation_status = relaxation.get("status")

            if relaxation_status == "INFEASIBLE":
                if node.get("kind") != "PRUNED_INFEASIBLE" or "children" in node:
                    return False
                farkas = relaxation.get("farkas_certificate")
                if (not isinstance(farkas, dict)
                        or farkas.get("kind") != "ALGEBRAIC_FARKAS_INFEASIBILITY"
                        or farkas.get("normalization") != _encode_element(
                            _rational(-1, generators))
                        or "primal_certificate" in relaxation
                        or "dual_certificate" in relaxation):
                    return False
                if not _verify_multipliers(
                        rows, farkas.get("multipliers"), generators,
                        "ALGEBRAIC_FARKAS_INFEASIBILITY"):
                    return False
                pruned_node_count += 1
                covered_assignment_count += prod(piece_counts[expected_depth:])
                continue

            if relaxation_status != "FEASIBLE_BOUND":
                return False
            primal = relaxation.get("primal_certificate")
            dual = relaxation.get("dual_certificate")
            if (not isinstance(primal, dict)
                    or primal.get("kind") != "ALGEBRAIC_PRIMAL_FEASIBILITY"
                    or not isinstance(dual, dict)
                    or dual.get("kind") != "ALGEBRAIC_DUAL_OPTIMALITY"):
                return False
            point_raw = primal.get("point")
            if not isinstance(point_raw, list) or len(point_raw) != n:
                return False
            point = tuple(_decode_element(value, generators) for value in point_raw)
            if any(_cmp(_dot(row, point, generators), bound, generators) > 0
                   for row, bound in rows):
                return False
            upper_bound = _decode_element(relaxation.get("upper_bound"), generators)
            primal_value = _decode_element(primal.get("objective_value"), generators)
            dual_value = _decode_element(dual.get("objective_value"), generators)
            if (_dot(objective, point, generators) != upper_bound
                    or primal_value != upper_bound or dual_value != upper_bound):
                return False
            if not _verify_multipliers(
                rows, dual.get("multipliers"), generators,
                "ALGEBRAIC_DUAL_OPTIMALITY", objective, upper_bound):
                return False

            if node.get("kind") == "PRUNED_BOUND":
                if (maximum is None or incumbent_value is None
                        or _cmp(upper_bound, incumbent_value, generators) >= 0
                        or _cmp(upper_bound, maximum, generators) >= 0):
                    return False
                incumbent_index = node.get("incumbent_assignment_index")
                if (type(incumbent_index) is not int
                        or incumbent_index not in leaf_visit_orders
                        or leaf_visit_orders[incumbent_index] >= current_visit_order):
                    return False
                incumbent_record = record_map.get(incumbent_index)
                if (not isinstance(incumbent_record, dict)
                        or incumbent_record.get("status") != "OPTIMAL"):
                    return False
                cited_incumbent = _decode_element(node.get("incumbent_value"), generators)
                cited_record_value = _decode_element(
                    incumbent_record["primal_certificate"].get("objective_value"),
                    generators
                )
                if (cited_incumbent != incumbent_value
                        or cited_record_value != incumbent_value):
                    return False
                if "children" in node:
                    return False
                pruned_node_count += 1
                covered_assignment_count += prod(piece_counts[expected_depth:])
                continue
            if node.get("kind") != "BRANCH":
                return False
            if incumbent_value is not None and _cmp(upper_bound, incumbent_value, generators) < 0:
                return False

        children = node.get("children")
        if not isinstance(children, list) or len(children) != piece_counts[expected_depth]:
            return False
        child_ids = set()
        for expected_piece, child in enumerate(children):
            if not isinstance(child, dict):
                return False
            if (type(child.get("piece_index")) is not int
                    or child["piece_index"] != expected_piece):
                return False
            child_id = child.get("node_id")
            if type(child_id) is not int or child_id in child_ids:
                return False
            child_ids.add(child_id)
        for expected_piece in range(len(children) - 1, -1, -1):
            stack.append((
                children[expected_piece]["node_id"], expected_depth + 1,
                expected_prefix + [expected_piece],
            ))

    return (
        visited == set(node_map)
        and visit_order == len(nodes)
        and tree.get("visit_count") == visit_order
        and (maximum is None or incumbent_value == maximum)
        and leaf_indices == set(record_map)
        and len(record_map) == leaf_count
        and covered_assignment_count == assignment_count
        and type(tree.get("leaf_count")) is int
        and tree["leaf_count"] == leaf_count
        and type(tree.get("pruned_node_count")) is int
        and tree["pruned_node_count"] == pruned_node_count
        and type(tree.get("covered_assignment_count")) is int
        and tree["covered_assignment_count"] == assignment_count
        and type(tree.get("relaxation_candidate_bases")) is int
        and tree["relaxation_candidate_bases"] == relaxation_candidate_bases
        and type(tree.get("assignment_candidate_bases")) is int
        and tree["assignment_candidate_bases"] == assignment_candidate_bases
    )


def verify_coupled_algebraic_certificate(pair_results, edges,
                                         external_stations, result,
                                         max_search_tree_nodes=250000,
                                         max_total_relaxation_combinations=250000,
                                         max_relaxation_depth=2,
                                         max_total_relaxation_certificate_combinations=250000,
                                         max_combinations=250000):
    """Verify assignment proofs, depth-limited relaxation bounds, and safe tree pruning.

    The primary bundle certifies maximum common slack. The separate secondary
    bundle certifies minimum total trim, each stable-ID station coordinate and
    the final canonical assignment-index tie-break. The search-tree verifier
    reconstructs evaluated prefix LPs and accepts pruning only with a normalized
    Farkas witness or an exact dual upper bound strictly below the verified
    primary maximum. Equal primary bounds must remain expanded.
    """
    try:
        bundle = result["certificate_bundle"]
        if bundle.get("schema") != "nagaplas.epc-coupled-algebraic-lp-certificate.v1":
            return False
        generators = _validate_generators(bundle.get("field_generators"))
        if result.get("field_generators") != [
                _encode_q(value) for value in generators]:
            return False
        station_ids, ordered_pairs, pair_map, normalized_edges, fixed, _ = (
            _normalize_inputs(pair_results, edges, external_stations, generators)
        )
        assignment_count = prod(len(pair_map[pair]["pieces"]) for pair in ordered_pairs)
        n = len(station_ids) + 1
        objective = tuple(
            _rational(1 if coordinate == n-1 else 0, generators)
            for coordinate in range(n)
        )
        if type(bundle.get("variable_count")) is not int or bundle["variable_count"] != n:
            return False
        if bundle.get("station_ids") != list(station_ids):
            return False
        if bundle.get("objective_coefficients") != [_encode_element(x) for x in objective]:
            return False
        if type(bundle.get("assignment_count")) is not int or bundle["assignment_count"] != assignment_count:
            return False
        records = bundle.get("assignments")
        if not isinstance(records, list) or len(records) > assignment_count:
            return False
        record_map = {}
        assignment_values = [None] * assignment_count
        piece_counts = [len(pair_map[pair]["pieces"]) for pair in ordered_pairs]
        prior_index = -1
        for record in records:
            if not isinstance(record, dict):
                return False
            index = record.get("assignment_index")
            if (type(index) is not int or index < 0 or index >= assignment_count
                    or index <= prior_index or index in record_map):
                return False
            prior_index = index
            pieces = record.get("piece_indices")
            if not isinstance(pieces, list) or len(pieces) != len(ordered_pairs):
                return False
            expected_index = 0
            for position, piece_index in enumerate(pieces):
                if (type(piece_index) is not int or piece_index < 0
                        or piece_index >= piece_counts[position]):
                    return False
                expected_index = expected_index * piece_counts[position] + piece_index
            if expected_index != index:
                return False
            record_map[index] = record
            rows = _build_rows(station_ids, ordered_pairs, pair_map,
                               normalized_edges, fixed, pieces, generators)
            if record.get("status") == "INFEASIBLE":
                proof = record.get("farkas_certificate")
                if not isinstance(proof, dict) or proof.get("kind") != "ALGEBRAIC_FARKAS_INFEASIBILITY":
                    return False
                if proof.get("normalization") != _encode_element(
                        _rational(-1, generators)):
                    return False
                if "primal_certificate" in record or "dual_certificate" in record:
                    return False
                if not _verify_multipliers(
                        rows, proof.get("multipliers"), generators,
                        "ALGEBRAIC_FARKAS_INFEASIBILITY"):
                    return False
                assignment_values[index] = None
            elif record.get("status") == "OPTIMAL":
                primal = record.get("primal_certificate")
                dual = record.get("dual_certificate")
                if ("farkas_certificate" in record or
                        not isinstance(primal, dict) or
                        primal.get("kind") != "ALGEBRAIC_PRIMAL_FEASIBILITY" or
                        not isinstance(dual, dict) or
                        dual.get("kind") != "ALGEBRAIC_DUAL_OPTIMALITY"):
                    return False
                point_raw = primal.get("point")
                if not isinstance(point_raw, list) or len(point_raw) != n:
                    return False
                point = tuple(_decode_element(x, generators) for x in point_raw)
                if any(_cmp(_dot(row, point, generators), bound, generators) > 0
                       for row, bound in rows):
                    return False
                value = _decode_element(primal.get("objective_value"), generators)
                if _dot(objective, point, generators) != value:
                    return False
                proof_value = _decode_element(dual.get("objective_value"), generators)
                if proof_value != value:
                    return False
                if not _verify_multipliers(
                        rows, dual.get("multipliers"), generators,
                        "ALGEBRAIC_DUAL_OPTIMALITY", objective, value):
                    return False
                assignment_values[index] = value
            else:
                return False

        feasible = [(value, index) for index, value in enumerate(assignment_values)
                    if value is not None]
        global_optimum = bundle.get("global_optimum")
        if not feasible:
            if not _verify_online_search_tree_certificate(
                    result.get("search_tree_certificate"), ordered_pairs,
                    pair_map, records, station_ids, normalized_edges, fixed,
                    generators, None, max_search_tree_nodes,
                    max_total_relaxation_combinations, max_relaxation_depth,
                    max_total_relaxation_certificate_combinations, max_combinations):
                return False
            return (global_optimum is None
                    and result.get("status") == "STRICT_SUFFICIENT_SYSTEM_INFEASIBLE"
                    and result.get("candidate") is None
                    and result.get("secondary_certificate_bundle") is None
                    and result.get("selection_semantics") == (
                        "PRIMARY_DELTA_CERTIFIED; NO_SECONDARY_SELECTION"
                    )
                    and bundle.get("selection_semantics") == (
                        "PRIMARY_DELTA_CERTIFIED; NO_SECONDARY_SELECTION"
                    ))
        maximum = max(
            (value for value, _ in feasible),
            key=cmp_to_key(lambda left, right: _cmp(left, right, generators)),
        )
        if not _verify_online_search_tree_certificate(
                result.get("search_tree_certificate"), ordered_pairs,
                pair_map, records, station_ids, normalized_edges, fixed,
                generators, maximum, max_search_tree_nodes,
                max_total_relaxation_combinations, max_relaxation_depth,
                max_total_relaxation_certificate_combinations, max_combinations):
            return False
        if not isinstance(global_optimum, dict):
            return False
        best_index = global_optimum.get("assignment_index")
        if type(best_index) is not int or best_index < 0 or best_index >= assignment_count:
            return False
        if assignment_values[best_index] != maximum:
            return False
        point_raw = global_optimum.get("primal_point")
        if not isinstance(point_raw, list) or len(point_raw) != n:
            return False
        point = tuple(_decode_element(x, generators) for x in point_raw)
        if _dot(objective, point, generators) != maximum:
            return False
        best_record = record_map.get(best_index)
        if not isinstance(best_record, dict):
            return False
        if best_record.get("primal_certificate", {}).get("point") != point_raw:
            return False
        if _decode_element(global_optimum.get("objective_value"), generators) != maximum:
            return False
        candidate = result.get("candidate")
        if not isinstance(candidate, dict) or candidate.get("assignment_index") != best_index:
            return False
        if candidate.get("primal_point") != point_raw:
            return False
        if _decode_element(candidate.get("delta"), generators) != maximum:
            return False
        expected_pair_values = {
            station: _encode_element(point[index])
            for index, station in enumerate(station_ids)
        }
        if candidate.get("pair_station_values") != expected_pair_values:
            return False
        expected_selected = [
            {"pair": list(pair), "piece_index": piece_index}
            for pair, piece_index in zip(
                ordered_pairs, best_record["piece_indices"]
            )
        ]
        if candidate.get("selected_piece_indices") != expected_selected:
            return False
        expected_station_values = {
            station: _encode_q(value) for station, value in fixed.items()
        }
        expected_station_values.update(expected_pair_values)
        if candidate.get("station_values") != expected_station_values:
            return False
        expected_status = ("FEASIBLE" if _sign(maximum, generators) > 0
                           else "STRICT_SUFFICIENT_SYSTEM_INFEASIBLE")
        if result.get("status") != expected_status:
            return False
        if result.get("assignment_count") != assignment_count:
            return False
        if result.get("feasible_assignments") != len(feasible):
            return False
        if result.get("station_ids") != list(station_ids):
            return False
        if result.get("pair_count") != len(ordered_pairs):
            return False
        if result.get("nonparticipant_ids") != sorted(set(
                station for edge in normalized_edges for station in edge[:2]
        ) - set(station_ids)):
            return False
        if result.get("candidate_status") != (
                "POSITIVE_SLACK_CANDIDATE" if _sign(maximum, generators) > 0
                else "NONPOSITIVE_SLACK_CANDIDATE"):
            return False
        if bundle.get("selection_semantics") != (
                "PRIMARY_DELTA_CERTIFIED; SECONDARY_LEXICOGRAPHIC_CERTIFIED_IN_SEPARATE_BUNDLE"):
            return False
        return _verify_secondary_lexicographic_bundle(
            result.get("secondary_certificate_bundle"), bundle, result,
            station_ids, ordered_pairs, pair_map, normalized_edges, fixed,
            assignment_values, [record_map.get(index) for index in range(assignment_count)],
            maximum, generators
        )
    except (KeyError, TypeError, ValueError, ZeroDivisionError, ArithmeticError,
            AttributeError, IndexError):
        return False
