# ADR-006 — Coupled reference solver source snapshot

Audit-only mirror of the exact source files committed in the ADR-006 PR branch.
The canonical source paths remain under .github/scripts; this document exists only because the current GigaChat review runner transmits Markdown files but excludes those Python paths.
No code is redefined by this snapshot. Verify the SHA-256 values against the canonical source files before relying on it.

## Canonical source: .github/scripts/adr006_epc_coupled_reference_solver.py
SHA-256: 457efc0b30c669524ded3db41ed26c424f79d67a2e44034d945edf60937fee29
Line count: 305

```python
0001 | """Exact rational coupled EPC reference solver for small finite fixtures.
0002 | 
0003 | This solver exhaustively enumerates every pairwise active-piece assignment and
0004 | all vertices of each bounded rational LP. It is intentionally a small-instance
0005 | research oracle, not a production or algebraic/binary64 solver.
0006 | """
0007 | from dataclasses import dataclass
0008 | from fractions import Fraction
0009 | from itertools import product, combinations
0010 | from math import comb, prod
0011 | 
0012 | FEASIBLE = "FEASIBLE"
0013 | BASE_INFEASIBLE = "INFEASIBLE"
0014 | STRICT_INFEASIBLE = "STRICT_SUFFICIENT_SYSTEM_INFEASIBLE"
0015 | NOT_CERTIFIED = "NOT CERTIFIED"
0016 | EMPTY_PAIR_BYPASS = "BYPASS_EMPTY_PAIR_SET"
0017 | MISSING_INPUT_REASON = "EPC_NONPARTICIPANT_STATION_INPUT_MISSING"
0018 | 
0019 | 
0020 | def _fraction(value):
0021 |     if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
0022 |         raise TypeError("All solver inputs must be exact integers or Fractions.")
0023 |     return value if isinstance(value, Fraction) else Fraction(value)
0024 | 
0025 | 
0026 | def _solve_square(matrix, rhs):
0027 |     n = len(rhs)
0028 |     augmented = [list(row) + [rhs[i]] for i, row in enumerate(matrix)]
0029 |     for col in range(n):
0030 |         pivot = next((r for r in range(col, n) if augmented[r][col] != 0), None)
0031 |         if pivot is None:
0032 |             return None
0033 |         augmented[col], augmented[pivot] = augmented[pivot], augmented[col]
0034 |         divisor = augmented[col][col]
0035 |         augmented[col] = [value / divisor for value in augmented[col]]
0036 |         for row in range(n):
0037 |             if row == col:
0038 |                 continue
0039 |             factor = augmented[row][col]
0040 |             if factor:
0041 |                 augmented[row] = [
0042 |                     augmented[row][j] - factor * augmented[col][j]
0043 |                     for j in range(n + 1)
0044 |                 ]
0045 |     return tuple(augmented[i][-1] for i in range(n))
0046 | 
0047 | 
0048 | def _enumerate_vertices(variable_count, inequalities, max_combinations):
0049 |     combination_count = comb(len(inequalities), variable_count)
0050 |     if combination_count > max_combinations:
0051 |         raise OverflowError("REFERENCE_VERTEX_ENUMERATION_LIMIT")
0052 |     vertices = set()
0053 |     for active in combinations(range(len(inequalities)), variable_count):
0054 |         point = _solve_square(
0055 |             [inequalities[i][0] for i in active],
0056 |             [inequalities[i][1] for i in active],
0057 |         )
0058 |         if point is None:
0059 |             continue
0060 |         if all(
0061 |             sum(a * x for a, x in zip(row, point)) <= bound
0062 |             for row, bound in inequalities
0063 |         ):
0064 |             vertices.add(point)
0065 |     return vertices
0066 | 
0067 | 
0068 | @dataclass(frozen=True)
0069 | class _Piece:
0070 |     lower: Fraction
0071 |     upper: Fraction
0072 |     intercept: Fraction
0073 |     slope: Fraction
0074 | 
0075 | 
0076 | def _piece_value(piece, x):
0077 |     return piece.intercept + piece.slope * x
0078 | 
0079 | 
0080 | def _normalize_piece_cover(pieces, station_length):
0081 |     if not pieces:
0082 |         return "EMPTY_PAIRWISE_PIECE_LIST", ()
0083 |     try:
0084 |         normalized = tuple(_Piece(
0085 |             _fraction(piece.lower), _fraction(piece.upper),
0086 |             _fraction(piece.intercept), _fraction(piece.slope),
0087 |         ) for piece in pieces)
0088 |     except (AttributeError, TypeError):
0089 |         return "INVALID_PAIRWISE_PIECE", ()
0090 |     ordered = tuple(sorted(normalized, key=lambda p: (p.lower, p.upper, p.slope, p.intercept)))
0091 |     if ordered[0].lower != 0 or ordered[-1].upper != station_length:
0092 |         return "PAIRWISE_PIECES_DO_NOT_COVER_STATION_DOMAIN", ()
0093 |     for piece in ordered:
0094 |         if piece.lower > piece.upper or piece.lower < 0 or piece.upper > station_length:
0095 |             return "INVALID_PAIRWISE_PIECE_INTERVAL", ()
0096 |         if piece.slope < 0:
0097 |             return "PAIRWISE_FUNCTION_NOT_NONDECREASING", ()
0098 |         if _piece_value(piece, piece.lower) < 0 or _piece_value(piece, piece.upper) < 0:
0099 |             return "PAIRWISE_FUNCTION_NEGATIVE", ()
0100 |     for left, right in zip(ordered, ordered[1:]):
0101 |         if left.upper != right.lower:
0102 |             return "PAIRWISE_PIECE_GAP_OR_OVERLAP", ()
0103 |         if _piece_value(left, left.upper) != _piece_value(right, right.lower):
0104 |             return "PAIRWISE_PIECE_DISCONTINUITY", ()
0105 |     return None, ordered
0106 | 
0107 | 
0108 | def solve_coupled_reference(pairs, edges, external_stations,
0109 |                             max_assignments=10000, max_combinations=250000):
0110 |     """Solve a small exact-rational coupled EPC instance.
0111 | 
0112 |     pairs: iterable of (i_id, j_id, tuple[AffinePiece, ...]); both directions
0113 |            of every unordered eligible pair are required.
0114 |     edges: iterable of (endpoint_a_id, endpoint_b_id, positive_length).
0115 |     external_stations: exact fixed values for every edge station not in I_P.
0116 | 
0117 |     Missing nonparticipant inputs, invalid piece coverage, non-rational values,
0118 |     or search caps return NOT CERTIFIED. Exhaustive empty/zero-slack results
0119 |     return STRICT_SUFFICIENT_SYSTEM_INFEASIBLE.
0120 |     """
0121 |     try:
0122 |         pairs = tuple(pairs or ())
0123 |         edges = tuple(edges or ())
0124 |         external_stations = dict(external_stations or {})
0125 |     except (TypeError, ValueError):
0126 |         return {"status": NOT_CERTIFIED, "reason": "INVALID_SOLVER_INPUT_CONTAINER"}
0127 |     if not pairs:
0128 |         return {"status": EMPTY_PAIR_BYPASS, "reason": "P_EMPTY", "assignment_count": 0}
0129 |     if not edges:
0130 |         return {"status": NOT_CERTIFIED, "reason": "EDGE_OWNERSHIP_DOMAIN_MISSING"}
0131 | 
0132 |     try:
0133 |         normalized_edges = []
0134 |         station_edge = {}
0135 |         edge_ids = set()
0136 |         for a, b, raw_length in edges:
0137 |             if not isinstance(a, str) or not a or not isinstance(b, str) or not b:
0138 |                 return {"status": NOT_CERTIFIED, "reason": "INVALID_STATION_ID"}
0139 |             length = _fraction(raw_length)
0140 |             if a == b or length <= 0:
0141 |                 return {"status": NOT_CERTIFIED, "reason": "INVALID_EDGE_OWNERSHIP_INPUT"}
0142 |             edge_key = frozenset((a, b))
0143 |             if edge_key in edge_ids:
0144 |                 return {"status": NOT_CERTIFIED, "reason": "DUPLICATE_EDGE"}
0145 |             edge_ids.add(edge_key)
0146 |             for station in (a, b):
0147 |                 if station in station_edge:
0148 |                     return {"status": NOT_CERTIFIED, "reason": "STATION_ID_NOT_UNIQUE_TO_EDGE"}
0149 |                 station_edge[station] = length
0150 |             normalized_edges.append((a, b, length))
0151 | 
0152 |         pair_map = {}
0153 |         pair_participants = set()
0154 |         for i, j, raw_pieces in pairs:
0155 |             if not isinstance(i, str) or not i or not isinstance(j, str) or not j:
0156 |                 return {"status": NOT_CERTIFIED, "reason": "INVALID_STATION_ID"}
0157 |             if i == j or (i, j) in pair_map:
0158 |                 return {"status": NOT_CERTIFIED, "reason": "INVALID_OR_DUPLICATE_DIRECTED_PAIR"}
0159 |             pair_map[(i, j)] = tuple(raw_pieces)
0160 |             pair_participants.update((i, j))
0161 |         if any((j, i) not in pair_map for i, j in pair_map):
0162 |             return {"status": NOT_CERTIFIED, "reason": "MISSING_REVERSE_DIRECTED_PAIR"}
0163 | 
0164 |         edge_stations = set(station_edge)
0165 |         if not pair_participants.issubset(edge_stations):
0166 |             return {"status": NOT_CERTIFIED, "reason": "PAIR_STATION_MISSING_FROM_EDGE_DOMAIN"}
0167 |         nonparticipants = edge_stations - pair_participants
0168 |         missing = sorted(nonparticipants - set(external_stations))
0169 |         extra = sorted(set(external_stations) - nonparticipants)
0170 |         if missing:
0171 |             return {
0172 |                 "status": NOT_CERTIFIED,
0173 |                 "reason": MISSING_INPUT_REASON,
0174 |                 "missing_station_ids": missing,
0175 |             }
0176 |         if extra:
0177 |             return {"status": NOT_CERTIFIED, "reason": "UNEXPECTED_EXTERNAL_STATION_INPUT", "extra_station_ids": extra}
0178 |         fixed_external = {station: _fraction(value) for station, value in external_stations.items()}
0179 |         if any(value < 0 for value in fixed_external.values()):
0180 |             return {"status": NOT_CERTIFIED, "reason": "NEGATIVE_EXTERNAL_STATION_INPUT"}
0181 | 
0182 |         for (i, j), pieces in tuple(pair_map.items()):
0183 |             problem, normalized = _normalize_piece_cover(pieces, station_edge[j])
0184 |             if problem:
0185 |                 return {"status": NOT_CERTIFIED, "reason": problem, "pair": (i, j)}
0186 |             pair_map[(i, j)] = normalized
0187 | 
0188 |         station_ids = tuple(sorted(pair_participants))
0189 |         station_index = {station: index for index, station in enumerate(station_ids)}
0190 |         variable_count = len(station_ids) + 1
0191 |         delta_index = len(station_ids)
0192 | 
0193 |         base = []
0194 |         def add(coefficients, bound):
0195 |             row = [Fraction(0)] * variable_count
0196 |             for station, coefficient in coefficients.items():
0197 |                 if station == "__delta__":
0198 |                     row[delta_index] += _fraction(coefficient)
0199 |                 else:
0200 |                     row[station_index[station]] += _fraction(coefficient)
0201 |             base.append((tuple(row), _fraction(bound)))
0202 | 
0203 |         for station in station_ids:
0204 |             add({station: -1}, 0)
0205 |         add({"__delta__": -1}, 0)
0206 |         # f_ij >= 0 implies delta <= tau_i. These redundant rows make the
0207 |         # boundedness premise explicit in the reference LP.
0208 |         for station in station_ids:
0209 |             add({station: -1, "__delta__": 1}, 0)
0210 | 
0211 |         for a, b, length in normalized_edges:
0212 |             a_in, b_in = a in pair_participants, b in pair_participants
0213 |             if a_in and b_in:
0214 |                 add({a: 1, b: 1}, length)
0215 |             elif a_in:
0216 |                 if fixed_external[b] > length:
0217 |                     return {"status": BASE_INFEASIBLE, "reason": "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH"}
0218 |                 add({a: 1}, length - fixed_external[b])
0219 |             elif b_in:
0220 |                 if fixed_external[a] > length:
0221 |                     return {"status": BASE_INFEASIBLE, "reason": "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH"}
0222 |                 add({b: 1}, length - fixed_external[a])
0223 |             elif fixed_external[a] + fixed_external[b] > length:
0224 |                 return {
0225 |                     "status": BASE_INFEASIBLE,
0226 |                     "reason": "FIXED_NONPARTICIPANT_STATIONS_EXCEED_EDGE_LENGTH",
0227 |                     "assignment_count": 0,
0228 |                 }
0229 | 
0230 |         ordered_pairs = tuple(sorted(pair_map))
0231 |         assignment_count = prod(len(pair_map[key]) for key in ordered_pairs)
0232 |         if assignment_count > max_assignments:
0233 |             return {"status": NOT_CERTIFIED, "reason": "REFERENCE_ASSIGNMENT_LIMIT", "assignment_count": assignment_count}
0234 | 
0235 |         best_key = None
0236 |         best = None
0237 |         feasible_assignments = 0
0238 |         vertices_checked = 0
0239 |         piece_index_products = product(*(range(len(pair_map[key])) for key in ordered_pairs))
0240 |         for assignment_index, selected_piece_indices in enumerate(piece_index_products):
0241 |             selected_pieces = tuple(pair_map[key][index] for key, index in zip(ordered_pairs, selected_piece_indices))
0242 |             constraints = list(base)
0243 |             for (i, j), piece in zip(ordered_pairs, selected_pieces):
0244 |                 constraints.append((tuple(
0245 |                     -1 if k == station_index[j] else 0
0246 |                     for k in range(variable_count)
0247 |                 ), -piece.lower))
0248 |                 constraints.append((tuple(
0249 |                     1 if k == station_index[j] else 0
0250 |                     for k in range(variable_count)
0251 |                 ), piece.upper))
0252 |                 slack_row = [Fraction(0)] * variable_count
0253 |                 slack_row[station_index[i]] = -1
0254 |                 slack_row[station_index[j]] += piece.slope
0255 |                 slack_row[delta_index] = 1
0256 |                 constraints.append((tuple(slack_row), -piece.intercept))
0257 | 
0258 |             vertices = _enumerate_vertices(variable_count, constraints, max_combinations)
0259 |             vertices_checked += len(vertices)
0260 |             if not vertices:
0261 |                 continue
0262 |             feasible_assignments += 1
0263 |             for point in vertices:
0264 |                 station_values = {station: point[station_index[station]] for station in station_ids}
0265 |                 delta = point[delta_index]
0266 |                 total_trim = sum(station_values.values(), Fraction(0))
0267 |                 lex_vector = tuple(station_values[station] for station in station_ids)
0268 |                 key = (delta, -total_trim, tuple(-value for value in lex_vector), -assignment_index)
0269 |                 if best_key is None or key > best_key:
0270 |                     best_key = key
0271 |                     combined = dict(fixed_external)
0272 |                     combined.update(station_values)
0273 |                     best = {
0274 |                         "delta": delta,
0275 |                         "station_values": combined,
0276 |                         "pair_station_values": station_values,
0277 |                         "selected_piece_indices": {
0278 |                             pair: index for pair, index in zip(ordered_pairs, selected_piece_indices)
0279 |                         },
0280 |                         "assignment_index": assignment_index,
0281 |                     }
0282 | 
0283 |     except (TypeError, ValueError, ZeroDivisionError, OverflowError) as error:
0284 |         return {"status": NOT_CERTIFIED, "reason": str(error)}
0285 | 
0286 |     if best is None:
0287 |         return {
0288 |             "status": STRICT_INFEASIBLE,
0289 |             "reason": "ALL_FINITE_PIECE_ASSIGNMENTS_INFEASIBLE",
0290 |             "assignment_count": assignment_count,
0291 |             "feasible_assignments": feasible_assignments,
0292 |             "vertices_checked": vertices_checked,
0293 |         }
0294 |     status = FEASIBLE if best["delta"] > 0 else STRICT_INFEASIBLE
0295 |     return {
0296 |         "status": status,
0297 |         "reason": "POSITIVE_CERTIFIED_RATIONAL_SLACK" if status == FEASIBLE else "MAXIMUM_SLACK_NOT_POSITIVE",
0298 |         **best,
0299 |         "pair_count": len(ordered_pairs),
0300 |         "pair_participant_ids": station_ids,
0301 |         "nonparticipant_ids": tuple(sorted(nonparticipants)),
0302 |         "assignment_count": assignment_count,
0303 |         "feasible_assignments": feasible_assignments,
0304 |         "vertices_checked": vertices_checked,
0305 |     }
```

