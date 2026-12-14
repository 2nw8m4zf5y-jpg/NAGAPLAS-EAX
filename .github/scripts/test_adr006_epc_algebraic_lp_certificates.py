"""Proof-object and independent-verifier tests for algebraic coupled EPC LPs."""
import copy
import unittest
from fractions import Fraction as F
from itertools import product
from types import SimpleNamespace

from adr006_epc_active_piece_oracle import PairwiseAlgebraicResult
from adr006_epc_algebraic_vertex_solver import (
    NOT_CERTIFIED,
    _enumerate_vertices,
    _encode_element,
    solve_coupled_algebraic_vertex_reference,
)
from adr006_epc_algebraic_lp_certificate_verifier import (
    _build_rows,
    _normalize_inputs,
    verify_coupled_algebraic_certificate,
)
from adr006_multiquadratic_field import MultiQuadraticField


def _pair_result(field, slope, pieces=None):
    zero, one = field.rational(0), field.rational(1)
    if pieces is None:
        pieces = (SimpleNamespace(
            lower=zero, upper=one,
            intercept=zero, slope=slope,
        ),)
    return PairwiseAlgebraicResult(
        cosine=one, sine=zero, pieces=tuple(pieces)
    )


def _split_pair_result(field):
    zero, half, one = (
        field.rational(0), field.rational(F(1, 2)), field.rational(1)
    )
    return _pair_result(field, field.rational(0), (
        SimpleNamespace(lower=zero, upper=half,
                       intercept=zero, slope=zero),
        SimpleNamespace(lower=half, upper=one,
                       intercept=zero, slope=zero),
    ))




def _exhaustive_cartesian_primary_oracle(field, pairs, edges, external):
    """Enumerate every complete assignment without consulting B&B evidence.

    LP rows are reconstructed by the separate Fraction-based verifier. The
    oracle shares the exact vertex primitive, but independently traverses the
    full Cartesian domain and applies the complete primary/secondary ordering.
    """
    generators = tuple(field.generators)
    station_ids, ordered_pairs, pair_map, normalized_edges, fixed, _ = (
        _normalize_inputs(pairs, edges, external, generators)
    )
    variable_count = len(station_ids) + 1
    zero = field.rational(0)
    piece_counts = tuple(len(pair_map[pair]["pieces"]) for pair in ordered_pairs)
    values = []
    best_key = None
    best_assignment = None
    best_point = None

    for assignment_index, assignment in enumerate(
            product(*(range(count) for count in piece_counts))):
        raw_rows = _build_rows(
            station_ids, ordered_pairs, pair_map, normalized_edges, fixed,
            assignment, generators
        )
        rows = [
            (tuple(field.element(coefficient) for coefficient in row),
             field.element(bound))
            for row, bound in raw_rows
        ]
        vertices = _enumerate_vertices(
            variable_count, rows, 250000, zero
        )
        if not vertices:
            values.append(None)
            continue

        assignment_point = max(
            vertices,
            key=lambda point: (
                point[-1],
                -sum(point[:-1], zero),
                tuple(-value for value in point[:-1]),
            ),
        )
        values.append(assignment_point[-1])
        key = (
            assignment_point[-1],
            -sum(assignment_point[:-1], zero),
            tuple(-value for value in assignment_point[:-1]),
            -assignment_index,
        )
        if best_key is None or key > best_key:
            best_key = key
            best_assignment = (assignment_index, tuple(assignment))
            best_point = tuple(assignment_point)

    return values, station_ids, best_assignment, best_point


