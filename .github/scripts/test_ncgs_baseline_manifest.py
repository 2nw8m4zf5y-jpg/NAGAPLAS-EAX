import json
import unittest
from pathlib import Path

import rfc8785
from jsonschema import Draft202012Validator, FormatChecker

from ncgs_baseline_manifest import (BaselineManifestError, build_baseline_manifest, verify_baseline_manifest, canonical_baseline_manifest_bytes, verify_baseline_manifest_bytes)

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SCHEMA = ROOT / "docs" / "ncgs" / "source" / "schemas" / "baseline-manifest.schema.json"
BOOTSTRAP_SCHEMA = ROOT / "docs" / "ncgs" / "candidate" / "initial-bootstrap-baseline-manifest.schema.json"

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
          conflicts=None, bootstrap_approval=None, schema=None):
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
    )


class DeterministicBaselineManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source_schema = json.loads(SOURCE_SCHEMA.read_text(encoding="utf-8"))
        cls.bootstrap_schema = json.loads(BOOTSTRAP_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.source_schema)
        Draft202012Validator.check_schema(cls.bootstrap_schema)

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
        manifest = build(self.contracts, conflicts=["\\U00010000", "\\uE000"])
        self.assertEqual(manifest["unresolved_conflicts"], ["\\uE000", "\\U00010000"])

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
        manifest = build(self.contracts, conflicts=["\\U00010000", "\\uE000"])
        self.assertEqual(manifest["unresolved_conflicts"], ["\\uE000", "\\U00010000"])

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

    def test_bootstrap_candidate_schema_requires_exact_approval_binding(self):
        approval = {
            "contract_id": "NAGAPLAS-CGF-001",
            "contract_revision": "0.3.2",
            "spec_hash": SPEC_A,
            "approval_decision_ref": "decision-001",
            "approval_decision_sha256": META_A,
            "approved_event_ref": "event-001",
            "approved_event_sha256": META_B,
        }
        manifest = build(
            self.contracts,
            bootstrap_approval=approval,
            schema=self.bootstrap_schema,
        )
        validator = Draft202012Validator(self.bootstrap_schema, format_checker=FormatChecker())
        self.assertEqual(list(validator.iter_errors(manifest)), [])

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
        self.assertIn("MANIFEST_INVALID_UTF8", verify_baseline_manifest_bytes(b"\\xff", self.source_schema))

    def test_bootstrap_schema_rejects_missing_approval_binding(self):
        with self.assertRaises(BaselineManifestError):
            build(self.contracts, schema=self.bootstrap_schema)


if __name__ == "__main__":
    unittest.main(verbosity=2)