## Canonical source: .github/scripts/test_adr006_epc_coupled_reference_solver.py
SHA-256: 263b6fbe3bdec33b576517be699040d54f7a1269431508c0fa3847c5e2d80f59
Line count: 193

```python
0001 | """Exact tests for the finite rational coupled EPC reference solver."""
0002 | import unittest
0003 | from fractions import Fraction as F
0004 | 
0005 | from adr006_epc_active_piece_oracle import enumerate_active_pieces
0006 | from adr006_epc_coupled_reference_solver import (
0007 |     BASE_INFEASIBLE,
0008 |     EMPTY_PAIR_BYPASS,
0009 |     FEASIBLE,
0010 |     NOT_CERTIFIED,
0011 |     STRICT_INFEASIBLE,
0012 |     solve_coupled_reference,
0013 | )
0014 | 
0015 | 
0016 | class CoupledReferenceSolverTests(unittest.TestCase):
0017 |     def test_empty_pair_set_bypasses_optimizer(self):
0018 |         result = solve_coupled_reference((), (), {})
0019 |         self.assertEqual(result["status"], EMPTY_PAIR_BYPASS)
0020 | 
0021 |     def test_missing_nonparticipant_station_input_is_not_certified(self):
0022 |         pieces = enumerate_active_pieces(
0023 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0024 |         )
0025 |         pairs = (("a", "b", pieces), ("b", "a", pieces))
0026 |         result = solve_coupled_reference(
0027 |             pairs, (("a", "u", F(1)), ("b", "v", F(1))), {"v": F(0)}
0028 |         )
0029 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0030 |         self.assertEqual(result["reason"], "EPC_NONPARTICIPANT_STATION_INPUT_MISSING")
0031 |         self.assertEqual(result["missing_station_ids"], ["u"])
0032 | 
0033 |     def test_antiparallel_pair_with_fixed_external_station_has_exact_delta(self):
0034 |         pieces = enumerate_active_pieces(
0035 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0036 |         )
0037 |         pairs = (("a", "b", pieces), ("b", "a", pieces))
0038 |         result = solve_coupled_reference(
0039 |             pairs,
0040 |             (("a", "u", F(1)), ("b", "v", F(1))),
0041 |             {"u": F(3, 4), "v": F(0)},
0042 |         )
0043 |         self.assertEqual(result["status"], FEASIBLE)
0044 |         self.assertEqual(result["delta"], F(1, 4))
0045 |         self.assertEqual(result["station_values"], {
0046 |             "a": F(1, 4), "b": F(1, 4), "u": F(3, 4), "v": F(0)
0047 |         })
0048 |         self.assertEqual(result["assignment_count"], 1)
0049 | 
0050 |     def test_empty_nonparticipant_set_needs_no_external_input(self):
0051 |         pieces = enumerate_active_pieces(
0052 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0053 |         )
0054 |         result = solve_coupled_reference(
0055 |             (("a", "b", pieces), ("b", "a", pieces)),
0056 |             (("a", "b", F(1)),),
0057 |             {},
0058 |         )
0059 |         self.assertEqual(result["status"], FEASIBLE)
0060 |         self.assertEqual(result["delta"], F(1, 2))
0061 |         self.assertEqual(result["nonparticipant_ids"], ())
0062 | 
0063 |     def test_nonparticipant_pair_over_edge_length_is_infeasible(self):
0064 |         pieces = enumerate_active_pieces(
0065 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0066 |         )
0067 |         pairs = (("a", "b", pieces), ("b", "a", pieces))
0068 |         edges = (("a", "u", F(1)), ("b", "v", F(1)), ("x", "y", F(1)))
0069 |         result = solve_coupled_reference(
0070 |             pairs, edges, {"u": F(0), "v": F(0), "x": F(3, 4), "y": F(1, 2)}
0071 |         )
0072 |         self.assertEqual(result["status"], BASE_INFEASIBLE)
0073 |         self.assertEqual(result["reason"], "FIXED_NONPARTICIPANT_STATIONS_EXCEED_EDGE_LENGTH")
0074 | 
0075 |     def test_external_station_exceeding_participant_edge_is_base_infeasible(self):
0076 |         pieces = enumerate_active_pieces(
0077 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0078 |         )
0079 |         result = solve_coupled_reference(
0080 |             (("a", "b", pieces), ("b", "a", pieces)),
0081 |             (("a", "u", F(1)), ("b", "v", F(1))),
0082 |             {"u": F(5, 4), "v": F(0)},
0083 |         )
0084 |         self.assertEqual(result["status"], BASE_INFEASIBLE)
0085 |         self.assertEqual(result["reason"], "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH")
0086 | 
0087 |     def test_float_external_station_input_is_not_certified(self):
0088 |         pieces = enumerate_active_pieces(
0089 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0090 |         )
0091 |         result = solve_coupled_reference(
0092 |             (("a", "b", pieces), ("b", "a", pieces)),
0093 |             (("a", "u", F(1)), ("b", "v", F(1))),
0094 |             {"u": 0.75, "v": F(0)},
0095 |         )
0096 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0097 | 
0098 |     def test_fixed_inputs_with_zero_maximum_are_strictly_infeasible(self):
0099 |         pieces = enumerate_active_pieces(
0100 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0101 |         )
0102 |         pairs = (("a", "b", pieces), ("b", "a", pieces))
0103 |         result = solve_coupled_reference(
0104 |             pairs,
0105 |             (("a", "u", F(1)), ("b", "v", F(1))),
0106 |             {"u": F(1), "v": F(0)},
0107 |         )
0108 |         self.assertEqual(result["status"], STRICT_INFEASIBLE)
0109 |         self.assertEqual(result["reason"], "MAXIMUM_SLACK_NOT_POSITIVE")
0110 |         self.assertEqual(result["delta"], F(0))
0111 | 
0112 |     def test_shared_station_multi_pair_constraints_have_exact_common_slack(self):
0113 |         h = F(1, 4)
0114 |         def pair(i, j, c, sigma):
0115 |             return (i, j, enumerate_active_pieces(c, sigma, h, h, h, h, F(1)))
0116 | 
0117 |         pairs = (
0118 |             pair("a", "b", F(0), F(1)),
0119 |             pair("b", "a", F(0), F(-1)),
0120 |             pair("a", "c", F(-1), F(0)),
0121 |             pair("c", "a", F(-1), F(0)),
0122 |             pair("b", "c", F(0), F(1)),
0123 |             pair("c", "b", F(0), F(-1)),
0124 |         )
0125 |         edges = (("a", "u", F(1)), ("b", "v", F(1)), ("c", "w", F(1)))
0126 |         result = solve_coupled_reference(
0127 |             pairs, edges, {"u": h, "v": h, "w": h}
0128 |         )
0129 |         self.assertEqual(result["status"], FEASIBLE)
0130 |         self.assertEqual(result["delta"], F(1, 2))
0131 |         self.assertEqual(result["pair_station_values"], {
0132 |             "a": F(3, 4), "b": F(3, 4), "c": F(3, 4)
0133 |         })
0134 |         self.assertEqual(result["assignment_count"], 1)
0135 | 
0136 |     def test_multi_piece_cartesian_assignments_are_exhausted(self):
0137 |         c, sigma = F(493, 565), F(276, 565)
0138 |         hir, hil, hjr, hjl = F(3, 97), F(2, 27), F(3, 100), F(1, 71)
0139 |         forward = enumerate_active_pieces(c, sigma, hir, hil, hjr, hjl, F(1))
0140 |         reverse = enumerate_active_pieces(c, -sigma, hjr, hjl, hir, hil, F(1))
0141 |         self.assertEqual(len(forward), 2)
0142 |         self.assertEqual(len(reverse), 3)
0143 |         result = solve_coupled_reference(
0144 |             (("a", "b", forward), ("b", "a", reverse)),
0145 |             (("a", "u", F(1)), ("b", "v", F(1))),
0146 |             {"u": F(0), "v": F(0)},
0147 |         )
0148 |         self.assertEqual(result["assignment_count"], 6)
0149 |         self.assertGreater(result["feasible_assignments"], 0)
0150 |         self.assertEqual(result["status"], FEASIBLE)
0151 | 
0152 |     def test_assignment_limit_returns_not_certified(self):
0153 |         c, sigma = F(493, 565), F(276, 565)
0154 |         forward = enumerate_active_pieces(c, sigma, F(3, 97), F(2, 27), F(3, 100), F(1, 71), F(1))
0155 |         reverse = enumerate_active_pieces(c, -sigma, F(3, 100), F(1, 71), F(3, 97), F(2, 27), F(1))
0156 |         result = solve_coupled_reference(
0157 |             (("a", "b", forward), ("b", "a", reverse)),
0158 |             (("a", "u", F(1)), ("b", "v", F(1))),
0159 |             {"u": F(0), "v": F(0)},
0160 |             max_assignments=1,
0161 |         )
0162 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0163 |         self.assertEqual(result["reason"], "REFERENCE_ASSIGNMENT_LIMIT")
0164 | 
0165 |     def test_vertex_combination_limit_returns_not_certified(self):
0166 |         c, sigma = F(493, 565), F(276, 565)
0167 |         forward = enumerate_active_pieces(c, sigma, F(3, 97), F(2, 27), F(3, 100), F(1, 71), F(1))
0168 |         reverse = enumerate_active_pieces(c, -sigma, F(3, 100), F(1, 71), F(3, 97), F(2, 27), F(1))
0169 |         result = solve_coupled_reference(
0170 |             (("a", "b", forward), ("b", "a", reverse)),
0171 |             (("a", "u", F(1)), ("b", "v", F(1))),
0172 |             {"u": F(0), "v": F(0)},
0173 |             max_combinations=1,
0174 |         )
0175 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0176 |         self.assertEqual(result["reason"], "REFERENCE_VERTEX_ENUMERATION_LIMIT")
0177 | 
0178 |     def test_incomplete_piece_cover_returns_not_certified(self):
0179 |         pieces = enumerate_active_pieces(
0180 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0181 |         )
0182 |         broken = (type(pieces[0])(F(0), F(1, 2), pieces[0].intercept, pieces[0].slope, pieces[0].active_basis),)
0183 |         result = solve_coupled_reference(
0184 |             (("a", "b", broken), ("b", "a", pieces)),
0185 |             (("a", "u", F(1)), ("b", "v", F(1))),
0186 |             {"u": F(0), "v": F(0)},
0187 |         )
0188 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0189 |         self.assertEqual(result["reason"], "PAIRWISE_PIECES_DO_NOT_COVER_STATION_DOMAIN")
0190 | 
0191 | 
0192 | if __name__ == "__main__":
0193 |     unittest.main()
```