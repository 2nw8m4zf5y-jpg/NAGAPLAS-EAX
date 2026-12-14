import hashlib
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from ncgs_approval_binding_oracle import verify_approval_binding, verify_bootstrap_manifest_binding

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / "docs" / "ncgs" / "candidate"
SOURCE = ROOT / "docs" / "ncgs" / "source" / "schemas"
SOURCE_EVENT = ROOT / "docs" / "ncgs" / "candidate" / "contract-transition-event.schema.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def decision():
    return {
        "schema_version":"1.0.0","decision_id":"approval-001","decision_type":"APPROVE",
        "contract_id":"NAGAPLAS-CGF-001","contract_revision":"0.3.2","spec_hash":"a"*64,
        "approving_owner_id":"owner-1","approved_at":"2026-12-13T10:00:00Z",
        "scope":{"scope_type":"ENTIRE_CONTRACT"},"rationale":"All required review and acceptance gates are satisfied.",
        "authority_ref":"authority://owners/owner-1","authenticated_identity_ref":"identity://owner-1",
        "evidence_refs":["evidence://ac-001-pass","evidence://ac-022-pass"],
        "signature":{"algorithm":"Ed25519","key_id":"owner-key-1","value":"signed-payload"}
    }


def event(d=None):
    d=d or decision()
    return {
        "event_id":"event-approve-001","contract_id":d["contract_id"],
        "contract_revision":d["contract_revision"],"spec_hash":d["spec_hash"],
        "sequence":4,"from_state":"IN_REVIEW","event_type":"approve","to_state":"APPROVED",
        "actor_id":d["approving_owner_id"],"actor_type":"HUMAN",
        "occurred_at":"2026-12-13T10:00:01Z","owner_decision_ref":d["decision_id"],
        "owner_decision_sha256":hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",",":")).encode()).hexdigest(),
        "previous_event_hash":"b"*64,"event_hash":"c"*64
    }


def decision_bytes(d):
    return json.dumps(d,sort_keys=True,separators=(",",":")).encode("utf-8")


class ApprovalDecisionSchemaTests(unittest.TestCase):
    def test_candidate_schemas_are_valid_draft_2020_12(self):
        for path in CANDIDATE.glob("*.schema.json"):
            Draft202012Validator.check_schema(load(path))

    def test_approval_decision_requires_exact_revision_binding_and_owner_identity(self):
        schema=load(CANDIDATE/"approval-decision.schema.json")
        validator=Draft202012Validator(schema)
        value=decision()
        self.assertTrue(validator.is_valid(value))
        for field in ("decision_id","contract_id","contract_revision","spec_hash",
                      "approving_owner_id","approved_at","scope","authority_ref"):
            with self.subTest(field=field):
                bad=dict(value)
                bad.pop(field)
                self.assertFalse(validator.is_valid(bad))

    def test_approval_decision_rejects_nonapproval_decision_type(self):
        schema=load(CANDIDATE/"approval-decision.schema.json")
        value=decision()
        value["decision_type"]="REJECT"
        self.assertFalse(Draft202012Validator(schema).is_valid(value))

    def test_scope_requirement_set_requires_requirement_ids(self):
        schema=load(CANDIDATE/"approval-decision.schema.json")
        value=decision()
        value["scope"]={"scope_type":"REQUIREMENT_SET"}
        self.assertFalse(Draft202012Validator(schema).is_valid(value))
        value["scope"]["requirement_ids"]=["NCGS-AC-001"]
        self.assertTrue(Draft202012Validator(schema).is_valid(value))

    def test_signature_shape_is_validated_but_not_cryptographically_verified(self):
        schema=load(CANDIDATE/"approval-decision.schema.json")
        value=decision()
        value["signature"]["algorithm"]="RSA"
        self.assertFalse(Draft202012Validator(schema).is_valid(value))

    def test_candidate_event_schema_requires_reference_and_digest_for_approval(self):
        schema=load(CANDIDATE/"contract-transition-event-approval-candidate.schema.json")
        value=event()
        validator=Draft202012Validator(schema)
        self.assertTrue(validator.is_valid(value))
        missing=dict(value)
        missing.pop("owner_decision_sha256")
        self.assertFalse(validator.is_valid(missing))
        missing=dict(value)
        missing.pop("owner_decision_ref")
        self.assertFalse(validator.is_valid(missing))


