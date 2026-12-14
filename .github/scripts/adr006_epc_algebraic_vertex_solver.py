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



def _station_id_key(value):
    """Canonical stable-ID ordering: strict UTF-8 bytes, without normalization."""
    if not isinstance(value, str) or not value:
        raise ValueError("INVALID_STATION_ID")
    try:
        return value.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise ValueError("INVALID_STATION_ID_UTF8") from error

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



def _solve_rectangular_unique(matrix, rhs, variable_count, zero):
    """Solve M*x=b only for a unique exact solution over the ordered field."""
    rows = len(rhs)
    a = [[value for value in matrix[i]] + [rhs[i]] for i in range(rows)]
    pivot_row = 0
    pivot_columns = []
    for column in range(variable_count):
        pivot = next((r for r in range(pivot_row, rows)
                      if a[r][column] != zero), None)
        if pivot is None:
            return None
        a[pivot_row], a[pivot] = a[pivot], a[pivot_row]
        divisor = a[pivot_row][column]
        a[pivot_row] = [value / divisor for value in a[pivot_row]]
        for row in range(rows):
            if row == pivot_row:
                continue
            factor = a[row][column]
            if factor != zero:
                a[row] = [a[row][j] - factor * a[pivot_row][j]
                          for j in range(variable_count + 1)]
        pivot_columns.append(column)
        pivot_row += 1
        if pivot_row == rows:
            break
    for row in range(rows):
        if (all(a[row][column] == zero for column in range(variable_count))
                and a[row][-1] != zero):
            return None
    if len(pivot_columns) != variable_count:
        return None
    result = [zero] * variable_count
    for row, column in enumerate(pivot_columns):
        result[column] = a[row][-1]
    return tuple(result)


def _encode_multiplier_entries(indices, values):
    return [
        {"constraint_index": index, "value": _encode_element(value)}
        for index, value in zip(indices, values) if value != 0
    ]


def _build_algebraic_dual_certificate(inequalities, objective, primal_point,
                                      zero, budget):
    """Find y>=0, A^T*y=c and b^T*y=c^T*x over the exact ordered field."""
    variable_count = len(objective)
    active = [
        index for index, (row, bound) in enumerate(inequalities)
        if _dot(row, primal_point, zero) == bound
    ]
    for support_size in range(1, min(variable_count, len(active)) + 1):
        for support in combinations(active, support_size):
            for coordinates in combinations(range(variable_count), support_size):
                budget[0] += 1
                if budget[0] > budget[1]:
                    return None, "ALGEBRAIC_CERTIFICATE_SEARCH_LIMIT"
                matrix = [
                    [inequalities[index][0][coordinate] for index in support]
                    for coordinate in coordinates
                ]
                rhs = [objective[coordinate] for coordinate in coordinates]
                multipliers = _solve_square(matrix, rhs, zero)
                if multipliers is None or any(value < zero for value in multipliers):
                    continue
                total = [zero] * variable_count
                bound_total = zero
                for index, multiplier in zip(support, multipliers):
                    for coordinate in range(variable_count):
                        total[coordinate] = (
                            total[coordinate] +
                            multiplier * inequalities[index][0][coordinate]
                        )
                    bound_total = bound_total + multiplier * inequalities[index][1]
                objective_value = _dot(objective, primal_point, zero)
                if tuple(total) != tuple(objective) or bound_total != objective_value:
                    continue
                return {
                    "kind": "ALGEBRAIC_DUAL_OPTIMALITY",
                    "multipliers": _encode_multiplier_entries(support, multipliers),
                    "objective_value": _encode_element(objective_value),
                }, None
    return None, "ALGEBRAIC_DUAL_CERTIFICATE_NOT_FOUND"


