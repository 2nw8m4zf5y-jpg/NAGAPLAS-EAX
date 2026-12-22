"""Fail-closed integrity gates for the 250-case NCVES Level-4 baseline.

These tests validate inventory, evidence identity and lifecycle separation only.
They do NOT issue semantic verdicts or substitute for Independent Auditor review.
"""
from __future__ import annotations

import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROADMAP = Path(__file__).resolve().parent
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
from ncves.engine.phase_gate import git_blob_sha

BASELINE_PATH = ROADMAP / "records" / "NCVES_REV03_LEVEL4_250_CASE_INDIVIDUAL_BASELINE_v0.3.1.json"
REGISTER_PATH = ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
MANIFEST_PATH = ROADMAP / "NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.29.json"
PREDECESSOR_MANIFEST_PATH = ROADMAP / "NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.28.json"
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "ncves-rev03-preflight.yml"

EXPECTED_BASELINE_BLOB = "ae15d78d2d56d011b673a9ffd65173130e3161d5"
EXPECTED_REGISTER_BLOB = "d741c5604ab8c32c03fa821eda8a22b6624bafe9"
EXPECTED_PREDECESSOR_MANIFEST_BLOB = "065110ca7e9070130494847a618cb8d6c5d3cc69"
EXPECTED_RUN_ID = 50837043978
EXPECTED_SOURCE_SHA = "c935410c5cf0ba8fb10248ada7882dc8f17c6b92"
EXPECTED_ARTIFACT_ID = 17453910446
EXPECTED_ARTIFACT_SHA256 = "68a74326f4bd0ecdca80fe48fbd3f0a394437bf6bc575da5cd6353ac6d470103"
TEST_RELATIVE_PATH = "ncves/roadmap-rev03/test_level4_acceptance_gate.py"
WORKFLOW_RELATIVE_PATH = ".github/workflows/ncves-rev03-preflight.yml"