class ApprovalBindingOracleTests(unittest.TestCase):
    def setUp(self):
        self.decision=decision()
        self.bytes=decision_bytes(self.decision)
        self.event=event(self.decision)

    def verify(self, author_type="HUMAN", authorized=("owner-1",)):
        return verify_approval_binding(self.decision,self.event,self.bytes,authorized,author_type)

    def test_exact_owner_decision_event_binding_passes(self):
        self.assertEqual(self.verify(),[])

    def test_decision_bytes_are_content_bound_by_event_digest(self):
        self.event["owner_decision_sha256"]="0"*64
        self.assertIn("DECISION_DIGEST_MISMATCH",self.verify())

    def test_decision_reference_must_match(self):
        self.event["owner_decision_ref"]="other-decision"
        self.assertIn("DECISION_REFERENCE_MISMATCH",self.verify())

    def test_exact_contract_revision_and_spec_hash_must_match(self):
        self.event["contract_revision"]="0.3.1"
        self.assertIn("REVISION_MISMATCH",self.verify())

    def test_approver_must_match_event_actor(self):
        self.event["actor_id"]="other-owner"
        self.assertIn("APPROVER_ACTOR_MISMATCH",self.verify())

    def test_approver_must_be_in_authority_snapshot(self):
        self.assertIn("APPROVER_NOT_AUTHORIZED",self.verify(authorized=()))

    def test_decision_must_precede_or_equal_approval_event(self):
        self.event["occurred_at"]="2026-12-13T09:59:59Z"
        self.assertIn("APPROVAL_EVENT_PRECEDES_DECISION",self.verify())

    def test_ai_authored_contract_requires_same_human_attestation_on_decision_and_event(self):
        self.assertIn("HUMAN_ATTESTATION_BINDING_MISSING_OR_MISMATCHED",self.verify(author_type="AI"))
        self.decision["human_review_attestation_ref"]="attestation-001"
        self.bytes=decision_bytes(self.decision)
        self.event=event(self.decision)
        self.event["review_attestation_ref"]="attestation-001"
        self.assertEqual(self.verify(author_type="AI"),[])

    def test_event_actor_must_be_human_and_transition_must_be_approve(self):
        self.event["actor_type"]="AI"
        self.assertIn("APPROVAL_EVENT_ACTOR_NOT_HUMAN",self.verify())
        self.event=event(self.decision)
        self.event["event_type"]="reject"
        self.assertIn("EVENT_TYPE_NOT_APPROVE",self.verify())

    def test_duplicate_decision_json_keys_are_rejected_even_when_last_value_matches(self):
        ambiguous=b'{"decision_id":"shadow",'+self.bytes[1:]
        self.event["owner_decision_sha256"]=hashlib.sha256(ambiguous).hexdigest()
        errors=verify_approval_binding(self.decision,self.event,ambiguous,("owner-1",))
        self.assertIn("DECISION_BYTES_INVALID_JSON",errors)


