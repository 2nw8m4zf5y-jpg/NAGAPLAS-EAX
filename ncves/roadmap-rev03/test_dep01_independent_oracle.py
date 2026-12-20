"""Fail-closed tests for the DEP-01 engineering reference oracle."""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import unittest

from adapters.dep01 import observe_dep01
from dep01_independent_oracle import (
    OWNER_DECISION_BLOB_SHA,
    evaluate_dep01_graph,
    verify_dep01,
)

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
        self.assertTrue(result["cyclic_edge_ids_verified"])
        self.assertTrue(result["owner_decision_content_verified"])
        self.assertFalse(result["owner_authority_authenticated"])
        self.assertEqual(result["authority_gaps"], ["OWNER_AUTHORITY_NOT_AUTHENTICATED"])
        self.assertEqual(result["errors"], [])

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
        observation["metadata_validation"]["decision_record_blob_sha"] = "0" * 40
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertIn("OWNER_DECISION_RECORD_BLOB_MISMATCH", result["errors"])
        self.assertFalse(result["owner_authority_authenticated"])

    def test_complete_loss_of_original_edges_is_rejected(self):
        record, fixture, observation = valid_inputs()
        observation["original_edges"] = []
        self.assert_oracle_failure(
            record, fixture, observation,
            "SUT_ORIGINAL_EDGE_COUNT_MISMATCH",
            "SUT_ORIGINAL_EDGE_ID_SET_MISMATCH",
            "METADATA_PASS_CONTRADICTS_OBSERVED_EDGE_DATA",
        )

    def test_single_original_edge_deletion_is_rejected(self):
        record, fixture, observation = valid_inputs()
        observation["original_edges"].pop()
        self.assert_oracle_failure(record, fixture, observation, "SUT_ORIGINAL_EDGE_COUNT_MISMATCH")

    def test_reversed_edge_direction_is_rejected(self):
        record, fixture, observation = valid_inputs()
        observation["original_edges"][0]["source"], observation["original_edges"][0]["target"] = (
            observation["original_edges"][0]["target"],
            observation["original_edges"][0]["source"],
        )
        self.assert_oracle_failure(record, fixture, observation, "SUT_ORIGINAL_EDGE_CONTENT_MISMATCH")

    def test_relation_type_mutation_is_rejected(self):
        record, fixture, observation = valid_inputs()
        observation["original_edges"][0]["relation_type"] = "INFORMS"
        self.assert_oracle_failure(record, fixture, observation, "SUT_ORIGINAL_EDGE_CONTENT_MISMATCH")

    def test_dependency_class_mutation_is_rejected(self):
        record, fixture, observation = valid_inputs()
        observation["original_edges"][0]["dependency_class"] = "OPTIONAL_RELATIONSHIP"
        self.assert_oracle_failure(record, fixture, observation, "SUT_ORIGINAL_EDGE_CONTENT_MISMATCH")

    def test_strict_prerequisite_mutation_is_rejected(self):
        record, fixture, observation = valid_inputs()
        observation["original_edges"][0]["strict_prerequisite"] = False
        self.assert_oracle_failure(record, fixture, observation, "SUT_ORIGINAL_EDGE_CONTENT_MISMATCH")

    def test_edge_id_substitution_is_rejected(self):
        record, fixture, observation = valid_inputs()
        observation["original_edges"][0]["relation_id"] = "UNREGISTERED-EDGE-ID"
        self.assert_oracle_failure(record, fixture, observation, "SUT_ORIGINAL_EDGE_ID_SET_MISMATCH")

    def test_unknown_edge_insertion_is_rejected(self):
        record, fixture, observation = valid_inputs()
        unknown = deepcopy(observation["original_edges"][0])
        unknown["relation_id"] = "UNKNOWN-EDGE"
        observation["original_edges"].append(unknown)
        self.assert_oracle_failure(
            record, fixture, observation,
            "SUT_ORIGINAL_EDGE_COUNT_MISMATCH",
            "SUT_ORIGINAL_EDGE_ID_SET_MISMATCH",
        )

    def test_duplicate_edge_insertion_is_rejected(self):
        record, fixture, observation = valid_inputs()
        observation["original_edges"].append(deepcopy(observation["original_edges"][0]))
        self.assert_oracle_failure(
            record, fixture, observation,
            "SUT_ORIGINAL_EDGE_COUNT_MISMATCH",
            "SUT_ORIGINAL_EDGE_DUPLICATE_ID",
        )

    def test_missing_original_edges_field_is_rejected(self):
        record, fixture, observation = valid_inputs()
        observation.pop("original_edges")
        self.assert_oracle_failure(record, fixture, observation, "SUT_ORIGINAL_EDGES_NOT_A_LIST")

    def test_correct_scc_does_not_mask_an_incorrect_edge_set(self):
        record, fixture, observation = valid_inputs()
        observation["original_edges"][0]["target"] = "C"
        self.assertEqual(observation["strongly_connected_components"], [["A", "B"]])
        result = self.assert_oracle_failure(
            record, fixture, observation,
            "SUT_ORIGINAL_EDGE_CONTENT_MISMATCH",
        )
        self.assertEqual(result["graph_verdict"], "FAIL")

    def test_metadata_pass_cannot_override_invalid_edge_content(self):
        record, fixture, observation = valid_inputs()
        observation["original_edges"][0]["relation_type"] = "INFORMS"
        observation["metadata_validation"]["decision"] = "PASS"
        self.assert_oracle_failure(
            record, fixture, observation,
            "SUT_ORIGINAL_EDGE_CONTENT_MISMATCH",
            "METADATA_PASS_CONTRADICTS_OBSERVED_EDGE_DATA",
        )

    def test_observed_edge_ids_must_match_the_original_edge_set(self):
        record, fixture, observation = valid_inputs()
        observation["observed_edge_ids"][0] = "UNKNOWN-EDGE"
        self.assert_oracle_failure(record, fixture, observation, "SUT_OBSERVED_EDGE_IDS_MISMATCH")

    def test_cyclic_edge_ids_must_match_the_independent_cycle_result(self):
        record, fixture, observation = valid_inputs()
        observation["cyclic_edge_ids"][0] = "UNKNOWN-EDGE"
        self.assert_oracle_failure(record, fixture, observation, "SUT_CYCLIC_EDGE_IDS_MISMATCH")

    def test_frozen_fixture_edges_cannot_be_changed_with_a_matching_sut_observation(self):
        record, fixture, observation = valid_inputs()
        fixture["payload"]["edges"][0]["target"]["node_id"] = "C"
        observation["original_edges"][0]["target"] = "C"
        result = self.assert_oracle_failure(
            record, fixture, observation,
            "FROZEN_INPUT_EDGE_SET_MISMATCH",
        )
        self.assertEqual(result["graph_verdict"], "FAIL")

    def test_malformed_graph_returns_fail_closed_without_key_error(self):
        record, fixture, observation = valid_inputs()
        fixture["payload"]["edges"] = "not-a-list"
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertEqual(result["graph_verdict"], "FAIL")
        self.assertEqual(result["algorithm"], "PAIRWISE_REACHABILITY_EQUIVALENCE_CLASSES")
        self.assertIn("EDGES_NOT_A_LIST", result["errors"])


if __name__ == "__main__":
    unittest.main()
