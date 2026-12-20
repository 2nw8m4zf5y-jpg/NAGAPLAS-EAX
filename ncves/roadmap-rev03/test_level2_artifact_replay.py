import unittest
from verify_level2_artifact_replay import (
    compare_expected_subset,
    git_blob_sha,
    validate_manifest_identity,
    validate_fixture_authority_binding,
    validate_evidence_execution_context,
    validate_report_execution_context,
    validate_host_context_shape,
    host_context_from_environment,
    validate_acceptance_mode,
    verify,
)

class Level2ExpectedObservationReplayTests(unittest.TestCase):
    def test_git_blob_sha_uses_exact_git_blob_framing(self):
        data = b"test\n"
        self.assertEqual(git_blob_sha(data), "9daeafb9864cf43055ae93beb0afd6c7d144bfa4")

    def test_wrong_manifest_path_content_is_rejected(self):
        manifest_bytes = b'{"revision":"2.24"}'
        manifest = {"revision": "2.24"}
        report = {"adapter_manifest_revision": "2.25", "adapter_manifest_blob_sha": "expected-v2.25"}
        errors = validate_manifest_identity(report, manifest_bytes, manifest)
        self.assertTrue(any("Git blob SHA" in error for error in errors))
        self.assertTrue(any("revision" in error for error in errors))

    def test_wrong_manifest_revision_is_rejected(self):
        manifest_bytes = b'{"revision":"2.25"}'
        manifest = {"revision": "2.25"}
        report = {"adapter_manifest_revision": "2.24", "adapter_manifest_blob_sha": git_blob_sha(manifest_bytes)}
        self.assertTrue(any("revision" in error for error in validate_manifest_identity(report, manifest_bytes, manifest)))

    def test_forged_manifest_blob_hash_is_rejected(self):
        manifest_bytes = b'{"revision":"2.25"}'
        manifest = {"revision": "2.25"}
        report = {"adapter_manifest_revision": "2.25", "adapter_manifest_blob_sha": "forged-hash"}
        self.assertTrue(any("Git blob SHA" in error for error in validate_manifest_identity(report, manifest_bytes, manifest)))

    def test_recursive_subset_allows_additional_actual_object_fields(self):
        self.assertEqual(
            compare_expected_subset({"outer": {"required": 1}}, {"outer": {"required": 1, "extra": True}}),
            [],
        )

    def test_boolean_is_not_accepted_as_numeric(self):
        self.assertTrue(compare_expected_subset({"value": 1}, {"value": True}))
        self.assertTrue(compare_expected_subset({"value": False}, {"value": 0}))

    def test_integer_and_float_json_numbers_compare_numerically(self):
        self.assertEqual(compare_expected_subset({"value": 1}, {"value": 1.0}), [])

    def test_array_order_is_preserved(self):
        self.assertTrue(compare_expected_subset({"items": [1, 2]}, {"items": [2, 1]}))

    def test_array_length_is_preserved(self):
        self.assertTrue(compare_expected_subset({"items": [1]}, {"items": [1, 2]}))

    def test_missing_expected_field_fails(self):
        self.assertTrue(compare_expected_subset({"required": "x"}, {}))

    def test_nested_arrays_and_objects_are_checked_recursively(self):
        expected = {"items": [{"id": "A", "value": True}, {"id": "B", "value": 2}]}
        actual = {"items": [{"id": "A", "value": True, "extra": 1}, {"id": "B", "value": 2.0}]}
        self.assertEqual(compare_expected_subset(expected, actual), [])


    def _fixture_case(self):
        record = {"test_id": "CASE-001", "fixture": "fixtures/register-reference.json"}
        binding = {"test_id": "CASE-001", "fixture_path_override": "fixtures/canonical.json"}
        authority = {"test_id": "CASE-001", "fixture_reference": record["fixture"],
                     "fixture_path": binding["fixture_path_override"], "fixture_file_sha256": "a" * 64}
        evidence = {"fixture_reference": record["fixture"], "fixture_path_used": binding["fixture_path_override"],
                    "fixture_file_sha256": "a" * 64, "fixture_authority_manifest_sha256": "b" * 64}
        return record, binding, authority, evidence

    def test_f017_rejects_alternate_fixture_path_even_with_self_consistent_evidence(self):
        record, binding, authority, evidence = self._fixture_case()
        evidence["fixture_path_used"] = "fixtures/alternate-same-case.json"
        errors = validate_fixture_authority_binding(record, binding, authority, evidence, "c" * 64, "b" * 64)
        self.assertTrue(any("canonical register/manifest selection" in item for item in errors))

    def test_f017_rejects_fixture_byte_substitution_after_evidence_digest_recalculation(self):
        record, binding, authority, evidence = self._fixture_case()
        evidence["fixture_file_sha256"] = "c" * 64
        errors = validate_fixture_authority_binding(record, binding, authority, evidence, "c" * 64, "b" * 64)
        self.assertTrue(any("trusted fixture authority" in item for item in errors))

    def _execution_case(self):
        context = {"repository": "owner/repo", "ref": "refs/heads/branch", "ref_name": "branch",
                   "commit_sha": "1" * 40, "run_attempt": "1", "host_run_id": "123", "run_id": "ncves-run-001"}
        report = {"run_id": "ncves-run-001", "execution_context": context}
        row = {"run_id": "ncves-run-001", "execution_id": "ncves-run-001-1-case"}
        evidence = {"run_id": "ncves-run-001", "baseline_commit_sha": "1" * 40,
                    "execution_context": {**context, "execution_id": "ncves-run-001-1-case"}}
        return row, evidence, report

    def test_f018_rejects_evidence_from_another_commit(self):
        row, evidence, report = self._execution_case()
        evidence["baseline_commit_sha"] = "2" * 40
        errors = validate_evidence_execution_context(row, evidence, report)
        self.assertTrue(any("baseline_commit_sha" in item for item in errors))

    def test_f018_rejects_stale_execution_context_commit_and_run(self):
        row, evidence, report = self._execution_case()
        evidence["execution_context"]["commit_sha"] = "2" * 40
        evidence["execution_context"]["host_run_id"] = "999"
        errors = validate_evidence_execution_context(row, evidence, report)
        self.assertTrue(any("commit_sha" in item for item in errors))
        self.assertTrue(any("host_run_id" in item for item in errors))

    def test_f018_rejects_evidence_from_a_different_functional_run(self):
        row, evidence, report = self._execution_case()
        evidence["run_id"] = "ncves-old-run"
        evidence["execution_context"]["run_id"] = "ncves-old-run"
        errors = validate_evidence_execution_context(row, evidence, report)
        self.assertTrue(any("run_id differs" in item for item in errors))

    def test_f018_rejects_mismatched_per_case_execution_id(self):
        row, evidence, report = self._execution_case()
        evidence["execution_context"]["execution_id"] = "different-case-execution"
        errors = validate_evidence_execution_context(row, evidence, report)
        self.assertTrue(any("execution_id differs" in item for item in errors))

    def test_f018_rejects_report_from_another_host_run_even_when_evidence_matches(self):
        row, evidence, report = self._execution_case()
        expected = {key: report["execution_context"][key] for key in
                    ("repository", "ref", "ref_name", "commit_sha", "host_run_id", "run_attempt")}
        report["execution_context"]["host_run_id"] = "999"
        errors = validate_report_execution_context(report, expected)
        self.assertTrue(any("host_run_id differs from actual host workflow run" in item for item in errors))

    def test_f018_rejects_missing_expected_host_context(self):
        _, _, report = self._execution_case()
        errors = validate_report_execution_context(report, {})
        self.assertEqual(len(errors), 6)

    def test_f018_accepts_exact_report_host_context(self):
        _, _, report = self._execution_case()
        expected = {key: report["execution_context"][key] for key in
                    ("repository", "ref", "ref_name", "commit_sha", "host_run_id", "run_attempt")}
        self.assertEqual(validate_report_execution_context(report, expected), [])

    def test_f018_rejects_missing_report_source_or_run_identity(self):
        row, evidence, report = self._execution_case()
        del report["execution_context"]["repository"]
        errors = validate_evidence_execution_context(row, evidence, report)
        self.assertTrue(any("repository is missing" in item for item in errors))



