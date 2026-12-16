import hashlib
import json
import unittest
from pathlib import Path

from ncgs_rejection_event_binding import verify_rejection_event_binding
from ncgs_event_chain_oracle import compute_event_hash

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / "docs" / "ncgs" / "candidate"


def load(name):
    return json.loads((CANDIDATE / name).read_text(encoding="utf-8"))


def make_decision(**overrides):
    value = {
        "schema_version": "1.0.0",
        "decision_id": "decision-reject-001",
        "decision_type": "REJECT",
        "contract_id": "NAGAPLAS-CGF-001",
        "contract_revision": "0.3.2",
        "spec_hash": "a" * 64,
        "decision_maker_id": "owner-1",
        "decision_at": "2026-12-16T10:00:00Z",
        "scope": {"scope_type": "ENTIRE_CONTRACT"},
        "rationale": "The reviewed proposal does not satisfy its acceptance conditions.",
        "authority_ref": "authority://owners/owner-1",
        "authenticated_identity_ref": "identity://owner-1",
        "evidence_refs": ["evidence://review-result-001"],
        "signature": {
            "algorithm": "Ed25519",
            "key_id": "owner-key-1",
            "value": "synthetic-signature-fixture",
        },
    }
    value.update(overrides)
    return value


def encode_decision(value, *, pretty=False):
    if pretty:
        return json.dumps(value, ensure_ascii=False, indent=2).encode("utf-8")
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def make_event(decision_raw, **overrides):
    decision = json.loads(decision_raw.decode("utf-8"))
    value = {
        "event_id": "event-reject-001",
        "contract_id": decision["contract_id"],
        "contract_revision": decision["contract_revision"],
        "spec_hash": decision["spec_hash"],
        "sequence": 3,
        "from_state": "IN_REVIEW",
        "event_type": "reject",
        "to_state": "REJECTED",
        "actor_id": "lifecycle-writer",
        "actor_type": "AUTOMATION",
        "occurred_at": "2026-12-16T10:00:01Z",
        "reason": "Owner rejection decision recorded.",
        "owner_decision_ref": decision["decision_id"],
        "owner_decision_sha256": hashlib.sha256(decision_raw).hexdigest(),
        "previous_event_hash": "b" * 64,
        "event_hash": "0" * 64,
    }
    value.update(overrides)
    value["event_hash"] = compute_event_hash(value)
    return value


def encode_event(value):
    return json.dumps(value, ensure_ascii=False, indent=2).encode("utf-8")