def _build_algebraic_farkas_certificate(inequalities, variable_count,
                                        zero, budget):
    """Find y>=0, A^T*y=0 and b^T*y=-1 over the exact ordered field."""
    count = len(inequalities)
    rhs_all = [zero] * variable_count + [-1]
    for support_size in range(1, min(variable_count + 1, count) + 1):
        for support in combinations(range(count), support_size):
            for equation_indices in combinations(range(variable_count + 1), support_size):
                budget[0] += 1
                if budget[0] > budget[1]:
                    return None, "ALGEBRAIC_CERTIFICATE_SEARCH_LIMIT"
                matrix = []
                rhs = []
                for equation in equation_indices:
                    if equation < variable_count:
                        matrix.append([
                            inequalities[index][0][equation] for index in support
                        ])
                    else:
                        matrix.append([inequalities[index][1] for index in support])
                    rhs.append(rhs_all[equation])
                multipliers = _solve_square(matrix, rhs, zero)
                if multipliers is None or any(value < zero for value in multipliers):
                    continue
                vector_total = [zero] * variable_count
                bound_total = zero
                for index, multiplier in zip(support, multipliers):
                    for coordinate in range(variable_count):
                        vector_total[coordinate] = (
                            vector_total[coordinate] +
                            multiplier * inequalities[index][0][coordinate]
                        )
                    bound_total = bound_total + multiplier * inequalities[index][1]
                if any(value != zero for value in vector_total) or bound_total != -1:
                    continue
                return {
                    "kind": "ALGEBRAIC_FARKAS_INFEASIBILITY",
                    "multipliers": _encode_multiplier_entries(support, multipliers),
                    "normalization": _encode_element(bound_total),
                }, None
    return None, "ALGEBRAIC_FARKAS_CERTIFICATE_NOT_FOUND"



def _append_equality(rows, coefficients, value):
    """Append the exact pair of inequalities representing coefficients*x=value."""
    coefficients = tuple(coefficients)
    rows.append((coefficients, value))
    rows.append((tuple(-item for item in coefficients), -value))


def _minimize_on_certified_face(vertices, base_constraints, equality_specs,
                                objective, zero, certificate_budget):
    """Minimize a linear objective on a face using vertices of the original polytope.

    A face of a polytope is itself a polytope whose vertices are vertices of the
    original polytope. Sequential objective equalities intersect exposed faces,
    so filtering the already complete original vertex set is sufficient and
    does not require a second vertex enumeration.
    """
    rows = list(base_constraints)
    equality_rows = []
    for coefficients, value in equality_specs:
        pair = []
        _append_equality(pair, coefficients, value)
        equality_rows.extend(pair)
        rows.extend(pair)
    candidates = [
        point for point in vertices
        if all(_dot(row, point, zero) == bound
               for row, bound in equality_rows)
    ]
    if not candidates:
        return None, "SECONDARY_OPTIMAL_FACE_HAS_NO_ENUMERATED_VERTEX"
    point = min(candidates, key=lambda candidate: _dot(objective, candidate, zero))
    value = _dot(objective, point, zero)
    maximizing_objective = tuple(-coefficient for coefficient in objective)
    dual, failure = _build_algebraic_dual_certificate(
        rows, maximizing_objective, point, zero, certificate_budget
    )
    if dual is None:
        return None, failure
    return {
        "point": point,
        "value": value,
        "dual_certificate": dual,
    }, None



def _build_prefix_constraints(base, ordered_pairs, pair_map, prefix,
                              station_index, variable_count, zero, one):
    """Build the exact LP relaxation containing only the assigned pair prefix."""
    constraints = list(base)
    for pair, piece_index in zip(ordered_pairs, prefix):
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
        slack_row[-1] = one
        constraints.append((tuple(slack_row), -piece.intercept))
    return constraints