def _assert_online_matches_exhaustive_oracle(
        test_case, field, pairs, edges, external, result):
    (oracle_values, station_ids, best_assignment, best_point) = (
        _exhaustive_cartesian_primary_oracle(field, pairs, edges, external)
    )
    feasible_values = [value for value in oracle_values if value is not None]
    oracle_maximum = max(feasible_values) if feasible_values else None
    records = result["certificate_bundle"]["assignments"]
    record_map = {record["assignment_index"]: record for record in records}
    tree = result["search_tree_certificate"]

    test_case.assertEqual(tree["assignment_count"], len(oracle_values))
    test_case.assertEqual(tree["leaf_count"], len(records))
    test_case.assertEqual(tree["covered_assignment_count"], len(oracle_values))

    if best_assignment is None:
        test_case.assertIsNone(result["candidate"])
        test_case.assertIsNone(result["certificate_bundle"]["global_optimum"])
        test_case.assertIsNone(result["secondary_certificate_bundle"])
        test_case.assertTrue(all(value is None for value in oracle_values))
    else:
        assignment_index, piece_indices = best_assignment
        test_case.assertEqual(
            result["candidate"]["delta"], _encode_element(oracle_maximum)
        )
        test_case.assertEqual(result["candidate"]["assignment_index"], assignment_index)
        expected_point = [_encode_element(value) for value in best_point]
        test_case.assertEqual(result["candidate"]["primal_point"], expected_point)
        test_case.assertEqual(
            result["certificate_bundle"]["global_optimum"]["primal_point"],
            expected_point,
        )

        expected_pair_values = {
            station: _encode_element(best_point[index])
            for index, station in enumerate(station_ids)
        }
        test_case.assertEqual(
            result["candidate"]["pair_station_values"], expected_pair_values
        )
        test_case.assertEqual(
            result["secondary_certificate_bundle"]["global_optimum"]["assignment_index"],
            assignment_index,
        )
        test_case.assertEqual(
            result["secondary_certificate_bundle"]["global_optimum"]["delta"],
            _encode_element(oracle_maximum),
        )
        test_case.assertEqual(
            result["secondary_certificate_bundle"]["global_optimum"]["total_trim"],
            _encode_element(sum(best_point[:-1], field.rational(0))),
        )
        test_case.assertEqual(
            result["secondary_certificate_bundle"]["global_optimum"]["station_values"],
            expected_pair_values,
        )
        test_case.assertEqual(
            result["candidate"]["selected_piece_indices"],
            [
                {"pair": list(pair), "piece_index": piece_index}
                for pair, piece_index in zip(sorted(pairs), piece_indices)
            ],
        )

    for index, record in record_map.items():
        oracle_value = oracle_values[index]
        if record["status"] == "INFEASIBLE":
            test_case.assertIsNone(oracle_value)
        else:
            test_case.assertEqual(
                record["primal_certificate"]["objective_value"],
                _encode_element(oracle_value),
            )
    for index, oracle_value in enumerate(oracle_values):
        if index not in record_map and oracle_value is not None:
            test_case.assertIsNotNone(oracle_maximum)
            test_case.assertLess(oracle_value, oracle_maximum)


