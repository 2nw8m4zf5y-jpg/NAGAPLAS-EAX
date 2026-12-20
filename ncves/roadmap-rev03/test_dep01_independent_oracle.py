"""Fail-closed tests for the DEP-01 engineering reference oracle."""
from __future__ import annotations

import unittest

from dep01_independent_oracle import (
    OWNER_DECISION_BLOB_SHA,
    evaluate_dep01_graph,
    verify_dep01,
)


def valid_inputs():
    fixture = {
        "payload": {
            "edges": [
                {
                    "relation_id": "NCVES-DEP-01-EDGE-A-TO-B",
                    "source": {"node_id": "A"},
                    "target": {"node_id": "B"},
                    "relation_type": "CONSTRAINS",
                    "dependency_class": "HARD_PREREQUISITE",
                    "strict_prerequisite": True,
                },
                {
                    "relation_id": "NCVES-DEP-01-EDGE-B-TO-A",
                    "source": {"node_id": "B"},
                    "target": {"node_id": "A"},
                    "relation_type": "CONSTRAINS",
                    "dependency_class": "HARD_PREREQUISITE",
                    "strict_prerequisite": True,
                },
            ],
            "decision": {
                "decision_id": "NCVES-DEP01-OWNER-DECISION-002",
                "decision_actor": "DELEGATED_ENGINEERING_AUTHORITY",
            },
            "scope_limit": "TEST_FIXTURE_ONLY_NOT_A_PRODUCTION_DEPENDENCY_ASSERTION",
        }
    }
    record = {"test_id": "NCVES-RM-DEP-01"}
    observation = {
        "strongly_connected_components": [["A", "B"]],
        "case_decision": "BLOCKED",
        "original_edges_preserved": True,
        "metadata_validation": {
            "decision": "PASS",
            "decision_record_blob_sha": OWNER_DECISION_BLOB_SHA,
        },
    }
    return record, fixture, observation


class Dep01ReferenceOracleFailClosedTests(unittest.TestCase):
    def test_graph_reference_computation_matches_the_frozen_negative_control(self):
        _, fixture, _ = valid_inputs()
        result = evaluate_dep01_graph(fixture["payload"])
        self.assertEqual(result["verdict"], "PASS")
        self.assertEqual(result["actual_scc"], [["A", "B"]])
        self.assertEqual(result["actual_decision"], "BLOCKED")

    def test_overall_decision_is_blocked_without_authenticated_owner_authority(self):
        record, fixture, observation = valid_inputs()
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "BLOCKED")
        self.assertEqual(result["oracle_type"], "ENGINEERING_REFERENCE_ORACLE")
        self.assertEqual(
            result["independence_scope"],
            "ALGORITHMIC_ONLY; NOT ROLE-INDEPENDENT OR OWNER-AUTHORITY-AUTHENTICATED",
        )
        self.assertEqual(result["graph_verdict"], "PASS")
        self.assertTrue(result["owner_decision_content_verified"])
        self.assertFalse(result["owner_authority_authenticated"])
        self.assertEqual(
            result["authority_gaps"],
            ["OWNER_AUTHORITY_NOT_AUTHENTICATED"],
        )
        self.assertEqual(result["errors"], [])

    def test_fixture_cannot_self_assert_authenticated_owner_authority(self):
        record, fixture, observation = valid_inputs()
        fixture["owner_authority_authenticated"] = True
        fixture["payload"]["owner_authority_authenticated"] = True
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "BLOCKED")
        self.assertFalse(result["owner_authority_authenticated"])
        self.assertIn(
            "OWNER_AUTHORITY_NOT_AUTHENTICATED",
            result["authority_gaps"],
        )

    def test_mismatched_owner_decision_blob_is_a_hard_failure(self):
        record, fixture, observation = valid_inputs()
        observation["metadata_validation"]["decision_record_blob_sha"] = "0" * 40
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(result["decision"], "FAIL")
        self.assertIn("OWNER_DECISION_RECORD_BLOB_MISMATCH", result["errors"])
        self.assertFalse(result["owner_authority_authenticated"])



    def test_aud022_f001_baseline_reproduction_empty_original_edges_with_true_flag(self):
        """Reproduce the pre-fix oracle accepting a lost edge list when the flag lies."""
        record, fixture, observation = valid_inputs()
        observation["original_edges"] = []
        result = verify_dep01(record, fixture, observation)
        self.assertEqual(
            result["graph_verdict"],
            "FAIL",
            "baseline oracle incorrectly accepted an empty original_edges list",
        )
        self.assertEqual(result["decision"], "FAIL")
        self.assertIn("SUT_ORIGINAL_EDGE_COUNT_MISMATCH", result["errors"])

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
