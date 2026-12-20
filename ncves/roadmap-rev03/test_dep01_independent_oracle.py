"""Fail-closed tests for the non-normative DEP-01 oracle candidate."""
import unittest

from dep01_independent_oracle import evaluate_dep01_graph, verify_dep01

OWNER_BLOB = "73a920f2729572bf9a59a829b7b83ae72703a522"


def valid_fixture():
    return {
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


def valid_observation():
    return {
        "strongly_connected_components": [["A", "B"]],
        "case_decision": "BLOCKED",
        "original_edges_preserved": True,
        "metadata_validation": {
            "decision": "PASS",
            "decision_record_blob_sha": OWNER_BLOB,
        },
    }


class DEP01IndependentOracleFailClosedTests(unittest.TestCase):
    def test_graph_oracle_recomputes_frozen_reciprocal_scc(self):
        result = evaluate_dep01_graph(valid_fixture()["payload"])
        self.assertEqual("PASS", result["verdict"])
        self.assertEqual([["A", "B"]], result["actual_scc"])
        self.assertEqual("BLOCKED", result["actual_decision"])

    def test_static_owner_record_integrity_does_not_authenticate_authority(self):
        result = verify_dep01(
            {"test_id": "NCVES-RM-DEP-01"}, valid_fixture(), valid_observation()
        )
        self.assertEqual("PASS", result["graph_verdict"])
        self.assertEqual("BLOCKED", result["decision"])
        self.assertTrue(result["owner_decision_record_integrity_verified"])
        self.assertFalse(result["owner_authority_authenticated"])
        self.assertIn("OWNER_AUTHORITY_NOT_AUTHENTICATED", result["blocking_reasons"])

    def test_wrong_owner_record_blob_fails_closed(self):
        observation = valid_observation()
        observation["metadata_validation"]["decision_record_blob_sha"] = "0" * 40
        result = verify_dep01(
            {"test_id": "NCVES-RM-DEP-01"}, valid_fixture(), observation
        )
        self.assertEqual("FAIL", result["decision"])
        self.assertIn("OWNER_DECISION_RECORD_BLOB_MISMATCH", result["errors"])

    def test_changed_frozen_edge_set_fails_graph_oracle(self):
        fixture = valid_fixture()["payload"]
        fixture["edges"].pop()
        result = evaluate_dep01_graph(fixture)
        self.assertEqual("FAIL", result["verdict"])
        self.assertIn("FROZEN_STRICT_EDGE_SET_MISMATCH", result["errors"])


if __name__ == "__main__":
    unittest.main()
