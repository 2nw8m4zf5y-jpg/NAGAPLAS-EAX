import unittest
import json
from github_oidc_context import HostContextCapability, validate_report_context_binding
from verify_level2_artifact_replay import (
    compare_expected_subset,
    validate_dep01_original_edge_return_boundary,
    expected_observation_projection,
    git_blob_sha,
    validate_manifest_identity, validate_execution_scope_binding, validate_manifest_execution_scope_contract,
    validate_fixture_authority_binding,
    validate_fixture_authority_schema_revision,
    normalize_execution_class_counts,
    validate_evidence_execution_context,
    validate_context_shape,
    validate_acceptance_mode,
    verify,
)


class FixtureAuthoritySchemaRevisionTests(unittest.TestCase):
    def _v03(self):
        return {
            "schema_revision": "NCVES-FIXTURE-AUTHORITY-0.3",
            "execution_context": {},
            "execution_scope_counts": {},
            "fixture_count": 250,
            "fixtures": [],
        }

    def test_current_v03_schema_is_supported(self):
        self.assertIsNone(validate_fixture_authority_schema_revision(self._v03()))

    def test_legacy_or_unknown_schema_revisions_are_rejected(self):
        for revision in ("NCVES-FIXTURE-AUTHORITY-0.2", "NCVES-FIXTURE-AUTHORITY-0.4", "unknown"):
            with self.subTest(revision=revision):
                with self.assertRaisesRegex(ValueError, "schema revision is unsupported"):
                    validate_fixture_authority_schema_revision({**self._v03(), "schema_revision": revision})

    def test_v03_required_fields_and_types_are_fail_closed(self):
        for field in ("execution_context", "execution_scope_counts", "fixture_count", "fixtures"):
            with self.subTest(missing=field):
                candidate = self._v03()
                candidate.pop(field)
                with self.assertRaisesRegex(ValueError, "required fields are missing"):
                    validate_fixture_authority_schema_revision(candidate)
        for field, value in (("execution_context", []), ("execution_scope_counts", []), ("fixture_count", True), ("fixtures", {})):
            with self.subTest(field=field):
                candidate = self._v03()
                candidate[field] = value
                with self.assertRaises(ValueError):
                    validate_fixture_authority_schema_revision(candidate)



