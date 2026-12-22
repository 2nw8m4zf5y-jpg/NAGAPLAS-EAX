from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ncves.research.prr.core import (
    append_hypothesis, build_evidence_record, build_experiment_record,
    build_hypothesis_record, build_uits_identity, detect_duplicate,
    duplicate_fingerprint, make_hypothesis_identity, require_authorized_transition,
    validate_directory, validate_schema_meta,
)
from ncves.uits.core import native_identity_ref

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "a" * 40
BLOB = "b" * 40
DIGEST = "c" * 64


def ref(native_id: str, object_type: str = "NCVES_RESEARCH_ENTITY") -> str:
    return build_uits_identity(object_type, native_id)["native_identity_ref"]


def candidate(native_id: str, *, mechanism: str = "Use an isolated reference implementation",
              expected: str = "Independent output matches the declared contract",
              family: str = "REFERENCE_ORACLE", blocker: str | None = None) -> dict:
    item = {
        "hypothesis_id": ref(native_id),
        "blocker_id": blocker or ref("BLOCKER-DEP-01", "NCVES_BLOCKER"),
        "solution_family": family,
        "proposed_mechanism": mechanism,
        "expected_observable_result": expected,
        "falsification_criteria": ["Reference result differs from the independently derived expected value"],
    }
    item["duplicate_fingerprint"] = duplicate_fingerprint(item)
    return item


def source_ref() -> dict:
    return {"repository":"fixture/repo","ref":"refs/heads/test","commit_sha":COMMIT,
            "path":"spec/NCVES.md","blob_sha":BLOB}


def complete_hypothesis():
    return build_hypothesis_record(
        problem_id=ref("PROBLEM-L4","NCVES_PROBLEM"),
        blocker_id=ref("BLOCKER-DEP-01","NCVES_BLOCKER"),
        research_batch_id=ref("BATCH-001","NCVES_RESEARCH_BATCH"),
        solution_family="PERSISTENCE_RECOVERY",
        hypothesis_title="Independent persisted-state verification",
        hypothesis_description="A separately derived readback oracle detects divergence after process restart.",
        proposed_mechanism="Reconstruct expected graph state from immutable source records and compare persisted bytes after a separate reader process.",
        expected_observable_result="The reader process observes exactly the expected records and reports any missing or changed edge.",
        falsification_criteria=["A persisted record differs from the independently derived expected record."],
        required_oracle="Auditor-authored expected graph and byte-level readback oracle.",
        required_test_cases=["restart-and-reload","corrupt-record","partial-write"],
        evidence_requirements=["Exact source commit/blob","Persisted artifact SHA-256","Independent reader log"],
        source_references=[source_ref()],
        created_at="2026-12-22T12:00:00Z",
    )