class F019HostContextFailClosedTests(unittest.TestCase):
    def _case(self):
        context = {"repository": "owner/repo", "ref": "refs/heads/branch", "ref_name": "branch",
                   "commit_sha": "1" * 40, "host_run_id": "123", "run_attempt": "1"}
        return context, {"execution_context": dict(context)}

    def test_f019_t01_none_expected_host_context_is_rejected(self):
        _, report = self._case()
        self.assertTrue(validate_report_execution_context(report, None))

    def test_f019_t02_missing_repository_is_rejected(self):
        context, report = self._case(); del context["repository"]
        self.assertTrue(any("repository" in e for e in validate_report_execution_context(report, context)))

    def test_f019_t03_missing_ref_is_rejected(self):
        context, report = self._case(); del context["ref"]
        self.assertTrue(any("ref" in e for e in validate_report_execution_context(report, context)))

    def test_f019_t04_missing_ref_name_is_rejected(self):
        context, report = self._case(); del context["ref_name"]
        self.assertTrue(any("ref_name" in e for e in validate_report_execution_context(report, context)))

    def test_f019_t05_missing_commit_sha_is_rejected(self):
        context, report = self._case(); del context["commit_sha"]
        self.assertTrue(any("commit_sha" in e for e in validate_report_execution_context(report, context)))

    def test_f019_t06_missing_host_run_id_is_rejected(self):
        context, report = self._case(); del context["host_run_id"]
        self.assertTrue(any("host_run_id" in e for e in validate_report_execution_context(report, context)))

    def test_f019_t07_missing_run_attempt_is_rejected(self):
        context, report = self._case(); del context["run_attempt"]
        self.assertTrue(any("run_attempt" in e for e in validate_report_execution_context(report, context)))

    def test_f019_t08_stale_commit_sha_is_rejected(self):
        context, report = self._case(); context["commit_sha"] = "2" * 40
        self.assertTrue(any("commit_sha differs" in e for e in validate_report_execution_context(report, context)))

    def test_f019_t09_stale_host_run_id_is_rejected(self):
        context, report = self._case(); context["host_run_id"] = "999"
        self.assertTrue(any("host_run_id differs" in e for e in validate_report_execution_context(report, context)))

    def test_f019_t10_stale_run_attempt_is_rejected(self):
        context, report = self._case(); context["run_attempt"] = "2"
        self.assertTrue(any("run_attempt differs" in e for e in validate_report_execution_context(report, context)))

    def test_f019_t11_repository_and_ref_mismatch_are_rejected(self):
        context, report = self._case()
        context.update(repository="other/repo", ref="refs/heads/other", ref_name="other")
        errors = validate_report_execution_context(report, context)
        self.assertTrue(any("repository differs" in e for e in errors))
        self.assertTrue(any("ref differs" in e for e in errors))

    def test_f019_t12_exact_complete_host_context_is_accepted(self):
        context, report = self._case()
        self.assertEqual(validate_report_execution_context(report, context), [])

    def test_f019_t13_non_acceptance_mode_cannot_produce_level2_pass(self):
        context, report = self._case()
        with self.assertRaisesRegex(ValueError, "prohibited"):
            validate_acceptance_mode("NON_ACCEPTANCE")
        self.assertTrue(validate_report_execution_context(report, context, "NON_ACCEPTANCE"))
        with self.assertRaisesRegex(ValueError, "prohibited"):
            verify(None, None, None, None, None, None,
                   expected_host_context=context, acceptance_mode="NON_ACCEPTANCE")

    def test_f019_t14_ci_entry_point_missing_host_environment_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "required"):
            host_context_from_environment({})

    def test_f019_t15_exact_host_context_and_complete_evidence_are_accepted(self):
        context, report = self._case()
        row = {"run_id": "functional-1", "execution_id": "functional-1-case"}
        report["run_id"] = "functional-1"
        report["execution_context"]["run_id"] = "functional-1"
        evidence = {"run_id": "functional-1", "baseline_commit_sha": context["commit_sha"],
                    "execution_context": {**context, "run_id": "functional-1",
                                          "execution_id": "functional-1-case"}}
        self.assertEqual(validate_report_execution_context(report, context), [])
        self.assertEqual(validate_evidence_execution_context(row, evidence, report), [])

    def test_f019_rejects_malformed_host_identifiers(self):
        context, report = self._case()
        context.update(commit_sha="not-a-sha", host_run_id="0", run_attempt="attempt-one")
        errors = validate_report_execution_context(report, context)
        self.assertTrue(any("commit_sha is malformed" in e for e in errors))
        self.assertTrue(any("host_run_id is malformed" in e for e in errors))
        self.assertTrue(any("run_attempt is malformed" in e for e in errors))

    def test_f019_rejects_ref_and_ref_name_inconsistency(self):
        context, report = self._case(); context["ref_name"] = "another-branch"
        self.assertTrue(any("ref_name does not match" in e for e in validate_report_execution_context(report, context)))

if __name__ == "__main__":
    unittest.main()