class ExecutionClassSummaryNormalizationTests(unittest.TestCase):
    def test_zero_count_classes_are_normalized_before_exact_comparison(self):
        observed = {"SUT_EXECUTED": 233, "CONTROL_OBSERVED": 17}
        declared = {"SUT_EXECUTED": 233, "CONTROL_OBSERVED": 17, "SOURCE_CAPTURE_ONLY": 0}
        self.assertEqual(normalize_execution_class_counts(observed), normalize_execution_class_counts(declared))
        self.assertEqual(normalize_execution_class_counts(observed), {
            "SUT_EXECUTED": 233, "CONTROL_OBSERVED": 17, "SOURCE_CAPTURE_ONLY": 0
        })

    def test_unknown_classes_and_invalid_counts_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown classes"):
            normalize_execution_class_counts({"SUT_EXECUTED": 250, "UNRECOGNIZED": 0})
        for value in (True, -1, "17", 1.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    normalize_execution_class_counts({"CONTROL_OBSERVED": value})


class Level2ExpectedObservationReplayTests(unittest.TestCase):
    def test_dep01_replay_projection_contains_only_production_sut_graph_outputs(self):
        expected = {
            "strongly_connected_components": [["A", "B"]],
            "cycle_present": True,
            "cyclic_edge_ids": ["edge-1"],
            "original_edges": [{"relation_id": "edge-1"}],
            "observed_edge_ids": ["edge-1"],
            "original_edges_preserved": True,
        }
        projected = expected_observation_projection("NCVES-RM-DEP-01", expected, "GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
        self.assertEqual(projected, {"execution_scope": "GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS", "sut_outputs": {"strongly_connected_components": [["A", "B"]]}})
        self.assertEqual(len(expected), 6)
        self.assertIs(expected_observation_projection("NCVES-RM-DEP-02", expected, None), expected)

    def test_dep01_level2_rederives_ids_and_raw_record_preservation(self):
        fixture = {
            "expected_observation": {"strongly_connected_components": [["A", "B"]], "cyclic_edge_ids": ["edge-1"]},
            "payload": {"edges": [{"relation_id": "edge-1", "source": {"node_id": "A"}, "target": {"node_id": "B"}}]},
        }
        valid = {
            "adapter_assessment": {"adapter_derived": {"derivation_origin": "ENGINEERING_ADAPTER_DERIVED_FROM_SUT_RETURNS_AND_FROZEN_FIXTURE", "original_edges_preserved": False}},
            "sut_outputs": {"strongly_connected_components": [["A", "B"]], "original_edge_records": [{"relation_id": "edge-1", "source": {"node_id": "A"}, "target": {"node_id": "B"}}]},
        }
        self.assertEqual(validate_dep01_original_edge_return_boundary(valid, fixture), [])
        tampered = json.loads(json.dumps(valid))
        tampered["sut_outputs"]["original_edge_records"][0]["relation_id"] = "forged"
        errors = validate_dep01_original_edge_return_boundary(tampered, fixture)
        self.assertTrue(any("identifiers derived from raw returned records" in error for error in errors))
        self.assertTrue(any("raw cyclic-edge records differ" in error for error in errors))
        misplaced = json.loads(json.dumps(valid))
        misplaced["sut_outputs"]["original_edges_preserved"] = True
        errors = validate_dep01_original_edge_return_boundary(misplaced, fixture)
        self.assertTrue(any("adapter-derived or unsupported fields" in error for error in errors))

    def test_dep01_scope_contract_rejects_missing_note_only_unsupported_and_contradictory_bindings(self):
        cases = [
            ({"test_id":"NCVES-RM-DEP-01","execution_class":"SUT_EXECUTED","note":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"}, "structured execution_scope"),
            ({"test_id":"NCVES-RM-DEP-01","execution_class":"SUT_EXECUTED","execution_scope":"FULL_RECORD_PRESERVATION"}, "structured execution_scope"),
            ({"test_id":"NCVES-RM-DEP-01","execution_class":"CONTROL_OBSERVED","execution_scope":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"}, "must remain attached"),
            ({"test_id":"NCVES-RM-DEP-02","execution_class":"SUT_EXECUTED","execution_scope":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"}, "structured execution_scope"),
        ]
        for binding, expected in cases:
            with self.subTest(binding=binding):
                self.assertTrue(any(expected in error for error in validate_execution_scope_binding(binding["test_id"], binding)))

    def test_ncgs_structural_scope_is_required_and_remains_nonsemantic(self):
        valid = {"test_id": "NCVES-RM-NCGS-OBL-0001", "execution_class": "SUT_EXECUTED",
                 "execution_scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY"}
        self.assertEqual(validate_execution_scope_binding(valid["test_id"], valid), [])
        missing = dict(valid); missing.pop("execution_scope")
        self.assertTrue(validate_execution_scope_binding(missing["test_id"], missing))
        wrong_scope = dict(valid, execution_scope="GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
        self.assertTrue(validate_execution_scope_binding(wrong_scope["test_id"], wrong_scope))
        wrong_class = dict(valid, execution_class="SOURCE_CAPTURE_ONLY")
        self.assertTrue(validate_execution_scope_binding(wrong_class["test_id"], wrong_class))
        expected = {"observation_scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY",
                    "semantic_verdict": "NOT_ISSUED", "independent_oracle": "INDEPENDENT_AUDITOR_REQUIRED"}
        self.assertEqual(expected_observation_projection("NCVES-RM-NCGS-OBL-0001", expected, "STRUCTURAL_NCGS_TRACEABILITY_ONLY"), expected)

    def test_legacy_manifest_without_structured_scope_is_not_currently_executable(self):
        manifest = {"revision":"2.89","bindings":[{"test_id":"NCVES-RM-DEP-01","execution_class":"SUT_EXECUTED","note":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"}]}
        errors = validate_manifest_execution_scope_contract(manifest)
        self.assertTrue(any("compatibility policy" in error for error in errors))
        self.assertTrue(any("structured execution_scope" in error for error in errors))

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
        capability = HostContextCapability(
            repository=expected["repository"], ref=expected["ref"], ref_name=expected["ref_name"],
            commit_sha=expected["commit_sha"], host_run_id=expected["host_run_id"],
            run_attempt=expected["run_attempt"], workflow_ref="owner/repo/.github/workflows/test.yml@refs/heads/branch",
            workflow_sha=expected["commit_sha"], repository_id="test-repository-id",
            event_name="push", token_sha256="0" * 64, jti="test-only-capability",
        )
        errors = validate_report_context_binding(report["execution_context"], capability)
        self.assertTrue(any("host_run_id differs from authenticated GitHub Actions host" in item for item in errors))

    def test_f018_rejects_missing_expected_host_context(self):
        _, _, report = self._execution_case()
        errors = validate_context_shape({})
        self.assertEqual(len(errors), 6)

    def test_f018_accepts_exact_report_host_context(self):
        _, _, report = self._execution_case()
        expected = {key: report["execution_context"][key] for key in
                    ("repository", "ref", "ref_name", "commit_sha", "host_run_id", "run_attempt")}
        capability = HostContextCapability(
            repository=expected["repository"], ref=expected["ref"], ref_name=expected["ref_name"],
            commit_sha=expected["commit_sha"], host_run_id=expected["host_run_id"],
            run_attempt=expected["run_attempt"], workflow_ref="owner/repo/.github/workflows/test.yml@refs/heads/branch",
            workflow_sha=expected["commit_sha"], repository_id="test-repository-id",
            event_name="push", token_sha256="0" * 64, jti="test-only-capability",
        )
        self.assertEqual(validate_report_context_binding(report["execution_context"], capability), [])

    def test_f018_rejects_missing_report_source_or_run_identity(self):
        row, evidence, report = self._execution_case()
        del report["execution_context"]["repository"]
        errors = validate_evidence_execution_context(row, evidence, report)
        self.assertTrue(any("repository is missing" in item for item in errors))



class F019HostContextShapeTests(unittest.TestCase):
    def _context(self):
        return {"repository": "owner/repo", "ref": "refs/heads/branch", "ref_name": "branch",
                "commit_sha": "1" * 40, "host_run_id": "123", "run_attempt": "1"}

    def test_f019_complete_context_shape_is_valid(self):
        self.assertEqual(validate_context_shape(self._context()), [])

    def test_f019_missing_context_is_rejected(self):
        self.assertTrue(validate_context_shape(None))

    def test_f019_each_missing_field_is_rejected(self):
        for field in ("repository", "ref", "ref_name", "commit_sha", "host_run_id", "run_attempt"):
            with self.subTest(field=field):
                context = self._context()
                del context[field]
                self.assertTrue(any(field in error for error in validate_context_shape(context)))

    def test_f019_malformed_identifiers_are_rejected(self):
        context = self._context()
        context.update(commit_sha="not-a-sha", host_run_id="0", run_attempt="attempt")
        errors = validate_context_shape(context)
        self.assertTrue(any("commit_sha is malformed" in error for error in errors))
        self.assertTrue(any("host_run_id is malformed" in error for error in errors))
        self.assertTrue(any("run_attempt is malformed" in error for error in errors))

    def test_f019_ref_and_ref_name_inconsistency_is_rejected(self):
        context = self._context()
        context["ref_name"] = "another-branch"
        self.assertTrue(any("ref_name does not match" in error for error in validate_context_shape(context)))

    def test_f019_non_acceptance_is_explicit_and_default_mode_is_non_acceptance(self):
        validate_acceptance_mode("NON_ACCEPTANCE")
        import inspect
        self.assertEqual(inspect.signature(verify).parameters["acceptance_mode"].default, "NON_ACCEPTANCE")


if __name__ == "__main__":
    unittest.main()