class AlgebraicCoupledCertificateTests(unittest.TestCase):
    def test_qsqrt2_primal_dual_bundle_is_independently_verified(self):
        field = MultiQuadraticField((F(2),))
        slope = field.sqrt(2) / 4
        pairs = {
            ("a", "b"): _pair_result(field, slope),
            ("b", "a"): _pair_result(field, slope),
        }
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(0), "v": F(0)}
        result = solve_coupled_algebraic_vertex_reference(
            pairs, edges, external
        )
        self.assertNotEqual(result["status"], NOT_CERTIFIED, result)
        self.assertEqual(result["status"], "FEASIBLE", result)
        self.assertEqual(
            result["certificate_verification"], "INDEPENDENT_VERIFIER_PASS"
        )
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, edges, external, result
        ))
        secondary = result["secondary_certificate_bundle"]
        self.assertEqual(
            secondary["schema"],
            "nagaplas.epc-coupled-algebraic-lexicographic-certificate.v1",
        )
        self.assertEqual(secondary["global_optimum"]["total_trim"], {
            "coefficients": [["2", "1"], ["0", "1"]]
        })
        self.assertEqual(
            [stage["objective"] for stage in secondary["assignments"][0]["stages"]],
            ["MIN_TOTAL_TRIM", "MIN_STATION", "MIN_STATION"],
        )
        self.assertEqual(
            [stage.get("station_id") for stage in secondary["assignments"][0]["stages"][1:]],
            ["a", "b"],
        )
        self.assertEqual(
            result["selection_semantics"],
            "PRIMARY_DELTA_AND_SECONDARY_LEXICOGRAPHIC_CERTIFIED",
        )
        bundle = result["certificate_bundle"]
        self.assertEqual(bundle["assignment_count"], 1)
        record = bundle["assignments"][0]
        self.assertEqual(record["status"], "OPTIMAL")
        self.assertEqual(
            record["dual_certificate"]["kind"], "ALGEBRAIC_DUAL_OPTIMALITY"
        )
        self.assertEqual(
            result["candidate"]["delta"]["coefficients"],
            [["1", "1"], ["-1", "4"]],
        )

    def test_two_independent_radicals_complete_shared_field_vertex_and_proof(self):
        field = MultiQuadraticField((F(2), F(3)))
        slope = (field.sqrt(2) + field.sqrt(3)) / 8
        pairs = {
            ("a", "b"): _pair_result(field, slope),
            ("b", "a"): _pair_result(field, slope),
        }
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(0), "v": F(0)}
        result = solve_coupled_algebraic_vertex_reference(
            pairs, edges, external,
            max_total_combinations=1000,
            max_total_certificate_combinations=1000,
        )
        self.assertEqual(result["status"], "FEASIBLE")
        self.assertEqual(result["field_generators"], [["2", "1"], ["3", "1"]])
        self.assertEqual(result["certificate_bundle"]["assignment_count"], 1)
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, edges, external, result
        ))

    def test_two_pair_local_radicals_are_certified_in_one_composited_lp(self):
        field = MultiQuadraticField((F(2), F(10)))
        slope2, slope10 = field.sqrt(2) / 4, field.sqrt(10) / 8
        pairs = {
            ("A", "B"): _pair_result(field, slope2),
            ("B", "A"): _pair_result(field, slope2),
            ("C", "D"): _pair_result(field, slope10),
            ("D", "C"): _pair_result(field, slope10),
        }
        edges = (
            ("A", "u", F(1)), ("B", "v", F(1)),
            ("C", "w", F(1)), ("D", "x", F(1)),
        )
        external = {"u": F(0), "v": F(0), "w": F(0), "x": F(0)}
        result = solve_coupled_algebraic_vertex_reference(
            pairs, edges, external,
            max_total_combinations=100000,
            max_total_certificate_combinations=100000,
        )
        self.assertEqual(result["status"], "FEASIBLE")
        self.assertEqual(result["field_generators"], [["2", "1"], ["10", "1"]])
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, edges, external, result
        ))

    def test_all_infeasible_piece_assignments_have_farkas_proofs(self):
        field = MultiQuadraticField((F(2),))
        zero, half, one = (
            field.rational(0), field.rational(F(1, 2)), field.rational(1)
        )
        impossible_intercept = field.rational(1)
        pieces = (
            SimpleNamespace(lower=zero, upper=half,
                            intercept=impossible_intercept, slope=zero),
            SimpleNamespace(lower=half, upper=one,
                            intercept=impossible_intercept, slope=zero),
        )
        pair = _pair_result(field, zero, pieces)
        pairs = {("a", "b"): pair, ("b", "a"): pair}
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(3, 4), "v": F(3, 4)}
        result = solve_coupled_algebraic_vertex_reference(
            pairs, edges, external
        )
        self.assertEqual(
            result["status"], "STRICT_SUFFICIENT_SYSTEM_INFEASIBLE", repr(result)
        )
        self.assertIsNone(result["candidate"])
        self.assertTrue(all(
            record["status"] == "INFEASIBLE"
            and record["farkas_certificate"]["kind"] == "ALGEBRAIC_FARKAS_INFEASIBILITY"
            for record in result["certificate_bundle"]["assignments"]
        ))
        self.assertIsNone(result["secondary_certificate_bundle"])
        self.assertEqual(
            result["selection_semantics"],
            "PRIMARY_DELTA_CERTIFIED; NO_SECONDARY_SELECTION",
        )
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, edges, external, result
        ))
        _assert_online_matches_exhaustive_oracle(
            self, field, pairs, edges, external, result
        )

    def test_piece_assignments_include_dual_and_farkas_proofs(self):
        field = MultiQuadraticField((F(2),))
        piece = _split_pair_result(field)
        pairs = {
            ("a", "b"): piece,
            ("b", "a"): piece,
        }
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(3, 4), "v": F(3, 4)}
        result = solve_coupled_algebraic_vertex_reference(
            pairs, edges, external
        )
        self.assertEqual(result["status"], "FEASIBLE")
        records = result["certificate_bundle"]["assignments"]
        tree = result["search_tree_certificate"]
        self.assertEqual(len(records), tree["leaf_count"])
        self.assertLess(len(records), tree["assignment_count"])
        self.assertEqual(tree["assignment_count"], 4)
        self.assertGreater(tree["pruned_node_count"], 0)
        self.assertEqual(
            sum(r["status"] == "OPTIMAL" for r in records),
            result["feasible_assignments"],
        )
        self.assertTrue(any(r["status"] == "INFEASIBLE" for r in records))
        for record in records:
            expected = (
                "ALGEBRAIC_DUAL_OPTIMALITY"
                if record["status"] == "OPTIMAL"
                else "ALGEBRAIC_FARKAS_INFEASIBILITY"
            )
            proof = (record["dual_certificate"] if record["status"] == "OPTIMAL"
                     else record["farkas_certificate"])
            self.assertEqual(proof["kind"], expected)
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, edges, external, result
        ))

    def test_dual_multiplier_tampering_is_rejected(self):
        field = MultiQuadraticField((F(2),))
        slope = field.sqrt(2) / 4
        pairs = {
            ("a", "b"): _pair_result(field, slope),
            ("b", "a"): _pair_result(field, slope),
        }
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(0), "v": F(0)}
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, external)
        damaged = copy.deepcopy(result)
        entry = damaged["certificate_bundle"]["assignments"][0]["dual_certificate"]["multipliers"][0]
        entry["value"]["coefficients"][0] = ["999", "1"]
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, external, damaged
        ))

    def test_farkas_tampering_and_missing_assignment_are_rejected(self):
        field = MultiQuadraticField((F(2),))
        piece = _split_pair_result(field)
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(3, 4), "v": F(3, 4)}
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, external)
        damaged_farkas = copy.deepcopy(result)
        record = next(r for r in damaged_farkas["certificate_bundle"]["assignments"]
                      if r["status"] == "INFEASIBLE")
        record["farkas_certificate"]["multipliers"][0]["value"]["coefficients"][0] = ["0", "1"]
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, external, damaged_farkas
        ))
        damaged_missing = copy.deepcopy(result)
        damaged_missing["certificate_bundle"]["assignments"].pop()
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, external, damaged_missing
        ))

    def test_field_generator_basis_tampering_is_rejected(self):
        field = MultiQuadraticField((F(2),))
        slope = field.sqrt(2) / 4
        pairs = {
            ("a", "b"): _pair_result(field, slope),
            ("b", "a"): _pair_result(field, slope),
        }
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(0), "v": F(0)}
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, external)
        damaged = copy.deepcopy(result)
        damaged["certificate_bundle"]["field_generators"] = [["4", "1"]]
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, external, damaged
        ))

    def test_candidate_station_map_tampering_is_rejected(self):
        field = MultiQuadraticField(())
        slope = field.rational(F(1, 2))
        pairs = {
            ("a", "b"): _pair_result(field, slope),
            ("b", "a"): _pair_result(field, slope),
        }
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(0), "v": F(0)}
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, external)
        damaged = copy.deepcopy(result)
        damaged["candidate"]["station_values"]["a"] = ["0", "1"]
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, external, damaged
        ))

    def test_all_primary_tied_piece_assignments_receive_lexicographic_proofs(self):
        field = MultiQuadraticField(())
        piece = _split_pair_result(field)
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        result = solve_coupled_algebraic_vertex_reference(
            pairs, (("a", "b", F(1)),), {}
        )
        self.assertEqual(result["status"], "FEASIBLE")
        self.assertEqual(result["assignment_count"], 4)
        self.assertEqual(result["feasible_assignments"], 4)
        secondary = result["secondary_certificate_bundle"]
        self.assertEqual(secondary["assignment_count"], 4)
        self.assertEqual(
            secondary["global_optimum"]["assignment_index"], 0
        )
        self.assertEqual(
            secondary["global_optimum"]["total_trim"],
            {"coefficients": [["1", "1"]]},
        )
        self.assertEqual(
            secondary["global_optimum"]["station_values"],
            {
                "a": {"coefficients": [["1", "2"]]},
                "b": {"coefficients": [["1", "2"]]},
            },
        )
        self.assertTrue(all(
            len(record["stages"]) == 3
            for record in secondary["assignments"]
        ))
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, (("a", "b", F(1)),), {}, result
        ))

    def test_global_total_trim_eliminates_primary_tied_assignment(self):
        field = MultiQuadraticField(())
        zero = field.rational(F(0))
        half = field.rational(F(1, 2))
        one = field.rational(F(1))
        short_piece = _pair_result(field, zero, (
            SimpleNamespace(
                lower=zero, upper=half, intercept=zero, slope=zero
            ),
        ))
        split_piece = _split_pair_result(field)
        pairs = {
            ("a", "b"): short_piece,
            ("b", "a"): short_piece,
            ("a", "c"): split_piece,
            ("c", "a"): short_piece,
            ("b", "c"): _pair_result(field, zero),
            ("c", "b"): short_piece,
        }
        edges = (("a", "b", F(1, 2)), ("c", "u", F(1)))
        external = {"u": F(0)}
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, external)
        self.assertEqual(result["status"], "FEASIBLE")
        self.assertEqual(result["assignment_count"], 2)
        secondary = result["secondary_certificate_bundle"]
        self.assertEqual(secondary["assignment_count"], 2)
        self.assertEqual(
            secondary["global_optimum"]["total_trim"],
            {"coefficients": [["3", "4"]]},
        )
        self.assertEqual(
            secondary["global_optimum"]["assignment_index"], 0
        )
        records = secondary["assignments"]
        self.assertEqual([record["assignment_index"] for record in records], [0, 1])
        self.assertEqual(len(records[0]["stages"]), 4)
        self.assertEqual(len(records[1]["stages"]), 1)
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, edges, external, result
        ))

    def test_secondary_dual_tampering_is_rejected(self):
        field = MultiQuadraticField((F(2),))
        slope = field.sqrt(2) / 4
        pairs = {
            ("a", "b"): _pair_result(field, slope),
            ("b", "a"): _pair_result(field, slope),
        }
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(0), "v": F(0)}
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, external)
        damaged = copy.deepcopy(result)
        stage = damaged["secondary_certificate_bundle"]["assignments"][0]["stages"][0]
        stage["dual_certificate"]["multipliers"][0]["value"]["coefficients"][0] = ["999", "1"]
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, external, damaged
        ))

    def test_missing_secondary_bundle_is_rejected_for_feasible_result(self):
        field = MultiQuadraticField(())
        slope = field.rational(F(1, 2))
        pairs = {
            ("a", "b"): _pair_result(field, slope),
            ("b", "a"): _pair_result(field, slope),
        }
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(0), "v": F(0)}
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, external)
        damaged = copy.deepcopy(result)
        damaged.pop("secondary_certificate_bundle")
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, external, damaged
        ))

    def test_station_id_order_uses_strict_utf8_bytes(self):
        field = MultiQuadraticField(())
        piece = _pair_result(field, field.rational(F(0)))
        first = chr(0xE000)
        second = chr(0x10000)
        pairs = {
            (first, second): piece,
            (second, first): piece,
        }
        edges = ((first, "u", F(1)), (second, "v", F(1)))
        external = {"u": F(0), "v": F(0)}
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, external)
        self.assertEqual(result["status"], "FEASIBLE")
        self.assertEqual(result["station_ids"], [first, second])
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, edges, external, result
        ))

    def test_assignment_index_and_secondary_tuple_are_input_permutation_invariant(self):
        field = MultiQuadraticField(())
        piece = _split_pair_result(field)
        pairs = {
            ("a", "b"): piece,
            ("b", "a"): piece,
        }
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(0), "v": F(0)}
        first = solve_coupled_algebraic_vertex_reference(pairs, edges, external)
        permuted_pairs = dict(reversed(list(pairs.items())))
        permuted_edges = tuple(reversed(edges))
        second = solve_coupled_algebraic_vertex_reference(
            permuted_pairs, permuted_edges, external
        )
        self.assertEqual(first["status"], "FEASIBLE", first)
        self.assertEqual(second["status"], "FEASIBLE", second)
        self.assertEqual(
            first["candidate"]["delta"], {"coefficients": [["1", "1"]]}
        )
        self.assertEqual(first["station_ids"], second["station_ids"])
        self.assertEqual(first["candidate"], second["candidate"])
        self.assertEqual(
            first["secondary_certificate_bundle"]["global_optimum"],
            second["secondary_certificate_bundle"]["global_optimum"],
        )
        self.assertEqual(
            [record["assignment_index"] for record in
             first["secondary_certificate_bundle"]["assignments"]],
            [record["assignment_index"] for record in
             second["secondary_certificate_bundle"]["assignments"]],
        )
        self.assertTrue(verify_coupled_algebraic_certificate(
            permuted_pairs, permuted_edges, external, second
        ))

    def test_station_id_with_unpaired_surrogate_is_rejected(self):
        field = MultiQuadraticField(())
        piece = _pair_result(field, field.rational(F(0)))
        invalid = chr(0xD800)
        pairs = {
            (invalid, "b"): piece,
            ("b", invalid): piece,
        }
        result = solve_coupled_algebraic_vertex_reference(
            pairs, ((invalid, "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)}
        )
        self.assertEqual(result["status"], "NOT CERTIFIED")
        self.assertEqual(result["reason"], "INVALID_STATION_ID_UTF8")

    def test_invalid_certificate_budget_fails_closed(self):
        field = MultiQuadraticField(())
        slope = field.rational(F(1, 2))
        pairs = {
            ("a", "b"): _pair_result(field, slope),
            ("b", "a"): _pair_result(field, slope),
        }
        result = solve_coupled_algebraic_vertex_reference(
            pairs,
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(0), "v": F(0)},
            max_total_certificate_combinations=True,
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "INVALID_TOTAL_CERTIFICATE_LIMIT")



    def test_secondary_equality_prefix_tampering_is_rejected(self):
        field = MultiQuadraticField(())
        piece = _split_pair_result(field)
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        edges = (("a", "b", F(1)),)
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, {})
        self.assertEqual(result["status"], "FEASIBLE")
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, edges, {}, result
        ))

        damaged = copy.deepcopy(result)
        first = damaged["secondary_certificate_bundle"]["assignments"][0]["stages"][0]
        self.assertEqual(first["objective"], "MIN_TOTAL_TRIM")
        first["value"] = {"coefficients": [["999", "1"]]}
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, {}, damaged
        ))

    def test_secondary_later_station_stage_tampering_is_rejected(self):
        field = MultiQuadraticField(())
        piece = _split_pair_result(field)
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        edges = (("a", "b", F(1)),)
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, {})
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, edges, {}, result
        ))

        damaged = copy.deepcopy(result)
        stages = damaged["secondary_certificate_bundle"]["assignments"][0]["stages"]
        self.assertEqual(stages[-1]["objective"], "MIN_STATION")
        stages[-1]["value"] = {"coefficients": [["999", "1"]]}
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, {}, damaged
        ))

    def test_secondary_station_stage_omission_is_rejected(self):
        field = MultiQuadraticField(())
        piece = _split_pair_result(field)
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        edges = (("a", "b", F(1)),)
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, {})
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, edges, {}, result
        ))

        damaged = copy.deepcopy(result)
        stages = damaged["secondary_certificate_bundle"]["assignments"][0]["stages"]
        self.assertGreaterEqual(len(stages), 2)
        stages.pop()
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, {}, damaged
        ))

    def test_secondary_certificate_budget_exhaustion_fails_closed(self):
        field = MultiQuadraticField((F(2),))
        zero, half, one = (
            field.rational(0), field.rational(F(1, 2)), field.rational(1)
        )
        pieces = (
            SimpleNamespace(lower=zero, upper=half,
                            intercept=zero, slope=zero),
            SimpleNamespace(lower=half, upper=one,
                            intercept=zero, slope=zero),
        )
        pair = _pair_result(field, zero, pieces)
        pairs = {("a", "b"): pair, ("b", "a"): pair}
        result = solve_coupled_algebraic_vertex_reference(
            pairs,
            (("a", "u", F(1)), ("b", "v", F(1))),
            {"u": F(3, 4), "v": F(3, 4)},
            max_total_certificate_combinations=1,
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "ALGEBRAIC_CERTIFICATE_SEARCH_LIMIT")
        self.assertNotIn("certificate_bundle", result)
        self.assertNotIn("secondary_certificate_bundle", result)



    def test_online_branch_and_bound_matches_cartesian_exhaustive_oracle(self):
        field = MultiQuadraticField(())
        zero, half, one = (
            field.rational(0), field.rational(F(1, 2)), field.rational(1)
        )
        forward = _pair_result(field, zero, (
            SimpleNamespace(lower=zero, upper=half,
                            intercept=zero, slope=one),
            SimpleNamespace(lower=half, upper=one,
                            intercept=field.rational(F(-1, 2)),
                            slope=field.rational(2)),
        ))
        reverse = _pair_result(field, zero)
        pairs = {("a", "b"): forward, ("b", "a"): reverse}
        edges = (("a", "b", F(1)),)
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, {})
        self.assertEqual(result["status"], "FEASIBLE", result)
        _assert_online_matches_exhaustive_oracle(
            self, field, pairs, edges, {}, result
        )
        self.assertLess(
            len(result["certificate_bundle"]["assignments"]),
            result["certificate_bundle"]["assignment_count"],
        )
        self.assertGreater(result["search_tree_certificate"]["pruned_node_count"], 0)

    def test_exhaustive_search_tree_certificate_is_complete(self):
        field = MultiQuadraticField(())
        piece = _split_pair_result(field)
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        edges = (("a", "b", F(1)),)
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, {})
        self.assertEqual(result["status"], "FEASIBLE", result)
        _assert_online_matches_exhaustive_oracle(
            self, field, pairs, edges, {}, result
        )
        tree = result["search_tree_certificate"]
        self.assertEqual(tree["schema"],
                         "nagaplas.epc-coupled-algebraic-search-tree.v3")
        self.assertEqual(tree["search_mode"], "ONLINE_DEPTH_FIRST_BRANCH_AND_BOUND")
        self.assertEqual(tree["piece_counts"], [2, 2])
        self.assertEqual(tree["assignment_count"], 4)
        self.assertEqual(tree["leaf_count"], 4)
        self.assertEqual(tree["node_count"], 7)
        self.assertEqual(tree["pruning_policy"],
                         "STRICT_PRIMARY_BOUND_OR_FARKAS")
        self.assertEqual(
            sum(node["kind"] == "LEAF" for node in tree["nodes"]), 4
        )
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, edges, {}, result
        ))

    def test_exhaustive_search_tree_missing_piece_branch_is_rejected(self):
        field = MultiQuadraticField(())
        piece = _split_pair_result(field)
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        edges = (("a", "b", F(1)),)
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, {})
        damaged = copy.deepcopy(result)
        damaged["search_tree_certificate"]["nodes"][0]["children"].pop()
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, {}, damaged
        ))

    def test_exhaustive_search_tree_duplicate_leaf_is_rejected(self):
        field = MultiQuadraticField(())
        piece = _split_pair_result(field)
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        edges = (("a", "b", F(1)),)
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, {})
        damaged = copy.deepcopy(result)
        leaves = [
            node for node in damaged["search_tree_certificate"]["nodes"]
            if node["kind"] == "LEAF"
        ]
        self.assertEqual(len(leaves), 4)
        leaves[1]["assignment_index"] = leaves[0]["assignment_index"]
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, {}, damaged
        ))

    def test_exhaustive_search_tree_node_budget_fails_closed(self):
        field = MultiQuadraticField(())
        piece = _split_pair_result(field)
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        result = solve_coupled_algebraic_vertex_reference(
            pairs, (("a", "b", F(1)),), {},
            max_search_tree_nodes=6,
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "ALGEBRAIC_SEARCH_TREE_NODE_LIMIT")
        self.assertNotIn("certificate_bundle", result)
        self.assertNotIn("search_tree_certificate", result)




    def test_online_pruning_budget_counts_only_explored_full_assignments(self):
        field = MultiQuadraticField(())
        zero, half, one = (
            field.rational(0), field.rational(F(1, 2)), field.rational(1)
        )
        forward = _pair_result(field, zero, (
            SimpleNamespace(lower=zero, upper=half,
                            intercept=zero, slope=one),
            SimpleNamespace(lower=half, upper=one,
                            intercept=field.rational(F(-1, 2)),
                            slope=field.rational(2)),
        ))
        reverse = _pair_result(field, zero)
        pairs = {("a", "b"): forward, ("b", "a"): reverse}
        edges = (("a", "b", F(1)),)
        unconstrained = solve_coupled_algebraic_vertex_reference(pairs, edges, {})
        self.assertEqual(unconstrained["status"], "FEASIBLE", unconstrained)
        tree = unconstrained["search_tree_certificate"]
        explored_budget = tree["assignment_candidate_bases"]
        self.assertEqual(tree["assignment_count"], 2)
        self.assertEqual(tree["leaf_count"], 1)
        self.assertLess(tree["leaf_count"], tree["assignment_count"])
        bounded = solve_coupled_algebraic_vertex_reference(
            pairs, edges, {}, max_total_combinations=explored_budget
        )
        self.assertEqual(bounded["status"], "FEASIBLE", bounded)
        self.assertEqual(
            bounded["search_tree_certificate"]["assignment_candidate_bases"],
            explored_budget,
        )

    def test_search_tree_strict_primary_bound_prunes_only_below_incumbent(self):
        field = MultiQuadraticField(())
        zero, half, one = (
            field.rational(0), field.rational(F(1, 2)), field.rational(1)
        )
        forward = _pair_result(field, zero, (
            SimpleNamespace(lower=zero, upper=half,
                            intercept=zero, slope=one),
            SimpleNamespace(lower=half, upper=one,
                            intercept=field.rational(F(-1, 2)),
                            slope=field.rational(2)),
        ))
        reverse = _pair_result(field, zero)
        pairs = {("a", "b"): forward, ("b", "a"): reverse}
        result = solve_coupled_algebraic_vertex_reference(
            pairs, (("a", "b", F(1)),), {}
        )
        self.assertEqual(result["status"], "FEASIBLE", result)
        self.assertEqual(
            result["candidate"]["delta"]["coefficients"], [["1", "3"]]
        )
        tree = result["search_tree_certificate"]
        self.assertEqual(tree["search_mode"], "ONLINE_DEPTH_FIRST_BRANCH_AND_BOUND")
        self.assertEqual(tree["assignment_count"], 2)
        self.assertEqual(tree["leaf_count"], 1)
        self.assertEqual(len(result["certificate_bundle"]["assignments"]), 1)
        self.assertEqual(
            result["certificate_bundle"]["assignments"][0]["assignment_index"], 0
        )
        pruned = [
            node for node in tree["nodes"] if node["kind"] == "PRUNED_BOUND"
        ]
        self.assertEqual(len(pruned), 1)
        self.assertEqual(pruned[0]["prefix_piece_indices"], [1])
        leaf = next(node for node in tree["nodes"] if node["kind"] == "LEAF")
        self.assertLess(leaf["visit_order"], pruned[0]["visit_order"])
        self.assertEqual(pruned[0]["incumbent_assignment_index"], leaf["assignment_index"])
        self.assertEqual(
            pruned[0]["relaxation_proof"]["upper_bound"]["coefficients"],
            [["0", "1"]],
        )
        equal_bound = next(
            node for node in tree["nodes"]
            if node["kind"] == "BRANCH"
            and node["depth"] == 1
            and node["prefix_piece_indices"] == [0]
        )
        self.assertEqual(
            equal_bound["relaxation_proof"]["upper_bound"]["coefficients"],
            [["1", "3"]],
        )
        self.assertTrue(equal_bound["children"])
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, (("a", "b", F(1)),), {}, result
        ))

    def test_search_tree_infeasible_partial_relaxation_is_farkas_pruned(self):
        field = MultiQuadraticField(())
        zero, half, one = (
            field.rational(0), field.rational(F(1, 2)), field.rational(1)
        )
        piece = _pair_result(field, zero, (
            SimpleNamespace(lower=zero, upper=half,
                            intercept=zero, slope=zero),
            SimpleNamespace(lower=half, upper=one,
                            intercept=zero, slope=zero),
        ))
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(3, 4), "v": F(3, 4)}
        result = solve_coupled_algebraic_vertex_reference(
            pairs, edges, external
        )
        self.assertNotEqual(result["status"], NOT_CERTIFIED, result)
        tree = result["search_tree_certificate"]
        pruned = [
            node for node in tree["nodes"]
            if node["kind"] == "PRUNED_INFEASIBLE"
        ]
        self.assertTrue(pruned)
        self.assertEqual(
            pruned[0]["relaxation_proof"]["status"], "INFEASIBLE"
        )
        self.assertEqual(
            pruned[0]["relaxation_proof"]["farkas_certificate"]["kind"],
            "ALGEBRAIC_FARKAS_INFEASIBILITY",
        )
        self.assertTrue(verify_coupled_algebraic_certificate(
            pairs, edges, external, result
        ))

    def test_search_tree_total_relaxation_budget_fails_closed(self):
        field = MultiQuadraticField(())
        piece = _split_pair_result(field)
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        result = solve_coupled_algebraic_vertex_reference(
            pairs, (("a", "b", F(1)),), {},
            max_total_relaxation_combinations=1,
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(
            result["reason"], "ALGEBRAIC_SEARCH_TREE_TOTAL_RELAXATION_LIMIT"
        )
        self.assertNotIn("certificate_bundle", result)
        self.assertNotIn("search_tree_certificate", result)


    def test_search_tree_relaxation_certificate_budget_fails_closed(self):
        field = MultiQuadraticField(())
        piece = _split_pair_result(field)
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        result = solve_coupled_algebraic_vertex_reference(
            pairs, (("a", "b", F(1)),), {},
            max_total_relaxation_certificate_combinations=1,
        )
        self.assertEqual(result["status"], NOT_CERTIFIED)
        self.assertEqual(result["reason"], "ALGEBRAIC_CERTIFICATE_SEARCH_LIMIT")
        self.assertNotIn("certificate_bundle", result)
        self.assertNotIn("search_tree_certificate", result)

        invalid = solve_coupled_algebraic_vertex_reference(
            pairs, (("a", "b", F(1)),), {},
            max_total_relaxation_certificate_combinations=True,
        )
        self.assertEqual(invalid["status"], NOT_CERTIFIED)
        self.assertEqual(
            invalid["reason"], "INVALID_RELAXATION_CERTIFICATE_LIMIT"
        )




    def test_online_search_tree_missing_explored_leaf_record_is_rejected(self):
        field = MultiQuadraticField(())
        piece = _split_pair_result(field)
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        edges = (("a", "b", F(1)),)
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, {})
        self.assertEqual(result["status"], "FEASIBLE", result)
        damaged = copy.deepcopy(result)
        damaged["certificate_bundle"]["assignments"].pop()
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, {}, damaged
        ))

    def test_search_tree_bound_prune_witness_tampering_is_rejected(self):
        field = MultiQuadraticField(())
        zero, half, one = (
            field.rational(0), field.rational(F(1, 2)), field.rational(1)
        )
        forward = _pair_result(field, zero, (
            SimpleNamespace(lower=zero, upper=half,
                            intercept=zero, slope=one),
            SimpleNamespace(lower=half, upper=one,
                            intercept=field.rational(F(-1, 2)),
                            slope=field.rational(2)),
        ))
        reverse = _pair_result(field, zero)
        pairs = {("a", "b"): forward, ("b", "a"): reverse}
        edges = (("a", "b", F(1)),)
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, {})
        tampered = copy.deepcopy(result)
        node = next(
            item for item in tampered["search_tree_certificate"]["nodes"]
            if item["kind"] == "PRUNED_BOUND"
        )
        node["relaxation_proof"]["upper_bound"] = {
            "coefficients": [["1", "4"]]
        }
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, {}, tampered
        ))


    def test_search_tree_bound_prune_rejects_noncausal_incumbent_witness(self):
        field = MultiQuadraticField(())
        zero, half, one = (
            field.rational(0), field.rational(F(1, 2)), field.rational(1)
        )
        forward = _pair_result(field, zero, (
            SimpleNamespace(lower=zero, upper=half,
                            intercept=zero, slope=one),
            SimpleNamespace(lower=half, upper=one,
                            intercept=field.rational(F(-1, 2)),
                            slope=field.rational(2)),
        ))
        reverse = _pair_result(field, zero)
        pairs = {("a", "b"): forward, ("b", "a"): reverse}
        edges = (("a", "b", F(1)),)
        result = solve_coupled_algebraic_vertex_reference(pairs, edges, {})
        damaged = copy.deepcopy(result)
        node = next(
            item for item in damaged["search_tree_certificate"]["nodes"]
            if item["kind"] == "PRUNED_BOUND"
        )
        node["incumbent_assignment_index"] = 1
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, {}, damaged
        ))

    def test_search_tree_farkas_prune_witness_tampering_is_rejected(self):
        field = MultiQuadraticField(())
        zero, half, one = (
            field.rational(0), field.rational(F(1, 2)), field.rational(1)
        )
        piece = _pair_result(field, zero, (
            SimpleNamespace(lower=zero, upper=half,
                            intercept=zero, slope=zero),
            SimpleNamespace(lower=half, upper=one,
                            intercept=zero, slope=zero),
        ))
        pairs = {("a", "b"): piece, ("b", "a"): piece}
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(3, 4), "v": F(3, 4)}
        result = solve_coupled_algebraic_vertex_reference(
            pairs, edges, external
        )
        tampered = copy.deepcopy(result)
        node = next(
            item for item in tampered["search_tree_certificate"]["nodes"]
            if item["kind"] == "PRUNED_INFEASIBLE"
        )
        node["relaxation_proof"]["farkas_certificate"]["normalization"] = {
            "coefficients": [["0", "1"]]
        }
        self.assertFalse(verify_coupled_algebraic_certificate(
            pairs, edges, external, tampered
        ))

if __name__ == "__main__":
    unittest.main()
