import json
import unittest
from pathlib import Path

import rfc8785
from jsonschema import Draft202012Validator, FormatChecker

from ncgs_baseline_manifest import (BaselineManifestError, build_baseline_manifest, verify_baseline_manifest, canonical_baseline_manifest_bytes, verify_baseline_manifest_bytes, verify_baseline_provenance_artifacts)

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SCHEMA = ROOT / "docs" / "ncgs" / "source" / "schemas" / "baseline-manifest.schema.json"
BOOTSTRAP_SCHEMA = ROOT / "docs" / "ncgs" / "candidate" / "initial-bootstrap-baseline-manifest.schema.json"
IMMUTABLE_SCHEMA = ROOT / "docs" / "ncgs" / "candidate" / "baseline-manifest-immutable-candidate.schema.json"
BOOTSTRAP_IMMUTABLE_SCHEMA = ROOT / "docs" / "ncgs" / "candidate" / "initial-bootstrap-immutable-baseline-candidate.schema.json"
PROVENANCE = {"repository":"https://github.com/2nw8m4zf5y-jpg/Documents","branch":"contracts/120-functions-and-ai-copilot-20261213","commit_sha":"1111111111111111111111111111111111111111","source_artifact_identities":[{"repository":"https://github.com/2nw8m4zf5y-jpg/Documents","commit_sha":"1111111111111111111111111111111111111111","path":"contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.2.md","blob_sha":"2222222222222222222222222222222222222222"}],"approved_exceptions":[],"conflicts":[{"ref":"CONFLICT-1","sha256":"3333333333333333333333333333333333333333333333333333333333333333"},{"ref":"CONFLICT-2","sha256":"4444444444444444444444444444444444444444444444444444444444444444"}],"test_evidence_baseline":[{"ref":"NCGS-MTR","repository":"https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX","commit_sha":"6666666666666666666666666666666666666666","path":"docs/ncgs/NCGS_MASTER_TEST_REGISTER.md","sha256":"5555555555555555555555555555555555555555555555555555555555555555"}]}

SPEC_A = "a" * 64
META_A = "b" * 64
SPEC_B = "c" * 64
META_B = "d" * 64
HEAD_A = "e" * 64
HEAD_B = "f" * 64


def contract(contract_id, revision, state, transition_head):
    return {
        "contract_id": contract_id,
        "revision": revision,
        "lifecycle_state": state,
        "spec_hash": SPEC_A if contract_id == "CONTRACT-A" else SPEC_B,
        "meta_hash": META_A if contract_id == "CONTRACT-A" else META_B,
        "transition_head": HEAD_A if transition_head == "event-a-2" else (HEAD_B if transition_head == "event-a-3" else transition_head),
    }


def build(contracts, generated_at="2026-12-14T12:00:00Z", active=None,
          conflicts=None, bootstrap_approval=None, schema=None, provenance=None):
    return build_baseline_manifest(
        manifest_id="baseline-001",
        generated_at=generated_at,
        generator_version="0.1.0",
        contracts=contracts,
        active_normative_set=active if active is not None else ["CONTRACT-A"],
        graph_status="VALID",
        unresolved_conflicts=conflicts if conflicts is not None else ["CONFLICT-2", "CONFLICT-1"],
        schema=schema if schema is not None else json.loads(SOURCE_SCHEMA.read_text(encoding="utf-8")),
        bootstrap_approval=bootstrap_approval,
        provenance=provenance,
    )


class DeterministicBaselineManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source_schema = json.loads(SOURCE_SCHEMA.read_text(encoding="utf-8"))
        cls.bootstrap_schema = json.loads(BOOTSTRAP_SCHEMA.read_text(encoding="utf-8"))
        cls.immutable_schema = json.loads(IMMUTABLE_SCHEMA.read_text(encoding="utf-8"))
        cls.bootstrap_immutable_schema = json.loads(BOOTSTRAP_IMMUTABLE_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.source_schema)
        Draft202012Validator.check_schema(cls.bootstrap_schema)
        Draft202012Validator.check_schema(cls.immutable_schema)
        Draft202012Validator.check_schema(cls.bootstrap_immutable_schema)

    def setUp(self):
        self.contracts = [
            contract("CONTRACT-B", "1.0.0", "PROPOSED", None),
            contract("CONTRACT-A", "1.0.0", "ACTIVE", "event-a-2"),
        ]

    def test_generated_manifest_validates_against_source_schema(self):
        manifest = build(self.contracts)
        validator = Draft202012Validator(self.source_schema, format_checker=FormatChecker())
        self.assertEqual(list(validator.iter_errors(manifest)), [])

    def test_whitespace_only_manifest_identity_and_generator_version_are_rejected(self):
        for field in ("manifest_id", "generator_version"):
            with self.subTest(field=field):
                kwargs = {
                    "manifest_id": "baseline-001",
                    "generated_at": "2026-12-14T12:00:00Z",
                    "generator_version": "0.1.0",
                    "contracts": self.contracts,
                    "active_normative_set": ["CONTRACT-A"],
                    "graph_status": "VALID",
                    "unresolved_conflicts": ["CONFLICT-1"],
                    "schema": self.source_schema,
                }
                kwargs[field] = " "
                with self.assertRaises(BaselineManifestError):
                    build_baseline_manifest(**kwargs)

    def test_unresolved_conflicts_use_unicode_code_point_order(self):
        higher = chr(0x10000)
        lower = chr(0xE000)
        manifest = build(self.contracts, conflicts=[higher, lower])
        self.assertEqual(manifest["unresolved_conflicts"], [lower, higher])

    def test_contract_input_order_does_not_change_registry_or_manifest_hash(self):
        first = build(self.contracts, generated_at="2026-12-14T12:00:00Z")
        second = build(list(reversed(self.contracts)), generated_at="2026-12-14T13:00:00Z")
        self.assertEqual(first["registry_snapshot_sha256"], second["registry_snapshot_sha256"])
        self.assertEqual(first["manifest_sha256"], second["manifest_sha256"])
        self.assertNotEqual(first["generated_at"], second["generated_at"])

    def test_contracts_and_conflicts_are_sorted_by_unicode_code_point_order(self):
        manifest = build(self.contracts)
        self.assertEqual(
            [(x["contract_id"], x["revision"]) for x in manifest["contracts"]],
            [("CONTRACT-A", "1.0.0"), ("CONTRACT-B", "1.0.0")],
        )
        self.assertEqual(manifest["unresolved_conflicts"], ["CONFLICT-1", "CONFLICT-2"])

    def test_active_normative_set_matches_active_contract_ids(self):
        manifest = build(self.contracts)
        self.assertEqual(manifest["active_normative_set"], ["CONTRACT-A"])
        with self.assertRaises(BaselineManifestError):
            build(self.contracts, active=["CONTRACT-B"])

    def test_duplicate_contract_revision_is_rejected(self):
        with self.assertRaises(BaselineManifestError):
            build(self.contracts + [dict(self.contracts[0])])

    def test_multiple_active_revisions_for_one_contract_are_rejected(self):
        contracts = self.contracts + [contract("CONTRACT-A", "2.0.0", "ACTIVE", "event-a-3")]
        with self.assertRaises(BaselineManifestError):
            build(contracts, active=["CONTRACT-A"])

    def test_duplicate_conflict_ids_are_rejected(self):
        with self.assertRaises(BaselineManifestError):
            build(self.contracts, conflicts=["CONFLICT-1", "CONFLICT-1"])

    def test_registry_snapshot_hash_uses_only_the_six_normative_projection_fields(self):
        manifest = build(self.contracts)
        projection = [
            {key: item[key] for key in (
                "contract_id", "revision", "lifecycle_state", "spec_hash", "meta_hash", "transition_head"
            )}
            for item in manifest["contracts"]
        ]
        expected = __import__("hashlib").sha256(rfc8785.dumps(projection)).hexdigest()
        self.assertEqual(manifest["registry_snapshot_sha256"], expected)

    def test_manifest_hash_omits_generated_at_and_manifest_sha256_but_keeps_manifest_id(self):
        manifest = build(self.contracts)
        payload = {key: value for key, value in manifest.items()
                   if key not in {"generated_at", "manifest_sha256"}}
        expected = __import__("hashlib").sha256(rfc8785.dumps(payload)).hexdigest()
        self.assertEqual(manifest["manifest_sha256"], expected)
        changed_id = build_baseline_manifest(
            manifest_id="baseline-002",
            generated_at=manifest["generated_at"],
            generator_version="0.1.0",
            contracts=self.contracts,
            active_normative_set=["CONTRACT-A"],
            graph_status="VALID",
            unresolved_conflicts=["CONFLICT-1", "CONFLICT-2"],
            schema=self.source_schema,
        )
        self.assertNotEqual(manifest["manifest_sha256"], changed_id["manifest_sha256"])

    def test_bootstrap_candidate_schema_requires_exact_rev020_approval_binding(self):
        approval = {
            "contract_id": "NAGAPLAS-CGF-001",
            "contract_revision": "0.2.0",
            "spec_hash": SPEC_B,
            "approval_decision_ref": "decision-001",
            "approval_decision_sha256": META_A,
            "approved_event_ref": "event-001",
            "approved_event_sha256": META_B,
        }
        bootstrap_contract = contract(
            "NAGAPLAS-CGF-001", "0.2.0", "APPROVED", "event-a-2"
        )
        manifest = build(
            self.contracts + [bootstrap_contract],
            bootstrap_approval=approval,
            schema=self.bootstrap_schema,
        )
        validator = Draft202012Validator(self.bootstrap_schema, format_checker=FormatChecker())
        self.assertEqual(list(validator.iter_errors(manifest)), [])

    def test_bootstrap_candidate_rejects_spec_hash_not_bound_to_registry_row(self):
        approval = {
            "contract_id": "NAGAPLAS-CGF-001",
            "contract_revision": "0.2.0",
            "spec_hash": SPEC_A,
            "approval_decision_ref": "decision-001",
            "approval_decision_sha256": META_A,
            "approved_event_ref": "event-001",
            "approved_event_sha256": META_B,
        }
        bootstrap_contract = contract(
            "NAGAPLAS-CGF-001", "0.2.0", "APPROVED", "event-a-2"
        )
        with self.assertRaisesRegex(BaselineManifestError, "BOOTSTRAP_SPEC_HASH_MISMATCH"):
            build(self.contracts + [bootstrap_contract], bootstrap_approval=approval,
                  schema=self.bootstrap_schema)

    def test_bootstrap_candidate_rejects_registry_row_not_approved(self):
        approval = {
            "contract_id": "NAGAPLAS-CGF-001",
            "contract_revision": "0.2.0",
            "spec_hash": SPEC_B,
            "approval_decision_ref": "decision-001",
            "approval_decision_sha256": META_A,
            "approved_event_ref": "event-001",
            "approved_event_sha256": META_B,
        }
        bootstrap_contract = contract(
            "NAGAPLAS-CGF-001", "0.2.0", "PROPOSED", "event-a-2"
        )
        with self.assertRaisesRegex(BaselineManifestError, "BOOTSTRAP_CONTRACT_NOT_APPROVED"):
            build(self.contracts + [bootstrap_contract], bootstrap_approval=approval,
                  schema=self.bootstrap_schema)

    def test_bootstrap_candidate_rejects_missing_approval_revision_registry_row(self):
        approval = {
            "contract_id": "NAGAPLAS-CGF-001",
            "contract_revision": "0.2.0",
            "spec_hash": SPEC_B,
            "approval_decision_ref": "decision-001",
            "approval_decision_sha256": META_A,
            "approved_event_ref": "event-001",
            "approved_event_sha256": META_B,
        }
        with self.assertRaisesRegex(BaselineManifestError, "BOOTSTRAP_CONTRACT_REVISION_NOT_UNIQUE_IN_REGISTRY"):
            build(self.contracts, bootstrap_approval=approval, schema=self.bootstrap_schema)

    def test_bootstrap_candidate_rejects_missing_approved_event_chain_head(self):
        approval = {
            "contract_id": "NAGAPLAS-CGF-001",
            "contract_revision": "0.2.0",
            "spec_hash": SPEC_B,
            "approval_decision_ref": "decision-001",
            "approval_decision_sha256": META_A,
            "approved_event_ref": "event-001",
            "approved_event_sha256": META_B,
        }
        bootstrap_contract = contract("NAGAPLAS-CGF-001", "0.2.0", "APPROVED", None)
        with self.assertRaisesRegex(BaselineManifestError, "BOOTSTRAP_APPROVED_EVENT_CHAIN_HEAD_REQUIRED"):
            build(self.contracts + [bootstrap_contract], bootstrap_approval=approval,
                  schema=self.bootstrap_schema)

    def test_bootstrap_candidate_verifier_detects_cross_record_spec_hash_tampering(self):
        approval = {
            "contract_id": "NAGAPLAS-CGF-001",
            "contract_revision": "0.2.0",
            "spec_hash": SPEC_B,
            "approval_decision_ref": "decision-001",
            "approval_decision_sha256": META_A,
            "approved_event_ref": "event-001",
            "approved_event_sha256": META_B,
        }
        bootstrap_contract = contract("NAGAPLAS-CGF-001", "0.2.0", "APPROVED", "event-a-2")
        manifest = build(self.contracts + [bootstrap_contract], bootstrap_approval=approval,
                         schema=self.bootstrap_schema)
        manifest["bootstrap_approval"]["spec_hash"] = SPEC_A
        manifest["manifest_sha256"] = __import__("hashlib").sha256(
            rfc8785.dumps({key: value for key, value in manifest.items()
                           if key not in {"generated_at", "manifest_sha256"}})
        ).hexdigest()
        self.assertIn("BOOTSTRAP_SPEC_HASH_MISMATCH",
                      verify_baseline_manifest(manifest, self.bootstrap_schema))

 
    def test_provenance_resolves_source_git_blob_and_test_evidence_sha256_at_exact_pins(self):
        import copy
        import hashlib
        provenance = copy.deepcopy(PROVENANCE)
        source_bytes = b"exact NCGS source bytes\\n"
        evidence_bytes = b"exact test evidence bytes\\n"
        source = provenance["source_artifact_identities"][0]
        evidence = provenance["test_evidence_baseline"][0]
        source["blob_sha"] = hashlib.sha1(
            b"blob " + str(len(source_bytes)).encode() + b"\\x00" + source_bytes
        ).hexdigest()
        evidence["sha256"] = hashlib.sha256(evidence_bytes).hexdigest()
        blobs = {
            (source["repository"], source["commit_sha"], source["path"]): source_bytes,
            (evidence["repository"], evidence["commit_sha"], evidence["path"]): evidence_bytes,
        }
        calls = []
        def resolver(repository, commit_sha, path):
            calls.append((repository, commit_sha, path))
            return blobs.get((repository, commit_sha, path))
        self.assertEqual(verify_baseline_provenance_artifacts(provenance, resolver), ())
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0], (source["repository"], source["commit_sha"], source["path"]))

    def test_provenance_fails_when_source_artifact_is_missing(self):
        import copy
        errors = verify_baseline_provenance_artifacts(copy.deepcopy(PROVENANCE), lambda *_: None)
        self.assertIn("SOURCE_ARTIFACT_NOT_FOUND:contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.2.md", errors)

    def test_provenance_fails_when_source_git_blob_bytes_do_not_match(self):
        import copy
        import hashlib
        provenance = copy.deepcopy(PROVENANCE)
        raw = b"declared source"
        provenance["source_artifact_identities"][0]["blob_sha"] = hashlib.sha1(
            b"blob " + str(len(raw)).encode() + b"\\x00" + raw
        ).hexdigest()
        errors = verify_baseline_provenance_artifacts(
            provenance, lambda _repo, _commit, path: b"tampered" if path.endswith(".md") else b"evidence"
        )
        self.assertIn("SOURCE_ARTIFACT_BLOB_SHA_MISMATCH:contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.2.md", errors)

    def test_provenance_fails_when_test_evidence_sha256_does_not_match(self):
        import copy
        errors = verify_baseline_provenance_artifacts(
            copy.deepcopy(PROVENANCE), lambda *_: b"wrong bytes"
        )
        self.assertIn("TEST_EVIDENCE_SHA256_MISMATCH:NCGS-MTR", errors)

    def test_provenance_rejects_non_bytes_resolver_output(self):
        import copy
        errors = verify_baseline_provenance_artifacts(
            copy.deepcopy(PROVENANCE), lambda *_: "not bytes"
        )
        self.assertIn("SOURCE_ARTIFACT_BYTES_INVALID:contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.2.md", errors)

    def test_provenance_reports_resolver_exception_without_failing_open(self):
        import copy
        def broken(*_):
            raise RuntimeError("offline")
        errors = verify_baseline_provenance_artifacts(copy.deepcopy(PROVENANCE), broken)
        self.assertIn("SOURCE_ARTIFACT_RESOLUTION_FAILED:contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.2.md", errors)
        self.assertIn("TEST_EVIDENCE_RESOLUTION_FAILED:docs/ncgs/NCGS_MASTER_TEST_REGISTER.md", errors)

    def test_provenance_rejects_noncanonical_paths_before_resolving(self):
        import copy
        provenance = copy.deepcopy(PROVENANCE)
        provenance["source_artifact_identities"][0]["path"] = "../NCGS.md"
        called = []
        errors = verify_baseline_provenance_artifacts(provenance, lambda *args: called.append(args))
        self.assertIn("PROVENANCE_SOURCE_PATH_INVALID:0", errors)
        self.assertEqual(called, [])

    def test_immutable_baseline_candidate_binds_repository_commit_sources_exceptions_conflicts_and_test_evidence(self):
        manifest = build(self.contracts, provenance=PROVENANCE, schema=self.immutable_schema)
        validator = Draft202012Validator(self.immutable_schema, format_checker=FormatChecker())
        self.assertEqual(list(validator.iter_errors(manifest)), [])
        self.assertEqual(manifest["provenance"]["conflicts"], PROVENANCE["conflicts"])

    def test_immutable_baseline_candidate_rejects_missing_provenance(self):
        with self.assertRaises(BaselineManifestError):
            build(self.contracts, schema=self.immutable_schema)

    def test_immutable_baseline_candidate_rejects_missing_commit_identity(self):
        provenance = dict(PROVENANCE)
        provenance.pop("commit_sha")
        with self.assertRaises(BaselineManifestError):
            build(self.contracts, provenance=provenance, schema=self.immutable_schema)

    def test_immutable_baseline_candidate_rejects_invalid_commit_sha(self):
        provenance = dict(PROVENANCE, commit_sha="branch-only")
        with self.assertRaises(BaselineManifestError):
            build(self.contracts, provenance=provenance, schema=self.immutable_schema)

    def test_immutable_baseline_candidate_rejects_duplicate_source_paths(self):
        provenance = dict(PROVENANCE)
        provenance["source_artifact_identities"] = [
            {"repository":PROVENANCE["repository"],"commit_sha":PROVENANCE["commit_sha"],"path":"contracts/NCGS/source.md","blob_sha":"2"*40},
            {"repository":PROVENANCE["repository"],"commit_sha":PROVENANCE["commit_sha"],"path":"contracts/NCGS/source.md","blob_sha":"3"*40},
        ]
        with self.assertRaises(BaselineManifestError):
            build(self.contracts, provenance=provenance, schema=self.immutable_schema)

    def test_immutable_baseline_candidate_sorts_source_artifacts_and_test_evidence(self):
        provenance = dict(PROVENANCE)
        provenance["source_artifact_identities"] = [
            {"repository":PROVENANCE["repository"],"commit_sha":PROVENANCE["commit_sha"],"path":"z.md","blob_sha":"2"*40},
            {"repository":PROVENANCE["repository"],"commit_sha":PROVENANCE["commit_sha"],"path":"a.md","blob_sha":"3"*40},
        ]
        provenance["test_evidence_baseline"] = [
            {"ref":"TEST-Z","repository":"https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX","commit_sha":"6666666666666666666666666666666666666666","path":"z-evidence.json","sha256":"6"*64},
            {"ref":"TEST-A","repository":"https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX","commit_sha":"7777777777777777777777777777777777777777","path":"a-evidence.json","sha256":"7"*64},
        ]
        manifest = build(self.contracts, provenance=provenance, schema=self.immutable_schema)
        self.assertEqual([x["path"] for x in manifest["provenance"]["source_artifact_identities"]], ["a.md","z.md"])
        self.assertEqual([x["ref"] for x in manifest["provenance"]["test_evidence_baseline"]], ["TEST-A","TEST-Z"])

    def test_immutable_baseline_conflicts_must_match_registry_conflicts(self):
        provenance = dict(PROVENANCE)
        provenance["conflicts"] = [{"ref":"CONFLICT-OTHER","sha256":"3"*64}]
        with self.assertRaisesRegex(BaselineManifestError, "PROVENANCE_CONFLICTS_MISMATCH"):
            build(self.contracts, provenance=provenance, schema=self.immutable_schema)

    def test_manifest_hash_commits_to_immutable_provenance(self):
        first = build(self.contracts, provenance=PROVENANCE, schema=self.immutable_schema)
        changed = dict(PROVENANCE, commit_sha="9"*40)
        second = build(self.contracts, provenance=changed, schema=self.immutable_schema)
        self.assertNotEqual(first["manifest_sha256"], second["manifest_sha256"])

    def test_initial_bootstrap_immutable_candidate_requires_both_approval_and_provenance(self):
        approval = {
            "contract_id": "NAGAPLAS-CGF-001",
            "contract_revision": "0.3.2",
            "spec_hash": SPEC_A,
            "approval_decision_ref": "decision-001",
            "approval_decision_sha256": META_A,
            "approved_event_ref": "event-001",
            "approved_event_sha256": META_B,
        }
        bootstrap_contract = contract("NAGAPLAS-CGF-001", "0.2.0", "APPROVED", "event-a-2")
        approval["contract_revision"] = "0.2.0"
        approval["spec_hash"] = SPEC_B
        manifest = build(self.contracts + [bootstrap_contract], bootstrap_approval=approval,
                         provenance=PROVENANCE, schema=self.bootstrap_immutable_schema)
        self.assertEqual(list(Draft202012Validator(self.bootstrap_immutable_schema,
                                                    format_checker=FormatChecker()).iter_errors(manifest)), [])


    def test_invalid_revision_and_contract_identifier_are_rejected(self):
        for field, value in (("revision", "0.3"), ("contract_id", "not-an-id")):
            with self.subTest(field=field):
                row = dict(self.contracts[0])
                row[field] = value
                with self.assertRaises(BaselineManifestError):
                    build([row], active=[])

    def test_transition_head_must_be_null_or_sha256(self):
        row = dict(self.contracts[0])
        row["transition_head"] = "event-a-2"
        with self.assertRaisesRegex(BaselineManifestError, "CONTRACT_TRANSITION_HEAD_INVALID"):
            build([row], active=[])

    def test_manifest_verifier_detects_hash_and_order_tampering(self):
        manifest = build(self.contracts)
        changed = dict(manifest)
        changed["manifest_sha256"] = "0" * 64
        self.assertIn("MANIFEST_HASH_MISMATCH", verify_baseline_manifest(changed, self.source_schema))
        reversed_manifest = dict(manifest)
        reversed_manifest["contracts"] = list(reversed(manifest["contracts"]))
        self.assertIn("CONTRACTS_NOT_SORTED", verify_baseline_manifest(reversed_manifest, self.source_schema))

    def test_manifest_jcs_serialization_is_stable(self):
        manifest = build(self.contracts)
        first = canonical_baseline_manifest_bytes(manifest, self.source_schema)
        second = canonical_baseline_manifest_bytes(manifest, self.source_schema)
        self.assertEqual(first, second)
        self.assertEqual(json.loads(first), manifest)

    def test_duplicate_json_keys_are_rejected_before_manifest_validation(self):
        raw = b'{"manifest_id":"first","manifest_id":"last"}'
        self.assertIn("DUPLICATE_JSON_PROPERTY:manifest_id", verify_baseline_manifest_bytes(raw, self.source_schema))

    def test_non_finite_json_numbers_are_rejected(self):
        raw = b'{"manifest_id":"x","generated_at":"2026-12-14T12:00:00Z","value":NaN}'
        self.assertIn("NON_FINITE_JSON_NUMBER:NaN", verify_baseline_manifest_bytes(raw, self.source_schema))

    def test_invalid_utf8_manifest_is_rejected(self):
        self.assertIn("MANIFEST_INVALID_UTF8", verify_baseline_manifest_bytes(b"\xff", self.source_schema))

    def test_bootstrap_schema_rejects_missing_approval_binding(self):
        with self.assertRaises(BaselineManifestError):
            build(self.contracts, schema=self.bootstrap_schema)


if __name__ == "__main__":
    unittest.main(verbosity=2)
