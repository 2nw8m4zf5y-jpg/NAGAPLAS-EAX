import json
import re
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = ROOT / "docs" / "ncgs" / "source" / "schemas"
CONTRACT_PATH = (
    ROOT / "docs" / "ncgs" / "source" / "revisions" / "Rev0.3.2-candidate-02"
    / "NCGS_Contract_Governance_Standard_Rev0.3.2.md"
)


def load_schema(name):
    return json.loads((SCHEMA_DIR / name).read_text(encoding="utf-8"))


def event_for(event_type, from_state, to_state):
    return {
        "event_id": "evt-cross-section-1",
        "contract_id": "NAGAPLAS-CGF-001",
        "contract_revision": "0.3.2",
        "spec_hash": "a" * 64,
        "sequence": 2,
        "from_state": from_state,
        "event_type": event_type,
        "to_state": to_state,
        "actor_id": "reviewer-1",
        "actor_type": "HUMAN",
        "occurred_at": "2026-12-14T00:00:00Z",
        "previous_event_hash": "b" * 64,
        "event_hash": "c" * 64,
    }


class NCGSCrossSectionGapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contract = CONTRACT_PATH.read_text(encoding="utf-8")
        cls.event_schema = load_schema("contract-transition-event.schema.json")
        cls.record_schema = load_schema("contract-record.schema.json")
        cls.baseline_schema = load_schema("baseline-manifest.schema.json")
        cls.review_schema = load_schema("human-review-attestation.schema.json")
        cls.owner_decision_schema = json.loads((ROOT / "docs" / "ncgs" / "candidate" / "owner-decision.schema.json").read_text(encoding="utf-8"))
        cls.candidate_event_schemas = [
            json.loads((ROOT / "docs" / "ncgs" / "candidate" / name).read_text(encoding="utf-8"))
            for name in ("contract-transition-event-owner-decision-candidate.schema.json",
                         "contract-transition-event-approval-candidate.schema.json")
        ]
        cls.event_validator = Draft202012Validator(
            cls.event_schema, format_checker=FormatChecker()
        )

    def test_owner_controlled_events_accept_missing_owner_decision_reference(self):
        cases = (
            ("reject", "IN_REVIEW", "REJECTED"),
            ("withdraw", "ACTIVE", "WITHDRAWN"),
            ("reopen_for_revision", "REJECTED", "DRAFT"),
            ("reinstate", "DEPRECATED", "ACTIVE"),
        )
        for event_type, source, target in cases:
            with self.subTest(event_type=event_type):
                event = event_for(event_type, source, target)
                self.assertNotIn("owner_decision_ref", event)
                self.assertTrue(
                    self.event_validator.is_valid(event),
                    f"source event schema unexpectedly rejected {event_type} without owner decision ref",
                )

    def test_lifecycle_event_schema_lacks_typed_guard_evidence_references(self):
        properties = self.event_schema["properties"]
        missing = {
            "baseline_manifest_ref",
            "withdrawal_impact_ref",
            "successor_contract_ref",
            "migration_record_refs",
            "deprecation_notice_ref",
            "review_assignment_ref",
            "review_scope_ref",
            "review_finding_ref",
        }
        self.assertTrue(missing.isdisjoint(properties), sorted(missing & set(properties)))
        self.assertIn("Valid baseline manifest", self.contract)
        self.assertIn("impact record", self.contract.lower())
        self.assertIn("migrations", self.contract.lower())

    def test_general_review_record_is_described_but_has_no_source_schema(self):
        schema_files = {path.name for path in SCHEMA_DIR.glob("*.schema.json")}
        self.assertEqual(len(schema_files), 7)
        self.assertNotIn("review-record.schema.json", schema_files)
        self.assertIn("The review record MUST distinguish findings", self.contract)

    def test_revision_predecessor_and_change_classification_are_not_machine_encoded(self):
        contract_properties = self.record_schema["properties"]
        baseline_item_properties = self.baseline_schema["properties"]["contracts"]["items"]["properties"]
        for properties in (contract_properties, baseline_item_properties):
            self.assertNotIn("predecessor_revision", properties)
            self.assertNotIn("change_classification", properties)
        self.assertIn("identifies its predecessor and change classification", self.contract)

    def test_verification_state_vocabulary_differs_between_contract_and_schema(self):
        verification_line = next(
            line for line in self.contract.splitlines()
            if line.strip().startswith("- Verification:")
        )
        contract_values = set(re.findall(r"`([A-Z_]+)`", verification_line))
        schema_values = set(self.record_schema["properties"]["verification_state"]["enum"])
        self.assertIn("UNVERIFIED", schema_values - contract_values)
        self.assertIn("BLOCKED", schema_values - contract_values)

    def test_candidate_event_schemas_still_lack_typed_lifecycle_guard_evidence(self):
        missing = {
            "baseline_manifest_ref", "withdrawal_impact_ref", "successor_contract_ref",
            "migration_record_refs", "deprecation_notice_ref", "review_assignment_ref",
            "review_scope_ref", "review_finding_ref",
        }
        for schema in self.candidate_event_schemas:
            self.assertTrue(missing.isdisjoint(schema["properties"]))

    def test_review_attestation_schema_does_not_resolve_trusted_reviewer_authority(self):
        properties = self.review_schema["properties"]
        self.assertEqual(properties["reviewer_type"].get("const"), "HUMAN")
        self.assertIn("reviewer_id", properties)
        self.assertIn("authenticated_identity_ref", properties)
        self.assertIn("signature", properties)
        self.assertNotIn("trusted_reviewer_authority_ref", properties)
        self.assertNotIn("key_registry_ref", properties)
        # Schema shape is not authentication or cryptographic verification.

    def test_transition_decision_and_attestation_records_do_not_separate_initiator_writer_signer(self):
        event_properties = self.event_schema["properties"]
        decision_properties = self.owner_decision_schema["properties"]
        review_properties = self.review_schema["properties"]
        self.assertIn("actor_id", event_properties)
        self.assertIn("decision_maker_id", decision_properties)
        self.assertIn("reviewer_id", review_properties)
        for field in ("initiator_id", "record_author_id", "record_writer_id", "signer_id"):
            self.assertNotIn(field, event_properties)
            self.assertNotIn(field, decision_properties)
            self.assertNotIn(field, review_properties)
        # The schema does not define whether actor_id is initiator, writer or signer.

    def test_actor_type_enum_and_ai_transition_record_prohibition_need_role_disambiguation(self):
        actor_types = set(self.event_schema["properties"]["actor_type"]["enum"])
        self.assertTrue({"AI", "AUTOMATION"}.issubset(actor_types))
        self.assertIn("create/modify/sign", self.contract)
        self.assertIn("transition records", self.contract)
        # Characterizes an unresolved actor-vs-writer/signer distinction; it
        # does not assume actor_type necessarily means the record author.


if __name__ == "__main__":
    unittest.main(verbosity=2)