class PRRTests(unittest.TestCase):
    def test_schema_is_valid_draft_2020_12(self):
        self.assertEqual(validate_schema_meta(), [])

    def test_uits_identity_uses_existing_uits_primitive(self):
        identity = make_hypothesis_identity("sample-hypothesis")
        self.assertEqual(identity["native_identity_ref"], native_identity_ref(identity))
        self.assertEqual(identity["registration_status"], "PENDING_UITS_NAMESPACE_APPROVAL")
        self.assertEqual(identity["namespace_id"], "ncves-research-record")
        self.assertEqual(identity["object_type"], "NCVES_RESEARCH_RECORD")
        self.assertEqual(identity["scope"], "PRR@0.1.0/HYPOTHESIS")
        self.assertRegex(identity["native_id"], r"^PRR-REC-[0-9a-f]{64}$")

    def test_one_uits_namespace_uses_one_object_type_and_distinct_scopes(self):
        hypothesis = make_hypothesis_identity("same-natural-key")
        experiment = build_uits_identity("EXPERIMENT", "same-natural-key")
        self.assertEqual(hypothesis["namespace_id"], experiment["namespace_id"])
        self.assertEqual(hypothesis["object_type"], experiment["object_type"])
        self.assertNotEqual(hypothesis["scope"], experiment["scope"])
        self.assertNotEqual(hypothesis["native_identity_ref"], experiment["native_identity_ref"])

    def test_hypothesis_builder_emits_complete_uits_native_record(self):
        item = complete_hypothesis()
        self.assertEqual(item["hypothesis_id"], item["identity"]["native_identity_ref"])
        self.assertTrue(item["hypothesis_id"].startswith("native:sha256:"))
        self.assertEqual(item["status"], "PROPOSED")
        self.assertEqual(item["identity"]["registration_status"], "PENDING_UITS_NAMESPACE_APPROVAL")

    def test_exact_duplicate_is_detected(self):
        first = candidate("H1")
        result = detect_duplicate(candidate("H2"), [first])
        self.assertEqual(result["status"], "EXACT_DUPLICATE")
        self.assertEqual(len(result["matches"]), 1)

    def test_semantic_duplicate_detected_when_mechanism_and_result_match(self):
        first = candidate("H1")
        first["falsification_criteria"] = ["A different falsification condition"]
        first["duplicate_fingerprint"] = duplicate_fingerprint(first)
        result = detect_duplicate(candidate("H2"), [first])
        self.assertEqual(result["status"], "SEMANTIC_DUPLICATE")

    def test_similarity_only_hit_requires_review(self):
        first = candidate("H1", mechanism="Use isolated independent reference implementation for exact contract output",
                          expected="Independent output matches the declared contract")
        second = candidate("H2", mechanism="implementation reference isolated use exact output contract independent",
                           expected="contract declared matches output independent the")
        result = detect_duplicate(second, [first])
        self.assertEqual(result["status"], "NEEDS_REVIEW")

    def test_new_approach_when_blocker_or_family_differs(self):
        first = candidate("H1")
        result = detect_duplicate(candidate("H2", family="PERSISTENCE"), [first])
        self.assertEqual(result["status"], "NEW_APPROACH")

    def test_justified_retest_requires_new_evidence_and_changed_conditions(self):
        first = candidate("H1")
        result = detect_duplicate(candidate("H2"), [first], retest_justification="New source commit changes the persistence boundary",
                                  new_evidence_ids=[ref("EVD-1","NCVES_EVIDENCE")], conditions_changed=True)
        self.assertEqual(result["status"], "JUSTIFIED_RETEST")

    def test_retest_without_new_basis_remains_duplicate(self):
        first = candidate("H1")
        result = detect_duplicate(candidate("H2"), [first], retest_justification="Try again")
        self.assertEqual(result["status"], "EXACT_DUPLICATE")

    def test_duplicate_candidate_cannot_be_appended(self):
        registry = {"hypotheses":[]}
        item = complete_hypothesis()
        with self.assertRaises(ValueError):
            append_hypothesis(registry, item, duplicate_disposition={"status":"NEEDS_REVIEW"})
        self.assertEqual(registry["hypotheses"], [])

    def test_experiment_builder_binds_exact_commit_and_digests(self):
        hypothesis = complete_hypothesis()
        experiment = build_experiment_record(
            hypothesis_id=hypothesis["hypothesis_id"],source_commit_sha=COMMIT,
            changed_files=["ncves/uits/core.py"],execution_environment="Python 3.14 / Ubuntu",
            input_sha256=DIGEST,expected_result="Two original edges survive reload",
            actual_result="Two original edges survive reload",log_refs=["run:123/job:456"],
            artifact_refs=["artifact:789"],result_sha256="d"*64,status="PASSED",
            executed_at="2026-12-22T12:10:00Z")
        self.assertEqual(experiment["identity"]["native_identity_ref"],experiment["experiment_id"])
        self.assertEqual(experiment["source_commit_sha"],COMMIT)

    def test_evidence_builder_requires_exact_source_and_bytes(self):
        item = build_evidence_record(kind="CI_LOG",repository="fixture/repo",ref="refs/heads/test",
            commit_sha=COMMIT,path="logs/run.txt",blob_sha=BLOB,evidence_sha256=DIGEST,
            source_version="1.0",claim="CI executed exact source",independence_status="ENGINEERING",
            captured_at="2026-12-22T12:10:00Z")
        self.assertEqual(item["identity"]["native_identity_ref"],item["evidence_id"])
        with self.assertRaises(ValueError):
            build_evidence_record(kind="CI_LOG",repository="fixture/repo",ref="refs/heads/test",
                commit_sha="not-a-sha",path="logs/run.txt",blob_sha=BLOB,evidence_sha256=DIGEST,
                source_version="1.0",claim="bad",independence_status="ENGINEERING",
                captured_at="2026-12-22T12:10:00Z")

    def test_engineering_cannot_self_assign_independent_verdict(self):
        for status in ("INDEPENDENTLY_VERIFIED","SUPPORTED","REFUTED"):
            with self.assertRaises(PermissionError):
                require_authorized_transition({}, actor_role="ENGINEERING", new_status=status)

    def test_owner_only_acceptance_requires_auditor_support(self):
        with self.assertRaises(PermissionError):
            require_authorized_transition({"independent_verdict":{"status":"SUPPORTED"}}, actor_role="ENGINEERING", new_status="ACCEPTED")
        with self.assertRaises(PermissionError):
            require_authorized_transition({"independent_verdict":{"status":"PENDING"}}, actor_role="OWNER", new_status="ACCEPTED")
        require_authorized_transition({"independent_verdict":{"status":"SUPPORTED"}}, actor_role="OWNER", new_status="ACCEPTED")

    def test_auditor_verdict_requires_report_reference(self):
        with self.assertRaises(PermissionError):
            require_authorized_transition({}, actor_role="INDEPENDENT_AUDITOR", new_status="INDEPENDENTLY_VERIFIED")
        require_authorized_transition({}, actor_role="INDEPENDENT_AUDITOR", new_status="INDEPENDENTLY_VERIFIED",
                                      auditor_report_id="NCVES-AUDIT-999")

    def test_empty_registry_bundle_passes_schema_and_semantic_validation(self):
        _, errors = validate_directory(ROOT)
        self.assertEqual(errors, [])

    def test_uits_native_ref_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in ROOT.iterdir():
                if path.is_file() and path.suffix == ".json":
                    (root / path.name).write_bytes(path.read_bytes())
            master_path = root / "PRR_MASTER_REGISTRY.json"
            master = json.loads(master_path.read_text(encoding="utf-8"))
            item = complete_hypothesis()
            master["hypotheses"].append(item)
            master_path.write_text(json.dumps(master), encoding="utf-8")
            duplicate_path = root / "PRR_DUPLICATE_INDEX.json"
            duplicate = json.loads(duplicate_path.read_text(encoding="utf-8"))
            duplicate["entries"].append({"hypothesis_id":item["hypothesis_id"],
                "duplicate_fingerprint":item["duplicate_fingerprint"],
                "solution_family":item["solution_family"],"blocker_id":item["blocker_id"]})
            duplicate_path.write_text(json.dumps(duplicate), encoding="utf-8")
            state_path = root / "PRR_RESEARCH_STATE.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state["hypotheses_registered"] = len(master["hypotheses"])
            state["hypotheses_unique"] = len(master["hypotheses"])
            state_path.write_text(json.dumps(state), encoding="utf-8")
            _, errors = validate_directory(root)
            self.assertEqual(errors, [])
            item["identity"]["native_identity_ref"] = ref("TAMPERED")
            master_path.write_text(json.dumps(master), encoding="utf-8")
            _, errors = validate_directory(root)
            self.assertTrue(any("HYPOTHESIS_IDENTITY_REF_MISMATCH" in error or "HYPOTHESIS_UITS_NATIVE_REF_MISMATCH" in error for error in errors))

    def test_same_native_key_is_idempotent(self):
        first = complete_hypothesis()
        second = complete_hypothesis()
        self.assertEqual(first["hypothesis_id"], second["hypothesis_id"])

    def test_dependency_cycle_is_rejected(self):
        first = complete_hypothesis()
        second = build_hypothesis_record(
            problem_id=first["problem_id"], blocker_id=first["blocker_id"],
            research_batch_id=first["research_batch_id"], solution_family="PERSISTENCE_RECOVERY",
            hypothesis_title="Alternative persisted-state verifier",
            hypothesis_description="A different mechanism checks persistence independently.",
            proposed_mechanism="Use a separately implemented canonical event replay and compare the replayed state with the durable store.",
            expected_observable_result="The independent event replay and durable store expose the same complete state.",
            falsification_criteria=["A replayed event is absent or altered in the durable store."],
            required_oracle="Auditor-authored event replay oracle.",
            required_test_cases=["event-replay","missing-event"],
            evidence_requirements=["Pinned event log","Durable store digest"],
            source_references=[source_ref()],
            created_at="2026-12-22T12:01:00Z",
        )
        self.assertNotEqual(first["hypothesis_id"], second["hypothesis_id"])
        first["dependency_ids"] = [second["hypothesis_id"]]
        second["dependency_ids"] = [first["hypothesis_id"]]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in ROOT.iterdir():
                if path.is_file() and path.suffix == ".json":
                    (root / path.name).write_bytes(path.read_bytes())
            master_path = root / "PRR_MASTER_REGISTRY.json"
            master = json.loads(master_path.read_text(encoding="utf-8"))
            master["hypotheses"] = [first, second]
            master_path.write_text(json.dumps(master), encoding="utf-8")
            duplicate_path = root / "PRR_DUPLICATE_INDEX.json"
            duplicate = json.loads(duplicate_path.read_text(encoding="utf-8"))
            duplicate["entries"] = [
                {"hypothesis_id":item["hypothesis_id"],"duplicate_fingerprint":item["duplicate_fingerprint"],
                 "solution_family":item["solution_family"],"blocker_id":item["blocker_id"]}
                for item in (first, second)
            ]
            duplicate_path.write_text(json.dumps(duplicate), encoding="utf-8")
            state_path = root / "PRR_RESEARCH_STATE.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state["hypotheses_registered"] = 2
            state["hypotheses_unique"] = 2
            state_path.write_text(json.dumps(state), encoding="utf-8")
            _, errors = validate_directory(root)
            self.assertTrue(any("HYPOTHESIS_DEPENDENCY_CYCLE" in error for error in errors))

    def test_append_experiment_and_evidence_update_hypothesis_links(self):
        from ncves.research.prr.core import append_evidence, append_experiment
        hypothesis = complete_hypothesis()
        experiment = build_experiment_record(
            hypothesis_id=hypothesis["hypothesis_id"], source_commit_sha=COMMIT,
            changed_files=["ncves/uits/core.py"], execution_environment="Python 3.14 / Ubuntu",
            input_sha256=DIGEST, expected_result="The declared independent result is observed",
            actual_result="The declared independent result is observed", log_refs=["run:1/job:1"],
            artifact_refs=["artifact:1"], result_sha256="d"*64, status="PASSED",
            executed_at="2026-12-22T12:10:00Z")
        experiment_register = {"experiments":[]}
        append_experiment(experiment_register, hypothesis, experiment)
        evidence = build_evidence_record(
            kind="CI_LOG", repository="fixture/repo", ref="refs/heads/test",
            commit_sha=COMMIT, path="logs/run.txt", blob_sha=BLOB, evidence_sha256=DIGEST,
            source_version="1.0", claim="The exact CI log is retained.",
            independence_status="ENGINEERING", captured_at="2026-12-22T12:10:00Z")
        evidence_ledger = {"records":[]}
        append_evidence(evidence_ledger, hypothesis, evidence)
        self.assertEqual(hypothesis["experiment_ids"], [experiment["experiment_id"]])
        self.assertEqual(hypothesis["evidence_ids"], [evidence["evidence_id"]])

    def test_non_finite_json_values_are_rejected_by_canonical_encoder(self):
        from ncves.research.prr.core import canonical_bytes
        with self.assertRaises(ValueError):
            canonical_bytes({"probability":float("nan")})


if __name__ == "__main__":
    unittest.main()