class Level4AcceptanceGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline_bytes = BASELINE_PATH.read_bytes()
        cls.register_bytes = REGISTER_PATH.read_bytes()
        cls.manifest_bytes = MANIFEST_PATH.read_bytes()
        cls.predecessor_manifest_bytes = PREDECESSOR_MANIFEST_PATH.read_bytes()
        cls.baseline = json.loads(cls.baseline_bytes.decode("utf-8"))
        cls.register = json.loads(cls.register_bytes.decode("utf-8"))
        cls.manifest = json.loads(cls.manifest_bytes.decode("utf-8"))
        cls.predecessor_manifest = json.loads(cls.predecessor_manifest_bytes.decode("utf-8"))
        cls.records = cls.baseline["records"]

    def test_exact_frozen_inventory_and_test_case_identity(self):
        self.assertEqual(git_blob_sha(self.baseline_bytes), EXPECTED_BASELINE_BLOB)
        self.assertEqual(git_blob_sha(self.register_bytes), EXPECTED_REGISTER_BLOB)
        registered = [item["test_id"] for item in self.register["tests"]]
        observed = [item["test_id"] for item in self.records]
        self.assertEqual(len(registered), 250)
        self.assertEqual(len(set(registered)), 250)
        self.assertEqual(len(observed), 250)
        self.assertEqual(len(set(observed)), 250)
        self.assertEqual(set(observed), set(registered))
        self.assertTrue(all(item["registered_item_kind"] == "TEST_CASE" for item in self.records))
        self.assertTrue(all(item["registered_function_id"] is None for item in self.records))

    def test_execution_classes_and_dispositions_are_not_collapsed(self):
        self.assertEqual(
            Counter(item["declared_execution_class"] for item in self.records),
            {"SUT_EXECUTED": 85, "CONTROL_OBSERVED": 17, "SOURCE_CAPTURE_ONLY": 148},
        )
        self.assertEqual(
            Counter(item["current_execution_disposition"] for item in self.records),
            {
                "EXECUTED_PENDING_INDEPENDENT_ORACLE": 84,
                "CONTROL_OBSERVED_PENDING_ORACLE": 17,
                "SOURCE_CAPTURE_ONLY": 148,
                "BLOCKED": 1,
            },
        )

    def test_all_84_sut_observations_still_require_auditor_oracles(self):
        pending = [
            item for item in self.records
            if item["current_execution_disposition"] == "EXECUTED_PENDING_INDEPENDENT_ORACLE"
        ]
        self.assertEqual(len(pending), 84)
        for item in pending:
            with self.subTest(test_id=item["test_id"]):
                self.assertIsNone(item["oracle"]["oracle_id"])
                self.assertEqual(item["oracle"]["oracle_status"], "NOT_REGISTERED")
                self.assertEqual(item["independent_verification_status"], "NOT VERIFIED")
                self.assertEqual(item["engineering_completion_status"], "NOT COMPLETE")
                self.assertEqual(item["audit_status"], "AUDIT_PENDING")
                self.assertEqual(item["owner_acceptance_status"], "NOT GRANTED")

    def test_all_17_control_observations_remain_nonsemantic_until_audited(self):
        controls = [
            item for item in self.records
            if item["current_execution_disposition"] == "CONTROL_OBSERVED_PENDING_ORACLE"
        ]
        self.assertEqual(len(controls), 17)
        for item in controls:
            with self.subTest(test_id=item["test_id"]):
                self.assertEqual(item["declared_execution_class"], "CONTROL_OBSERVED")
                self.assertIsNone(item["oracle"]["oracle_id"])
                self.assertEqual(item["oracle"]["oracle_status"], "NOT_REGISTERED")
                self.assertEqual(item["independent_verification_status"], "NOT VERIFIED")
                self.assertEqual(item["audit_status"], "AUDIT_PENDING")

    def test_historical_baseline_retains_original_source_only_classification(self):
        source_only = [
            item for item in self.records
            if item["current_execution_disposition"] == "SOURCE_CAPTURE_ONLY"
        ]
        self.assertEqual(len(source_only), 148)
        self.assertEqual(
            Counter(item["case_family"] for item in source_only),
            {"NCGS": 138, "CG": 10},
        )
        for item in source_only:
            with self.subTest(test_id=item["test_id"]):
                self.assertEqual(item["declared_execution_class"], "SOURCE_CAPTURE_ONLY")
                self.assertEqual(item["oracle"]["oracle_status"], "NOT_REGISTERED")
                self.assertEqual(item["independent_verification_status"], "NOT VERIFIED")
                self.assertEqual(item["audit_status"], "AUDIT_PENDING")

    def test_dep01_engineering_reference_does_not_clear_owner_or_auditor_blockers(self):
        dep01 = next(item for item in self.records if item["test_id"] == "NCVES-RM-DEP-01")
        self.assertEqual(dep01["current_execution_disposition"], "BLOCKED")
        self.assertEqual(dep01["oracle"]["oracle_type"], "ENGINEERING_REFERENCE_ORACLE")
        self.assertNotEqual(dep01["oracle"]["oracle_authority"], "INDEPENDENT_AUDITOR")
        self.assertEqual(dep01["independent_verification_status"], "NOT VERIFIED")
        self.assertEqual(dep01["engineering_completion_status"], "NOT COMPLETE")
        self.assertEqual(dep01["audit_status"], "AUDIT_PENDING")
        self.assertEqual(dep01["owner_acceptance_status"], "NOT GRANTED")
        self.assertEqual(dep01["persistence"]["status"], "NOT VERIFIED")

    def test_single_case_pass_cannot_promote_phase_or_level4_acceptance(self):
        phase00 = next(item for item in self.records if item["test_id"] == "NCVES-RM-PHASE-00")
        self.assertEqual(phase00["case_decision"], "PASS")
        self.assertEqual(phase00["current_execution_disposition"], "EXECUTED_PENDING_INDEPENDENT_ORACLE")
        self.assertEqual(phase00["engineering_completion_status"], "NOT COMPLETE")
        self.assertEqual(phase00["audit_status"], "AUDIT_PENDING")
        self.assertEqual(phase00["owner_acceptance_status"], "NOT GRANTED")

    def test_aggregate_completion_counters_remain_fail_closed(self):
        aggregate = self.baseline["aggregate_status"]
        self.assertEqual(aggregate["engineering_complete"], 0)
        self.assertEqual(aggregate["audit_verified"], 0)
        self.assertEqual(aggregate["owner_accepted"], 0)
        self.assertEqual(aggregate["functional_pass"], 0)
        self.assertEqual(aggregate["functional_fail"], 0)
        self.assertEqual(aggregate["overall"], "LEVEL4_BLOCKED_NOT_COMPLETE / NCVES_NOT_ACCEPTED")
        self.assertTrue(all(item["engineering_completion_status"] == "NOT COMPLETE" for item in self.records))
        self.assertTrue(all(item["audit_status"] == "AUDIT_PENDING" for item in self.records))
        self.assertTrue(all(item["owner_acceptance_status"] == "NOT GRANTED" for item in self.records))

    def test_run448_evidence_identity_is_consistent_across_all_cases(self):
        execution = self.baseline["execution_evidence"]
        self.assertEqual(execution["run_id"], EXPECTED_RUN_ID)
        self.assertEqual(execution["exact_checkout_sha"], EXPECTED_SOURCE_SHA)
        self.assertEqual(execution["artifact"]["artifact_id"], EXPECTED_ARTIFACT_ID)
        self.assertEqual(execution["artifact"]["sha256"], EXPECTED_ARTIFACT_SHA256)
        self.assertEqual(execution["per_case_integrity"]["evidence_hashes_recomputed_and_matched"], 250)
        self.assertEqual(execution["per_case_integrity"]["fixture_hashes_recomputed_and_matched"], 250)
        for item in self.records:
            with self.subTest(test_id=item["test_id"]):
                self.assertEqual(item["ci"]["run_id"], EXPECTED_RUN_ID)
                self.assertEqual(item["ci"]["source_commit_sha"], EXPECTED_SOURCE_SHA)
                self.assertEqual(item["evidence"]["artifact_id"], EXPECTED_ARTIFACT_ID)
                self.assertEqual(item["evidence"]["artifact_sha256"], EXPECTED_ARTIFACT_SHA256)
                self.assertTrue(item["evidence"]["sha256_recomputed_and_matched"])
                self.assertTrue(item["evidence"]["readback_verified"])

    def test_current_manifest_executes_all_148_structural_cases_without_semantic_acceptance(self):
        by_id = {item["test_id"]: item for item in self.manifest["bindings"]}
        structural = [item for item in by_id.values() if item["test_id"].startswith(("NCVES-RM-NCGS-OBL-", "NCVES-RM-CG-"))]
        self.assertEqual(len(structural), 148)
        self.assertEqual(Counter(item["execution_class"] for item in structural), {"SUT_EXECUTED": 148})
        self.assertEqual(Counter(item["execution_scope"] for item in structural), {"STRUCTURAL_NCGS_TRACEABILITY_ONLY": 148})
        self.assertTrue(all(item.get("oracle") is None for item in structural))
        self.assertEqual(self.manifest["independent_verification_count"], 0)
        self.assertEqual(self.manifest["oracle_registered_count"], 1)
        self.assertIn("NOT COMPLETE", self.manifest["completion_claim"])
        self.assertEqual(self.manifest["successor_register_blob_sha"], EXPECTED_REGISTER_BLOB)

    def test_manifest_successor_preserves_case_bindings_and_pins_this_gate(self):
        self.assertNotEqual(MANIFEST_PATH, PREDECESSOR_MANIFEST_PATH)
        self.assertEqual(git_blob_sha(self.predecessor_manifest_bytes), EXPECTED_PREDECESSOR_MANIFEST_BLOB)
        self.assertEqual(self.manifest["revision"], "4.29")
        self.assertEqual(
            self.manifest["predecessor"],
            {
                "revision": "4.27",
                "blob_sha": EXPECTED_PREDECESSOR_MANIFEST_BLOB,
                "path": "ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.27.json",
            },
        )
        self.assertEqual([x["test_id"] for x in self.manifest["bindings"]], [x["test_id"] for x in self.predecessor_manifest["bindings"]])
        old_by_id = {x["test_id"]: x for x in self.predecessor_manifest["bindings"]}
        new_by_id = {x["test_id"]: x for x in self.manifest["bindings"]}
        structural_ids = {x["test_id"] for x in self.manifest["bindings"] if x["test_id"].startswith(("NCVES-RM-NCGS-OBL-", "NCVES-RM-CG-"))}
        self.assertEqual(len(structural_ids), 148)
        for test_id, old in old_by_id.items():
            new = new_by_id[test_id]
            self.assertEqual(new["adapter"], old["adapter"], test_id)
            self.assertEqual(new.get("oracle"), old.get("oracle"), test_id)
            if test_id in structural_ids:
                self.assertEqual(old["execution_class"], "SOURCE_CAPTURE_ONLY", test_id)
                self.assertEqual(new["execution_class"], "SUT_EXECUTED", test_id)
                self.assertEqual(new["execution_scope"], "STRUCTURAL_NCGS_TRACEABILITY_ONLY", test_id)
                self.assertIsNone(new.get("oracle"), test_id)
            else:
                self.assertEqual(new, old, test_id)
        self.assertEqual(self.manifest["execution_class_counts"], {"SUT_EXECUTED": 233, "CONTROL_OBSERVED": 17, "SOURCE_CAPTURE_ONLY": 0})
        self.assertEqual(self.manifest["execution_scope_counts"], {"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS": 1, "STRUCTURAL_NCGS_TRACEABILITY_ONLY": 148})
        self.assertEqual(self.manifest["oracle_registered_count"], 1)
        self.assertEqual(self.manifest["independent_verification_count"], 0)
        self.assertIn("NOT COMPLETE", self.manifest["completion_claim"])
        test_sha = git_blob_sha(Path(__file__).read_bytes())
        workflow_sha = git_blob_sha(WORKFLOW_PATH.read_bytes())
        self.assertEqual(self.manifest["regression_test_source_pins"].get(TEST_RELATIVE_PATH), test_sha)
        self.assertEqual(self.manifest["execution_configuration_source_pins"].get(WORKFLOW_RELATIVE_PATH), workflow_sha)
        self.assertEqual(self.manifest["successor_register_blob_sha"], EXPECTED_REGISTER_BLOB)


if __name__ == "__main__":
    unittest.main()
