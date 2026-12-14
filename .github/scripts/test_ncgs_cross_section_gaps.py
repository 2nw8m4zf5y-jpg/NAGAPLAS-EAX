import json
import re
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from ncgs_lifecycle_oracle import validate_event
from ncgs_approval_binding_oracle import verify_bootstrap_manifest_binding
from ncgs_baseline_manifest import BaselineManifestError, build_baseline_manifest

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

    def test_candidate_oracles_disagree_on_transition_head_representation(self):
        # The source §24.6 and source schema do not define whether transition_head
        # is an event ID or event hash. Two EAX candidates currently disagree.
        import hashlib

        decision = {
            "decision_id": "decision-bootstrap-001",
            "contract_id": "NAGAPLAS-CGF-001",
            "contract_revision": "0.2.0",
            "spec_hash": "a" * 64,
        }
        decision_bytes = json.dumps(
            decision, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        event = {
            "event_id": "event-bootstrap-001",
            "event_hash": "f" * 64,
        }
        digest = hashlib.sha256(decision_bytes).hexdigest()
        bootstrap = {
            "contract_id": decision["contract_id"],
            "contract_revision": decision["contract_revision"],
            "spec_hash": decision["spec_hash"],
            "approval_decision_ref": decision["decision_id"],
            "approval_decision_sha256": digest,
            "approved_event_ref": event["event_id"],
            "approved_event_sha256": event["event_hash"],
        }
        registry_row = {
            "contract_id": decision["contract_id"],
            "revision": decision["contract_revision"],
            "lifecycle_state": "APPROVED",
            "spec_hash": decision["spec_hash"],
            "meta_hash": "b" * 64,
            "transition_head": event["event_id"],
        }
        approval_manifest = {
            "contracts": [registry_row],
            "active_normative_set": [],
            "bootstrap_approval": bootstrap,
        }
        self.assertEqual(
            verify_bootstrap_manifest_binding(
                approval_manifest, decision, event, decision_bytes
            ),
            [],
        )
        with self.assertRaisesRegex(
            BaselineManifestError, "CONTRACT_TRANSITION_HEAD_INVALID"
        ):
            build_baseline_manifest(
                manifest_id="baseline-head-probe",
                generated_at="2026-12-14T12:00:00Z",
                generator_version="0.1.0",
                contracts=[registry_row],
                active_normative_set=[],
                graph_status="VALID",
                unresolved_conflicts=[],
                schema=self.baseline_schema,
            )

        hash_row = dict(registry_row, transition_head=event["event_hash"])
        hash_manifest = build_baseline_manifest(
            manifest_id="baseline-head-probe",
            generated_at="2026-12-14T12:00:00Z",
            generator_version="0.1.0",
            contracts=[hash_row],
            active_normative_set=[],
            graph_status="VALID",
            unresolved_conflicts=[],
            schema=self.baseline_schema,
        )
        self.assertTrue(hash_manifest["manifest_sha256"])
        hash_head_manifest = dict(approval_manifest, contracts=[hash_row])
        self.assertIn(
            "BOOTSTRAP_TRANSITION_HEAD_MISMATCH",
            verify_bootstrap_manifest_binding(
                hash_head_manifest, decision, event, decision_bytes
            ),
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

    def test_event_reference_schema_has_no_canonical_address_or_resolution_contract(self):
        refs = self.record_schema["properties"]["lifecycle_event_refs"]
        self.assertEqual(refs["type"], "array")
        self.assertEqual(refs["items"]["type"], "string")
        self.assertNotIn("format", refs["items"])
        self.assertNotIn("pattern", refs["items"])
        for field in ("event_store_id", "event_store_uri", "event_uri", "stream_id"):
            self.assertNotIn(field, self.record_schema["properties"])
            self.assertNotIn(field, self.event_schema["properties"])
        record = {
            "schema_version": "1.0.0",
            "contract_id": "NAGAPLAS-CGF-001",
            "title": "NCGS research fixture",
            "revision": "0.3.2",
            "spec_hash": "a" * 64,
            "meta_hash": "b" * 64,
            "subject_family": "GOVERNANCE",
            "refinement_level": "L0_GOVERNANCE",
            "lifecycle_state": "PROPOSED",
            "canonical_location": "contracts/NCGS/",
            "owner": "owner-1",
            "author_type": "HUMAN",
            "actor_id": "owner-1",
            "current_transition_event_id": "event-001",
            "lifecycle_event_refs": ["not-a-resolvable-event-address"],
            "implementation_state": "NOT_AUTHORIZED",
            "verification_state": "NOT_EXECUTED",
            "integration_state": "NOT_ASSESSED",
            "delivery_state": "NOT_DELIVERED",
            "acceptance_state": "PENDING",
        }
        self.assertTrue(Draft202012Validator(self.record_schema).is_valid(record))
        # The SQLite research stores use local path/stream identifiers, but
        # the normative schema does not define how lifecycle_event_refs resolve.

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

    def test_start_review_boolean_context_can_pass_without_resolvable_artifact_references(self):
        event = event_for("start_review", "PROPOSED", "IN_REVIEW")
        context = {
            "current_contract_id": "NAGAPLAS-CGF-001",
            "current_contract_revision": "0.3.2",
            "current_spec_hash": "a" * 64,
            "reviewers_assigned": True,
            "scope_recorded": True,
            "sla_recorded": True,
        }
        self.assertEqual([], validate_event(event, context))
        for field in ("review_assignment_ref", "review_scope_ref", "sla_ref"):
            self.assertNotIn(field, event)
        # This exposes that booleans are accepted as caller assertions, not resolved immutable evidence.

    def test_source_approval_schema_accepts_empty_decision_reference_but_candidate_rejects_it(self):
        source_event = event_for("approve", "IN_REVIEW", "APPROVED")
        source_event["owner_decision_ref"] = ""
        self.assertTrue(self.event_validator.is_valid(source_event))
        candidate_event = dict(source_event)
        candidate_event["owner_decision_sha256"] = "d" * 64
        approval_candidate = Draft202012Validator(
            self.candidate_event_schemas[1], format_checker=FormatChecker()
        )
        self.assertFalse(approval_candidate.is_valid(candidate_event))

    def test_baseline_schema_cannot_encode_required_repository_commit_identity(self):
        properties = self.baseline_schema["properties"]
        self.assertTrue(self.baseline_schema.get("additionalProperties") is False)
        for field in ("repository", "branch", "commit_sha", "source_artifacts", "test_evidence_baseline"):
            self.assertNotIn(field, properties)
        self.assertIn("repository and branch/tag/commit SHA", self.contract)

    def test_review_attestation_schema_accepts_unresolved_identity_and_signature_envelope(self):
        attestation = {
            "attestation_id": "att-1",
            "reviewer_id": "reviewer-not-in-registry",
            "reviewer_type": "HUMAN",
            "contract_id": "NAGAPLAS-CGF-001",
            "contract_revision": "0.3.2",
            "spec_hash": "a" * 64,
            "reviewed_artifact_refs": ["artifact:unresolved"],
            "reviewed_diff_sha256": "b" * 64,
            "review_scope": "full contract",
            "checklist_results": [{"check_id": "C1", "result": "PASS", "notes": ""}],
            "findings": [],
            "decision": "ATTESTED",
            "reviewed_at": "2026-12-14T12:00:00Z",
            "authenticated_identity_ref": "identity:unverified",
            "signature": {"algorithm": "Ed25519", "key_id": "unknown-key", "value": "not-a-signature"},
        }
        validator = Draft202012Validator(self.review_schema, format_checker=FormatChecker())
        self.assertTrue(validator.is_valid(attestation))
        # Structural acceptance does not authenticate the reviewer or verify the signature.

    def test_actor_type_enum_and_ai_transition_record_prohibition_need_role_disambiguation(self):
        actor_types = set(self.event_schema["properties"]["actor_type"]["enum"])
        self.assertTrue({"AI", "AUTOMATION"}.issubset(actor_types))
        self.assertIn("create/modify/sign", self.contract)
        self.assertIn("transition records", self.contract)
        # Characterizes an unresolved actor-vs-writer/signer distinction; it
        # does not assume actor_type necessarily means the record author.


if __name__ == "__main__":
    unittest.main(verbosity=2)
