"""Fail-closed DEP-01 graph tests with an explicit original-record observability limit."""
from __future__ import annotations

from copy import deepcopy
import json
import random
import sqlite3
from pathlib import Path
import unittest
from unittest.mock import patch

from adapters.dep01 import observe_dep01
from ncves.engine.dependency_graph import cyclic_edges, strongly_connected_components
from dep01_independent_oracle import evaluate_dep01_graph, verify_dep01

FIXTURE_PATH = Path(__file__).resolve().parent / "fixtures" / "dependencies" / "NCVES-RM-DEP-01.json"


def valid_inputs():
    fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    record = {"test_id": "NCVES-RM-DEP-01"}
    observation = observe_dep01(record, fixture)
    return record, fixture, observation


class Dep01ReferenceOracleFailClosedTests(unittest.TestCase):
    def assert_oracle_failure(self, record, fixture, observation, *expected_errors):
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        for expected_error in expected_errors:
            self.assertIn(expected_error, result["errors"])
        return result

    def assert_fixture_mutation_rejected(self, mutate, *expected_errors):
        record, fixture, _ = valid_inputs()
        mutate(fixture["payload"])
        observation = observe_dep01(record, fixture)
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertEqual(result["graph_verdict"], "FAIL")
        for expected_error in expected_errors:
            self.assertIn(expected_error, result["errors"])
        return result

    def test_graph_reference_computation_matches_the_frozen_negative_control(self):
        _, fixture, _ = valid_inputs()
        result = evaluate_dep01_graph(fixture["payload"])
        self.assertEqual(result["verdict"], "PASS")
        self.assertEqual(result["actual_scc"], [["A", "B"]])
        self.assertEqual(result["actual_decision"], "BLOCKED")
        self.assertEqual(
            result["actual_cyclic_edge_ids"],
            ["NCVES-DEP-01-EDGE-A-TO-B", "NCVES-DEP-01-EDGE-B-TO-A"],
        )

    def test_valid_sut_observation_has_graph_pass_but_overall_authority_blocked(self):
        record, fixture, observation = valid_inputs()
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "BLOCKED")
        self.assertEqual(result["graph_verdict"], "PASS")
        self.assertEqual(result["oracle_type"], "ENGINEERING_REFERENCE_ORACLE")
        self.assertEqual(
            result["independence_scope"],
            "ALGORITHMIC_ONLY; NOT ROLE-INDEPENDENT OR OWNER-AUTHORITY-AUTHENTICATED",
        )
        self.assertTrue(result["original_edges_verified"])
        self.assertTrue(result["observed_edge_ids_verified"])
        self.assertEqual(result["original_edge_preservation_status"], "ENGINEERING_REFERENCE_VERIFIED_AT_FUNCTION_RETURN_BOUNDARY")
        self.assertTrue(result["cyclic_edge_ids_verified"])
        self.assertTrue(result["owner_decision_content_verified"])
        self.assertFalse(result["owner_authority_authenticated"])
        self.assertEqual(result["authority_gaps"], ["OWNER_AUTHORITY_NOT_AUTHENTICATED"])
        self.assertEqual(result["errors"], [])
        self.assertEqual(observation["execution_scope"], "GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
        self.assertEqual(observation["sut_outputs"]["original_edge_records"], fixture["payload"]["edges"])
        self.assertEqual(set(observation["sut_outputs"]), {"strongly_connected_components", "original_edge_records"})
        self.assertTrue(observation["adapter_assessment"]["adapter_derived"]["original_edges_preserved"])
        self.assertNotIn("case_decision", observation)
        self.assertNotIn("disposition", observation)

    def test_fixture_cannot_self_assert_authenticated_owner_authority(self):
        record, fixture, observation = valid_inputs()
        fixture["owner_authority_authenticated"] = True
        fixture["payload"]["owner_authority_authenticated"] = True
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "BLOCKED")
        self.assertFalse(result["owner_authority_authenticated"])
        self.assertEqual(result["authority_gaps"], ["OWNER_AUTHORITY_NOT_AUTHENTICATED"])

    def test_mismatched_owner_decision_blob_is_a_hard_failure(self):
        record, fixture, observation = valid_inputs()
        observation["adapter_assessment"]["metadata_validation"]["decision_record_blob_sha"] = "0" * 40
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertIn("OWNER_DECISION_RECORD_BLOB_MISMATCH", result["errors"])
        self.assertFalse(result["owner_authority_authenticated"])

    def test_original_edge_preservation_and_durable_reload_are_verified_separately(self):
        record, fixture, observation = valid_inputs()
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["graph_verdict"], "PASS")
        self.assertEqual(result["decision"], "BLOCKED")
        self.assertEqual(result["original_edge_preservation_status"], "ENGINEERING_REFERENCE_VERIFIED_AT_FUNCTION_RETURN_BOUNDARY")
        self.assertTrue(result["original_edges_verified"])
        self.assertTrue(result["observed_edge_ids_verified"])
        self.assertTrue(result["durable_persistence_verified"])
        self.assertEqual(result["durable_persistence_status"], "ENGINEERING_REFERENCE_VERIFIED_ACROSS_PROCESS_RELOAD")
        persistence = observation["persistence_observation"]
        self.assertEqual(persistence["status"], "PERSISTED_AND_RELOADED")
        self.assertTrue(persistence["writer_process_terminated_before_reload"])
        self.assertNotEqual(persistence["writer_process_id"], persistence["reader_process_id"])
        self.assertTrue(persistence["readback_exact_match"])

    def test_oracle_rejects_tampered_persisted_snapshot_bytes(self):
        record, fixture, observation = valid_inputs()
        persistence = observation["persistence_observation"]
        connection = sqlite3.connect(persistence["database_path_absolute"])
        try:
            connection.execute(
                "UPDATE dependency_snapshots SET payload = ? WHERE graph_id = ?",
                (sqlite3.Binary(b'{"tampered":true}'), persistence["graph_id"]),
            )
            connection.commit()
        finally:
            connection.close()
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertIn("PERSISTED_SNAPSHOT_SHA256_MISMATCH", result["persistence_errors"])

    def test_oracle_rejects_missing_persisted_snapshot_database(self):
        record, fixture, observation = valid_inputs()
        Path(observation["persistence_observation"]["database_path_absolute"]).unlink()
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertIn("DURABLE_PERSISTENCE_DATABASE_MISSING", result["persistence_errors"])

    def test_oracle_rejects_reused_writer_and_reader_process_identity(self):
        record, fixture, observation = valid_inputs()
        persistence = observation["persistence_observation"]
        persistence["reader_process_id"] = persistence["writer_process_id"]
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertIn("PERSISTENCE_WRITER_READER_PROCESS_NOT_DISTINCT", result["persistence_errors"])

    def test_fabricated_original_edge_observation_claim_is_rejected(self):
        record, fixture, observation = valid_inputs()
        observation["sut_outputs"]["original_edge_records"][0]["rationale"] = "fabricated"
        self.assert_oracle_failure(
            record, fixture, observation, "SUT_ORIGINAL_EDGE_RECORDS_MISMATCH"
        )

    def test_single_missing_cyclic_edge_output_is_rejected(self):
        record, fixture, observation = valid_inputs()
        observation["sut_outputs"]["original_edge_records"].pop()
        self.assert_oracle_failure(record, fixture, observation, "SUT_ORIGINAL_EDGE_RECORDS_MISMATCH")

    def test_reversed_edge_direction_in_input_is_rejected(self):
        def mutate(payload):
            edge = payload["edges"][0]
            edge["source"]["node_id"], edge["target"]["node_id"] = (
                edge["target"]["node_id"], edge["source"]["node_id"]
            )
        self.assert_fixture_mutation_rejected(mutate)

    def test_relation_type_mutation_in_input_is_rejected(self):
        self.assert_fixture_mutation_rejected(
            lambda payload: payload["edges"][0].update(relation_type="INFORMS"),
            
        )

    def test_dependency_class_mutation_in_input_is_rejected(self):
        self.assert_fixture_mutation_rejected(
            lambda payload: payload["edges"][0].update(dependency_class="OPTIONAL_RELATIONSHIP"),
            
        )

    def test_strict_prerequisite_mutation_in_input_is_rejected(self):
        self.assert_fixture_mutation_rejected(
            lambda payload: payload["edges"][0].update(strict_prerequisite=False),
            
        )

    def test_edge_id_substitution_in_input_is_rejected(self):
        self.assert_fixture_mutation_rejected(
            lambda payload: payload["edges"][0].update(relation_id="UNREGISTERED-EDGE-ID"),
            
        )

    def test_unknown_edge_insertion_is_rejected(self):
        def mutate(payload):
            unknown = deepcopy(payload["edges"][0])
            unknown["relation_id"] = "UNKNOWN-EDGE"
            payload["edges"].append(unknown)
        self.assert_fixture_mutation_rejected(mutate)

    def test_duplicate_edge_insertion_is_rejected(self):
        def mutate(payload):
            payload["edges"].append(deepcopy(payload["edges"][0]))
        self.assert_fixture_mutation_rejected(mutate)

    def test_missing_input_edge_is_rejected(self):
        def mutate(payload):
            payload["edges"].pop()
        self.assert_fixture_mutation_rejected(mutate)

    def test_correct_scc_and_edge_records_do_not_mask_owner_authority_blocker(self):
        record, fixture, observation = valid_inputs()
        self.assertEqual(observation["sut_outputs"]["strongly_connected_components"], [["A", "B"]])
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["graph_verdict"], "PASS")
        self.assertTrue(result["original_edges_verified"])
        self.assertEqual(result["original_edge_preservation_status"], "ENGINEERING_REFERENCE_VERIFIED_AT_FUNCTION_RETURN_BOUNDARY")
        self.assertEqual(result["decision"], "BLOCKED")
        self.assertFalse(result["owner_authority_authenticated"])

    def test_metadata_pass_cannot_override_invalid_edge_content(self):
        record, fixture, _ = valid_inputs()
        fixture["payload"]["edges"][0]["relation_type"] = "INFORMS"
        observation = observe_dep01(record, fixture)
        self.assertEqual(observation["adapter_assessment"]["metadata_validation"]["decision"], "PASS")
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertEqual(result["graph_verdict"], "FAIL")
        self.assertIn("EDGE_NCVES-DEP-01-EDGE-A-TO-B_STRICT_SEMANTICS_MISMATCH", result["errors"])

    def test_cyclic_edge_ids_must_match_the_independent_cycle_result(self):
        record, fixture, observation = valid_inputs()
        observation["adapter_assessment"]["adapter_derived"]["cyclic_edge_ids"][0] = "UNKNOWN-EDGE"
        self.assert_oracle_failure(record, fixture, observation, "ADAPTER_DERIVED_CYCLIC_EDGE_IDS_MISMATCH")

    def test_malformed_graph_returns_fail_closed_without_key_error(self):
        record, fixture, observation = valid_inputs()
        fixture["payload"]["edges"] = "not-a-list"
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertEqual(result["graph_verdict"], "FAIL")
        self.assertEqual(result["algorithm"], "PAIRWISE_REACHABILITY_EQUIVALENCE_CLASSES")
        self.assertIn("EDGES_NOT_A_LIST", result["errors"])


    def test_sut_boundary_dropping_all_cyclic_edges_is_rejected(self):
        record, fixture, _ = valid_inputs()
        with patch("adapters.dep01.cyclic_edges", return_value=[]):
            observation = observe_dep01(record, fixture)
        self.assertEqual(observation["sut_outputs"]["strongly_connected_components"], [["A", "B"]])
        self.assertEqual(observation["adapter_assessment"]["adapter_derived"]["cyclic_edge_ids"], [])
        self.assert_oracle_failure(
            record, fixture, observation, "SUT_CYCLIC_EDGE_IDS_MISMATCH"
        )

    def test_sut_boundary_dropping_one_cyclic_edge_is_rejected(self):
        record, fixture, _ = valid_inputs()
        one_edge = [{"id": "NCVES-DEP-01-EDGE-A-TO-B"}]
        with patch("adapters.dep01.cyclic_edges", return_value=one_edge):
            observation = observe_dep01(record, fixture)
        self.assertEqual(observation["sut_outputs"]["strongly_connected_components"], [["A", "B"]])
        self.assertEqual(observation["adapter_assessment"]["adapter_derived"]["cyclic_edge_ids"], ["NCVES-DEP-01-EDGE-A-TO-B"])
        self.assert_oracle_failure(
            record, fixture, observation, "SUT_CYCLIC_EDGE_IDS_MISMATCH"
        )

    def test_sut_boundary_substituted_cyclic_edge_id_is_rejected(self):
        record, fixture, _ = valid_inputs()
        forged_edge = [{"id": "UNREGISTERED-SUT-EDGE"}]
        with patch("adapters.dep01.cyclic_edges", return_value=forged_edge):
            observation = observe_dep01(record, fixture)
        self.assertEqual(observation["adapter_assessment"]["adapter_derived"]["cyclic_edge_ids"], ["UNREGISTERED-SUT-EDGE"])
        self.assert_oracle_failure(
            record, fixture, observation, "SUT_CYCLIC_EDGE_IDS_MISMATCH"
        )

    def test_sut_boundary_incorrect_scc_projection_is_rejected(self):
        record, fixture, _ = valid_inputs()
        with patch("adapters.dep01.strongly_connected_components", return_value=[]):
            observation = observe_dep01(record, fixture)
        self.assertEqual(observation["sut_outputs"]["strongly_connected_components"], [])
        self.assert_oracle_failure(
            record, fixture, observation, "SUT_SCC_DIFFERS_FROM_INDEPENDENT_ORACLE"
        )

    def test_sut_boundary_returns_complete_original_cyclic_edge_records_without_promoting_acceptance(self):
        record, fixture, _ = valid_inputs()
        observation = observe_dep01(record, fixture)
        self.assertEqual(observation["sut_outputs"]["strongly_connected_components"], [["A", "B"]])
        self.assertEqual(observation["sut_outputs"]["original_edge_records"], fixture["payload"]["edges"])
        self.assertEqual(observation["adapter_assessment"]["adapter_derived"]["normalized_original_edges"], fixture["expected_observation"]["original_edges"])
        self.assertNotIn("cyclic_edge_ids", observation["sut_outputs"])
        self.assertNotIn("original_edges_preserved", observation["sut_outputs"])
        self.assertEqual(observation["adapter_assessment"]["adapter_derived"]["observed_edge_ids"], fixture["expected_observation"]["observed_edge_ids"])
        self.assertTrue(observation["adapter_assessment"]["adapter_derived"]["original_edges_preserved"])
        self.assertEqual(observation["adapter_assessment"]["adapter_derived"]["original_edge_preservation_status"], "SUT_RETURNED_FULL_CYCLIC_EDGE_RECORDS")
        self.assertEqual(observation["execution_scope"], "GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
        self.assertNotIn("case_decision", observation)
        self.assertNotIn("disposition", observation)
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["graph_verdict"], "PASS")
        self.assertTrue(result["original_edges_verified"])
        self.assertTrue(result["observed_edge_ids_verified"])
        self.assertEqual(result["decision"], "BLOCKED")

    def test_real_sut_boundary_dropped_edge_input_changes_projection_and_fails_oracle(self):
        record, fixture, _ = valid_inputs()
        fixture["payload"]["edges"].pop()
        observation = observe_dep01(record, fixture)
        self.assertEqual(observation["execution_scope"], "GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
        self.assertEqual(observation["sut_outputs"]["strongly_connected_components"], [])
        self.assertFalse(observation["adapter_assessment"]["adapter_derived"]["cycle_present"])
        self.assertEqual(observation["adapter_assessment"]["adapter_derived"]["cyclic_edge_ids"], [])
        self.assertEqual(observation["adapter_assessment"]["adapter_derived"]["original_edge_preservation_status"], "SUT_RETURNED_FULL_CYCLIC_EDGE_RECORDS")
        self.assertTrue(observation["adapter_assessment"]["adapter_derived"]["original_edges_preserved"])
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertEqual(result["graph_verdict"], "FAIL")

    def test_real_sut_boundary_reversed_edge_input_changes_projection_and_fails_oracle(self):
        record, fixture, _ = valid_inputs()
        edge = fixture["payload"]["edges"][0]
        edge["source"]["node_id"], edge["target"]["node_id"] = edge["target"]["node_id"], edge["source"]["node_id"]
        observation = observe_dep01(record, fixture)
        self.assertEqual(observation["execution_scope"], "GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
        self.assertEqual(observation["sut_outputs"]["strongly_connected_components"], [])
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertEqual(result["graph_verdict"], "FAIL")

    def test_real_sut_boundary_duplicate_edge_is_not_silently_normalized(self):
        record, fixture, _ = valid_inputs()
        fixture["payload"]["edges"].append(deepcopy(fixture["payload"]["edges"][0]))
        observation = observe_dep01(record, fixture)
        self.assertEqual(len(observation["adapter_assessment"]["adapter_derived"]["cyclic_edge_ids"]), 3)
        self.assertEqual(observation["adapter_assessment"]["adapter_derived"]["original_edge_preservation_status"], "SUT_RETURNED_FULL_CYCLIC_EDGE_RECORDS")
        self.assertTrue(observation["adapter_assessment"]["adapter_derived"]["original_edges_preserved"])
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertEqual(result["graph_verdict"], "FAIL")

    def test_seeded_randomized_scc_matches_independent_pairwise_reachability_oracle(self):
        def independent_scc(nodes, edges):
            reach = {node: {node} for node in nodes}
            for edge in edges:
                reach[edge["source_node"]].add(edge["target_node"])
            for pivot in nodes:
                for source in nodes:
                    if pivot in reach[source]:
                        reach[source].update(reach[pivot])
            components = []
            remaining = set(nodes)
            while remaining:
                first = min(remaining)
                component = sorted(node for node in nodes if node in reach[first] and first in reach[node])
                if len(component) > 1 or any(
                    edge["source_node"] == first and edge["target_node"] == first for edge in edges
                ):
                    components.append(component)
                remaining.difference_update(component)
            return sorted(components)

        rng = random.Random(20261221)
        nodes = ["A", "B", "C", "D", "E"]
        for case_index in range(120):
            edges = []
            for source in nodes:
                for target in nodes:
                    if rng.random() < 0.24:
                        edges.append({
                            "id": f"case-{case_index}-edge-{len(edges)}",
                            "source_node": source,
                            "target_node": target,
                        })
            with self.subTest(case=case_index):
                expected = independent_scc(nodes, edges)
                self.assertEqual(strongly_connected_components(nodes, edges), expected)
                cyclic = cyclic_edges(edges)
                expected_ids = sorted(
                    edge["id"] for edge in edges
                    if any(edge["source_node"] in component and edge["target_node"] in component for component in expected)
                )
                self.assertEqual([edge["id"] for edge in cyclic], expected_ids)

    
    def test_sut_boundary_mutated_original_record_is_rejected(self):
        record, fixture, _ = valid_inputs()
        from ncves.engine.dependency_graph import cyclic_edges as production_cyclic_edges
        def tampered(edges):
            returned = production_cyclic_edges(edges)
            returned[0]["rationale"] = "tampered after SUT return"
            return returned
        with patch("adapters.dep01.cyclic_edges", side_effect=tampered):
            observation = observe_dep01(record, fixture)
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["graph_verdict"], "FAIL")
        self.assertIn("SUT_ORIGINAL_EDGE_RECORDS_MISMATCH", result["graph_errors"])

    def test_adapter_rejects_malformed_raw_edge_without_key_error(self):
        record, fixture, _ = valid_inputs()
        fixture["payload"]["edges"][0]["source"] = "A"
        with self.assertRaisesRegex(ValueError, "source/target must be objects"):
            observe_dep01(record, fixture)

    def test_adapter_rejects_malformed_source_locator_without_key_error(self):
        mutations = (
            lambda edge: edge.update(source_locator=[]),
            lambda edge: edge.update(source_locator=[None]),
            lambda edge: edge.update(source_locator=[{"repository": "2nw8m4zf5y-jpg/Documents"}]),
            lambda edge: edge.update(source_locator=[{
                "source": "NCGS §6",
                "repository": "2nw8m4zf5y-jpg/Documents",
                "path": "contracts/canonical/NCGS.md",
                "commit_sha": "g" * 40,
                "blob_sha": "2eab2b84e087d60aba96e736aa000d7ae119d95d",
            }]),
        )
        expected_messages = (
            "source_locator must be a non-empty list",
            r"source_locator\[0\] must be an object",
            r"source_locator\[0\] source is invalid",
            r"source_locator\[0\] commit_sha must be a lowercase Git SHA-1",
        )
        for mutate, message in zip(mutations, expected_messages):
            with self.subTest(message=message):
                record, fixture, _ = valid_inputs()
                mutate(fixture["payload"]["edges"][0])
                with self.assertRaisesRegex(ValueError, message):
                    observe_dep01(record, fixture)

    def test_scc_empty_graph_and_parallel_edges_preserve_every_cyclic_record(self):
        self.assertEqual(strongly_connected_components([], []), [])
        self.assertEqual(cyclic_edges([]), [])
        edges = [
            {"id": "ab-1", "source_node": "A", "target_node": "B", "payload": {"owner": "one"}},
            {"id": "ab-2", "source_node": "A", "target_node": "B", "payload": {"owner": "two"}},
            {"id": "ba-1", "source_node": "B", "target_node": "A", "payload": {"owner": "three"}},
        ]
        self.assertEqual(strongly_connected_components(["A", "B"], edges), [["A", "B"]])
        self.assertEqual(cyclic_edges(edges), sorted(edges, key=lambda edge: edge["id"]))


    def test_cyclic_edges_accepts_full_raw_records_and_returns_original_objects(self):
        edges = [
            {
                "relation_id": "edge-b-c",
                "source": {"node_id": "B", "revision": "rev-1"},
                "target": {"node_id": "C", "revision": "rev-1"},
                "owner": "owner-bc",
                "rationale": "outside the cycle",
                "source_locator": [{"path": "bc.md", "blob_sha": "b" * 40}],
            },
            {
                "relation_id": "edge-b-a",
                "source": {"node_id": "B", "revision": "rev-1"},
                "target": {"node_id": "A", "revision": "rev-1"},
                "owner": "owner-ba",
                "rationale": "reverse cycle edge",
                "source_locator": [{"path": "ba.md", "blob_sha": "a" * 40}],
            },
            {
                "relation_id": "edge-a-b",
                "source": {"node_id": "A", "revision": "rev-1"},
                "target": {"node_id": "B", "revision": "rev-1"},
                "owner": "owner-ab",
                "rationale": "forward cycle edge",
                "source_locator": [{"path": "ab.md", "blob_sha": "c" * 40}],
                "unmodeled_extension": {"preserve": [1, 2, 3]},
            },
        ]
        returned = cyclic_edges(edges)
        self.assertEqual([edge["relation_id"] for edge in returned], ["edge-a-b", "edge-b-a"])
        self.assertIs(returned[0], edges[2])
        self.assertIs(returned[1], edges[1])
        self.assertEqual(returned[0]["source_locator"], edges[2]["source_locator"])
        self.assertEqual(returned[0]["unmodeled_extension"], {"preserve": [1, 2, 3]})

    def test_scc_large_chain_and_cycle_do_not_depend_on_python_recursion_limit(self):
        nodes = [f"N{index:04d}" for index in range(1500)]
        chain = [
            {"id": f"E{index:04d}", "source_node": nodes[index], "target_node": nodes[index + 1]}
            for index in range(len(nodes) - 1)
        ]
        self.assertEqual(strongly_connected_components(nodes, chain), [])
        cycle = chain + [{"id": "E-CLOSE", "source_node": nodes[-1], "target_node": nodes[0]}]
        self.assertEqual(strongly_connected_components(nodes, cycle), [nodes])


    def test_adapter_rejects_malformed_decision_container_without_attribute_error(self):
        for malformed_decision in (None, [], "invalid", 7):
            with self.subTest(decision=malformed_decision):
                record, fixture, _ = valid_inputs()
                fixture["payload"]["decision"] = malformed_decision
                with self.assertRaisesRegex(ValueError, "decision must be an object"):
                    observe_dep01(record, fixture)

    def test_adapter_rejects_missing_or_malformed_decision_identity_without_attribute_error(self):
        malformed_decisions = (
            {},
            {"decision_id": None, "decision_actor": "DELEGATED_ENGINEERING_AUTHORITY"},
            {"decision_id": "NCVES-DEP01-OWNER-DECISION-002", "decision_actor": []},
        )
        for malformed_decision in malformed_decisions:
            with self.subTest(decision=malformed_decision):
                record, fixture, _ = valid_inputs()
                fixture["payload"]["decision"] = malformed_decision
                with self.assertRaisesRegex(ValueError, "decision identity/actor mismatch"):
                    observe_dep01(record, fixture)

if __name__ == "__main__":
    unittest.main()
