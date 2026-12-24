import hashlib, json, tempfile, unittest
from pathlib import Path
from fixture_authority import build_fixture_authority_manifest, validate_fixture_authority_manifest, expected_execution_scope, sha256, canonical_json

class FixtureAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ncves-fixture-authority-")
        self.root = Path(self.temp.name)
        (self.root / "canonical.json").write_text(json.dumps({
            "test_id":"CASE-001","source_revision":"SRC-1","payload":{"x":1},
            "expected_observation":{"value":1},"payload_sha256":sha256(canonical_json({"x":1}))
        }), encoding="utf-8")
        self.context = {"repository":"owner/repo","ref":"refs/heads/branch","ref_name":"branch",
            "commit_sha":"a"*40,"run_id":"12345","run_attempt":"1"}
        self.register = {"tests":[{"test_id":"CASE-001","fixture":"canonical.json","source_revision":"SRC-1"}]}
        self.manifest = {"revision":"2.35","successor_register_blob_sha":"b"*40,
            "bindings":[{"test_id":"CASE-001","fixture_path_override":"canonical.json"}]}
    def tearDown(self):
        self.temp.cleanup()
    def test_manifest_binds_register_selection_and_fixture_bytes(self):
        authority=build_fixture_authority_manifest(self.register,self.manifest,self.root,"b"*40,"c"*40,self.context,1)
        self.assertEqual(authority["fixtures"][0]["fixture_path"],"canonical.json")
        by_id=validate_fixture_authority_manifest(authority,self.register,self.manifest,"b"*40,"c"*40,self.context,1)
        self.assertIn("CASE-001",by_id)
    def test_alternate_same_case_fixture_is_not_authorized(self):
        authority=build_fixture_authority_manifest(self.register,self.manifest,self.root,"b"*40,"c"*40,self.context,1)
        authority["fixtures"][0]["fixture_path"]="alternate.json"
        with self.assertRaisesRegex(ValueError,"selection differs"):
            validate_fixture_authority_manifest(authority,self.register,self.manifest,"b"*40,"c"*40,self.context,1)
    def test_wrong_commit_or_run_context_is_rejected(self):
        authority=build_fixture_authority_manifest(self.register,self.manifest,self.root,"b"*40,"c"*40,self.context,1)
        stale=dict(self.context,commit_sha="d"*40)
        with self.assertRaisesRegex(ValueError,"context differs"):
            validate_fixture_authority_manifest(authority,self.register,self.manifest,"b"*40,"c"*40,stale,1)


    def test_every_registered_case_family_has_an_explicit_scope(self):
        expected = {
            "NCVES-RM-ADV-01": "SOURCE_CAPTURE_PLUS_SYNTHETIC_CONTROL_OBSERVATION",
            "NCVES-RM-PHASE-00": "PH-00_SOURCE_RECOVERY_AND_FAIL_CLOSED_CLOSURE_PROBE",
            "NCVES-RM-PHASE-01": "PHASE_GATE_POLICY_ENGINE_ONLY_NOT_PHASE_GATE_ACCEPTANCE",
            "NCVES-RM-GATE-12": "PHASE_GATE_POLICY_ENGINE_ONLY_NOT_PHASE_GATE_ACCEPTANCE",
            "NCVES-RM-AC-001": "ONE_EXISTING_ENGINE_REGRESSION_METHOD_REPLAY_NOT_FULL_AC_ACCEPTANCE",
            "NCVES-RM-AC-018": "OWNER_DECISION_BOUNDARY_SUT_GUARD_NOT_ACCEPTANCE",
            "NCVES-RM-FINDING-010": "APPEND_ONLY_FINDING_LIFECYCLE_HARNESS_NOT_AUDITOR_DISPOSITION",
            "NCVES-RM-COMP-020": "VERSIONED_COMPONENT_SOURCE_COMPARISON_WITH_RECORDED_ODR001_BOUNDARY",
            "NCVES-RM-GOV-004": "GOVERNANCE_CONTROL_SCENARIO_NOT_NORMATIVE_APPROVAL",
            "NCVES-RM-DEP-02": "OWNER_ACCEPTED_SYNTHETIC_DEPENDENCY_SCENARIO_PENDING_INDEPENDENT_AUDITOR",
            "NCVES-RM-DEP-03": "OWNER_ACCEPTED_SYNTHETIC_DEPENDENCY_SCENARIO_PENDING_INDEPENDENT_AUDITOR",
        }
        for test_id, scope in expected.items():
            self.assertEqual(expected_execution_scope(test_id), scope, test_id)
        self.assertIsNone(expected_execution_scope("CASE-001"))

    def test_dep01_execution_scope_is_frozen_into_fixture_authority(self):
        fixture = {"test_id":"NCVES-RM-DEP-01","source_revision":"SRC-DEP01","payload":{"edges":[]},"expected_observation":{}}
        fixture["payload_sha256"] = sha256(canonical_json(fixture["payload"]))
        (self.root / "dep01.json").write_text(json.dumps(fixture), encoding="utf-8")
        register = {"tests":[{"test_id":"NCVES-RM-DEP-01","fixture":"dep01.json","source_revision":"SRC-DEP01"}]}
        manifest = {"revision":"2.93","successor_register_blob_sha":"b"*40,
            "bindings":[{"test_id":"NCVES-RM-DEP-01","fixture_path_override":"dep01.json",
                         "execution_class":"SUT_EXECUTED","execution_scope":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"}]}
        authority = build_fixture_authority_manifest(register,manifest,self.root,"b"*40,"c"*40,self.context,1)
        self.assertEqual(authority["fixtures"][0]["execution_scope"],"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
        self.assertEqual(authority["execution_scope_counts"],{"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS":1})
        validate_fixture_authority_manifest(authority,register,manifest,"b"*40,"c"*40,self.context,1)
        authority["fixtures"][0]["execution_scope"] = None
        with self.assertRaisesRegex(ValueError,"execution_scope"):
            validate_fixture_authority_manifest(authority,register,manifest,"b"*40,"c"*40,self.context,1)

    def test_ncgs_structural_execution_scope_is_frozen_into_fixture_authority(self):
        test_id = "NCVES-RM-NCGS-OBL-0001"
        fixture = {"test_id": test_id, "source_revision": "SRC-NCGS-REV0.3.2",
            "payload": {"source_line": 10},
            "expected_observation": {"observation_scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY",
                "semantic_verdict": "NOT_ISSUED", "independent_oracle": "INDEPENDENT_AUDITOR_REQUIRED"}}
        fixture["payload_sha256"] = sha256(canonical_json(fixture["payload"]))
        (self.root / "obligation.json").write_text(json.dumps(fixture), encoding="utf-8")
        register = {"tests": [{"test_id": test_id, "fixture": "obligation.json", "source_revision": "SRC-NCGS-REV0.3.2"}]}
        manifest = {"revision": "4.28", "successor_register_blob_sha": "b" * 40,
            "bindings": [{"test_id": test_id, "fixture_path_override": "obligation.json",
                "execution_class": "SUT_EXECUTED", "execution_scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY"}]}
        authority = build_fixture_authority_manifest(register, manifest, self.root, "b" * 40, "c" * 40, self.context, 1)
        self.assertEqual(authority["fixtures"][0]["execution_scope"], "STRUCTURAL_NCGS_TRACEABILITY_ONLY")
        self.assertEqual(authority["execution_scope_counts"], {"STRUCTURAL_NCGS_TRACEABILITY_ONLY": 1})
        validate_fixture_authority_manifest(authority, register, manifest, "b" * 40, "c" * 40, self.context, 1)

    def test_dep01_successor_registers_match_frozen_authority_and_run335_evidence(self):
        base = Path(__file__).resolve().parent

        def read_json(relative_path):
            return json.loads((base / relative_path).read_text(encoding="utf-8"))

        def git_blob_sha(content):
            header = b"blob " + str(len(content)).encode("ascii") + bytes([0])
            return hashlib.sha1(header + content).hexdigest()

        active_manifest = read_json("NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.32.json")
        disposition = read_json("NCVES_REV03_TEST_DISPOSITION_REGISTER_v0.10.json")
        readiness = read_json("NCVES_REV03_FIXTURE_READINESS_REGISTER_v0.6.json")
        ci = read_json("NCVES_REV03_CI_EVIDENCE_RECORD_RUN335_v0.2.json")
        fixture_path = base / "fixtures/dependencies/NCVES-RM-DEP-01.json"
        fixture = read_json("fixtures/dependencies/NCVES-RM-DEP-01.json")
        owner_path = base / "NCVES-REV033-OWNER-DECISION-RECORD-003.md"
        fixture_blob = git_blob_sha(fixture_path.read_bytes())
        owner_blob = git_blob_sha(owner_path.read_bytes())
        dep = next(item for item in disposition["tests"] if item["test_id"] == "NCVES-RM-DEP-01")
        ready = next(item for item in readiness["fixtures"] if item["test_id"] == "NCVES-RM-DEP-01")
        evidence = ci["dep01"]
        fixture_rel = "ncves/roadmap-rev03/fixtures/dependencies/NCVES-RM-DEP-01.json"
        self.assertEqual(fixture_blob, active_manifest["execution_configuration_source_pins"][fixture_rel])
        self.assertEqual(fixture_blob, dep["fixture_file_blob_sha"])
        self.assertEqual(fixture_blob, ready["fixture_file_blob_sha"])
        self.assertEqual(fixture_blob, evidence["fixture_blob_sha"])
        self.assertEqual(owner_blob, evidence["owner_decision_blob_sha"])
        self.assertEqual(owner_blob, dep["decision_record_blob_sha"])
        self.assertEqual(fixture["payload"]["decision"]["decision_id"], "NCVES-DEP01-OWNER-DECISION-002")
        self.assertEqual(dep["decision_record_id"], fixture["payload"]["decision"]["decision_id"])
        self.assertEqual(ready["authority_input_review"]["decision_record_id"], fixture["payload"]["decision"]["decision_id"])
        self.assertTrue(any("NCVES-REV033-OWNER-DECISION-RECORD-003" in item for item in ready["authority_input_review"]["source_basis"]))
        self.assertEqual(ready["purpose"], fixture["purpose"])
        self.assertIn("ENGINEERING_REFERENCE_ORACLE", ready["oracle_reference"])
        self.assertIn("Independent Auditor", ready["oracle_reference"])
        self.assertEqual(dep["independent_verification_status"], "NOT VERIFIED")
        self.assertEqual(dep["result_status"], "GRAPH_PASS / OVERALL_BLOCKED / INDEPENDENT_VERIFICATION_NOT_VERIFIED")
        self.assertEqual(dep["oracle_status"], "ENGINEERING_REFERENCE_EXECUTED")
        self.assertEqual(dep["evidence_artifact_id"], ci["artifact"]["id"])
        self.assertEqual(dep["evidence_path"], evidence["evidence_path"])
        self.assertEqual(dep["evidence_sha256"], evidence["evidence_sha256"])
        self.assertEqual(dep["fixture_file_sha256"], evidence["fixture_file_sha256"])
        self.assertEqual(dep["fixture_payload_sha256"], fixture["payload_sha256"])
        self.assertEqual(ready["payload_sha256"], fixture["payload_sha256"])
        self.assertEqual(evidence["fixture_payload_sha256"], fixture["payload_sha256"])
        self.assertEqual(evidence["input_sha256"], fixture["payload_sha256"])
        self.assertEqual(ready["materialization_artifact_id"], ci["artifact"]["id"])
        self.assertEqual(ready["materialization_artifact_sha256"], ci["artifact"]["sha256"])
        self.assertEqual(ready["evidence_path"], evidence["evidence_path"])
        self.assertEqual(ready["evidence_sha256"], evidence["evidence_sha256"])
        self.assertEqual(readiness["materialized_fixture_payload_count"], 250)
        self.assertEqual(readiness["template_reference_count"], 0)
        self.assertEqual(readiness["concrete_reference_count"], 250)
        self.assertEqual(ci["source"]["commit_sha"], "0db872bf91e5cc06da3bc8ed6f6a07b8ef1cd89a")
        self.assertEqual(ci["source"]["manifest"]["path"], "ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.68.json")
        prior_manifest_path = base / Path(ci["source"]["manifest"]["path"]).name
        self.assertEqual(git_blob_sha(prior_manifest_path.read_bytes()), ci["source"]["manifest"]["blob_sha"])
        self.assertTrue(ci["artifact"]["sha256_verified_from_bytes"])
        self.assertEqual(ci["artifact"]["sha256"], ci["artifact"]["github_upload_log_sha256"])
        self.assertEqual(ci["artifact"]["integrity_checks"]["case_evidence_hashes"], {"verified": 250, "total": 250})
        self.assertEqual(ci["artifact"]["integrity_checks"]["fixture_hashes"], {"verified": 250, "total": 250})
        self.assertEqual(evidence["graph_verdict"], "PASS")
        self.assertEqual(evidence["overall_decision"], "BLOCKED")
        self.assertFalse(evidence["owner_authority_authenticated"])
        self.assertEqual(evidence["independent_verification_status"], "NOT VERIFIED")
        self.assertEqual(evidence["oracle_errors"], [])
        self.assertEqual(fixture["payload_sha256"], sha256(canonical_json(fixture["payload"])))

        for relative_path in (
            "ncves/roadmap-rev03/NCVES_REV03_TEST_DISPOSITION_REGISTER_v0.10.json",
            "ncves/roadmap-rev03/NCVES_REV03_FIXTURE_READINESS_REGISTER_v0.6.json",
            "ncves/roadmap-rev03/NCVES_REV03_CI_EVIDENCE_RECORD_RUN335_v0.2.json",
        ):
            actual_path = base / relative_path.split("ncves/roadmap-rev03/", 1)[1]
            self.assertEqual(git_blob_sha(actual_path.read_bytes()), active_manifest["execution_configuration_source_pins"][relative_path])
        self.assertEqual(
            git_blob_sha((base / "test_fixture_authority.py").read_bytes()),
            active_manifest["regression_test_source_pins"]["ncves/roadmap-rev03/test_fixture_authority.py"],
        )
        self.assertEqual(
            git_blob_sha((base / "test_functional_runner.py").read_bytes()),
            active_manifest["regression_test_source_pins"]["ncves/roadmap-rev03/test_functional_runner.py"],
        )
        workflow_path = base.parents[1] / ".github" / "workflows" / "ncves-rev03-preflight.yml"
        self.assertEqual(
            git_blob_sha(workflow_path.read_bytes()),
            active_manifest["execution_configuration_source_pins"][".github/workflows/ncves-rev03-preflight.yml"],
        )

    def test_dep01_successor_registers_v011_v07_and_run350_bind_observability_limit(self):
        base = Path(__file__).resolve().parent

        def read_json(relative_path):
            return json.loads((base / relative_path).read_text(encoding="utf-8"))

        def git_blob_sha(content):
            header = b"blob " + str(len(content)).encode("ascii") + bytes([0])
            return hashlib.sha1(header + content).hexdigest()

        active = read_json("NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.99.json")
        disposition = read_json("NCVES_REV03_TEST_DISPOSITION_REGISTER_v0.11.json")
        readiness = read_json("NCVES_REV03_FIXTURE_READINESS_REGISTER_v0.7.json")
        ci = read_json("NCVES_REV03_CI_EVIDENCE_RECORD_RUN350_v0.1.json")
        fixture = read_json("fixtures/dependencies/NCVES-RM-DEP-01.json")
        dep = next(x for x in disposition["tests"] if x["test_id"] == "NCVES-RM-DEP-01")
        ready = next(x for x in readiness["fixtures"] if x["test_id"] == "NCVES-RM-DEP-01")

        self.assertEqual(dep["result_status"], "GRAPH_PASS / OVERALL_BLOCKED / ORIGINAL_EDGE_PRESERVATION_NOT_VERIFIED")
        self.assertEqual(dep["original_edge_preservation_status"], "NOT_VERIFIED")
        self.assertFalse(dep["original_edges_verified"])
        self.assertFalse(dep["observed_edge_ids_verified"])
        self.assertTrue(dep["cyclic_edge_ids_verified"])
        self.assertEqual(dep["evidence_artifact_id"], ci["artifact"]["id"])
        self.assertEqual(dep["evidence_sha256"], ci["dep01"]["evidence_sha256"])
        self.assertEqual(dep["tested_source_sha"], ci["head_sha"])
        self.assertEqual(dep["evidence_path"], ci["dep01"]["evidence_path"])

        self.assertEqual(ready["original_edge_preservation_status"], "NOT_VERIFIED")
        self.assertFalse(ready["original_edges_verified"])
        self.assertTrue(ready["cyclic_edge_ids_verified"])
        self.assertEqual(ready["evidence_artifact_id"], ci["artifact"]["id"])
        self.assertEqual(ready["evidence_sha256"], ci["dep01"]["evidence_sha256"])

        # Frozen fixture is intentionally unchanged and still declares its own expected edge records.
        self.assertEqual(len(fixture["expected_observation"]["original_edges"]), 2)
        self.assertTrue(fixture["expected_observation"]["original_edges_preserved"])
        self.assertEqual(ci["dep01"]["original_edge_preservation_status"], "NOT_VERIFIED")
        self.assertFalse(ci["dep01"]["original_edges_verified"])
        self.assertEqual(ci["dep01"]["graph_verdict"], "PASS")
        self.assertEqual(ci["dep01"]["overall_decision"], "BLOCKED")
        self.assertEqual(ci["source_pins"]["total"], {"verified": 79, "total": 79})
        self.assertEqual(ci["head_sha"], "04a165ea79d6bdd89aebdabe43afabd5579815a1")

        for relative in (
            "ncves/roadmap-rev03/NCVES_REV03_TEST_DISPOSITION_REGISTER_v0.11.json",
            "ncves/roadmap-rev03/NCVES_REV03_FIXTURE_READINESS_REGISTER_v0.7.json",
            "ncves/roadmap-rev03/NCVES_REV03_CI_EVIDENCE_RECORD_RUN350_v0.1.json",
        ):
            actual = base / relative.split("ncves/roadmap-rev03/", 1)[1]
            self.assertEqual(git_blob_sha(actual.read_bytes()), active["execution_configuration_source_pins"][relative])




if __name__ == "__main__":
    unittest.main()
