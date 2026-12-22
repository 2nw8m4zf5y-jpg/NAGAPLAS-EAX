import unittest
import json
import tempfile
from pathlib import Path
from verify_level3_oracle_boundary import (
    EXPECTED_ORACLE_AUTHOR, is_auditor_lifecycle_claim, validate_execution_scope_binding, validate_manifest_execution_scope_contract,
    validate_auditor_evidence_records, validate_control_observation, validate_dep01_observation_provenance,
    validate_engineering_reference_oracle, validate_method_results,
    validate_source_capture, validate_ncgs_structural_sut, summarize_oracle_coverage,
    count_crosswalk_method_selectors, active_ac_crosswalk_method_count, git_blob_sha,
)

class Level3OracleBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.tests = [{"test_id": "CASE-001", "oracle_author": EXPECTED_ORACLE_AUTHOR}]
        self.source = "a" * 40
        self.manifest_revision = "2.28"
        self.manifest_sha = "b" * 40
        self.register_sha = "c" * 40

    def _record(self, payload=None, envelope="CASE-001"):
        return {"envelope_test_id": envelope, "payload": payload or {}}

    def _errors(self, records, tests=None):
        return validate_auditor_evidence_records(
            records, tests or self.tests, self.source, self.manifest_revision,
            self.manifest_sha, self.register_sha
        )

    def _assert_zero_counters(self, records):
        summary = summarize_oracle_coverage(self.tests, records)
        self.assertEqual(summary["cases_assigned_to_auditor_oracle_authority_count"], 1)
        for key in ("independent_oracle_authored_count", "independent_oracle_executed_count",
                    "independent_oracle_verified_count", "independent_verdicts_issued_count",
                    "independently_accepted_count"):
            self.assertEqual(summary[key], 0, key)
        self.assertEqual(summary["auditor_trust_model_status"], "BLOCKED_NO_VERIFIABLE_TRUST_ROOT")
        self.assertEqual(summary["untrusted_auditor_claim_count"], len(records))

    def test_dep01_level3_rederives_identifiers_and_raw_record_preservation(self):
        fixture = {
            "expected_observation": {"strongly_connected_components": [["A", "B"]], "cyclic_edge_ids": ["edge-1"]},
            "payload": {"edges": [{"relation_id": "edge-1", "source": {"node_id": "A"}, "target": {"node_id": "B"}}]},
        }
        observation = {
            "sut_outputs": {"strongly_connected_components": [["A", "B"]], "original_edge_records": [{"relation_id": "edge-1", "source": {"node_id": "A"}, "target": {"node_id": "B"}}]},
            "adapter_assessment": {"adapter_derived": {"derivation_origin": "ENGINEERING_ADAPTER_DERIVED_FROM_SUT_RETURNS_AND_FROZEN_FIXTURE", "original_edges_preserved": False}},
        }
        self.assertEqual(validate_dep01_observation_provenance(observation, fixture), [])
        tampered = json.loads(json.dumps(observation))
        tampered["sut_outputs"]["original_edge_records"][0]["relation_id"] = "forged"
        errors = validate_dep01_observation_provenance(tampered, fixture)
        self.assertTrue(any("raw-return-derived identifiers" in error for error in errors))
        self.assertTrue(any("raw cyclic-edge records differ" in error for error in errors))

    def test_dep01_scope_binding_is_machine_readable_and_fail_closed(self):
        self.assertTrue(validate_execution_scope_binding("NCVES-RM-DEP-01", {
            "test_id":"NCVES-RM-DEP-01","execution_class":"SUT_EXECUTED","execution_scope":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"
        }) == [])
        invalid = [
            {"test_id":"NCVES-RM-DEP-01","execution_class":"SUT_EXECUTED","note":"GRAPH_PROJECTION_ONLY"},
            {"test_id":"NCVES-RM-DEP-01","execution_class":"SUT_EXECUTED","execution_scope":"FULL_RECORD_PRESERVATION"},
            {"test_id":"NCVES-RM-DEP-01","execution_class":"CONTROL_OBSERVED","execution_scope":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"},
            {"test_id":"NCVES-RM-DEP-02","execution_class":"SUT_EXECUTED","execution_scope":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"},
        ]
        for binding in invalid:
            with self.subTest(binding=binding):
                self.assertTrue(validate_execution_scope_binding(binding["test_id"], binding))

    def test_legacy_note_only_manifest_cannot_pass_level3_scope_contract(self):
        manifest = {"revision":"2.89","bindings":[
            {"test_id":"NCVES-RM-DEP-01","execution_class":"SUT_EXECUTED","note":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"}
        ]}
        errors = validate_manifest_execution_scope_contract(manifest)
        self.assertTrue(any("compatibility policy" in error for error in errors))
        self.assertTrue(any("structured execution_scope" in error for error in errors))

    def test_ncgs_structural_sut_scope_is_fail_closed_and_nonsemantic(self):
        valid = {"execution_class": "SUT_EXECUTED", "observation_type": "SUT_EXECUTION",
            "execution_scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY",
            "observation_scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY",
            "independent_oracle": "INDEPENDENT_AUDITOR_REQUIRED",
            "semantic_verdict": "NOT_ISSUED", "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
            "functional_analysis": {"decision": "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW",
                "validation_errors": [], "semantic_verdict": "NOT_ISSUED",
                "independent_verification": "PENDING_INDEPENDENT_AUDITOR", "candidate_id": "NCGS-OBL-0001"}}
        self.assertEqual(validate_ncgs_structural_sut(valid, "NCVES-RM-NCGS-OBL-0001"), [])
        forged = json.loads(json.dumps(valid)); forged["semantic_verdict"] = "PASS"
        self.assertTrue(validate_ncgs_structural_sut(forged, "NCVES-RM-NCGS-OBL-0001"))
        missing_scope = json.loads(json.dumps(valid)); missing_scope.pop("execution_scope")
        self.assertTrue(validate_ncgs_structural_sut(missing_scope, "NCVES-RM-NCGS-OBL-0001"))

    def test_01_forged_role_and_all_lifecycle_booleans_fail_closed(self):
        payload = {"author_role": "Independent Auditor", "authored": True, "executed": True,
                   "verified": True, "verdict_issued": True, "accepted": True}
        self.assertTrue(is_auditor_lifecycle_claim(payload))
        self.assertTrue(self._errors([self._record(payload)]))
        self._assert_zero_counters([self._record(payload)])

    def test_02_unregistered_case_id_is_rejected(self):
        records = [self._record({"author_role": "Independent Auditor"}, "UNKNOWN-999")]
        self.assertTrue(any("unknown or unregistered" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_03_registered_case_not_assigned_to_auditor_is_rejected(self):
        tests = [{"test_id": "CASE-001", "oracle_author": "Engineering"}]
        records = [self._record({"author_role": "Independent Auditor"})]
        self.assertTrue(any("not assigned" in x for x in self._errors(records, tests)))
        self._assert_zero_counters(records)

    def test_04_nested_test_id_override_is_rejected(self):
        records = [self._record({"test_id": "CASE-999", "author_role": "Independent Auditor"})]
        self.assertTrue(any("nested test_id override" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_05_duplicate_identical_record_is_rejected(self):
        record = self._record({"author_role": "Independent Auditor"})
        records = [record, record]
        self.assertTrue(any("duplicate or conflicting" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_06_duplicate_conflicting_record_is_rejected(self):
        records = [self._record({"author_role": "Independent Auditor", "verdict": "PASS"}),
                   self._record({"author_role": "Independent Auditor", "verdict": "FAIL"})]
        self.assertTrue(any("duplicate or conflicting" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_07_missing_auditor_origin_reference_is_rejected(self):
        records = [self._record({"author_role": "Independent Auditor"})]
        self.assertTrue(any("missing immutable Auditor-origin" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_08_fabricated_or_malformed_digest_is_rejected(self):
        records = [self._record({"author_role": "Independent Auditor", "evidence_digest": "0" * 63})]
        self.assertTrue(any("malformed evidence SHA-256" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_09_source_commit_mismatch_is_rejected(self):
        records = [self._record({"author_role": "Independent Auditor", "source_commit_sha": "f" * 40})]
        self.assertTrue(any("source commit binding mismatch" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_10_manifest_revision_or_blob_mismatch_is_rejected(self):
        records = [self._record({"author_role": "Independent Auditor", "manifest_revision": "2.27",
                                 "manifest_blob_sha": "f" * 40})]
        self.assertTrue(any("active manifest binding mismatch" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_11_frozen_register_blob_mismatch_is_rejected(self):
        records = [self._record({"author_role": "Independent Auditor", "register_blob_sha": "f" * 40})]
        self.assertTrue(any("frozen-register binding mismatch" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_12_missing_or_invalid_signature_and_trust_root_fail_closed(self):
        records = [self._record({"author_role": "Independent Auditor", "signature": "invalid",
                                 "trust_root_id": "unconfigured"})]
        self.assertTrue(any("no independently verified Auditor trust root" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_13_unsigned_or_unauthorized_repository_record_fails_closed(self):
        records = [self._record({"author_role": "Independent Auditor", "auditor_record_ref": "repo/path",
                                 "evidence_digest": "d" * 64})]
        self.assertTrue(any("no independently verified Auditor trust root" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_14_accepted_without_issued_verdict_is_rejected(self):
        records = [self._record({"author_role": "Independent Auditor", "accepted": True,
                                 "verdict_issued": False})]
        self.assertTrue(any("requires an issued case verdict" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_15_owner_acceptance_cannot_be_forged(self):
        records = [self._record({"author_role": "Independent Auditor", "owner_accepted": True})]
        self.assertTrue(any("owner acceptance cannot be asserted" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_16_valid_shaped_record_without_trust_root_still_contributes_zero(self):
        records = [self._record({
            "author_role": "Independent Auditor", "authored": True, "executed": True,
            "verified": True, "verdict_issued": True, "accepted": True,
            "auditor_record_ref": "auditor-registry/CASE-001.json", "evidence_digest": "e" * 64,
            "source_commit_sha": self.source, "manifest_revision": self.manifest_revision,
            "manifest_blob_sha": self.manifest_sha, "register_blob_sha": self.register_sha,
            "schema_revision": "1.0", "signature": "well-formed-but-unverifiable",
            "trust_root_id": "not-configured",
        })]
        self.assertTrue(any("no independently verified Auditor trust root" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_17_supersession_is_rejected_until_schema_supports_it(self):
        records = [self._record({"author_role": "Independent Auditor", "supersedes": "record-000"})]
        self.assertTrue(any("supersession is unsupported" in x for x in self._errors(records)))
        self._assert_zero_counters(records)

    def test_assignment_alone_does_not_increment_lifecycle_counters(self):
        summary = summarize_oracle_coverage(self.tests, [])
        self.assertEqual(summary["cases_assigned_to_auditor_oracle_authority_count"], 1)
        self.assertEqual(summary["independent_oracle_authored_count"], 0)
        self.assertEqual(summary["independent_verdicts_issued_count"], 0)

    def test_method_replay_requires_real_assertion_pass_and_zero_failure_counters(self):
        good = {"method_results": [{"assertions_passed": True, "tests_run": 1, "failures": 0,
                 "errors": 0, "skipped": 0, "expected_failures": 0, "unexpected_successes": 0}]}
        self.assertEqual(validate_method_results(good), [])
        bad = {"method_results": [{"assertions_passed": True, "tests_run": 1, "failures": 1,
                "errors": 0, "skipped": 0, "expected_failures": 0, "unexpected_successes": 0}]}
        self.assertTrue(validate_method_results(bad))

    def test_control_requires_safe_state_reason_and_no_normative_activation(self):
        good = {"semantic_verdict": "NOT_ISSUED",
                "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
                "adversarial_control_observation": {"safe_state": "BLOCKED",
                "reason": "missing independent review", "normative_activation_allowed": False}}
        self.assertEqual(validate_control_observation(good), [])
        bad = {"semantic_verdict": "PASS", "independent_verification": "VERIFIED",
               "adversarial_control_observation": {"safe_state": "APPROVED", "reason": "",
               "normative_activation_allowed": True}}
        self.assertTrue(validate_control_observation(bad))

    def test_source_capture_must_remain_pending_semantic_review(self):
        good = {"semantic_verdict": "NOT_ISSUED",
                "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
                "functional_analysis": {"decision": "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW",
                "validation_errors": [], "semantic_verdict": "NOT_ISSUED",
                "independent_verification": "PENDING_INDEPENDENT_AUDITOR"}}
        self.assertEqual(validate_source_capture(good), [])
        bad = {"semantic_verdict": "PASS", "independent_verification": "VERIFIED",
               "functional_analysis": {"decision": "ACCEPTED", "validation_errors": ["missing atom"],
               "semantic_verdict": "PASS", "independent_verification": "VERIFIED"}}
        self.assertTrue(validate_source_capture(bad))

    def test_frozen_register_requires_independent_auditor_author(self):
        self.assertIn("Independent Auditor", EXPECTED_ORACLE_AUTHOR)
        self.assertIn("specification author only", EXPECTED_ORACLE_AUTHOR)


    def _engineering_reference(self):
        row = {
            "oracle_decision": "BLOCKED",
            "independent_verification": "NOT VERIFIED; separate Auditor execution required",
        }
        oracle = {
            "graph_verdict": "PASS",
            "decision": "BLOCKED",
            "owner_decision_content_verified": True,
            "owner_authority_authenticated": False,
            "authority_gaps": ["OWNER_AUTHORITY_NOT_AUTHENTICATED"],
            "independence_scope": "ALGORITHMIC_ONLY; NOT ROLE-INDEPENDENT OR OWNER-AUTHORITY-AUTHENTICATED",
            "common_mode_risks": ["shared frozen fixture"],
        }
        return row, oracle

    def test_engineering_reference_graph_pass_does_not_promote_overall_acceptance(self):
        row, oracle = self._engineering_reference()
        self.assertEqual(validate_engineering_reference_oracle(row, oracle), [])

    def test_engineering_reference_rejects_overall_pass_without_owner_authority(self):
        row, oracle = self._engineering_reference()
        row["oracle_decision"] = "PASS"
        oracle["decision"] = "PASS"
        self.assertTrue(validate_engineering_reference_oracle(row, oracle))

    def test_engineering_reference_rejects_graph_failure(self):
        row, oracle = self._engineering_reference()
        oracle["graph_verdict"] = "FAIL"
        self.assertTrue(validate_engineering_reference_oracle(row, oracle))

    def test_engineering_reference_rejects_owner_authority_promotion(self):
        row, oracle = self._engineering_reference()
        oracle["owner_authority_authenticated"] = True
        self.assertTrue(validate_engineering_reference_oracle(row, oracle))

    def test_engineering_reference_requires_explicit_authority_gap(self):
        row, oracle = self._engineering_reference()
        oracle["authority_gaps"] = []
        self.assertTrue(validate_engineering_reference_oracle(row, oracle))

    def test_crosswalk_method_count_is_derived_from_mapped_selectors(self):
        crosswalk = {"mappings": [
            {"method_selectors": [{"method": "one"}, {"method": "two"}]},
            {"method_selectors": [{"method": "three"}]},
        ]}
        self.assertEqual(count_crosswalk_method_selectors(crosswalk), 3)

    def test_crosswalk_method_count_rejects_malformed_mappings(self):
        with self.assertRaises(ValueError):
            count_crosswalk_method_selectors({"mappings": "not-an-array"})

    def test_active_ac017_crosswalk_has_24_mapped_method_selectors(self):
        path = Path(__file__).with_name("NCVES_REV03_AC_ENGINE_TEST_CROSSWALK_v0.8.json")
        crosswalk = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(count_crosswalk_method_selectors(crosswalk), 24)

    def test_active_crosswalk_method_count_selects_highest_pinned_revision(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pins = {}
            fixtures = {
                "NCVES_REV03_AC_ENGINE_TEST_CROSSWALK_v0.7.json": {"mappings": [{"method_selectors": [{"method": "old"}]}]},
                "NCVES_REV03_AC_ENGINE_TEST_CROSSWALK_v0.8.json": {"mappings": [{"method_selectors": [{"method": "one"}, {"method": "two"}]}]},
            }
            for relative, payload in fixtures.items():
                raw = json.dumps(payload, sort_keys=True).encode("utf-8")
                (root / relative).write_bytes(raw)
                pins[relative] = git_blob_sha(raw)
            count, errors = active_ac_crosswalk_method_count(
                root, {"execution_configuration_source_pins": pins}
            )
            self.assertEqual(errors, [])
            self.assertEqual(count, 2)

if __name__ == "__main__":
    unittest.main()