def _build_pruned_search_tree_certificate(
        ordered_pairs, pair_map, base, station_index, variable_count,
        objective, zero, one, incumbent_delta, max_combinations,
        max_search_tree_nodes, max_total_relaxation_combinations,
        max_total_relaxation_certificate_combinations,
        max_relaxation_depth):
    """Build a post-hoc proof tree with exact partial-LP bounds and safe pruning.

    The reference solver has already exhaustively established the incumbent.
    This routine constructs a compact proof tree: infeasible partial relaxations
    are Farkas-pruned; feasible nodes are dual-bounded and are pruned only when
    their exact upper bound is strictly below the certified incumbent.
    """
    piece_counts = tuple(len(pair_map[pair]) for pair in ordered_pairs)
    assignment_count = prod(piece_counts)

    full_node_count = 1
    prefix_count = 1
    relaxation_candidate_bases = 0
    for depth, piece_count in enumerate(piece_counts):
        prefix_count *= piece_count
        full_node_count += prefix_count
    if full_node_count > max_search_tree_nodes:
        return None, "ALGEBRAIC_SEARCH_TREE_NODE_LIMIT"

    prefix_count = 1
    for depth in range(min(len(ordered_pairs), max_relaxation_depth)):
        candidate_bases = comb(
            len(base) + 3 * depth, variable_count
        )
        if candidate_bases > max_combinations:
            return None, "ALGEBRAIC_SEARCH_TREE_RELAXATION_VERTEX_LIMIT"
        relaxation_candidate_bases += prefix_count * candidate_bases
        prefix_count *= piece_counts[depth]
    if relaxation_candidate_bases > max_total_relaxation_combinations:
        return None, "ALGEBRAIC_SEARCH_TREE_TOTAL_RELAXATION_LIMIT"

    relaxation_certificate_budget = [
        0, max_total_relaxation_certificate_combinations
    ]

    nodes = [{
        "node_id": 0,
        "depth": 0,
        "prefix_piece_indices": [],
    }]
    leaf_count = 0
    pruned_node_count = 0
    covered_assignment_count = 0
    for node in nodes:
        depth = node["depth"]
        prefix = node["prefix_piece_indices"]
        if depth == len(ordered_pairs):
            assignment_index = 0
            for index, piece_index in enumerate(prefix):
                assignment_index = (
                    assignment_index * piece_counts[index] + piece_index
                )
            node["kind"] = "LEAF"
            node["assignment_index"] = assignment_index
            leaf_count += 1
            covered_assignment_count += 1
            continue

        node["pair_index"] = depth
        node["pair"] = list(ordered_pairs[depth])
        if depth >= max_relaxation_depth:
            node["kind"] = "BRANCH"
            children = []
            for piece_index in range(piece_counts[depth]):
                child_id = len(nodes)
                nodes.append({
                    "node_id": child_id,
                    "depth": depth + 1,
                    "prefix_piece_indices": prefix + [piece_index],
                })
                children.append({
                    "piece_index": piece_index,
                    "node_id": child_id,
                })
            node["children"] = children
            continue
        constraints = _build_prefix_constraints(
            base, ordered_pairs, pair_map, prefix,
            station_index, variable_count, zero, one,
        )
        vertices = _enumerate_vertices(
            variable_count, constraints, max_combinations, zero
        )
        if not vertices:
            farkas, failure = _build_algebraic_farkas_certificate(
                constraints, variable_count, zero, relaxation_certificate_budget
            )
            if farkas is None:
                return None, failure
            node["kind"] = "PRUNED_INFEASIBLE"
            node["relaxation_proof"] = {
                "status": "INFEASIBLE",
                "farkas_certificate": farkas,
            }
            pruned_node_count += 1
            covered_assignment_count += prod(piece_counts[depth:])
            continue

        relaxation_best = None
        for point in vertices:
            if (relaxation_best is None
                    or point[-1] > relaxation_best[-1]
                    or (point[-1] == relaxation_best[-1]
                        and tuple(point[:-1]) < tuple(relaxation_best[:-1]))):
                relaxation_best = point
        upper_bound = relaxation_best[-1]
        dual, failure = _build_algebraic_dual_certificate(
            constraints, objective, relaxation_best, zero,
            relaxation_certificate_budget
        )
        if dual is None:
            return None, failure
        node["relaxation_proof"] = {
            "status": "FEASIBLE_BOUND",
            "upper_bound": _encode_element(upper_bound),
            "primal_certificate": {
                "kind": "ALGEBRAIC_PRIMAL_FEASIBILITY",
                "point": [_encode_element(value) for value in relaxation_best],
                "objective_value": _encode_element(upper_bound),
            },
            "dual_certificate": dual,
        }

        if incumbent_delta is not None and upper_bound < incumbent_delta:
            node["kind"] = "PRUNED_BOUND"
            pruned_node_count += 1
            covered_assignment_count += prod(piece_counts[depth:])
            continue

        node["kind"] = "BRANCH"
        children = []
        for piece_index in range(piece_counts[depth]):
            child_id = len(nodes)
            nodes.append({
                "node_id": child_id,
                "depth": depth + 1,
                "prefix_piece_indices": prefix + [piece_index],
            })
            children.append({
                "piece_index": piece_index,
                "node_id": child_id,
            })
        node["children"] = children

    if covered_assignment_count != assignment_count:
        return None, "ALGEBRAIC_SEARCH_TREE_COVERAGE_INTERNAL_MISMATCH"
    return {
        "schema": "nagaplas.epc-coupled-algebraic-search-tree.v2",
        "pair_order": [list(pair) for pair in ordered_pairs],
        "piece_counts": list(piece_counts),
        "assignment_count": assignment_count,
        "node_count": len(nodes),
        "leaf_count": leaf_count,
        "pruned_node_count": pruned_node_count,
        "covered_assignment_count": covered_assignment_count,
        "root_node": 0,
        "pruning_policy": "STRICT_PRIMARY_BOUND_OR_FARKAS",
        "search_mode": "POSTHOC_CERTIFICATE_FROM_EXHAUSTIVE_REFERENCE_ASSIGNMENT_ENUMERATION",
        "relaxation_candidate_bases": relaxation_candidate_bases,
        "relaxation_depth_limit": max_relaxation_depth,
        "relaxation_certificate_attempts": relaxation_certificate_budget[0],
        "max_total_relaxation_certificate_combinations": max_total_relaxation_certificate_combinations,
        "max_search_tree_nodes": max_search_tree_nodes,
        "max_total_relaxation_combinations": max_total_relaxation_combinations,
        "nodes": nodes,
    }, None


