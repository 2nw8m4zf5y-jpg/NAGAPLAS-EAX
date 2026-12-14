# ADR-006 Rev 2.6.2 — Coupled reference solver source snapshot

**Purpose:** exact read-only source transmission for independent review.  
**Canonical branch:** `engineering/adr006-candidate-contract-20261212`  
**Pre-fix baseline commit:** 65d1af738244f0675a094b199f937eb78f56d682  
**No source PART files or product implementation are changed.**

## Canonical source: `.github/scripts/adr006_epc_coupled_reference_solver.py`

SHA-256: 985759559d0e457b1680291b4689e274c94fc524f2a31482aa6d0aae11d05d40  
Line count: 306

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
0028 |     # Normalize integer coefficients before division: Python int/int uses
0029 |     # binary float division, which would silently break exact-rational LP math.
0030 |     augmented = [
0031 |         [_fraction(value) for value in row] + [_fraction(rhs[i])]
0032 |         for i, row in enumerate(matrix)
0033 |     ]
0034 |     for col in range(n):
0035 |         pivot = next((r for r in range(col, n) if augmented[r][col] != 0), None)
0036 |         if pivot is None:
0037 |             return None
0038 |         augmented[col], augmented[pivot] = augmented[pivot], augmented[col]
0039 |         divisor = augmented[col][col]
0040 |         augmented[col] = [value / divisor for value in augmented[col]]
0041 |         for row in range(n):
0042 |             if row == col:
0043 |                 continue
0044 |             factor = augmented[row][col]
0045 |             if factor:
0046 |                 augmented[row] = [
0047 |                     augmented[row][j] - factor * augmented[col][j]
0048 |                     for j in range(n + 1)
0049 |                 ]
0050 |     return tuple(augmented[i][-1] for i in range(n))
0051 | 
0052 | 
0053 | def _enumerate_vertices(variable_count, inequalities, max_combinations):
0054 |     combination_count = comb(len(inequalities), variable_count)
0055 |     if combination_count > max_combinations:
0056 |         raise OverflowError("REFERENCE_VERTEX_ENUMERATION_LIMIT")
0057 |     vertices = set()
0058 |     for active in combinations(range(len(inequalities)), variable_count):
0059 |         point = _solve_square(
0060 |             [inequalities[i][0] for i in active],
0061 |             [inequalities[i][1] for i in active],
0062 |         )
0063 |         if point is None:
0064 |             continue
0065 |         if all(
0066 |             sum(a * x for a, x in zip(row, point)) <= bound
0067 |             for row, bound in inequalities
0068 |         ):
0069 |             vertices.add(point)
0070 |     return vertices
0071 | 
0072 | 
0073 | @dataclass(frozen=True)
0074 | class _Piece:
0075 |     lower: Fraction
0076 |     upper: Fraction
0077 |     intercept: Fraction
0078 |     slope: Fraction
0079 | 
0080 | 
0081 | def _piece_value(piece, x):
0082 |     return piece.intercept + piece.slope * x
0083 | 
0084 | 
0085 | def _normalize_piece_cover(pieces, station_length):
0086 |     if not pieces:
0087 |         return "EMPTY_PAIRWISE_PIECE_LIST", ()
0088 |     try:
0089 |         normalized = tuple(_Piece(
0090 |             _fraction(piece.lower), _fraction(piece.upper),
0091 |             _fraction(piece.intercept), _fraction(piece.slope),
0092 |         ) for piece in pieces)
0093 |     except (AttributeError, TypeError):
0094 |         return "INVALID_PAIRWISE_PIECE", ()
0095 |     ordered = tuple(sorted(normalized, key=lambda p: (p.lower, p.upper, p.slope, p.intercept)))
0096 |     if ordered[0].lower != 0 or ordered[-1].upper != station_length:
0097 |         return "PAIRWISE_PIECES_DO_NOT_COVER_STATION_DOMAIN", ()
0098 |     for piece in ordered:
0099 |         if piece.lower > piece.upper or piece.lower < 0 or piece.upper > station_length:
0100 |             return "INVALID_PAIRWISE_PIECE_INTERVAL", ()
0101 |         if piece.slope < 0:
0102 |             return "PAIRWISE_FUNCTION_NOT_NONDECREASING", ()
0103 |         if _piece_value(piece, piece.lower) < 0 or _piece_value(piece, piece.upper) < 0:
0104 |             return "PAIRWISE_FUNCTION_NEGATIVE", ()
0105 |     for left, right in zip(ordered, ordered[1:]):
0106 |         if left.upper != right.lower:
0107 |             return "PAIRWISE_PIECE_GAP_OR_OVERLAP", ()
0108 |         if _piece_value(left, left.upper) != _piece_value(right, right.lower):
0109 |             return "PAIRWISE_PIECE_DISCONTINUITY", ()
0110 |     return None, ordered
0111 | 
0112 | 
0113 | def solve_coupled_reference(pairs, edges, external_stations,
0114 |                             max_assignments=10000, max_combinations=250000):
0115 |     """Solve a small exact-rational coupled EPC instance.
0116 | 
0117 |     pairs: iterable of (i_id, j_id, tuple[AffinePiece, ...]); both directions
0118 |            of every unordered eligible pair are required.
0119 |     edges: iterable of (endpoint_a_id, endpoint_b_id, positive_length).
0120 |     external_stations: exact fixed values for every edge station not in I_P.
0121 | 
0122 |     Missing nonparticipant inputs, invalid piece coverage, non-rational values,
0123 |     or search caps return NOT CERTIFIED. Exhaustive empty/zero-slack results
0124 |     return STRICT_SUFFICIENT_SYSTEM_INFEASIBLE.
0125 |     """
0126 |     try:
0127 |         pairs = tuple(pairs or ())
0128 |         edges = tuple(edges or ())
0129 |         external_stations = dict(external_stations or {})
0130 |     except (TypeError, ValueError):
0131 |         return {"status": NOT_CERTIFIED, "reason": "INVALID_SOLVER_INPUT_CONTAINER"}
0132 |     if not pairs:
0133 |         return {"status": EMPTY_PAIR_BYPASS, "reason": "P_EMPTY", "assignment_count": 0}
0134 |     if not edges:
0135 |         return {"status": NOT_CERTIFIED, "reason": "EDGE_OWNERSHIP_DOMAIN_MISSING"}
0136 | 
0137 |     try:
0138 |         normalized_edges = []
0139 |         station_edge = {}
0140 |         edge_ids = set()
0141 |         for a, b, raw_length in edges:
0142 |             if not isinstance(a, str) or not a or not isinstance(b, str) or not b:
0143 |                 return {"status": NOT_CERTIFIED, "reason": "INVALID_STATION_ID"}
0144 |             length = _fraction(raw_length)
0145 |             if a == b or length <= 0:
0146 |                 return {"status": NOT_CERTIFIED, "reason": "INVALID_EDGE_OWNERSHIP_INPUT"}
0147 |             edge_key = frozenset((a, b))
0148 |             if edge_key in edge_ids:
0149 |                 return {"status": NOT_CERTIFIED, "reason": "DUPLICATE_EDGE"}
0150 |             edge_ids.add(edge_key)
0151 |             for station in (a, b):
0152 |                 if station in station_edge:
0153 |                     return {"status": NOT_CERTIFIED, "reason": "STATION_ID_NOT_UNIQUE_TO_EDGE"}
0154 |                 station_edge[station] = length
0155 |             normalized_edges.append((a, b, length))
0156 | 
0157 |         pair_map = {}
0158 |         pair_participants = set()
0159 |         for i, j, raw_pieces in pairs:
0160 |             if not isinstance(i, str) or not i or not isinstance(j, str) or not j:
0161 |                 return {"status": NOT_CERTIFIED, "reason": "INVALID_STATION_ID"}
0162 |             if i == j or (i, j) in pair_map:
0163 |                 return {"status": NOT_CERTIFIED, "reason": "INVALID_OR_DUPLICATE_DIRECTED_PAIR"}
0164 |             pair_map[(i, j)] = tuple(raw_pieces)
0165 |             pair_participants.update((i, j))
0166 |         if any((j, i) not in pair_map for i, j in pair_map):
0167 |             return {"status": NOT_CERTIFIED, "reason": "MISSING_REVERSE_DIRECTED_PAIR"}
0168 | 
0169 |         edge_stations = set(station_edge)
0170 |         if not pair_participants.issubset(edge_stations):
0171 |             return {"status": NOT_CERTIFIED, "reason": "PAIR_STATION_MISSING_FROM_EDGE_DOMAIN"}
0172 |         nonparticipants = edge_stations - pair_participants
0173 |         missing = sorted(nonparticipants - set(external_stations))
0174 |         extra = sorted(set(external_stations) - nonparticipants)
0175 |         if missing:
0176 |             return {
0177 |                 "status": NOT_CERTIFIED,
0178 |                 "reason": MISSING_INPUT_REASON,
0179 |                 "missing_station_ids": missing,
0180 |             }
0181 |         if extra:
0182 |             return {"status": NOT_CERTIFIED, "reason": "UNEXPECTED_EXTERNAL_STATION_INPUT", "extra_station_ids": extra}
0183 |         fixed_external = {station: _fraction(value) for station, value in external_stations.items()}
0184 |         if any(value < 0 for value in fixed_external.values()):
0185 |             return {"status": NOT_CERTIFIED, "reason": "NEGATIVE_EXTERNAL_STATION_INPUT"}
0186 | 
0187 |         for (i, j), pieces in tuple(pair_map.items()):
0188 |             problem, normalized = _normalize_piece_cover(pieces, station_edge[j])
0189 |             if problem:
0190 |                 return {"status": NOT_CERTIFIED, "reason": problem, "pair": (i, j)}
0191 |             pair_map[(i, j)] = normalized
0192 | 
0193 |         station_ids = tuple(sorted(pair_participants))
0194 |         station_index = {station: index for index, station in enumerate(station_ids)}
0195 |         variable_count = len(station_ids) + 1
0196 |         delta_index = len(station_ids)
0197 | 
0198 |         base = []
0199 |         def add(coefficients, bound, delta_coefficient=0):
0200 |             row = [Fraction(0)] * variable_count
0201 |             for station, coefficient in coefficients.items():
0202 |                 row[station_index[station]] += _fraction(coefficient)
0203 |             row[delta_index] += _fraction(delta_coefficient)
0204 |             base.append((tuple(row), _fraction(bound)))
0205 | 
0206 |         for station in station_ids:
0207 |             add({station: -1}, 0)
0208 |         add({}, 0, delta_coefficient=-1)
0209 |         # f_ij >= 0 implies delta <= tau_i. These redundant rows make the
0210 |         # boundedness premise explicit in the reference LP.
0211 |         for station in station_ids:
0212 |             add({station: -1}, 0, delta_coefficient=1)
0213 | 
0214 |         for a, b, length in normalized_edges:
0215 |             a_in, b_in = a in pair_participants, b in pair_participants
0216 |             if a_in and b_in:
0217 |                 add({a: 1, b: 1}, length)
0218 |             elif a_in:
0219 |                 if fixed_external[b] > length:
0220 |                     return {"status": BASE_INFEASIBLE, "reason": "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH"}
0221 |                 add({a: 1}, length - fixed_external[b])
0222 |             elif b_in:
0223 |                 if fixed_external[a] > length:
0224 |                     return {"status": BASE_INFEASIBLE, "reason": "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH"}
0225 |                 add({b: 1}, length - fixed_external[a])
0226 |             elif fixed_external[a] + fixed_external[b] > length:
0227 |                 return {
0228 |                     "status": BASE_INFEASIBLE,
0229 |                     "reason": "FIXED_NONPARTICIPANT_STATIONS_EXCEED_EDGE_LENGTH",
0230 |                     "assignment_count": 0,
0231 |                 }
0232 | 
0233 |         ordered_pairs = tuple(sorted(pair_map))
0234 |         assignment_count = prod(len(pair_map[key]) for key in ordered_pairs)
0235 |         if assignment_count > max_assignments:
0236 |             return {"status": NOT_CERTIFIED, "reason": "REFERENCE_ASSIGNMENT_LIMIT", "assignment_count": assignment_count}
0237 | 
0238 |         best_key = None
0239 |         best = None
0240 |         feasible_assignments = 0
0241 |         vertices_checked = 0
0242 |         piece_index_products = product(*(range(len(pair_map[key])) for key in ordered_pairs))
0243 |         for assignment_index, selected_piece_indices in enumerate(piece_index_products):
0244 |             selected_pieces = tuple(pair_map[key][index] for key, index in zip(ordered_pairs, selected_piece_indices))
0245 |             constraints = list(base)
0246 |             for (i, j), piece in zip(ordered_pairs, selected_pieces):
0247 |                 lower_row = [Fraction(0)] * variable_count
0248 |                 lower_row[station_index[j]] = -1
0249 |                 constraints.append((tuple(lower_row), -piece.lower))
0250 |                 upper_row = [Fraction(0)] * variable_count
0251 |                 upper_row[station_index[j]] = 1
0252 |                 constraints.append((tuple(upper_row), piece.upper))
0253 |                 slack_row = [Fraction(0)] * variable_count
0254 |                 slack_row[station_index[i]] = -1
0255 |                 slack_row[station_index[j]] += piece.slope
0256 |                 slack_row[delta_index] = 1
0257 |                 constraints.append((tuple(slack_row), -piece.intercept))
0258 | 
0259 |             vertices = _enumerate_vertices(variable_count, constraints, max_combinations)
0260 |             vertices_checked += len(vertices)
0261 |             if not vertices:
0262 |                 continue
0263 |             feasible_assignments += 1
0264 |             for point in vertices:
0265 |                 station_values = {station: point[station_index[station]] for station in station_ids}
0266 |                 delta = point[delta_index]
0267 |                 total_trim = sum(station_values.values(), Fraction(0))
0268 |                 lex_vector = tuple(station_values[station] for station in station_ids)
0269 |                 key = (delta, -total_trim, tuple(-value for value in lex_vector), -assignment_index)
0270 |                 if best_key is None or key > best_key:
0271 |                     best_key = key
0272 |                     combined = dict(fixed_external)
0273 |                     combined.update(station_values)
0274 |                     best = {
0275 |                         "delta": delta,
0276 |                         "station_values": combined,
0277 |                         "pair_station_values": station_values,
0278 |                         "selected_piece_indices": {
0279 |                             pair: index for pair, index in zip(ordered_pairs, selected_piece_indices)
0280 |                         },
0281 |                         "assignment_index": assignment_index,
0282 |                     }
0283 | 
0284 |     except (TypeError, ValueError, ZeroDivisionError, OverflowError) as error:
0285 |         return {"status": NOT_CERTIFIED, "reason": str(error)}
0286 | 
0287 |     if best is None:
0288 |         return {
0289 |             "status": STRICT_INFEASIBLE,
0290 |             "reason": "ALL_FINITE_PIECE_ASSIGNMENTS_INFEASIBLE",
0291 |             "assignment_count": assignment_count,
0292 |             "feasible_assignments": feasible_assignments,
0293 |             "vertices_checked": vertices_checked,
0294 |         }
0295 |     status = FEASIBLE if best["delta"] > 0 else STRICT_INFEASIBLE
0296 |     return {
0297 |         "status": status,
0298 |         "reason": "POSITIVE_CERTIFIED_RATIONAL_SLACK" if status == FEASIBLE else "MAXIMUM_SLACK_NOT_POSITIVE",
0299 |         **best,
0300 |         "pair_count": len(ordered_pairs),
0301 |         "pair_participant_ids": station_ids,
0302 |         "nonparticipant_ids": tuple(sorted(nonparticipants)),
0303 |         "assignment_count": assignment_count,
0304 |         "feasible_assignments": feasible_assignments,
0305 |         "vertices_checked": vertices_checked,
0306 |     }
```

## Canonical tests: `.github/scripts/test_adr006_epc_coupled_reference_solver.py`

SHA-256: 502f7db77f46cc1b55103fdda84cb734147b6ee26c2e0060d12ddfbcb27e3452  
Line count: 321

```python
0001 | """Exact tests for the finite rational coupled EPC reference solver."""
0002 | import unittest
0003 | from fractions import Fraction as F
0004 | from itertools import combinations
0005 | from random import Random
0006 | from types import SimpleNamespace
0007 | 
0008 | from adr006_epc_active_piece_oracle import enumerate_active_pieces
0009 | from adr006_epc_coupled_reference_solver import (
0010 |     BASE_INFEASIBLE,
0011 |     EMPTY_PAIR_BYPASS,
0012 |     FEASIBLE,
0013 |     NOT_CERTIFIED,
0014 |     STRICT_INFEASIBLE,
0015 |     solve_coupled_reference,
0016 | )
0017 | 
0018 | 
0019 | def _det3(matrix):
0020 |     return (
0021 |         matrix[0][0] * (matrix[1][1] * matrix[2][2] - matrix[1][2] * matrix[2][1])
0022 |         - matrix[0][1] * (matrix[1][0] * matrix[2][2] - matrix[1][2] * matrix[2][0])
0023 |         + matrix[0][2] * (matrix[1][0] * matrix[2][1] - matrix[1][1] * matrix[2][0])
0024 |     )
0025 | 
0026 | 
0027 | def _cramers_vertex(matrix, rhs):
0028 |     determinant = _det3(matrix)
0029 |     if determinant == 0:
0030 |         return None
0031 |     result = []
0032 |     for column in range(3):
0033 |         replaced = [list(row) for row in matrix]
0034 |         for row in range(3):
0035 |             replaced[row][column] = rhs[row]
0036 |         result.append(_det3(replaced) / determinant)
0037 |     return tuple(result)
0038 | 
0039 | 
0040 | def _independent_three_variable_vertices(inequalities):
0041 |     vertices = set()
0042 |     for active in combinations(range(len(inequalities)), 3):
0043 |         matrix = [inequalities[index][0] for index in active]
0044 |         rhs = [inequalities[index][1] for index in active]
0045 |         point = _cramers_vertex(matrix, rhs)
0046 |         if point is None:
0047 |             continue
0048 |         if all(
0049 |             sum(coefficient * value for coefficient, value in zip(row, point)) <= bound
0050 |             for row, bound in inequalities
0051 |         ):
0052 |             vertices.add(point)
0053 |     return vertices
0054 | 
0055 | 
0056 | class CoupledReferenceSolverTests(unittest.TestCase):
0057 |     def test_empty_pair_set_bypasses_optimizer(self):
0058 |         result = solve_coupled_reference((), (), {})
0059 |         self.assertEqual(result["status"], EMPTY_PAIR_BYPASS)
0060 | 
0061 |     def test_missing_nonparticipant_station_input_is_not_certified(self):
0062 |         pieces = enumerate_active_pieces(
0063 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0064 |         )
0065 |         pairs = (("a", "b", pieces), ("b", "a", pieces))
0066 |         result = solve_coupled_reference(
0067 |             pairs, (("a", "u", F(1)), ("b", "v", F(1))), {"v": F(0)}
0068 |         )
0069 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0070 |         self.assertEqual(result["reason"], "EPC_NONPARTICIPANT_STATION_INPUT_MISSING")
0071 |         self.assertEqual(result["missing_station_ids"], ["u"])
0072 | 
0073 |     def test_antiparallel_pair_with_fixed_external_station_has_exact_delta(self):
0074 |         pieces = enumerate_active_pieces(
0075 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0076 |         )
0077 |         pairs = (("a", "b", pieces), ("b", "a", pieces))
0078 |         result = solve_coupled_reference(
0079 |             pairs,
0080 |             (("a", "u", F(1)), ("b", "v", F(1))),
0081 |             {"u": F(3, 4), "v": F(0)},
0082 |         )
0083 |         self.assertEqual(result["status"], FEASIBLE)
0084 |         self.assertEqual(result["delta"], F(1, 4))
0085 |         self.assertEqual(result["station_values"], {
0086 |             "a": F(1, 4), "b": F(1, 4), "u": F(3, 4), "v": F(0)
0087 |         })
0088 |         self.assertEqual(result["assignment_count"], 1)
0089 | 
0090 |     def test_station_id_cannot_collide_with_internal_delta_slot(self):
0091 |         pieces = enumerate_active_pieces(
0092 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0093 |         )
0094 |         result = solve_coupled_reference(
0095 |             (("__delta__", "b", pieces), ("b", "__delta__", pieces)),
0096 |             (("__delta__", "u", F(1)), ("b", "v", F(1))),
0097 |             {"u": F(3, 4), "v": F(0)},
0098 |         )
0099 |         self.assertEqual(result["status"], FEASIBLE)
0100 |         self.assertEqual(result["delta"], F(1, 4))
0101 |         self.assertEqual(result["pair_station_values"]["__delta__"], F(1, 4))
0102 | 
0103 |     def test_integer_constraint_rows_preserve_exact_fraction_optimum(self):
0104 |         pieces_ab = (SimpleNamespace(
0105 |             lower=F(0), upper=F(1), intercept=F(0), slope=F(1, 2)
0106 |         ),)
0107 |         pieces_ba = (SimpleNamespace(
0108 |             lower=F(0), upper=F(1), intercept=F(0), slope=F(3, 4)
0109 |         ),)
0110 |         result = solve_coupled_reference(
0111 |             (("a", "b", pieces_ab), ("b", "a", pieces_ba)),
0112 |             (("a", "u", F(1)), ("b", "v", F(1))),
0113 |             {"u": F(0), "v": F(3, 4)},
0114 |         )
0115 |         self.assertEqual(result["status"], FEASIBLE)
0116 |         self.assertEqual(result["delta"], F(5, 56))
0117 |         self.assertEqual(result["pair_station_values"], {
0118 |             "a": F(3, 14), "b": F(1, 4)
0119 |         })
0120 |         self.assertIsInstance(result["delta"], F)
0121 |         self.assertTrue(all(isinstance(value, F) for value in result["pair_station_values"].values()))
0122 | 
0123 |     def test_random_two_station_lp_matches_independent_cramers_oracle(self):
0124 |         rng = Random(20261213)
0125 |         for case_index in range(100):
0126 |             u = F(rng.randrange(0, 5), 4)
0127 |             v = F(rng.randrange(0, 5), 4)
0128 |             c_ab = F(rng.randrange(0, 5), 4)
0129 |             s_ab = F(rng.randrange(0, 5), 4)
0130 |             c_ba = F(rng.randrange(0, 5), 4)
0131 |             s_ba = F(rng.randrange(0, 5), 4)
0132 |             pieces_ab = (SimpleNamespace(
0133 |                 lower=F(0), upper=F(1), intercept=c_ab, slope=s_ab
0134 |             ),)
0135 |             pieces_ba = (SimpleNamespace(
0136 |                 lower=F(0), upper=F(1), intercept=c_ba, slope=s_ba
0137 |             ),)
0138 |             result = solve_coupled_reference(
0139 |                 (("a", "b", pieces_ab), ("b", "a", pieces_ba)),
0140 |                 (("a", "u", F(1)), ("b", "v", F(1))),
0141 |                 {"u": u, "v": v},
0142 |             )
0143 |             inequalities = [
0144 |                 ((F(-1), F(0), F(0)), F(0)),
0145 |                 ((F(0), F(-1), F(0)), F(0)),
0146 |                 ((F(0), F(0), F(-1)), F(0)),
0147 |                 ((F(-1), F(0), F(1)), F(0)),
0148 |                 ((F(0), F(-1), F(1)), F(0)),
0149 |                 ((F(1), F(0), F(0)), F(1) - u),
0150 |                 ((F(0), F(1), F(0)), F(1) - v),
0151 |                 ((F(0), F(-1), F(0)), F(0)),
0152 |                 ((F(0), F(1), F(0)), F(1)),
0153 |                 ((F(-1), F(0), F(0)), F(0)),
0154 |                 ((F(1), F(0), F(0)), F(1)),
0155 |                 ((F(-1), s_ab, F(1)), -c_ab),
0156 |                 ((s_ba, F(-1), F(1)), -c_ba),
0157 |             ]
0158 |             vertices = _independent_three_variable_vertices(inequalities)
0159 |             if not vertices:
0160 |                 self.assertEqual(result["status"], STRICT_INFEASIBLE, case_index)
0161 |                 self.assertEqual(result["feasible_assignments"], 0, case_index)
0162 |                 continue
0163 |             oracle = max(
0164 |                 vertices,
0165 |                 key=lambda point: (point[2], -(point[0] + point[1]), -point[0], -point[1]),
0166 |             )
0167 |             expected_status = FEASIBLE if oracle[2] > 0 else STRICT_INFEASIBLE
0168 |             self.assertEqual(result["status"], expected_status, case_index)
0169 |             self.assertEqual(result["delta"], oracle[2], case_index)
0170 |             self.assertEqual(result["pair_station_values"], {
0171 |                 "a": oracle[0], "b": oracle[1]
0172 |             }, case_index)
0173 |             self.assertIsInstance(result["delta"], F, case_index)
0174 |             self.assertTrue(all(
0175 |                 isinstance(value, F) for value in result["pair_station_values"].values()
0176 |             ), case_index)
0177 | 
0178 |     def test_empty_nonparticipant_set_needs_no_external_input(self):
0179 |         pieces = enumerate_active_pieces(
0180 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0181 |         )
0182 |         result = solve_coupled_reference(
0183 |             (("a", "b", pieces), ("b", "a", pieces)),
0184 |             (("a", "b", F(1)),),
0185 |             {},
0186 |         )
0187 |         self.assertEqual(result["status"], FEASIBLE)
0188 |         self.assertEqual(result["delta"], F(1, 2))
0189 |         self.assertEqual(result["nonparticipant_ids"], ())
0190 | 
0191 |     def test_nonparticipant_pair_over_edge_length_is_infeasible(self):
0192 |         pieces = enumerate_active_pieces(
0193 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0194 |         )
0195 |         pairs = (("a", "b", pieces), ("b", "a", pieces))
0196 |         edges = (("a", "u", F(1)), ("b", "v", F(1)), ("x", "y", F(1)))
0197 |         result = solve_coupled_reference(
0198 |             pairs, edges, {"u": F(0), "v": F(0), "x": F(3, 4), "y": F(1, 2)}
0199 |         )
0200 |         self.assertEqual(result["status"], BASE_INFEASIBLE)
0201 |         self.assertEqual(result["reason"], "FIXED_NONPARTICIPANT_STATIONS_EXCEED_EDGE_LENGTH")
0202 | 
0203 |     def test_external_station_exceeding_participant_edge_is_base_infeasible(self):
0204 |         pieces = enumerate_active_pieces(
0205 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0206 |         )
0207 |         result = solve_coupled_reference(
0208 |             (("a", "b", pieces), ("b", "a", pieces)),
0209 |             (("a", "u", F(1)), ("b", "v", F(1))),
0210 |             {"u": F(5, 4), "v": F(0)},
0211 |         )
0212 |         self.assertEqual(result["status"], BASE_INFEASIBLE)
0213 |         self.assertEqual(result["reason"], "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH")
0214 | 
0215 |     def test_fixed_inputs_with_zero_maximum_are_strictly_infeasible(self):
0216 |         pieces = enumerate_active_pieces(
0217 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0218 |         )
0219 |         pairs = (("a", "b", pieces), ("b", "a", pieces))
0220 |         result = solve_coupled_reference(
0221 |             pairs,
0222 |             (("a", "u", F(1)), ("b", "v", F(1))),
0223 |             {"u": F(1), "v": F(0)},
0224 |         )
0225 |         self.assertEqual(result["status"], STRICT_INFEASIBLE)
0226 |         self.assertEqual(result["reason"], "MAXIMUM_SLACK_NOT_POSITIVE")
0227 |         self.assertEqual(result["delta"], F(0))
0228 | 
0229 |     def test_float_external_station_input_is_not_certified(self):
0230 |         pieces = enumerate_active_pieces(
0231 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0232 |         )
0233 |         result = solve_coupled_reference(
0234 |             (("a", "b", pieces), ("b", "a", pieces)),
0235 |             (("a", "u", F(1)), ("b", "v", F(1))),
0236 |             {"u": 0.75, "v": F(0)},
0237 |         )
0238 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0239 | 
0240 |     def test_incomplete_piece_cover_returns_not_certified(self):
0241 |         pieces = enumerate_active_pieces(
0242 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0243 |         )
0244 |         broken = (type(pieces[0])(F(0), F(1, 2), pieces[0].intercept, pieces[0].slope, pieces[0].active_basis),)
0245 |         result = solve_coupled_reference(
0246 |             (("a", "b", broken), ("b", "a", pieces)),
0247 |             (("a", "u", F(1)), ("b", "v", F(1))),
0248 |             {"u": F(0), "v": F(0)},
0249 |         )
0250 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0251 |         self.assertEqual(result["reason"], "PAIRWISE_PIECES_DO_NOT_COVER_STATION_DOMAIN")
0252 | 
0253 |     def test_multi_piece_cartesian_assignments_are_exhausted(self):
0254 |         c, sigma = F(493, 565), F(276, 565)
0255 |         hir, hil, hjr, hjl = F(3, 97), F(2, 27), F(3, 100), F(1, 71)
0256 |         forward = enumerate_active_pieces(c, sigma, hir, hil, hjr, hjl, F(1))
0257 |         reverse = enumerate_active_pieces(c, -sigma, hjr, hjl, hir, hil, F(1))
0258 |         self.assertEqual(len(forward), 2)
0259 |         self.assertEqual(len(reverse), 3)
0260 |         result = solve_coupled_reference(
0261 |             (("a", "b", forward), ("b", "a", reverse)),
0262 |             (("a", "u", F(1)), ("b", "v", F(1))),
0263 |             {"u": F(0), "v": F(0)},
0264 |         )
0265 |         self.assertEqual(result["assignment_count"], 6)
0266 |         self.assertGreater(result["feasible_assignments"], 0)
0267 |         self.assertEqual(result["status"], FEASIBLE)
0268 | 
0269 |     def test_shared_station_multi_pair_constraints_have_exact_common_slack(self):
0270 |         h = F(1, 4)
0271 |         def pair(i, j, c, sigma):
0272 |             return (i, j, enumerate_active_pieces(c, sigma, h, h, h, h, F(1)))
0273 | 
0274 |         pairs = (
0275 |             pair("a", "b", F(0), F(1)),
0276 |             pair("b", "a", F(0), F(-1)),
0277 |             pair("a", "c", F(-1), F(0)),
0278 |             pair("c", "a", F(-1), F(0)),
0279 |             pair("b", "c", F(0), F(1)),
0280 |             pair("c", "b", F(0), F(-1)),
0281 |         )
0282 |         edges = (("a", "u", F(1)), ("b", "v", F(1)), ("c", "w", F(1)))
0283 |         result = solve_coupled_reference(
0284 |             pairs, edges, {"u": h, "v": h, "w": h}
0285 |         )
0286 |         self.assertEqual(result["status"], FEASIBLE)
0287 |         self.assertEqual(result["delta"], F(1, 2))
0288 |         self.assertEqual(result["pair_station_values"], {
0289 |             "a": F(3, 4), "b": F(3, 4), "c": F(3, 4)
0290 |         })
0291 |         self.assertEqual(result["assignment_count"], 1)
0292 | 
0293 |     def test_assignment_limit_returns_not_certified(self):
0294 |         c, sigma = F(493, 565), F(276, 565)
0295 |         forward = enumerate_active_pieces(c, sigma, F(3, 97), F(2, 27), F(3, 100), F(1, 71), F(1))
0296 |         reverse = enumerate_active_pieces(c, -sigma, F(3, 100), F(1, 71), F(3, 97), F(2, 27), F(1))
0297 |         result = solve_coupled_reference(
0298 |             (("a", "b", forward), ("b", "a", reverse)),
0299 |             (("a", "u", F(1)), ("b", "v", F(1))),
0300 |             {"u": F(0), "v": F(0)},
0301 |             max_assignments=1,
0302 |         )
0303 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0304 |         self.assertEqual(result["reason"], "REFERENCE_ASSIGNMENT_LIMIT")
0305 | 
0306 |     def test_vertex_combination_limit_returns_not_certified(self):
0307 |         c, sigma = F(493, 565), F(276, 565)
0308 |         forward = enumerate_active_pieces(c, sigma, F(3, 97), F(2, 27), F(3, 100), F(1, 71), F(1))
0309 |         reverse = enumerate_active_pieces(c, -sigma, F(3, 100), F(1, 71), F(3, 97), F(2, 27), F(1))
0310 |         result = solve_coupled_reference(
0311 |             (("a", "b", forward), ("b", "a", reverse)),
0312 |             (("a", "u", F(1)), ("b", "v", F(1))),
0313 |             {"u": F(0), "v": F(0)},
0314 |             max_combinations=1,
0315 |         )
0316 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0317 |         self.assertEqual(result["reason"], "REFERENCE_VERTEX_ENUMERATION_LIMIT")
0318 | 
0319 | 
0320 | if __name__ == "__main__":
0321 |     unittest.main()
```

## Review focus

- Confirm integer coefficient normalization before exact Gaussian elimination.
- Confirm EPC-021 expected optimum a=3/14, b=1/4, delta=5/56.
- Review the independent 100-fixture Cramer's-rule vertex oracle and its constraint construction.
- Recheck EPC-020 opaque station identifiers and the indexed delta coordinate.
- Distinguish research-oracle scope from production solver, algebraic directions, portable certificates, and owner-approved R-10/R-27 semantics.
