# ADR-006 Rev 2.6.3 — Coupled reference solver source snapshot

**Purpose:** exact read-only source transmission for independent review.  
**Canonical branch:** `engineering/adr006-candidate-contract-20261212`  
**Baseline commit:** 7c7051d71bfe0a1e8ac845dd9b585814f4ad147e  
**No source PART files or product implementation are changed.**

## Canonical source: `.github/scripts/adr006_epc_coupled_reference_solver.py`

SHA-256: f69a913e203d936f4e7f2af18af52c20347fd54c94d597a9ff9ed1701e14cf7a  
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

SHA-256: cd1fee63aad05fe0b3e2a0bf172506010c10ecbdc18c20b6e069d4e91538d1c1  
Line count: 427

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
0040 | 
0041 | def _det4(matrix):
0042 |     total = F(0)
0043 |     for column in range(4):
0044 |         minor = [row[:column] + row[column + 1:] for row in matrix[1:]]
0045 |         total += (F(-1) if column % 2 else F(1)) * matrix[0][column] * _det3(minor)
0046 |     return total
0047 | 
0048 | 
0049 | def _cramers_vertex4(matrix, rhs):
0050 |     determinant = _det4(matrix)
0051 |     if determinant == 0:
0052 |         return None
0053 |     result = []
0054 |     for column in range(4):
0055 |         replaced = [list(row) for row in matrix]
0056 |         for row in range(4):
0057 |             replaced[row][column] = rhs[row]
0058 |         result.append(_det4(replaced) / determinant)
0059 |     return tuple(result)
0060 | 
0061 | 
0062 | def _independent_four_variable_vertices(inequalities):
0063 |     vertices = set()
0064 |     for active in combinations(range(len(inequalities)), 4):
0065 |         matrix = [inequalities[index][0] for index in active]
0066 |         rhs = [inequalities[index][1] for index in active]
0067 |         point = _cramers_vertex4(matrix, rhs)
0068 |         if point is not None and all(
0069 |             sum(coefficient * value for coefficient, value in zip(row, point)) <= bound
0070 |             for row, bound in inequalities
0071 |         ):
0072 |             vertices.add(point)
0073 |     return vertices
0074 | 
0075 | 
0076 | def _independent_three_variable_vertices(inequalities):
0077 |     vertices = set()
0078 |     for active in combinations(range(len(inequalities)), 3):
0079 |         matrix = [inequalities[index][0] for index in active]
0080 |         rhs = [inequalities[index][1] for index in active]
0081 |         point = _cramers_vertex(matrix, rhs)
0082 |         if point is None:
0083 |             continue
0084 |         if all(
0085 |             sum(coefficient * value for coefficient, value in zip(row, point)) <= bound
0086 |             for row, bound in inequalities
0087 |         ):
0088 |             vertices.add(point)
0089 |     return vertices
0090 | 
0091 | 
0092 | class CoupledReferenceSolverTests(unittest.TestCase):
0093 |     def test_empty_pair_set_bypasses_optimizer(self):
0094 |         result = solve_coupled_reference((), (), {})
0095 |         self.assertEqual(result["status"], EMPTY_PAIR_BYPASS)
0096 | 
0097 |     def test_missing_nonparticipant_station_input_is_not_certified(self):
0098 |         pieces = enumerate_active_pieces(
0099 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0100 |         )
0101 |         pairs = (("a", "b", pieces), ("b", "a", pieces))
0102 |         result = solve_coupled_reference(
0103 |             pairs, (("a", "u", F(1)), ("b", "v", F(1))), {"v": F(0)}
0104 |         )
0105 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0106 |         self.assertEqual(result["reason"], "EPC_NONPARTICIPANT_STATION_INPUT_MISSING")
0107 |         self.assertEqual(result["missing_station_ids"], ["u"])
0108 | 
0109 |     def test_antiparallel_pair_with_fixed_external_station_has_exact_delta(self):
0110 |         pieces = enumerate_active_pieces(
0111 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0112 |         )
0113 |         pairs = (("a", "b", pieces), ("b", "a", pieces))
0114 |         result = solve_coupled_reference(
0115 |             pairs,
0116 |             (("a", "u", F(1)), ("b", "v", F(1))),
0117 |             {"u": F(3, 4), "v": F(0)},
0118 |         )
0119 |         self.assertEqual(result["status"], FEASIBLE)
0120 |         self.assertEqual(result["delta"], F(1, 4))
0121 |         self.assertEqual(result["station_values"], {
0122 |             "a": F(1, 4), "b": F(1, 4), "u": F(3, 4), "v": F(0)
0123 |         })
0124 |         self.assertEqual(result["assignment_count"], 1)
0125 | 
0126 |     def test_station_id_cannot_collide_with_internal_delta_slot(self):
0127 |         pieces = enumerate_active_pieces(
0128 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0129 |         )
0130 |         result = solve_coupled_reference(
0131 |             (("__delta__", "b", pieces), ("b", "__delta__", pieces)),
0132 |             (("__delta__", "u", F(1)), ("b", "v", F(1))),
0133 |             {"u": F(3, 4), "v": F(0)},
0134 |         )
0135 |         self.assertEqual(result["status"], FEASIBLE)
0136 |         self.assertEqual(result["delta"], F(1, 4))
0137 |         self.assertEqual(result["pair_station_values"]["__delta__"], F(1, 4))
0138 | 
0139 |     def test_integer_constraint_rows_preserve_exact_fraction_optimum(self):
0140 |         pieces_ab = (SimpleNamespace(
0141 |             lower=F(0), upper=F(1), intercept=F(0), slope=F(1, 2)
0142 |         ),)
0143 |         pieces_ba = (SimpleNamespace(
0144 |             lower=F(0), upper=F(1), intercept=F(0), slope=F(3, 4)
0145 |         ),)
0146 |         result = solve_coupled_reference(
0147 |             (("a", "b", pieces_ab), ("b", "a", pieces_ba)),
0148 |             (("a", "u", F(1)), ("b", "v", F(1))),
0149 |             {"u": F(0), "v": F(3, 4)},
0150 |         )
0151 |         self.assertEqual(result["status"], FEASIBLE)
0152 |         self.assertEqual(result["delta"], F(5, 56))
0153 |         self.assertEqual(result["pair_station_values"], {
0154 |             "a": F(3, 14), "b": F(1, 4)
0155 |         })
0156 |         self.assertIsInstance(result["delta"], F)
0157 |         self.assertTrue(all(isinstance(value, F) for value in result["pair_station_values"].values()))
0158 | 
0159 |     def test_random_two_station_lp_matches_independent_cramers_oracle(self):
0160 |         rng = Random(20261213)
0161 |         for case_index in range(100):
0162 |             u = F(rng.randrange(0, 5), 4)
0163 |             v = F(rng.randrange(0, 5), 4)
0164 |             c_ab = F(rng.randrange(0, 5), 4)
0165 |             s_ab = F(rng.randrange(0, 5), 4)
0166 |             c_ba = F(rng.randrange(0, 5), 4)
0167 |             s_ba = F(rng.randrange(0, 5), 4)
0168 |             pieces_ab = (SimpleNamespace(
0169 |                 lower=F(0), upper=F(1), intercept=c_ab, slope=s_ab
0170 |             ),)
0171 |             pieces_ba = (SimpleNamespace(
0172 |                 lower=F(0), upper=F(1), intercept=c_ba, slope=s_ba
0173 |             ),)
0174 |             result = solve_coupled_reference(
0175 |                 (("a", "b", pieces_ab), ("b", "a", pieces_ba)),
0176 |                 (("a", "u", F(1)), ("b", "v", F(1))),
0177 |                 {"u": u, "v": v},
0178 |             )
0179 |             inequalities = [
0180 |                 ((F(-1), F(0), F(0)), F(0)),
0181 |                 ((F(0), F(-1), F(0)), F(0)),
0182 |                 ((F(0), F(0), F(-1)), F(0)),
0183 |                 ((F(-1), F(0), F(1)), F(0)),
0184 |                 ((F(0), F(-1), F(1)), F(0)),
0185 |                 ((F(1), F(0), F(0)), F(1) - u),
0186 |                 ((F(0), F(1), F(0)), F(1) - v),
0187 |                 ((F(0), F(-1), F(0)), F(0)),
0188 |                 ((F(0), F(1), F(0)), F(1)),
0189 |                 ((F(-1), F(0), F(0)), F(0)),
0190 |                 ((F(1), F(0), F(0)), F(1)),
0191 |                 ((F(-1), s_ab, F(1)), -c_ab),
0192 |                 ((s_ba, F(-1), F(1)), -c_ba),
0193 |             ]
0194 |             vertices = _independent_three_variable_vertices(inequalities)
0195 |             if not vertices:
0196 |                 self.assertEqual(result["status"], STRICT_INFEASIBLE, case_index)
0197 |                 self.assertEqual(result["feasible_assignments"], 0, case_index)
0198 |                 continue
0199 |             oracle = max(
0200 |                 vertices,
0201 |                 key=lambda point: (point[2], -(point[0] + point[1]), -point[0], -point[1]),
0202 |             )
0203 |             expected_status = FEASIBLE if oracle[2] > 0 else STRICT_INFEASIBLE
0204 |             self.assertEqual(result["status"], expected_status, case_index)
0205 |             self.assertEqual(result["delta"], oracle[2], case_index)
0206 |             self.assertEqual(result["pair_station_values"], {
0207 |                 "a": oracle[0], "b": oracle[1]
0208 |             }, case_index)
0209 |             self.assertIsInstance(result["delta"], F, case_index)
0210 |             self.assertTrue(all(
0211 |                 isinstance(value, F) for value in result["pair_station_values"].values()
0212 |             ), case_index)
0213 | 
0214 |     def test_random_three_station_lp_matches_independent_cramers_oracle(self):
0215 |         rng = Random(20261214)
0216 |         station_ids = ("a", "b", "c")
0217 |         external_ids = ("u", "v", "w")
0218 |         for case_index in range(5):
0219 |             external = {
0220 |                 external_id: F(rng.randrange(0, 5), 4)
0221 |                 for external_id in external_ids
0222 |             }
0223 |             functions = {}
0224 |             pairs = []
0225 |             for i in station_ids:
0226 |                 for j in station_ids:
0227 |                     if i == j:
0228 |                         continue
0229 |                     intercept = F(rng.randrange(0, 5), 4)
0230 |                     slope = F(rng.randrange(0, 5), 4)
0231 |                     functions[(i, j)] = (intercept, slope)
0232 |                     pairs.append((i, j, (SimpleNamespace(
0233 |                         lower=F(0), upper=F(1), intercept=intercept, slope=slope
0234 |                     ),)))
0235 |             edges = tuple(
0236 |                 (station, external_id, F(1))
0237 |                 for station, external_id in zip(station_ids, external_ids)
0238 |             )
0239 |             result = solve_coupled_reference(tuple(pairs), edges, external)
0240 | 
0241 |             # Independent 4D oracle: nonnegative station values, fixed edge
0242 |             # ownership, nonnegative delta, and all six directed pair inequalities.
0243 |             inequalities = []
0244 |             for index, station in enumerate(station_ids):
0245 |                 row = [F(0)] * 4
0246 |                 row[index] = F(-1)
0247 |                 inequalities.append((tuple(row), F(0)))
0248 |                 row = [F(0)] * 4
0249 |                 row[index] = F(1)
0250 |                 inequalities.append((tuple(row), F(1) - external[external_ids[index]]))
0251 |             row = [F(0)] * 4
0252 |             row[3] = F(-1)
0253 |             inequalities.append((tuple(row), F(0)))
0254 |             for (i, j), (intercept, slope) in functions.items():
0255 |                 row = [F(0)] * 4
0256 |                 row[station_ids.index(i)] = F(-1)
0257 |                 row[station_ids.index(j)] += slope
0258 |                 row[3] = F(1)
0259 |                 inequalities.append((tuple(row), -intercept))
0260 | 
0261 |             vertices = _independent_four_variable_vertices(inequalities)
0262 |             if not vertices:
0263 |                 self.assertEqual(result["status"], STRICT_INFEASIBLE, case_index)
0264 |                 self.assertEqual(result["feasible_assignments"], 0, case_index)
0265 |                 continue
0266 |             oracle = max(
0267 |                 vertices,
0268 |                 key=lambda point: (
0269 |                     point[3], -(point[0] + point[1] + point[2]),
0270 |                     -point[0], -point[1], -point[2]
0271 |                 ),
0272 |             )
0273 |             expected_status = FEASIBLE if oracle[3] > 0 else STRICT_INFEASIBLE
0274 |             self.assertEqual(result["status"], expected_status, case_index)
0275 |             self.assertEqual(result["delta"], oracle[3], case_index)
0276 |             self.assertEqual(result["pair_station_values"], {
0277 |                 station: oracle[index] for index, station in enumerate(station_ids)
0278 |             }, case_index)
0279 |             self.assertIsInstance(result["delta"], F, case_index)
0280 |             self.assertTrue(all(
0281 |                 isinstance(value, F) for value in result["pair_station_values"].values()
0282 |             ), case_index)
0283 | 
0284 |     def test_empty_nonparticipant_set_needs_no_external_input(self):
0285 |         pieces = enumerate_active_pieces(
0286 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0287 |         )
0288 |         result = solve_coupled_reference(
0289 |             (("a", "b", pieces), ("b", "a", pieces)),
0290 |             (("a", "b", F(1)),),
0291 |             {},
0292 |         )
0293 |         self.assertEqual(result["status"], FEASIBLE)
0294 |         self.assertEqual(result["delta"], F(1, 2))
0295 |         self.assertEqual(result["nonparticipant_ids"], ())
0296 | 
0297 |     def test_nonparticipant_pair_over_edge_length_is_infeasible(self):
0298 |         pieces = enumerate_active_pieces(
0299 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0300 |         )
0301 |         pairs = (("a", "b", pieces), ("b", "a", pieces))
0302 |         edges = (("a", "u", F(1)), ("b", "v", F(1)), ("x", "y", F(1)))
0303 |         result = solve_coupled_reference(
0304 |             pairs, edges, {"u": F(0), "v": F(0), "x": F(3, 4), "y": F(1, 2)}
0305 |         )
0306 |         self.assertEqual(result["status"], BASE_INFEASIBLE)
0307 |         self.assertEqual(result["reason"], "FIXED_NONPARTICIPANT_STATIONS_EXCEED_EDGE_LENGTH")
0308 | 
0309 |     def test_external_station_exceeding_participant_edge_is_base_infeasible(self):
0310 |         pieces = enumerate_active_pieces(
0311 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0312 |         )
0313 |         result = solve_coupled_reference(
0314 |             (("a", "b", pieces), ("b", "a", pieces)),
0315 |             (("a", "u", F(1)), ("b", "v", F(1))),
0316 |             {"u": F(5, 4), "v": F(0)},
0317 |         )
0318 |         self.assertEqual(result["status"], BASE_INFEASIBLE)
0319 |         self.assertEqual(result["reason"], "FIXED_NONPARTICIPANT_STATION_EXCEEDS_EDGE_LENGTH")
0320 | 
0321 |     def test_fixed_inputs_with_zero_maximum_are_strictly_infeasible(self):
0322 |         pieces = enumerate_active_pieces(
0323 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0324 |         )
0325 |         pairs = (("a", "b", pieces), ("b", "a", pieces))
0326 |         result = solve_coupled_reference(
0327 |             pairs,
0328 |             (("a", "u", F(1)), ("b", "v", F(1))),
0329 |             {"u": F(1), "v": F(0)},
0330 |         )
0331 |         self.assertEqual(result["status"], STRICT_INFEASIBLE)
0332 |         self.assertEqual(result["reason"], "MAXIMUM_SLACK_NOT_POSITIVE")
0333 |         self.assertEqual(result["delta"], F(0))
0334 | 
0335 |     def test_float_external_station_input_is_not_certified(self):
0336 |         pieces = enumerate_active_pieces(
0337 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0338 |         )
0339 |         result = solve_coupled_reference(
0340 |             (("a", "b", pieces), ("b", "a", pieces)),
0341 |             (("a", "u", F(1)), ("b", "v", F(1))),
0342 |             {"u": 0.75, "v": F(0)},
0343 |         )
0344 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0345 | 
0346 |     def test_incomplete_piece_cover_returns_not_certified(self):
0347 |         pieces = enumerate_active_pieces(
0348 |             F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
0349 |         )
0350 |         broken = (type(pieces[0])(F(0), F(1, 2), pieces[0].intercept, pieces[0].slope, pieces[0].active_basis),)
0351 |         result = solve_coupled_reference(
0352 |             (("a", "b", broken), ("b", "a", pieces)),
0353 |             (("a", "u", F(1)), ("b", "v", F(1))),
0354 |             {"u": F(0), "v": F(0)},
0355 |         )
0356 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0357 |         self.assertEqual(result["reason"], "PAIRWISE_PIECES_DO_NOT_COVER_STATION_DOMAIN")
0358 | 
0359 |     def test_multi_piece_cartesian_assignments_are_exhausted(self):
0360 |         c, sigma = F(493, 565), F(276, 565)
0361 |         hir, hil, hjr, hjl = F(3, 97), F(2, 27), F(3, 100), F(1, 71)
0362 |         forward = enumerate_active_pieces(c, sigma, hir, hil, hjr, hjl, F(1))
0363 |         reverse = enumerate_active_pieces(c, -sigma, hjr, hjl, hir, hil, F(1))
0364 |         self.assertEqual(len(forward), 2)
0365 |         self.assertEqual(len(reverse), 3)
0366 |         result = solve_coupled_reference(
0367 |             (("a", "b", forward), ("b", "a", reverse)),
0368 |             (("a", "u", F(1)), ("b", "v", F(1))),
0369 |             {"u": F(0), "v": F(0)},
0370 |         )
0371 |         self.assertEqual(result["assignment_count"], 6)
0372 |         self.assertGreater(result["feasible_assignments"], 0)
0373 |         self.assertEqual(result["status"], FEASIBLE)
0374 | 
0375 |     def test_shared_station_multi_pair_constraints_have_exact_common_slack(self):
0376 |         h = F(1, 4)
0377 |         def pair(i, j, c, sigma):
0378 |             return (i, j, enumerate_active_pieces(c, sigma, h, h, h, h, F(1)))
0379 | 
0380 |         pairs = (
0381 |             pair("a", "b", F(0), F(1)),
0382 |             pair("b", "a", F(0), F(-1)),
0383 |             pair("a", "c", F(-1), F(0)),
0384 |             pair("c", "a", F(-1), F(0)),
0385 |             pair("b", "c", F(0), F(1)),
0386 |             pair("c", "b", F(0), F(-1)),
0387 |         )
0388 |         edges = (("a", "u", F(1)), ("b", "v", F(1)), ("c", "w", F(1)))
0389 |         result = solve_coupled_reference(
0390 |             pairs, edges, {"u": h, "v": h, "w": h}
0391 |         )
0392 |         self.assertEqual(result["status"], FEASIBLE)
0393 |         self.assertEqual(result["delta"], F(1, 2))
0394 |         self.assertEqual(result["pair_station_values"], {
0395 |             "a": F(3, 4), "b": F(3, 4), "c": F(3, 4)
0396 |         })
0397 |         self.assertEqual(result["assignment_count"], 1)
0398 | 
0399 |     def test_assignment_limit_returns_not_certified(self):
0400 |         c, sigma = F(493, 565), F(276, 565)
0401 |         forward = enumerate_active_pieces(c, sigma, F(3, 97), F(2, 27), F(3, 100), F(1, 71), F(1))
0402 |         reverse = enumerate_active_pieces(c, -sigma, F(3, 100), F(1, 71), F(3, 97), F(2, 27), F(1))
0403 |         result = solve_coupled_reference(
0404 |             (("a", "b", forward), ("b", "a", reverse)),
0405 |             (("a", "u", F(1)), ("b", "v", F(1))),
0406 |             {"u": F(0), "v": F(0)},
0407 |             max_assignments=1,
0408 |         )
0409 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0410 |         self.assertEqual(result["reason"], "REFERENCE_ASSIGNMENT_LIMIT")
0411 | 
0412 |     def test_vertex_combination_limit_returns_not_certified(self):
0413 |         c, sigma = F(493, 565), F(276, 565)
0414 |         forward = enumerate_active_pieces(c, sigma, F(3, 97), F(2, 27), F(3, 100), F(1, 71), F(1))
0415 |         reverse = enumerate_active_pieces(c, -sigma, F(3, 100), F(1, 71), F(3, 97), F(2, 27), F(1))
0416 |         result = solve_coupled_reference(
0417 |             (("a", "b", forward), ("b", "a", reverse)),
0418 |             (("a", "u", F(1)), ("b", "v", F(1))),
0419 |             {"u": F(0), "v": F(0)},
0420 |             max_combinations=1,
0421 |         )
0422 |         self.assertEqual(result["status"], NOT_CERTIFIED)
0423 |         self.assertEqual(result["reason"], "REFERENCE_VERTEX_ENUMERATION_LIMIT")
0424 | 
0425 | 
0426 | if __name__ == "__main__":
0427 |     unittest.main()
```

## Review focus

- Confirm integer coefficient normalization before exact Gaussian elimination.
- Confirm EPC-021 expected optimum a=3/14, b=1/4, delta=5/56.
- Review the independent 100-fixture three-variable Cramer's-rule oracle and 5-fixture four-variable Cramer's-rule oracle.
- Recheck EPC-020 opaque station identifiers and the indexed delta coordinate.
- Distinguish research-oracle scope from production solver, algebraic directions, portable certificates, and owner-approved R-10/R-27 semantics.
