import hashlib
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from ncgs_event_address_oracle import EventAddressError, build_event_address, verify_event_address
from ncgs_event_chain_oracle import compute_event_hash


IDENTITY = {
    "contract_id":"NAGAPLAS-CGF-001",
    "contract_revision":"0.3.2",
    "spec_hash":"a" * 64,
    "stream_id":"NAGAPLAS-CGF-001@0.3.2",
}


def raw_event(event_id="event-1", sequence=1, identity=None):
    value = {
        "event_id":event_id,
        "contract_id":IDENTITY["contract_id"],
        "contract_revision":IDENTITY["contract_revision"],
        "spec_hash":IDENTITY["spec_hash"],
        "sequence":sequence,
        "event_type":"INITIALIZE",
        "from_state":None,
        "to_state":"DRAFT",
        "actor_id":"owner-1",
        "actor_type":"HUMAN",
        "occurred_at":"2026-12-14T12:00:00Z",
        "previous_event_hash":None,
    }
    if identity:
        value.update(identity)
    value["event_hash"] = compute_event_hash(value)
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


class EventAddressCandidateTests(unittest.TestCase):
    def test_address_binds_store_identity_event_identity_and_exact_raw_bytes(self):
        raw = raw_event()
        address = build_event_address(IDENTITY, raw)
        self.assertEqual(address.contract_id, IDENTITY["contract_id"])
        self.assertEqual(address.contract_revision, IDENTITY["contract_revision"])
        self.assertEqual(address.event_id, "event-1")
        self.assertEqual(address.sequence, 1)
        self.assertEqual(address.raw_sha256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(verify_event_address(address, IDENTITY, raw), ())

    def test_wrong_contract_revision_or_spec_hash_is_rejected(self):
        raw = raw_event()
        for field, value in (("contract_id","OTHER"),("contract_revision","0.3.1"),("spec_hash","b"*64)):
            with self.subTest(field=field):
                store = dict(IDENTITY, **{field:value})
                with self.assertRaises(EventAddressError):
                    build_event_address(store, raw)

    def test_changed_raw_bytes_invalidate_existing_address(self):
        raw = raw_event()
        address = build_event_address(IDENTITY, raw)
        self.assertEqual(verify_event_address(address, IDENTITY, raw + b" "), ("EVENT_ADDRESS_BINDING_MISMATCH",))

    def test_event_hash_tampering_is_rejected(self):
        raw = raw_event()
        value = json.loads(raw)
        value["event_hash"] = "0" * 64
        tampered = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
        with self.assertRaisesRegex(EventAddressError, "EVENT_HASH_MISMATCH"):
            build_event_address(IDENTITY, tampered)

    def test_event_address_is_namespaced_by_stream_and_contract_revision(self):
        raw = raw_event()
        first = build_event_address(IDENTITY, raw)
        other_identity = dict(IDENTITY, contract_revision="0.3.3", stream_id="NAGAPLAS-CGF-001@0.3.3")
        other_event = raw_event(identity={"contract_revision":"0.3.3"})
        second = build_event_address(other_identity, other_event)
        self.assertNotEqual(first.key, second.key)

    def test_stream_id_is_part_of_the_address_key(self):
        raw = raw_event()
        first = build_event_address(IDENTITY, raw)
        second = build_event_address(dict(IDENTITY, stream_id="alternate-stream"), raw)
        self.assertNotEqual(first.key, second.key)

    def test_invalid_store_contract_identity_is_rejected(self):
        raw = raw_event()
        with self.assertRaisesRegex(EventAddressError, "STORE_CONTRACT_ID_INVALID"):
            build_event_address(dict(IDENTITY, contract_id="not-an-id"), raw)
        with self.assertRaisesRegex(EventAddressError, "STORE_CONTRACT_REVISION_INVALID"):
            build_event_address(dict(IDENTITY, contract_revision="0.3"), raw)

    def test_candidate_address_schema_is_valid(self):
        path = Path(__file__).resolve().parents[2] / "docs" / "ncgs" / "candidate" / "event-address-candidate.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        address = build_event_address(IDENTITY, raw_event())
        errors = list(Draft202012Validator(schema).iter_errors(address.as_dict()))
        self.assertEqual(errors, [], [error.message for error in errors])

    def test_duplicate_json_keys_are_rejected(self):
        raw = b'{"event_id":"event-1","event_id":"shadow"}'
        with self.assertRaises(EventAddressError):
            build_event_address(IDENTITY, raw)

    def test_non_bytes_event_is_rejected(self):
        with self.assertRaises(EventAddressError):
            build_event_address(IDENTITY, "not bytes")


if __name__ == "__main__":
    unittest.main(verbosity=2)
