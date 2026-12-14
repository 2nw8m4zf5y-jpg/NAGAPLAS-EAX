import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = ROOT / "docs" / "ncgs" / "source" / "schemas"

SCHEMA_NAMES = (
    "baseline-manifest.schema.json",
    "contract-record.schema.json",
    "contract-transition-event.schema.json",
    "delegation-record.schema.json",
    "evidence-bundle.schema.json",
    "human-review-attestation.schema.json",
    "revocation-record.schema.json",
)


def load_schema(name):
    return json.loads((SCHEMA_DIR / name).read_text(encoding="utf-8"))


def required_unconstrained_strings(node, path=()):
    found = []
    if not isinstance(node, dict):
        return found
    if node.get("type") == "object":
        required = set(node.get("required", ()))
        for name, prop in node.get("properties", {}).items():
            prop_path = path + (name,)
            if (
                name in required
                and prop.get("type") == "string"
                and not any(key in prop for key in ("minLength", "pattern", "format"))
            ):
                found.append((".".join(prop_path), prop))
            found.extend(required_unconstrained_strings(prop, prop_path))
    if node.get("type") == "array" and "items" in node:
        found.extend(required_unconstrained_strings(node["items"], path + ("[]",)))
    for keyword in ("allOf", "oneOf", "anyOf"):
        for index, child in enumerate(node.get(keyword, ())):
            found.extend(required_unconstrained_strings(child, path + (f"{keyword}[{index}]",)))
    return found


class NCGSCrossSchemaCounterexampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = {name: load_schema(name) for name in SCHEMA_NAMES}

    def test_52_required_string_properties_accept_empty_values(self):
        fields = []
        for schema_name, schema in self.schemas.items():
            for path, property_schema in required_unconstrained_strings(schema):
                fields.append((schema_name, path, property_schema))
        self.assertEqual(52, len(fields), [f"{name}:{path}" for name, path, _ in fields])
        accepted = [
            f"{schema_name}:{path}"
            for schema_name, path, prop in fields
            if Draft202012Validator(prop).is_valid("")
        ]
        self.assertEqual(52, len(accepted), accepted)

    def test_baseline_accepts_duplicate_conflicts_duplicate_contract_revision_and_bad_nested_hash(self):
        schema = self.schemas["baseline-manifest.schema.json"]
        contract = {
            "contract_id": "NAGAPLAS-CGF-001",
            "revision": "not-semver",
            "lifecycle_state": "ACTIVE",
            "spec_hash": "a" * 64,
            "meta_hash": "b" * 64,
            "transition_head": "not-a-hash",
        }
        instance = {
            "manifest_id": "manifest-1",
            "generated_at": "2026-12-14T00:00:00Z",
            "generator_version": "test",
            "registry_snapshot_sha256": "c" * 64,
            "contracts": [contract, dict(contract)],
            "active_normative_set": [],
            "graph_status": "VALID",
            "unresolved_conflicts": ["conflict-1", "conflict-1"],
            "manifest_sha256": "d" * 64,
        }
        self.assertTrue(Draft202012Validator(schema).is_valid(instance))

    def test_relation_accepts_whitespace_required_fields_and_non_semver_target_revision(self):
        relation = self.schemas["contract-record.schema.json"]["properties"]["relations"]["items"]
        instance = {
            "relation_id": "   ",
            "relation_type": "GOVERNS",
            "target_id": "",
            "target_revision": "not-semver",
            "rationale": "   ",
            "owner": "",
        }
        self.assertTrue(Draft202012Validator(relation).is_valid(instance))

    def test_delegation_accepts_empty_identity_scope_and_signature_references(self):
        instance = {
            "delegation_id": "",
            "principal_actor_id": "",
            "delegate_actor_id": "",
            "scope": [{"contract_id": "", "requirement_ids": []}],
            "capabilities": ["DRAFT"],
            "constraints": [],
            "issued_at": "2026-12-14T00:00:00Z",
            "valid_from": "2026-12-14T00:00:00Z",
            "expires_at": "2026-12-15T00:00:00Z",
            "issued_by": "",
            "approval_record_ref": "",
            "signature": {"algorithm": "Ed25519", "key_id": "", "value": ""},
        }
        self.assertTrue(Draft202012Validator(self.schemas["delegation-record.schema.json"]).is_valid(instance))

    def test_evidence_bundle_accepts_empty_source_execution_and_artifact_references(self):
        instance = {
            "evidence_id": "",
            "contract_id": "",
            "contract_revision": "",
            "spec_hash": "a" * 64,
            "requirement_id": "",
            "evidence_type": "TEST_LOG",
            "method": "AUTOMATED_TEST",
            "result": "PASS",
            "actor_id": "",
            "actor_type": "HUMAN",
            "created_at": "2026-12-14T00:00:00Z",
            "source_identity": {"repository": "", "commit_sha": "a" * 40},
            "execution": {
                "command": "",
                "exit_code": 0,
                "stdout_ref": "",
                "stderr_ref": "",
                "environment": "",
            },
            "artifact_refs": [{
                "artifact_id": "",
                "uri": "",
                "sha256": "b" * 64,
                "media_type": "",
            }],
            "redaction_applied": False,
            "retention_until": "2027-01-01",
        }
        self.assertTrue(Draft202012Validator(self.schemas["evidence-bundle.schema.json"]).is_valid(instance))

    def test_human_attestation_accepts_empty_identity_scope_and_signature_fields(self):
        instance = {
            "attestation_id": "",
            "reviewer_id": "",
            "reviewer_type": "HUMAN",
            "contract_id": "",
            "contract_revision": "",
            "spec_hash": "a" * 64,
            "reviewed_artifact_refs": [""],
            "reviewed_diff_sha256": "b" * 64,
            "review_scope": "",
            "checklist_results": [{"check_id": "", "result": "PASS", "notes": ""}],
            "findings": [],
            "decision": "ATTESTED",
            "reviewed_at": "2026-12-14T00:00:00Z",
            "authenticated_identity_ref": "",
            "signature": {"algorithm": "Ed25519", "key_id": "", "value": ""},
        }
        self.assertTrue(Draft202012Validator(self.schemas["human-review-attestation.schema.json"]).is_valid(instance))

    def test_revocation_accepts_empty_identifiers_reason_and_evidence_reference(self):
        instance = {
            "revocation_id": "",
            "target_type": "EVIDENCE",
            "target_id": "",
            "reason_code": "OTHER",
            "reason": "",
            "effective_from": "2026-12-14T00:00:00Z",
            "retroactive": False,
            "issued_at": "2026-12-14T00:00:00Z",
            "issued_by": "",
            "evidence_refs": [""],
            "affected_contract_ids": [],
        }
        self.assertTrue(Draft202012Validator(self.schemas["revocation-record.schema.json"]).is_valid(instance))


if __name__ == "__main__":
    unittest.main(verbosity=2)