class BootstrapManifestBindingTests(unittest.TestCase):
    def setUp(self):
        self.decision=decision()
        # The one-time bootstrap exception in Rev0.3.2 §24.10 is bound only to Rev0.2.0.
        self.decision["contract_revision"]="0.2.0"
        self.bytes=decision_bytes(self.decision)
        self.event=event(self.decision)
        digest=hashlib.sha256(self.bytes).hexdigest()
        self.manifest={
            "manifest_id":"manifest-001","generated_at":"2026-12-13T10:01:00Z",
            "generator_version":"1.0.0","registry_snapshot_sha256":"d"*64,
            "contracts":[{"contract_id":self.decision["contract_id"],"revision":self.decision["contract_revision"],
                          "lifecycle_state":"APPROVED","spec_hash":self.decision["spec_hash"],
                          "meta_hash":"e"*64,"transition_head":self.event["event_id"]}],
            "active_normative_set":[],"graph_status":"VALID","unresolved_conflicts":[],
            "manifest_sha256":"f"*64,
            "bootstrap_approval":{
                "contract_id":self.decision["contract_id"],"contract_revision":self.decision["contract_revision"],
                "spec_hash":self.decision["spec_hash"],"approval_decision_ref":self.decision["decision_id"],
                "approval_decision_sha256":digest,"approved_event_ref":self.event["event_id"],
                "approved_event_sha256":self.event["event_hash"]
            }
        }

    def test_bootstrap_manifest_schema_requires_explicit_approval_binding(self):
        schema=load(CANDIDATE/"initial-bootstrap-baseline-manifest.schema.json")
        validator=Draft202012Validator(schema)
        self.assertTrue(validator.is_valid(self.manifest))
        missing=dict(self.manifest)
        missing.pop("bootstrap_approval")
        self.assertFalse(validator.is_valid(missing))
        wrong_revision=json.loads(json.dumps(self.manifest))
        wrong_revision["bootstrap_approval"]["contract_revision"]="0.3.2"
        self.assertFalse(validator.is_valid(wrong_revision))

    def test_bootstrap_manifest_binds_exact_decision_and_approved_event(self):
        self.assertEqual(verify_bootstrap_manifest_binding(self.manifest,self.decision,self.event,self.bytes),[])

    def test_bootstrap_manifest_rejects_wrong_decision_hash(self):
        self.manifest["bootstrap_approval"]["approval_decision_sha256"]="0"*64
        self.assertTrue(any(x.endswith(":approval_decision_sha256") for x in
                            verify_bootstrap_manifest_binding(self.manifest,self.decision,self.event,self.bytes)))

    def test_bootstrap_manifest_transition_head_must_match_approved_event(self):
        self.manifest["contracts"][0]["transition_head"]="different-event"
        self.assertIn("BOOTSTRAP_TRANSITION_HEAD_MISMATCH",
                      verify_bootstrap_manifest_binding(self.manifest,self.decision,self.event,self.bytes))

    def test_bootstrap_manifest_cannot_activate_before_ac018_gate(self):
        self.manifest["active_normative_set"]=[self.decision["contract_id"]]
        self.assertIn("BOOTSTRAP_CONTRACT_PREMATURELY_ACTIVE",
                      verify_bootstrap_manifest_binding(self.manifest,self.decision,self.event,self.bytes))

    def test_bootstrap_manifest_requires_unique_exact_contract_entry(self):
        self.manifest["contracts"][0]["revision"]="0.3.1"
        self.assertIn("BOOTSTRAP_CONTRACT_ENTRY_NOT_UNIQUE",
                      verify_bootstrap_manifest_binding(self.manifest,self.decision,self.event,self.bytes))


class CurrentSchemaGapTests(unittest.TestCase):
    def test_current_event_schema_accepts_reject_without_owner_decision_reference(self):
        schema=load(SOURCE_EVENT)
        value={
            "event_id":"event-reject-001","contract_id":"NAGAPLAS-CGF-001",
            "contract_revision":"0.3.2","spec_hash":"a"*64,"sequence":4,
            "from_state":"IN_REVIEW","event_type":"reject","to_state":"REJECTED",
            "actor_id":"owner-1","actor_type":"HUMAN","occurred_at":"2026-12-13T10:00:00Z",
            "previous_event_hash":"b"*64,"event_hash":"c"*64,"reason":"Not accepted."
        }
        self.assertTrue(Draft202012Validator(schema).is_valid(value))

    def test_current_baseline_schema_has_no_declared_bootstrap_approval_binding(self):
        schema=load(SOURCE/"baseline-manifest.schema.json")
        self.assertNotIn("bootstrap_approval",schema["properties"])
        self.assertNotIn("bootstrap_approval",schema["required"])


if __name__=="__main__":
    unittest.main(verbosity=2)
