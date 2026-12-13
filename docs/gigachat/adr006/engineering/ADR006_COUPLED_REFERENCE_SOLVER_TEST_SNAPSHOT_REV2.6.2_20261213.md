# ADR-006 Rev 2.6.2 — Coupled reference solver test snapshot

**Purpose:** exact read-only test source transmission for independent review.  
**Canonical branch:** `engineering/adr006-candidate-contract-20261212`  
**Baseline commit:** 41580500895c5beb7ef3e89fc7dc39e4107bb22d  
**Source test path:** `.github/scripts/test_adr006_epc_coupled_reference_solver.py`

SHA-256: c8d21ab012d250cc9f8c0cefa5e66caeb654e0a89641f9deb7ac3c0dbb0ffad2  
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

## Audit focus

- EPC-020: valid station identifier `__delta__` must not alias the internal slack variable.
- EPC-021: exact optimum a=3/14, b=1/4, delta=5/56; old integer-division implementation must fail.
- Independent Cramer's-rule helpers must not call the production Gaussian elimination or vertex enumeration.
- 100 deterministic fixtures compare status, exact delta, station values and Fraction types.
- Existing cases cover empty pair set, fixed external station scope, multi-piece assignments, shared station constraints, and both search caps.
