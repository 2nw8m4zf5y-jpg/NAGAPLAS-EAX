import json
import re
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"
CONTRACTS = [
    ROOT / "NCGS_Contract_Governance_Standard_Rev0.2.md",
    ROOT / "NCGS_Contract_Governance_Standard_Rev0.3.md",
]
CURRENT = ROOT / "NCGS_Contract_Governance_Standard_Rev0.3.md"

def load_schema(name):
    return json.loads((SCHEMA_DIR / name).read_text(encoding="utf-8"))

def validator_for(schema):
    return Draft202012Validator(schema, format_checker=FormatChecker())

class NCGSSchemaTests(unittest.TestCase):
    def test_all_schemas_are_valid_draft_2020_12(self):
        paths = sorted(SCHEMA_DIR.glob("*.schema.json"))
        self.assertEqual(len(paths), 7)
        for path in paths:
            with self.subTest(schema=path.name):
                Draft202012Validator.check_schema(load_schema(path.name))

    def test_contract_record_rejects_unknown_state(self):
        s = load_schema("contract-record.schema.json")
        value = {"schema_version":"1.0.0","contract_id":"NAGAPLAS-CGF-001","title":"NCGS",
          "revision":"0.3.1","spec_hash":"a"*64,"meta_hash":"b"*64,"subject_family":"GOVERNANCE",
          "refinement_level":"L0_GOVERNANCE","lifecycle_state":"NOT_A_STATE","canonical_location":"contracts/NCGS/file.md",
          "owner":"OWNER","author_type":"HUMAN","actor_id":"owner","current_transition_event_id":"evt-1",
          "lifecycle_event_refs":["evt-1"],"implementation_state":"NOT_AUTHORIZED","verification_state":"NOT_EXECUTED",
          "integration_state":"NOT_ASSESSED","delivery_state":"NOT_DELIVERED","acceptance_state":"PENDING"}
        validator = validator_for(s)
        self.assertFalse(validator.is_valid(value))
        valid = dict(value, lifecycle_state="PROPOSED")
        self.assertTrue(validator.is_valid(valid))

    def test_ai_authored_approved_record_requires_human_attestation(self):
        s = load_schema("contract-record.schema.json")
        value = {"schema_version":"1.0.0","contract_id":"NAGAPLAS-CGF-001","title":"NCGS",
          "revision":"0.3.1","spec_hash":"a"*64,"meta_hash":"b"*64,"subject_family":"GOVERNANCE",
          "refinement_level":"L0_GOVERNANCE","lifecycle_state":"APPROVED","canonical_location":"contracts/NCGS/file.md",
          "owner":"OWNER","author_type":"AI","actor_id":"agent","current_transition_event_id":"evt-1",
          "lifecycle_event_refs":["evt-1"],"implementation_state":"NOT_AUTHORIZED","verification_state":"NOT_EXECUTED",
          "integration_state":"NOT_ASSESSED","delivery_state":"NOT_DELIVERED","acceptance_state":"PENDING",
          "ai_provenance":{"provider":"OpenAI","model_version":"GPT-6","prompt_hash":"c"*64,"tool_calls":[]}}
        self.assertFalse(validator_for(s).is_valid(value))

    def test_automated_test_pass_requires_exit_zero(self):
        s = load_schema("evidence-bundle.schema.json")
        value = {"evidence_id":"ev-1","contract_id":"NAGAPLAS-CGF-001","contract_revision":"0.3.0",
          "spec_hash":"a"*64,"requirement_id":"NCGS-AC-014","evidence_type":"TEST_LOG","method":"AUTOMATED_TEST",
          "result":"PASS","actor_id":"ci","actor_type":"AUTOMATION","created_at":"2026-12-13T10:00:00Z",
          "source_identity":{"repository":"owner/repo","commit_sha":"a"*40},
          "artifact_refs":[{"artifact_id":"log","uri":"artifact://log","sha256":"b"*64,"media_type":"text/plain"}],
          "redaction_applied":False,"retention_until":"2027-12-13",
          "execution":{"command":"test","exit_code":1,"stdout_ref":"artifact://stdout","stderr_ref":"artifact://stderr","environment":"ci"}}
        self.assertFalse(validator_for(s).is_valid(value))

    def test_delegation_cannot_grant_approval(self):
        s = load_schema("delegation-record.schema.json")
        value = {"delegation_id":"del-1","principal_actor_id":"owner","delegate_actor_id":"agent",
          "scope":[{"contract_id":"NAGAPLAS-CGF-001","requirement_ids":["NCGS-AC-014"]}],
          "capabilities":["APPROVE"],"constraints":[],"issued_at":"2026-12-13T10:00:00Z",
          "valid_from":"2026-12-13T10:00:00Z","expires_at":"2026-12-14T10:00:00Z",
          "issued_by":"owner","approval_record_ref":"approval-1",
          "signature":{"algorithm":"Ed25519","key_id":"test","value":"placeholder"}}
        self.assertFalse(validator_for(s).is_valid(value))

    def test_acceptance_criteria_are_unique_and_contiguous_in_each_revision(self):
        for path in CONTRACTS:
            with self.subTest(contract=path.name):
                text = path.read_text(encoding="utf-8")
                ids = re.findall(r"^\|\s*NCGS-AC-([0-9]{3})\s*\|", text, flags=re.MULTILINE)
                self.assertEqual(len(ids), len(set(ids)), "duplicate acceptance criterion IDs in acceptance table")
                self.assertEqual(sorted(set(ids)), [f"{i:03d}" for i in range(1, 23)])

    def test_required_controls_are_present_in_each_revision(self):
        markers = ("spec_hash","meta_hash","RFC 8785","escalate_timeout","DEPRECATED",
          "revocation-record.json","human-review-attestation","bootstrap exception","24 hours","HARD_PREREQUISITE")
        for path in CONTRACTS:
            with self.subTest(contract=path.name):
                text = path.read_text(encoding="utf-8")
                for marker in markers:
                    with self.subTest(marker=marker):
                        self.assertIn(marker.lower(), text.lower())

    def test_rev03_inventory_tree_and_registration_workflow(self):
        text = CURRENT.read_text(encoding="utf-8")
        self.assertIn("**Revision:** 0.3.2", text)
        for marker in ("28. Rev0.3.1 corrective normative amendments", "26.2 Contract tree", "NAGAPLAS-CGF-001", "NAGAPLAS-PRODUCT-120",
          "NAGAPLAS-AI-INTEROP-001", "NAGAPLAS-SEC-001", "ADR-006",
          "F001-F120 individual child contracts: NOT FOUND",
          "NOT IMPLEMENTED / NOT VERIFIED",
          "26.8 Required workflow for creating and registering a new contract",
          "29. Rev0.3.2 corrective normative amendment",
          "29.1 Amendment to §9",
          "27. Rev0.3.2 revision identity and external lifecycle record"):
            with self.subTest(marker=marker):
                self.assertIn(marker.lower(), text.lower())


    def _transition_event(self, from_state, event_type, to_state, **extra):
        value = {
            "event_id": "evt-1", "contract_id": "NAGAPLAS-CGF-001", "contract_revision": "0.3.1",
            "spec_hash": "a" * 64, "sequence": 2, "from_state": from_state,
            "event_type": event_type, "to_state": to_state, "actor_id": "owner",
            "actor_type": "HUMAN", "occurred_at": "2026-12-13T00:00:00Z",
            "previous_event_hash": "b" * 64, "event_hash": "c" * 64,
            "owner_decision_ref": "decision-1", "reason": "reason",
            "sla_ref": "sla-1", "escalation_target": "owner"
        }
        value.update(extra)
        return value

    def test_transition_schema_rejects_illegal_state_event_pair(self):
        validator = validator_for(load_schema("contract-transition-event.schema.json"))
        invalid = self._transition_event("DRAFT", "approve", "ACTIVE")
        valid = self._transition_event("IN_REVIEW", "approve", "APPROVED")
        self.assertFalse(validator.is_valid(invalid))
        self.assertTrue(validator.is_valid(valid))

    def test_transition_schema_accepts_all_nineteen_defined_transitions(self):
        validator = validator_for(load_schema("contract-transition-event.schema.json"))
        transitions = [
            ("DRAFT","submit_for_review","PROPOSED"),
            ("PROPOSED","start_review","IN_REVIEW"),
            ("IN_REVIEW","approve","APPROVED"),
            ("IN_REVIEW","reject","REJECTED"),
            ("IN_REVIEW","return_for_revision","DRAFT"),
            ("IN_REVIEW","escalate_timeout","IN_REVIEW"),
            ("REJECTED","reopen_for_revision","DRAFT"),
            ("APPROVED","activate","ACTIVE"),
            ("APPROVED","withdraw","WITHDRAWN"),
            ("ACTIVE","deprecate","DEPRECATED"),
            ("ACTIVE","supersede","SUPERSEDED"),
            ("ACTIVE","withdraw","WITHDRAWN"),
            ("DEPRECATED","reinstate","ACTIVE"),
            ("DEPRECATED","supersede","SUPERSEDED"),
            ("DEPRECATED","withdraw","WITHDRAWN"),
            ("DRAFT","withdraw","WITHDRAWN"),
            ("PROPOSED","withdraw","WITHDRAWN"),
            ("IN_REVIEW","withdraw","WITHDRAWN"),
            ("REJECTED","withdraw","WITHDRAWN")
        ]
        for source, event, target in transitions:
            with self.subTest(source=source, event=event, target=target):
                self.assertTrue(validator.is_valid(self._transition_event(source, event, target)))

    def test_initialize_and_rejected_transition_are_fail_closed(self):
        validator = validator_for(load_schema("contract-transition-event.schema.json"))
        initialize = self._transition_event(None, "INITIALIZE", "DRAFT", sequence=1, previous_event_hash=None)
        invalid_initialize = self._transition_event(None, "INITIALIZE", "ACTIVE", sequence=1, previous_event_hash=None)
        rejected = self._transition_event("ACTIVE", "TRANSITION_REJECTED", "ACTIVE")
        invalid_rejected = self._transition_event("ACTIVE", "TRANSITION_REJECTED", "DRAFT")
        self.assertTrue(validator.is_valid(initialize))
        self.assertFalse(validator.is_valid(invalid_initialize))
        self.assertTrue(validator.is_valid(rejected))
        self.assertFalse(validator.is_valid(invalid_rejected))


    def test_all_declared_date_and_datetime_formats_are_asserted(self):
        cases = [
            ("baseline-manifest.schema.json", ("properties", "generated_at"), "not-a-timestamp"),
            ("contract-record.schema.json", ("properties", "ai_provenance", "properties", "tool_calls", "items", "properties", "timestamp"), "not-a-timestamp"),
            ("contract-transition-event.schema.json", ("properties", "occurred_at"), "not-a-timestamp"),
            ("delegation-record.schema.json", ("properties", "issued_at"), "not-a-timestamp"),
            ("delegation-record.schema.json", ("properties", "valid_from"), "not-a-timestamp"),
            ("delegation-record.schema.json", ("properties", "expires_at"), "not-a-timestamp"),
            ("evidence-bundle.schema.json", ("properties", "created_at"), "not-a-timestamp"),
            ("evidence-bundle.schema.json", ("properties", "retention_until"), "2026-99-99"),
            ("evidence-bundle.schema.json", ("properties", "ai_provenance", "properties", "tool_calls", "items", "properties", "timestamp"), "not-a-timestamp"),
            ("human-review-attestation.schema.json", ("properties", "reviewed_at"), "not-a-timestamp"),
            ("revocation-record.schema.json", ("properties", "effective_from"), "not-a-timestamp"),
            ("revocation-record.schema.json", ("properties", "issued_at"), "not-a-timestamp"),
        ]
        for schema_name, path, invalid_value in cases:
            with self.subTest(schema=schema_name, path=path):
                field_schema = load_schema(schema_name)
                for key in path:
                    field_schema = field_schema[key]
                self.assertIn("format", field_schema)
                self.assertFalse(validator_for(field_schema).is_valid(invalid_value))
    def test_normative_markdown_does_not_embed_mutable_current_status(self):
        text = CURRENT.read_text(encoding="utf-8")
        self.assertNotIn("**Status:**", text)
        self.assertIn("Current lifecycle state | NOT EMBEDDED IN THIS FILE", text)

if __name__ == "__main__":
    unittest.main()