def solve_coupled_algebraic_vertex_reference(
        pair_results, edges, external_stations,
        max_assignments=10000, max_combinations=250000,
        max_total_combinations=250000,
        max_total_certificate_combinations=250000,
        max_search_tree_nodes=250000,
        max_total_relaxation_combinations=250000,
        max_relaxation_depth=2,
        max_total_relaxation_certificate_combinations=250000):
    """Solve the bounded exact reference LP and emit proof-carrying search evidence.

    pair_results maps (i_id, j_id) to a PairwiseAlgebraicResult. Both
    orientations are mandatory and every piece must use one shared field.
    edges contain (a_id, b_id, exact_length). external_stations contains exact
    rational fixed values for every endpoint in I_E minus I_P. No default or
    inferred station value is permitted.

    The reference solver exhaustively enumerates complete active-piece
    assignments to establish the exact primary incumbent and secondary
    lexicographic optimum. It then emits a post-hoc search tree. At configured
    prefix depths, each partial LP relaxation is reconstructed from base
    constraints plus only the assigned pair-piece constraints. Feasible
    relaxations carry exact primal/dual upper-bound proofs; infeasible
    relaxations carry normalized Farkas proofs. Bound pruning is permitted
    only for an exact upper bound strictly below the verified primary
    incumbent; equal bounds remain expanded for secondary-optimum completeness.

    This is proof-carrying post-hoc pruning, not runtime branch-and-bound
    acceleration. Deeper prefixes are expanded without LP pruning. Full-tree
    nodes, aggregate relaxation vertex bases, and relaxation-certificate
    search attempts have separate fail-closed limits.
    """
    if (not isinstance(max_search_tree_nodes, int)
            or isinstance(max_search_tree_nodes, bool)
            or max_search_tree_nodes <= 0):
        return {"status": NOT_CERTIFIED, "reason": "INVALID_SEARCH_TREE_NODE_LIMIT"}

    if (not isinstance(max_total_relaxation_combinations, int)
            or isinstance(max_total_relaxation_combinations, bool)
            or max_total_relaxation_combinations <= 0):
        return {"status": NOT_CERTIFIED, "reason": "INVALID_TOTAL_RELAXATION_LIMIT"}

    if (not isinstance(max_relaxation_depth, int)
            or isinstance(max_relaxation_depth, bool)
            or max_relaxation_depth <= 0):
        return {"status": NOT_CERTIFIED, "reason": "INVALID_RELAXATION_DEPTH_LIMIT"}

    if (not isinstance(max_total_relaxation_certificate_combinations, int)
            or isinstance(max_total_relaxation_certificate_combinations, bool)
            or max_total_relaxation_certificate_combinations <= 0):
        return {"status": NOT_CERTIFIED, "reason": "INVALID_RELAXATION_CERTIFICATE_LIMIT"}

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
    if (not isinstance(max_total_certificate_combinations, int)
            or isinstance(max_total_certificate_combinations, bool)
            or max_total_certificate_combinations <= 0):
        return {"status": NOT_CERTIFIED, "reason": "INVALID_TOTAL_CERTIFICATE_LIMIT"}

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
            if a == b:
                return {"status": NOT_CERTIFIED, "reason": "INVALID_STATION_ID"}
            try:
                _station_id_key(a)
                _station_id_key(b)
            except ValueError:
                return {"status": NOT_CERTIFIED, "reason": "INVALID_STATION_ID_UTF8"}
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
            if not isinstance(raw_pair, tuple) or len(raw_pair) != 2:
                return {"status": NOT_CERTIFIED, "reason": "INVALID_DIRECTED_PAIR_ID"}
            try:
                for value in raw_pair:
                    _station_id_key(value)
            except ValueError:
                return {"status": NOT_CERTIFIED, "reason": "INVALID_DIRECTED_PAIR_ID_UTF8"}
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
        missing = sorted(nonparticipants - set(external_stations), key=_station_id_key)
        extra = sorted(set(external_stations) - nonparticipants, key=_station_id_key)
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

        station_ids = tuple(sorted(participants, key=_station_id_key))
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

        ordered_pairs = tuple(sorted(pair_map, key=lambda pair: (_station_id_key(pair[0]), _station_id_key(pair[1]))))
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

        objective = tuple(
            one if coordinate == delta_index else zero
            for coordinate in range(variable_count)
        )
        best_key = None
        best = None
        assignment_records = []
        assignment_contexts = []
        feasible_assignments = 0
        vertices_checked = 0
        certificate_budget = [0, max_total_certificate_combinations]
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
                farkas, failure = _build_algebraic_farkas_certificate(
                    constraints, variable_count, zero, certificate_budget
                )
                if farkas is None:
                    return {
                        "status": NOT_CERTIFIED,
                        "reason": failure,
                        "assignment_index": assignment_index,
                        "certificate_attempts": certificate_budget[0],
                    }
                assignment_records.append({
                    "assignment_index": assignment_index,
                    "piece_indices": list(piece_indices),
                    "status": "INFEASIBLE",
                    "farkas_certificate": farkas,
                })
                continue

            feasible_assignments += 1
            assignment_best = None
            assignment_best_key = None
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
                )
                if assignment_best_key is None or key > assignment_best_key:
                    assignment_best_key = key
                    assignment_best = point

            dual, failure = _build_algebraic_dual_certificate(
                constraints, objective, assignment_best, zero, certificate_budget
            )
            if dual is None:
                return {
                    "status": NOT_CERTIFIED,
                    "reason": failure,
                    "assignment_index": assignment_index,
                    "certificate_attempts": certificate_budget[0],
                }
            assignment_value = _dot(objective, assignment_best, zero)
            encoded_point = [_encode_element(value) for value in assignment_best]
            assignment_records.append({
                "assignment_index": assignment_index,
                "piece_indices": list(piece_indices),
                "status": "OPTIMAL",
                "primal_certificate": {
                    "kind": "ALGEBRAIC_PRIMAL_FEASIBILITY",
                    "point": encoded_point,
                    "objective_value": _encode_element(assignment_value),
                },
                "dual_certificate": dual,
            })
            assignment_contexts.append({
                "assignment_index": assignment_index,
                "piece_indices": tuple(piece_indices),
                "constraints": tuple(constraints),
                "vertices": tuple(vertices),
                "primary_value": assignment_value,
            })

            station_values = {
                station: assignment_best[station_index[station]]
                for station in station_ids
            }
            total_trim = sum(
                (station_values[station] for station in station_ids), zero
            )
            lex_vector = tuple(station_values[station] for station in station_ids)
            key = (
                assignment_value,
                -total_trim,
                tuple(-value for value in lex_vector),
                -assignment_index,
            )
            if best_key is None or key > best_key:
                best_key = key
                combined = dict(fixed_external)
                combined.update(station_values)
                best = {
                    "delta": assignment_value,
                    "station_values": combined,
                    "pair_station_values": station_values,
                    "selected_piece_indices": {
                        pair: index
                        for pair, index in zip(ordered_pairs, piece_indices)
                    },
                    "assignment_index": assignment_index,
                    "primal_point": tuple(assignment_best),
                }

        secondary_bundle = None
        if best is not None:
            primary_delta = best["delta"]
            delta_coefficients = tuple(
                one if coordinate == delta_index else zero
                for coordinate in range(variable_count)
            )
            total_trim_coefficients = tuple(
                one if coordinate < len(station_ids) else zero
                for coordinate in range(variable_count)
            )
            station_coefficients = []
            for coordinate in range(len(station_ids)):
                station_coefficients.append(tuple(
                    one if index == coordinate else zero
                    for index in range(variable_count)
                ))

            primary_ties = [
                context for context in assignment_contexts
                if context["primary_value"] == primary_delta
            ]
            secondary_records = {}
            local_total_trim = {}
            certificate_stages = {}
            for context in primary_ties:
                assignment_index = context["assignment_index"]
                minimized, failure = _minimize_on_certified_face(
                    context["vertices"], context["constraints"],
                    ((delta_coefficients, primary_delta),),
                    total_trim_coefficients, zero, certificate_budget,
                )
                if minimized is None:
                    return {
                        "status": NOT_CERTIFIED,
                        "reason": failure,
                        "assignment_index": assignment_index,
                        "certificate_attempts": certificate_budget[0],
                    }
                local_total_trim[assignment_index] = minimized["value"]
                secondary_records[assignment_index] = {
                    "assignment_index": assignment_index,
                    "stages": [{
                        "objective": "MIN_TOTAL_TRIM",
                        "value": _encode_element(minimized["value"]),
                        "primal_point": [
                            _encode_element(value) for value in minimized["point"]
                        ],
                        "dual_certificate": minimized["dual_certificate"],
                    }],
                }
                certificate_stages[assignment_index] = [minimized["point"]]

            global_total_trim = min(local_total_trim.values())
            active_contexts = [
                context for context in primary_ties
                if local_total_trim[context["assignment_index"]] == global_total_trim
            ]
            global_station_values = {}
            for coordinate, station_id in enumerate(station_ids):
                local_station_values = {}
                for context in active_contexts:
                    assignment_index = context["assignment_index"]
                    equality_specs = [
                        (delta_coefficients, primary_delta),
                        (total_trim_coefficients, global_total_trim),
                    ]
                    for previous in range(coordinate):
                        equality_specs.append((
                            station_coefficients[previous],
                            global_station_values[station_ids[previous]],
                        ))
                    minimized, failure = _minimize_on_certified_face(
                        context["vertices"], context["constraints"],
                        equality_specs, station_coefficients[coordinate],
                        zero, certificate_budget,
                    )
                    if minimized is None:
                        return {
                            "status": NOT_CERTIFIED,
                            "reason": failure,
                            "assignment_index": assignment_index,
                            "station_id": station_id,
                            "certificate_attempts": certificate_budget[0],
                        }
                    local_station_values[assignment_index] = minimized["value"]
                    secondary_records[assignment_index]["stages"].append({
                        "objective": "MIN_STATION",
                        "station_id": station_id,
                        "value": _encode_element(minimized["value"]),
                        "primal_point": [
                            _encode_element(value) for value in minimized["point"]
                        ],
                        "dual_certificate": minimized["dual_certificate"],
                    })
                    certificate_stages[assignment_index].append(minimized["point"])

                global_value = min(local_station_values.values())
                global_station_values[station_id] = global_value
                active_contexts = [
                    context for context in active_contexts
                    if local_station_values[context["assignment_index"]] == global_value
                ]

            selected_assignment_index = min(
                context["assignment_index"] for context in active_contexts
            )
            selected_point = certificate_stages[selected_assignment_index][-1]
            if (selected_assignment_index != best["assignment_index"]
                    or selected_point != best["primal_point"]):
                return {
                    "status": NOT_CERTIFIED,
                    "reason": "SECONDARY_CERTIFICATE_SELECTION_MISMATCH",
                    "primary_selected_assignment": best["assignment_index"],
                    "certified_selected_assignment": selected_assignment_index,
                }
            secondary_bundle = {
                "schema": "nagaplas.epc-coupled-algebraic-lexicographic-certificate.v1",
                "field_generators": [
                    _encode_rational(value) for value in field.generators
                ],
                "station_ids": list(station_ids),
                "primary_delta": _encode_element(primary_delta),
                "assignment_count": len(primary_ties),
                "assignments": [
                    secondary_records[index]
                    for index in sorted(secondary_records)
                ],
                "global_optimum": {
                    "assignment_index": selected_assignment_index,
                    "delta": _encode_element(primary_delta),
                    "total_trim": _encode_element(global_total_trim),
                    "station_values": {
                        station: _encode_element(value)
                        for station, value in global_station_values.items()
                    },
                },
                "assignment_tie_break": (
                    "LOWEST_ASSIGNMENT_INDEX_AFTER_IDENTICAL_COMPLETE_STATION_VECTOR"
                ),
            }

        search_tree_certificate, tree_failure = (
            _build_pruned_search_tree_certificate(
                ordered_pairs, pair_map, base, station_index,
                variable_count, objective, zero, one,
                None if best is None else best["delta"],
                max_combinations, max_search_tree_nodes,
                max_total_relaxation_combinations,
                max_total_relaxation_certificate_combinations,
                max_relaxation_depth,
            )
        )
        if search_tree_certificate is None:
            return {
                "status": NOT_CERTIFIED,
                "reason": tree_failure,
                "certificate_attempts": certificate_budget[0],
                "max_search_tree_nodes": max_search_tree_nodes,
                "max_total_relaxation_combinations": max_total_relaxation_combinations,
            }

        bundle = {
            "schema": "nagaplas.epc-coupled-algebraic-lp-certificate.v1",
            "field_generators": [
                _encode_rational(value) for value in field.generators
            ],
            "variable_count": variable_count,
            "station_ids": list(station_ids),
            "objective_coefficients": [
                _encode_element(value) for value in objective
            ],
            "assignment_count": assignment_count,
            "assignments": assignment_records,
            "global_optimum": None if best is None else {
                "assignment_index": best["assignment_index"],
                "primal_point": [
                    _encode_element(value) for value in best["primal_point"]
                ],
                "objective_value": _encode_element(best["delta"]),
            },
            "selection_semantics": (
                "PRIMARY_DELTA_CERTIFIED; SECONDARY_LEXICOGRAPHIC_CERTIFIED_IN_SEPARATE_BUNDLE"
                if best is not None
                else "PRIMARY_DELTA_CERTIFIED; NO_SECONDARY_SELECTION"
            ),
        }
        if best is None:
            result = {
                "status": "STRICT_SUFFICIENT_SYSTEM_INFEASIBLE",
                "reason": "ALL_FINITE_PIECE_ASSIGNMENTS_HAVE_FARKAS_CERTIFICATES",
                "field_generators": bundle["field_generators"],
                "station_ids": list(station_ids),
                "assignment_count": assignment_count,
                "feasible_assignments": 0,
                "vertices_checked": vertices_checked,
                "candidate": None,
                "certificate_bundle": bundle,
                "search_tree_certificate": search_tree_certificate,
                "secondary_certificate_bundle": None,
                "selection_semantics": "PRIMARY_DELTA_CERTIFIED; NO_SECONDARY_SELECTION",
            }
        else:
            candidate_status = (
                "POSITIVE_SLACK_CANDIDATE" if best["delta"] > zero
                else "NONPOSITIVE_SLACK_CANDIDATE"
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
                    for pair, index in sorted(best["selected_piece_indices"].items(), key=lambda item: (_station_id_key(item[0][0]), _station_id_key(item[0][1])))
                ],
            }
            result = {
                "status": (
                    "FEASIBLE" if best["delta"] > zero
                    else "STRICT_SUFFICIENT_SYSTEM_INFEASIBLE"
                ),
                "reason": "ALGEBRAIC_PRIMAL_DUAL_AND_FARKAS_CERTIFICATES_GENERATED",
                "candidate_status": candidate_status,
                "field_generators": bundle["field_generators"],
                "station_ids": list(station_ids),
                "pair_count": len(ordered_pairs),
                "nonparticipant_ids": sorted(nonparticipants, key=_station_id_key),
                "assignment_count": assignment_count,
                "feasible_assignments": feasible_assignments,
                "vertices_checked": vertices_checked,
                "candidate": encoded_candidate,
                "certificate_bundle": bundle,
                "search_tree_certificate": search_tree_certificate,
                "secondary_certificate_bundle": secondary_bundle,
                "selection_semantics": "PRIMARY_DELTA_AND_SECONDARY_LEXICOGRAPHIC_CERTIFIED",
            }

        from adr006_epc_algebraic_lp_certificate_verifier import (
            verify_coupled_algebraic_certificate,
        )
        if not verify_coupled_algebraic_certificate(
                pair_results, normalized_edges, fixed_external, result,
                max_search_tree_nodes=max_search_tree_nodes,
                max_total_relaxation_combinations=max_total_relaxation_combinations,
                max_relaxation_depth=max_relaxation_depth,
                max_total_relaxation_certificate_combinations=max_total_relaxation_certificate_combinations):
            return {
                **result,
                "status": NOT_CERTIFIED,
                "reason": "INDEPENDENT_ALGEBRAIC_CERTIFICATE_VERIFIER_REJECTED",
            }
        result["certificate_verification"] = "INDEPENDENT_VERIFIER_PASS"
        result["selection_semantics"] = (
            "PRIMARY_DELTA_AND_SECONDARY_LEXICOGRAPHIC_CERTIFIED"
            if best is not None else "PRIMARY_DELTA_CERTIFIED; NO_SECONDARY_SELECTION"
        )
        return result
    except (AttributeError, TypeError, ValueError, ZeroDivisionError, OverflowError,
            ArithmeticError) as error:
        return {"status": NOT_CERTIFIED, "reason": str(error)}
