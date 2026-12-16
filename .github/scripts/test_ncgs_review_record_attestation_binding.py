from __future__ import annotations

import base64
import copy
import hashlib
import json
import subprocess
import unittest
from pathlib import Path

import rfc8785

from ncgs_review_record_attestation_binding import (
    review_record_attestation_digest,
    verify_review_record_attestations,
)
from ncgs_review_signature_oracle import build_human_review_signature_payload

ROOT = Path(__file__).resolve().parents[2]
SEED_HEX = "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"
SIGNER_SCRIPT = r"""
const crypto = require("node:crypto");
const fs = require("node:fs");
const payload = Buffer.from(fs.readFileSync(0, "utf8"), "base64");
const seed = Buffer.from("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60", "hex");
const prefix = Buffer.from("302e020100300506032b657004220420", "hex");
const privateKey = crypto.createPrivateKey({ key: Buffer.concat([prefix, seed]), format: "der", type: "pkcs8" });
const publicKey = crypto.createPublicKey(privateKey).export({ format: "der", type: "spki" }).subarray(-32);
const signature = crypto.sign(null, payload, privateKey);
process.stdout.write(JSON.stringify({ public_key_b64: publicKey.toString("base64"), signature_b64: signature.toString("base64") }));
"""


def sign(payload):
    result = subprocess.run(
        ["node", "-e", SIGNER_SCRIPT],
        input=base64.b64encode(payload).decode("ascii"),
        text=True, capture_output=True, timeout=10, check=False,
    )
    if result.returncode:
        raise AssertionError(result.stderr or "fixture signer failed")
    return json.loads(result.stdout)


class ReviewRecordAttestationBindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.review_schema = json.loads(
            (ROOT / "docs/ncgs/candidate/review-record-candidate.schema.json").read_text(encoding="utf-8")
        )
        cls.attestation_schema = json.loads(
            (ROOT / "docs/ncgs/source/schemas/human-review-attestation.schema.json").read_text(encoding="utf-8")
        )
        cls.registry_schema = json.loads(
            (ROOT / "docs/ncgs/candidate/trusted-reviewer-key-registry-candidate.schema.json").read_text(encoding="utf-8")
        )

    def fixture(self):
        record = {
            "schema_version": "1.0.0",
            "review_id": "NCGS-REV-001",
            "record_ref": "review://NCGS-REV-001/1",
            "record_revision": 1,
            "previous_record_ref": None,
            "contract_id": "NAGAPLAS-CGF-001",
            "contract_revision": "0.3.2",
            "spec_hash": "a" * 64,
            "review_scope": {
                "scope_id": "scope-full",
                "description": "Review of the identified NCGS revision",
                "requirement_ids": ["NCGS-CGF-REQ-001"],
                "artifact_refs": ["artifact://reviewed/change"],
            },
            "review_sla": {
                "sla_ref": "sla://ncgs/review-001",
                "due_at": "2026-12-20T12:00:00Z",
                "escalation_target_ref": "owner://ncgs",
            },
            "review_status": "REVIEW_COMPLETE",
            "created_at": "2026-12-16T00:00:00Z",
            "updated_at": "2026-12-16T00:20:00Z",
            "record_author_id": "author-1",
            "author_type": "AI",
            "ai_provenance": {
                "provider": "OpenAI", "model_version": "GPT-6", "prompt_hash": "c" * 64,
                "tool_calls": [],
                "source_identities": [{"source_ref": "repo://Documents/NCGS", "revision": "0.3.2", "sha256": "a" * 64}],
                "generated_artifact_sha256": "d" * 64,
            },
            "reviewer_assignments": [{
                "assignment_id": "assignment-1",
                "reviewer_id": "reviewer-1",
                "review_role": "INDEPENDENT",
                "assigned_scope": "FULL_CONTRACT",
                "assigned_at": "2026-12-16T00:05:00Z",
                "reviewer_authority_ref": "authority://reviewer-1",
            }],
            "reviewer_attestation_refs": ["attestation://NCGS-REV-001/reviewer-1"],
            "findings": [],
            "recommendations": [],
            "owner_decision_refs": [],
            "corrections": [],
            "closure_basis_refs": [],
        }
        diff_digest = review_record_attestation_digest(record)
        attestation = {
            "attestation_id": "attestation-001",
            "reviewer_id": "reviewer-1",
            "reviewer_type": "HUMAN",
            "contract_id": record["contract_id"],
            "contract_revision": record["contract_revision"],
            "spec_hash": record["spec_hash"],
            "reviewed_artifact_refs": sorted([record["record_ref"], *record["review_scope"]["artifact_refs"]]),
            "reviewed_diff_sha256": diff_digest,
            "review_scope": "NCGS_REVIEW",
            "checklist_results": [{"check_id": "C-01", "result": "PASS", "notes": "reviewed"}],
            "findings": [],
            "decision": "ATTESTED",
            "reviewed_at": "2026-12-16T00:10:00Z",
            "authenticated_identity_ref": "identity://reviewer-1",
            "signature": {"algorithm": "Ed25519", "key_id": "review-key-1", "value": "pending"},
        }
        signed = sign(build_human_review_signature_payload(attestation))
        attestation["signature"]["value"] = signed["signature_b64"]
        registry = {
            "schema_version": "1.0.0", "registry_id": "NCGS-TRUSTED-REVIEWERS",
            "revision": "1.0.0", "generated_at": "2026-12-16T00:00:00Z",
            "reviewers": [{
                "reviewer_id": "reviewer-1", "identity_ref": "identity://reviewer-1",
                "key_ids": ["review-key-1"], "scopes": ["NCGS_REVIEW"],
                "valid_from": "2026-01-01T00:00:00Z", "valid_until": "2027-01-01T00:00:00Z",
                "revoked": False,
                "keys": [{
                    "key_id": "review-key-1", "algorithm": "Ed25519",
                    "public_key_b64": signed["public_key_b64"],
                    "valid_from": "2026-01-01T00:00:00Z", "valid_until": "2027-01-01T00:00:00Z",
                    "revoked": False,
                }],
            }],
        }
        raw_attestation = json.dumps(attestation, sort_keys=True, separators=(",", ":")).encode()
        raw_registry = json.dumps(registry, sort_keys=True, separators=(",", ":")).encode()
        pin = hashlib.sha256(rfc8785.dumps(registry)).hexdigest()
        return record, attestation, raw_attestation, raw_registry, pin

    def verify(self, fixture, **overrides):
        record, attestation, raw_attestation, raw_registry, pin = fixture
        resolver = {"attestation://NCGS-REV-001/reviewer-1": raw_attestation}
        args = {
            "record": record,
            "review_record_schema": self.review_schema,
            "attestation_resolver": resolver.get,
            "trusted_registry_raw": raw_registry,
            "trusted_registry_sha256": pin,
            "attestation_schema": self.attestation_schema,
            "registry_schema": self.registry_schema,
            "required_scope": "NCGS_REVIEW",
            "independent_review_required": True,
        }
        args.update(overrides)
        return verify_review_record_attestations(**args)

    def resign(self, attestation, fixture):
        value = copy.deepcopy(attestation)
        value["signature"]["value"] = "pending"
        value["signature"]["value"] = sign(build_human_review_signature_payload(value))["signature_b64"]
        return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()

    def test_valid_signed_attestation_is_bound_to_exact_review_snapshot(self):
        self.assertEqual(self.verify(self.fixture()), ())

    def test_digest_excludes_only_reference_list(self):
        record = self.fixture()[0]
        changed_refs = copy.deepcopy(record)
        changed_refs["reviewer_attestation_refs"] = ["attestation://different"]
        self.assertEqual(review_record_attestation_digest(record), review_record_attestation_digest(changed_refs))
        changed_body = copy.deepcopy(record)
        changed_body["review_status"] = "IN_REVIEW"
        self.assertNotEqual(review_record_attestation_digest(record), review_record_attestation_digest(changed_body))

    def test_unresolved_attestation_reference_fails_closed(self):
        f = self.fixture()
        result = self.verify(f, attestation_resolver=lambda _ref: None)
        self.assertIn("ATTESTATION_REFERENCE_UNRESOLVED", result)

    def test_non_bytes_resolver_result_is_rejected(self):
        f = self.fixture()
        self.assertIn("ATTESTATION_RESOLVER_RESULT_INVALID",
                      self.verify(f, attestation_resolver=lambda _ref: "{}"))

    def test_resolver_exception_is_reported(self):
        f = self.fixture()
        def fail(_ref):
            raise OSError("offline")
        self.assertIn("ATTESTATION_RESOLVER_FAILED:OSError", self.verify(f, attestation_resolver=fail))

    def test_attestation_reviewer_must_be_assigned(self):
        f = list(self.fixture())
        att = copy.deepcopy(f[1]); att["reviewer_id"] = "unassigned"
        f[2] = self.resign(att, f)
        self.assertIn("ATTESTATION_REVIEWER_NOT_ASSIGNED", self.verify(tuple(f)))

    def test_contract_id_must_match_review_record(self):
        f = list(self.fixture()); att = copy.deepcopy(f[1]); att["contract_id"] = "OTHER"
        f[2] = self.resign(att, f)
        self.assertIn("REVIEW_ATTESTATION_CONTRACT_ID_MISMATCH", self.verify(tuple(f)))

    def test_contract_revision_must_match_review_record(self):
        f = list(self.fixture()); att = copy.deepcopy(f[1]); att["contract_revision"] = "0.3.1"
        f[2] = self.resign(att, f)
        self.assertIn("REVIEW_ATTESTATION_CONTRACT_REVISION_MISMATCH", self.verify(tuple(f)))

    def test_spec_hash_must_match_review_record(self):
        f = list(self.fixture()); att = copy.deepcopy(f[1]); att["spec_hash"] = "e" * 64
        f[2] = self.resign(att, f)
        self.assertIn("REVIEW_ATTESTATION_SPEC_HASH_MISMATCH", self.verify(tuple(f)))

    def test_reviewed_diff_must_bind_exact_record_digest(self):
        f = list(self.fixture()); att = copy.deepcopy(f[1]); att["reviewed_diff_sha256"] = "f" * 64
        f[2] = self.resign(att, f)
        self.assertIn("REVIEW_ATTESTATION_DIFF_DIGEST_MISMATCH", self.verify(tuple(f)))

    def test_reviewed_artifact_set_must_include_exact_scope_and_record(self):
        f = list(self.fixture()); att = copy.deepcopy(f[1]); att["reviewed_artifact_refs"] = ["artifact://reviewed/change"]
        f[2] = self.resign(att, f)
        self.assertIn("REVIEW_ATTESTATION_ARTIFACT_SET_MISMATCH", self.verify(tuple(f)))

    def test_review_scope_must_match_policy(self):
        f = list(self.fixture()); att = copy.deepcopy(f[1]); att["review_scope"] = "OTHER_SCOPE"
        f[2] = self.resign(att, f)
        self.assertIn("REVIEW_ATTESTATION_SCOPE_MISMATCH", self.verify(tuple(f)))

    def test_rejected_attestation_cannot_complete_review(self):
        f = list(self.fixture()); att = copy.deepcopy(f[1]); att["decision"] = "REJECTED"
        f[2] = self.resign(att, f)
        self.assertIn("REVIEW_ATTESTATION_DECISION_NOT_ATTESTED", self.verify(tuple(f)))

    def test_invalid_signature_is_rejected(self):
        f = list(self.fixture()); att = copy.deepcopy(f[1]); att["signature"]["value"] = base64.b64encode(b"x" * 64).decode()
        f[2] = json.dumps(att, sort_keys=True, separators=(",", ":")).encode()
        self.assertIn("REVIEW_SIGNATURE_INVALID", self.verify(tuple(f)))

    def test_registry_pin_is_mandatory(self):
        f = self.fixture()
        self.assertIn("TRUSTED_KEY_REGISTRY_HASH_REQUIRED", self.verify(f, trusted_registry_sha256=None))

    def test_ai_review_completion_requires_verified_attestation(self):
        f = list(self.fixture()); f[0]["reviewer_attestation_refs"] = []
        self.assertIn("AI_REVIEW_ARTIFACT_REQUIRES_HUMAN_ATTESTATION_REFERENCE", self.verify(tuple(f)))

    def test_human_draft_does_not_require_attestation(self):
        f = list(self.fixture())
        f[0]["author_type"] = "HUMAN"
        f[0]["review_status"] = "DRAFT"
        f[0]["reviewer_assignments"] = []
        f[0]["reviewer_attestation_refs"] = []
        self.assertEqual(self.verify(tuple(f)), ())

    def test_self_review_is_rejected_when_independence_is_required(self):
        f = list(self.fixture()); f[0]["record_author_id"] = "reviewer-1"
        attestation = copy.deepcopy(f[1])
        attestation["reviewed_diff_sha256"] = review_record_attestation_digest(f[0])
        f[2] = self.resign(attestation, f)
        self.assertIn("INDEPENDENT_REVIEWER_MUST_NOT_BE_ARTIFACT_AUTHOR", self.verify(tuple(f)))

    def test_duplicate_attestation_id_across_refs_is_rejected(self):
        f = list(self.fixture())
        f[0]["reviewer_attestation_refs"] = [
            "attestation://NCGS-REV-001/reviewer-1",
            "attestation://NCGS-REV-001/reviewer-2",
        ]
        resolver = lambda _ref: f[2]
        self.assertIn("REVIEW_ATTESTATION_ID_DUPLICATE",
                      self.verify(tuple(f), attestation_resolver=resolver))

    def test_duplicate_attestation_reviewer_is_rejected(self):
        f = list(self.fixture())
        f[0]["reviewer_attestation_refs"] = [
            "attestation://NCGS-REV-001/reviewer-1",
            "attestation://NCGS-REV-001/reviewer-2",
        ]
        resolver = lambda _ref: f[2]
        self.assertIn("REVIEWER_HAS_MULTIPLE_ATTESTATIONS",
                      self.verify(tuple(f), attestation_resolver=resolver))

    def test_duplicate_json_property_fails_closed(self):
        f = list(self.fixture())
        raw = b'{"attestation_id":"first","attestation_id":"shadow"}'
        self.assertTrue(any(error.startswith("ATTESTATION_RECORD_INVALID:") for error in
                            self.verify(tuple(f), attestation_resolver=lambda _ref: raw)))

    def test_attestation_signature_must_use_registry_key(self):
        f = list(self.fixture()); att = copy.deepcopy(f[1])
        att["signature"]["key_id"] = "unknown-key"
        f[2] = self.resign(att, f)
        self.assertIn("REVIEW_SIGNING_KEY_NOT_AUTHORIZED", self.verify(tuple(f)))


if __name__ == "__main__":
    unittest.main()
