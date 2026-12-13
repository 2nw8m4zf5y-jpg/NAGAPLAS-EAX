import json
import re
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"
CONTRACTS = [
    ROOT / "NCGS_Contract_Governance_Standard_Rev0.2.md",
    ROOT / "NCGS_Contract_Governance_Standard_Rev0.3.md",
]
CURRENT = ROOT / "NCGS_Contract_Governance_Standard_Rev0.3.md"

def load_schema(name):
    return json.loads((SCHEMA_DIR / name).read_text(encoding="utf-8"))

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
          "revision":"0.3.0","spec_hash":"a"*64,"meta_hash":"b"*64,"subject_family":"GOVERNANCE",
          "refinement_level":"L0_GOVERNANCE","lifecycle_state":"NOT_A_STATE","canonical_location":"contracts/NCGS/file.md",
          "owner":"OWNER","author_type":"HUMAN","actor_id":"owner","current_transition_event_id":"evt-1",
          "lifecycle_event_refs":["evt-1"],"implementation_state":"NOT_AUTHORIZED","verification_state":"NOT_EXECUTED",
          "integration_state":"NOT_ASSESSED","delivery_state":"NOT_DELIVERED","acceptance_state":"PENDING"}
        validator = Draft202012Validator(s)
        self.assertFalse(validator.is_valid(value))
        valid = dict(value, lifecycle_state="PROPOSED")
        self.assertTrue(validator.is_valid(valid))

    def test_ai_authored_approved_record_requires_human_attestation(self):
        s = load_schema("contract-record.schema.json")
        value = {"schema_version":"1.0.0","contract_id":"NAGAPLAS-CGF-001","title":"NCGS",
          "revision":"0.3.0","spec_hash":"a"*64,"meta_hash":"b"*64,"subject_family":"GOVERNANCE",
          "refinement_level":"L0_GOVERNANCE","lifecycle_state":"APPROVED","canonical_location":"contracts/NCGS/file.md",
          "owner":"OWNER","author_type":"AI","actor_id":"agent","current_transition_event_id":"evt-1",
          "lifecycle_event_refs":["evt-1"],"implementation_state":"NOT_AUTHORIZED","verification_state":"NOT_EXECUTED",
          "integration_state":"NOT_ASSESSED","delivery_state":"NOT_DELIVERED","acceptance_state":"PENDING",
          "ai_provenance":{"provider":"OpenAI","model_version":"GPT-6","prompt_hash":"c"*64,"tool_calls":[]}}
        self.assertFalse(Draft202012Validator(s).is_valid(value))

    def test_automated_test_pass_requires_exit_zero(self):
        s = load_schema("evidence-bundle.schema.json")
        value = {"evidence_id":"ev-1","contract_id":"NAGAPLAS-CGF-001","contract_revision":"0.3.0",
          "spec_hash":"a"*64,"requirement_id":"NCGS-AC-014","evidence_type":"TEST_LOG","method":"AUTOMATED_TEST",
          "result":"PASS","actor_id":"ci","actor_type":"AUTOMATION","created_at":"2026-12-13T10:00:00Z",
          "source_identity":{"repository":"owner/repo","commit_sha":"a"*40},
          "artifact_refs":[{"artifact_id":"log","uri":"artifact://log","sha256":"b"*64,"media_type":"text/plain"}],
          "redaction_applied":False,"retention_until":"2027-12-13",
          "execution":{"command":"test","exit_code":1,"stdout_ref":"artifact://stdout","stderr_ref":"artifact://stderr","environment":"ci"}}
        self.assertFalse(Draft202012Validator(s).is_valid(value))

    def test_delegation_cannot_grant_approval(self):
        s = load_schema("delegation-record.schema.json")
        value = {"delegation_id":"del-1","principal_actor_id":"owner","delegate_actor_id":"agent",
          "scope":[{"contract_id":"NAGAPLAS-CGF-001","requirement_ids":["NCGS-AC-014"]}],
          "capabilities":["APPROVE"],"constraints":[],"issued_at":"2026-12-13T10:00:00Z",
          "valid_from":"2026-12-13T10:00:00Z","expires_at":"2026-12-14T10:00:00Z",
          "issued_by":"owner","approval_record_ref":"approval-1",
          "signature":{"algorithm":"Ed25519","key_id":"test","value":"placeholder"}}
        self.assertFalse(Draft202012Validator(s).is_valid(value))

    def test_acceptance_criteria_are_unique_and_contiguous_in_each_revision(self):
        for path in CONTRACTS:
            with self.subTest(contract=path.name):
                text = path.read_text(encoding="utf-8")
                ids = re.findall(r"NCGS-AC-([0-9]{3})", text)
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
        self.assertIn("**Revision:** 0.3.0", text)
        for marker in ("26.2 Contract tree", "NAGAPLAS-CGF-001", "NAGAPLAS-PRODUCT-120",
          "NAGAPLAS-AI-INTEROP-001", "NAGAPLAS-SEC-001", "ADR-006",
          "F001-F120 individual child contracts: NOT FOUND",
          "NOT IMPLEMENTED / NOT VERIFIED",
          "26.8 Required workflow for creating and registering a new contract"):
            with self.subTest(marker=marker):
                self.assertIn(marker.lower(), text.lower())

if __name__ == "__main__":
    unittest.main()
