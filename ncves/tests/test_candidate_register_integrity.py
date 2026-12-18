from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

NCVES_ROOT = Path(__file__).resolve().parents[1]
ROADMAP = NCVES_ROOT / "roadmap-rev03"
SOURCES = ROADMAP / "sources"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def git_blob_sha(content: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(content)).encode() + b"\0" + content).hexdigest()


class CandidateRegisterIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frozen = load(ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json")
        cls.predecessor = load(ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.3_CANDIDATE.json")
        cls.candidate = load(ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.4_CANDIDATE.json")
        cls.manifest = load(SOURCES / "NCVES_REV03_SOURCE_SNAPSHOT_MANIFEST_v0.2.json")
        cls.oracle = load(ROADMAP / "NCVES_PHASE_GATE_ORACLE_MATRIX_v0.1.json")
        cls.matrix = load(ROADMAP / "NCVES_REV03_FUNCTIONAL_EXECUTION_READINESS_MATRIX_v0.8_CANDIDATE.json")
        cls.disposition = load(ROADMAP / "NCVES_REV03_TEST_DISPOSITION_REGISTER_v0.8_CANDIDATE.json")

    def test_frozen_and_predecessor_identities_are_unchanged(self):
        self.assertEqual(git_blob_sha((ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_bytes()),
                         "d741c5604ab8c32c03fa821eda8a22b6624bafe9")
        self.assertEqual(git_blob_sha((ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.3_CANDIDATE.json").read_bytes()),
                         "74460ed6246e738b0dc15fcc8320343a95ca989e")
        self.assertEqual(len(self.frozen["tests"]), 250)
        self.assertEqual([x["test_id"] for x in self.frozen["tests"]],
                         [x["test_id"] for x in self.candidate["tests"]])

    def test_source_manifest_pins_supplemental_phase_gate_spec(self):
        source = next(x for x in self.manifest["sources"]
                      if x["source_id"] == "SRC-NCVES-PHASE-GATE-SPEC-v0.2")
        self.assertEqual(source["blob_sha"], self.oracle["source"]["blob_sha"])
        self.assertEqual(source["commit_sha"], self.oracle["source"]["commit_sha"])
        snapshot = SOURCES / "SRC-NCVES-PHASE-GATE-SPEC-v0.2.md"
        self.assertEqual(git_blob_sha(snapshot.read_bytes()), source["blob_sha"])
        self.assertEqual(source["status"], "DRAFT / NOT APPROVED")
        self.assertEqual(self.manifest["register_lineage"][1]["blob_sha"],
                         "d741c5604ab8c32c03fa821eda8a22b6624bafe9")

    def test_all_26_phase_gate_tests_are_bound_to_exact_specification(self):
        source_id = "SRC-NCVES-PHASE-GATE-SPEC-v0.2"
        rows = [x for x in self.candidate["tests"]
                if x["test_id"].startswith("NCVES-RM-PHASE-") or x["test_id"].startswith("NCVES-RM-GATE-")]
        self.assertEqual(len(rows), 26)
        for row in rows:
            binding = next(x for x in row["source_bindings"] if x["source_id"] == source_id)
            self.assertEqual(binding["blob_sha"], self.oracle["source"]["blob_sha"])
            self.assertEqual(binding["commit_sha"], self.oracle["source"]["commit_sha"])
            self.assertEqual(row["test_specification_status"],
                             "ENGINEERING_SPECIFIED_PENDING_INDEPENDENT_AUDITOR")
            self.assertTrue(row["pass_oracle"])
            self.assertTrue(row["fail_oracle"])
            self.assertTrue(row["blocked_condition"])
            self.assertEqual(row["execution_status"], "NOT EXECUTED")

    def test_phase_gate_oracle_matrix_maps_14_phases_and_12_gates(self):
        self.assertEqual(len(self.oracle["phases"]), 14)
        self.assertEqual(len(self.oracle["gates"]), 12)
        for phase in self.oracle["phases"]:
            self.assertIn("PASS criteria", phase["fields"])
            self.assertIn("FAIL criteria", phase["fields"])
            self.assertIn("BLOCKED criteria", phase["fields"])
            self.assertIn("Mandatory test", phase["fields"])
        for gate in self.oracle["gates"]:
            self.assertIn("PASS criteria", gate["fields"])
            self.assertIn("FAIL criteria", gate["fields"])
            self.assertIn("BLOCKED criteria", gate["fields"])
            self.assertIn("Mandatory test", gate["fields"])

    def test_readiness_candidate_reclassifies_only_specified_cases(self):
        expected = {"A_READY_NOW": 0, "B_AFTER_FIXTURE_CREATION": 0,
                    "C_SPECIFICATION_BLOCKED": 0, "D_EXTERNAL_CAPABILITY_BLOCKED": 53,
                    "E_OWNER_DECISION_REQUIRED": 34, "F_AUDITOR_VERIFICATION_REQUIRED": 163}
        self.assertEqual(self.matrix["category_counts"], expected)
        self.assertEqual(self.disposition["candidate_readiness_counts"], expected)
        ids = {x["test_id"] for x in self.matrix["tests"]
               if x["candidate_readiness_category"] == "F_AUDITOR_VERIFICATION_REQUIRED"}
        self.assertTrue({"NCVES-RM-GOV-001", "NCVES-RM-GOV-002", "NCVES-RM-GOV-003"} <= ids)
        self.assertEqual(self.candidate["status"],
                         "PROPOSED SUCCESSOR CANDIDATE / DRAFT / NOT APPROVED / NOT FROZEN")
        self.assertEqual(self.candidate["freeze"]["state"], "NOT FROZEN")
        self.assertEqual(self.candidate["change_control"]["authorized_decision"], "PENDING_OWNER_DECISION")

    def test_reclassification_does_not_claim_execution_or_independent_verification(self):
        affected = ({f"NCVES-RM-PHASE-{i:02}" for i in range(14)}
                    | {f"NCVES-RM-GATE-{i:02}" for i in range(1, 8)}
                    | {"NCVES-RM-GOV-001", "NCVES-RM-GOV-002", "NCVES-RM-GOV-003"})
        rows = {x["test_id"]: x for x in self.matrix["tests"]}
        for test_id in affected:
            row = rows[test_id]
            self.assertEqual(row["candidate_readiness_category"], "F_AUDITOR_VERIFICATION_REQUIRED")
            self.assertEqual(row["execution_status"], "NOT EXECUTED")
            self.assertEqual(row["independent_verification_status"], "NOT VERIFIED")
        for i in range(8, 13):
            self.assertEqual(rows[f"NCVES-RM-GATE-{i:02}"]["candidate_readiness_category"],
                             "D_EXTERNAL_CAPABILITY_BLOCKED")
        self.assertEqual(self.candidate["execution_summary"]["functional_execution_status"],
                         "UNCHANGED; this change does not execute tests")


if __name__ == "__main__":
    unittest.main()