class RejectionEventBindingTests(unittest.TestCase):
    def setUp(self):
        self.event_schema = load("contract-transition-event-owner-decision-candidate.schema.json")
        self.owner_schema = load("owner-decision.schema.json")
        self.reject_schema = load("rejection-decision.schema.json")
        self.decision = make_decision()
        self.decision_raw = encode_decision(self.decision)
        self.event = make_event(self.decision_raw)
        self.event_raw = encode_event(self.event)
        self.resolver = {self.decision["decision_id"]: self.decision_raw}

    def verify(self, **overrides):
        return verify_rejection_event_binding(
            overrides.get("event_raw", self.event_raw),
            overrides.get("resolver", self.resolver),
            overrides.get("authorized", ("owner-1",)),
            overrides.get("event_schema", self.event_schema),
            overrides.get("owner_schema", self.owner_schema),
            overrides.get("reject_schema", self.reject_schema),
        )

    def test_exact_rejection_decision_bytes_resolve_and_bind(self):
        self.assertEqual(self.verify(), ())

    def test_pretty_printed_exact_decision_bytes_are_supported(self):
        raw = encode_decision(self.decision, pretty=True)
        event = make_event(raw)
        self.assertEqual(
            self.verify(event_raw=encode_event(event), resolver={self.decision["decision_id"]: raw}),
            (),
        )

    def test_decision_digest_binds_exact_bytes_not_reserialized_object(self):
        altered = self.decision_raw + b" "
        self.assertIn(
            "OWNER_DECISION_RAW_BYTES_DIGEST_MISMATCH",
            self.verify(resolver={self.decision["decision_id"]: altered}),
        )

    def test_missing_decision_reference_is_rejected_by_event_schema(self):
        event = dict(self.event)
        event.pop("owner_decision_ref")
        event["event_hash"] = compute_event_hash(event)
        errors = self.verify(event_raw=encode_event(event))
        self.assertTrue(any("EVENT_SCHEMA_INVALID" in item and "owner_decision_ref" in item for item in errors))

    def test_missing_decision_digest_is_rejected_by_event_schema(self):
        event = dict(self.event)
        event.pop("owner_decision_sha256")
        event["event_hash"] = compute_event_hash(event)
        errors = self.verify(event_raw=encode_event(event))
        self.assertTrue(any("EVENT_SCHEMA_INVALID" in item and "owner_decision_sha256" in item for item in errors))

    def test_unresolved_decision_reference_fails_closed(self):
        self.assertIn("OWNER_DECISION_REFERENCE_UNRESOLVED", self.verify(resolver={}))

    def test_non_byte_resolver_result_fails_closed(self):
        self.assertIn(
            "OWNER_DECISION_REFERENCE_UNRESOLVED",
            self.verify(resolver={self.decision["decision_id"]: self.decision_raw.decode("utf-8")}),
        )

    def test_decision_id_must_equal_event_reference(self):
        wrong = make_decision(decision_id="another-decision")
        raw = encode_decision(wrong)
        event = make_event(raw, owner_decision_ref="decision-reject-001")
        self.assertIn(
            "OWNER_DECISION_ID_REFERENCE_MISMATCH",
            self.verify(event_raw=encode_event(event), resolver={"decision-reject-001": raw}),
        )

    def test_decision_bytes_with_duplicate_properties_are_rejected(self):
        ambiguous = b'{"decision_id":"shadow",' + self.decision_raw[1:]
        event = dict(self.event)
        event["owner_decision_sha256"] = hashlib.sha256(ambiguous).hexdigest()
        event["event_hash"] = compute_event_hash(event)
        errors = self.verify(
            event_raw=encode_event(event),
            resolver={self.decision["decision_id"]: ambiguous},
        )
        self.assertTrue(any(item.startswith("OWNER_DECISION_BYTES_INVALID") for item in errors))

    def test_event_bytes_with_duplicate_properties_are_rejected(self):
        ambiguous = b'{"event_id":"shadow",' + self.event_raw[1:]
        self.assertTrue(any(item.startswith("EVENT_BYTES_INVALID") for item in self.verify(event_raw=ambiguous)))

    def test_event_hash_mismatch_is_rejected(self):
        event = dict(self.event, reason="tampered after hash")
        self.assertIn("EVENT_HASH_MISMATCH", self.verify(event_raw=encode_event(event)))

    def test_non_reject_event_is_rejected(self):
        event = dict(self.event, event_type="withdraw")
        event["event_hash"] = compute_event_hash(event)
        withdraw = make_decision(decision_type="WITHDRAW")
        raw = encode_decision(withdraw)
        event = make_event(raw, event_type="withdraw", from_state="ACTIVE", to_state="WITHDRAWN")
        errors = self.verify(event_raw=encode_event(event), resolver={withdraw["decision_id"]: raw})
        self.assertIn("EVENT_TYPE_NOT_REJECT", errors)

    def test_invalid_reject_state_pair_is_rejected(self):
        event = dict(self.event, from_state="APPROVED")
        event["event_hash"] = compute_event_hash(event)
        self.assertTrue(any(item.startswith("EVENT_SCHEMA_INVALID") for item in self.verify(event_raw=encode_event(event))))

    def test_decision_contract_revision_and_spec_hash_bind_to_event(self):
        event = dict(self.event, contract_revision="0.3.1")
        event["event_hash"] = compute_event_hash(event)
        self.assertIn("REVISION_MISMATCH", self.verify(event_raw=encode_event(event)))

    def test_reject_decision_schema_rejects_other_decision_types(self):
        wrong = make_decision(decision_type="WITHDRAW")
        raw = encode_decision(wrong)
        event = make_event(raw)
        errors = self.verify(event_raw=encode_event(event), resolver={wrong["decision_id"]: raw})
        self.assertTrue(any(item.startswith("REJECTION_DECISION_SCHEMA_INVALID") for item in errors))

    def test_decision_maker_must_be_in_supplied_authority_snapshot(self):
        self.assertIn("DECISION_MAKER_NOT_AUTHORIZED", self.verify(authorized=()))

    def test_human_event_actor_must_match_decision_maker(self):
        event = dict(self.event, actor_type="HUMAN", actor_id="different-owner")
        event["event_hash"] = compute_event_hash(event)
        self.assertIn("HUMAN_EVENT_ACTOR_MISMATCH", self.verify(event_raw=encode_event(event)))

    def test_invalid_utf8_and_non_finite_decision_bytes_are_rejected(self):
        for raw in (b"\xff", self.decision_raw[:-1] + b',"value":NaN}'):
            event = dict(self.event, owner_decision_sha256=hashlib.sha256(raw).hexdigest())
            event["event_hash"] = compute_event_hash(event)
            with self.subTest(raw=raw):
                errors = self.verify(
                    event_raw=encode_event(event),
                    resolver={self.decision["decision_id"]: raw},
                )
                self.assertTrue(any(item.startswith("OWNER_DECISION_BYTES_INVALID") for item in errors))

    def test_event_schema_must_be_supplied_and_valid(self):
        self.assertIn("EVENT_SCHEMA_REQUIRED", self.verify(event_schema=None))
        self.assertTrue(any(item.startswith("EVENT_SCHEMA_VALIDATION_FAILED") for item in self.verify(event_schema={"type": "not-a-schema"})))

    def test_event_hash_is_checked_using_jcs_without_rewriting_event_bytes(self):
        event = dict(self.event)
        self.assertEqual(self.verify(event_raw=encode_event(event)), ())
        compact = json.dumps(event, sort_keys=True, separators=(",", ":")).encode("utf-8")
        self.assertEqual(self.verify(event_raw=compact), ())


if __name__ == "__main__":
    unittest.main(verbosity=2)
