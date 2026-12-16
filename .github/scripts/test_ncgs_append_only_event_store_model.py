import json
import unittest
from pathlib import Path

from ncgs_event_chain_oracle import compute_event_hash, verify_event_chain
from ncgs_append_only_event_store_model import (
    EventStoreSnapshot,
    append_event,
    validate_store_snapshot,
)

ROOT=Path(__file__).resolve().parents[2]
SCHEMA=json.loads((ROOT/"docs"/"ncgs"/"candidate"/"contract-transition-event-owner-decision-candidate.schema.json").read_text(encoding="utf-8"))
SPEC_HASH="a"*64


def event(event_id, sequence, previous_hash, event_type, from_state, to_state, **extra):
    value={
        "event_id":event_id,
        "contract_id":"NAGAPLAS-CGF-001",
        "contract_revision":"0.3.2",
        "spec_hash":SPEC_HASH,
        "sequence":sequence,
        "from_state":from_state,
        "event_type":event_type,
        "to_state":to_state,
        "actor_id":"owner-1",
        "actor_type":"HUMAN",
        "occurred_at":"2026-12-14T05:30:00Z",
        "previous_event_hash":previous_hash,
    }
    value.update(extra)
    value["event_hash"]=compute_event_hash(value)
    return value


def raw(value):
    return json.dumps(value,ensure_ascii=False,separators=(",",":")).encode("utf-8")


def empty_store():
    return EventStoreSnapshot("NAGAPLAS-CGF-001","0.3.2",SPEC_HASH,())


def append_genesis(snapshot=None):
    snapshot=snapshot or empty_store()
    first=raw(event("evt-1",1,None,"INITIALIZE",None,"DRAFT"))
    return append_event(snapshot,first,None,None,0,SCHEMA)


def append_submit(snapshot, head):
    second=raw(event("evt-2",2,head,"submit_for_review","DRAFT","PROPOSED"))
    return append_event(snapshot,second,head,head,1,SCHEMA)


class AppendOnlyEventStoreModelTests(unittest.TestCase):
    def test_empty_store_accepts_only_valid_genesis(self):
        result=append_genesis()
        self.assertTrue(result.accepted)
        self.assertEqual(result.errors,())
        self.assertEqual(result.next_sequence,1)
        self.assertEqual(len(result.snapshot.events),1)

    def test_valid_next_event_appends_contiguously(self):
        first=append_genesis()
        second=append_submit(first.snapshot,first.next_head_hash)
        self.assertTrue(second.accepted)
        self.assertEqual(second.next_sequence,2)
        self.assertEqual(len(second.snapshot.events),2)

    def test_append_preserves_old_raw_bytes_as_exact_prefix(self):
        first=append_genesis()
        old=first.snapshot.events
        second=append_submit(first.snapshot,first.next_head_hash)
        self.assertTrue(second.accepted)
        self.assertEqual(second.snapshot.events[:len(old)],old)
        self.assertEqual(first.snapshot.events,old)

    def test_snapshot_is_immutable_and_append_does_not_mutate_input(self):
        first=append_genesis()
        before=first.snapshot.events
        append_submit(first.snapshot,first.next_head_hash)
        self.assertEqual(first.snapshot.events,before)

    def test_stale_compare_and_swap_writer_is_rejected(self):
        initial=empty_store()
        winner=append_genesis(initial)
        loser_event=raw(event("evt-loser",1,None,"INITIALIZE",None,"DRAFT"))
        loser=append_event(
            winner.snapshot,loser_event,
            expected_head_hash=None,
            trusted_head_hash=winner.next_head_hash,
            trusted_sequence=1,
            event_schema=SCHEMA,
        )
        self.assertFalse(loser.accepted)
        self.assertIn("STALE_EXPECTED_HEAD",loser.errors)

    def test_truncated_prefix_is_indistinguishable_without_external_anchor(self):
        first=append_genesis()
        second=append_submit(first.snapshot,first.next_head_hash)
        truncated=EventStoreSnapshot(
            second.snapshot.contract_id,
            second.snapshot.contract_revision,
            second.snapshot.spec_hash,
            second.snapshot.events[:1],
        )
        self.assertEqual(verify_event_chain(truncated.events,event_schema=SCHEMA)["errors"],[])
        self.assertTrue(validate_store_snapshot(
            truncated,second.next_head_hash,second.next_sequence,SCHEMA
        ))

    def test_truncated_snapshot_is_detected_by_external_head_and_sequence_anchor(self):
        first=append_genesis()
        second=append_submit(first.snapshot,first.next_head_hash)
        truncated=EventStoreSnapshot(
            second.snapshot.contract_id,
            second.snapshot.contract_revision,
            second.snapshot.spec_hash,
            second.snapshot.events[:1],
        )
        errors=validate_store_snapshot(
            truncated,second.next_head_hash,second.next_sequence,SCHEMA
        )
        self.assertIn("TRUSTED_SEQUENCE_MISMATCH",errors)
        self.assertIn("TRUSTED_HEAD_MISMATCH",errors)

    def test_wrong_trusted_head_fails_closed(self):
        first=append_genesis()
        errors=validate_store_snapshot(first.snapshot,"f"*64,1,SCHEMA)
        self.assertIn("TRUSTED_HEAD_MISMATCH",errors)

    def test_wrong_trusted_sequence_fails_closed(self):
        first=append_genesis()
        errors=validate_store_snapshot(first.snapshot,first.next_head_hash,2,SCHEMA)
        self.assertIn("TRUSTED_SEQUENCE_MISMATCH",errors)

    def test_sequence_gap_is_rejected_before_append(self):
        first=append_genesis()
        candidate=raw(event("evt-3",3,first.next_head_hash,"submit_for_review","DRAFT","PROPOSED"))
        result=append_event(first.snapshot,candidate,first.next_head_hash,first.next_head_hash,1,SCHEMA)
        self.assertFalse(result.accepted)
        self.assertIn("CANDIDATE_SEQUENCE_NOT_NEXT",result.errors)

    def test_wrong_previous_hash_is_rejected_before_append(self):
        first=append_genesis()
        candidate=raw(event("evt-2",2,"f"*64,"submit_for_review","DRAFT","PROPOSED"))
        result=append_event(first.snapshot,candidate,first.next_head_hash,first.next_head_hash,1,SCHEMA)
        self.assertFalse(result.accepted)
        self.assertIn("CANDIDATE_PREVIOUS_HASH_MISMATCH",result.errors)

    def test_contract_revision_or_spec_hash_drift_is_rejected(self):
        first=append_genesis()
        candidate_event=event("evt-2",2,first.next_head_hash,"submit_for_review","DRAFT","PROPOSED")
        candidate_event["contract_revision"]="0.3.3"
        candidate_event["event_hash"]=compute_event_hash(candidate_event)
        result=append_event(first.snapshot,raw(candidate_event),first.next_head_hash,first.next_head_hash,1,SCHEMA)
        self.assertFalse(result.accepted)
        self.assertIn("CANDIDATE_IDENTITY_MISMATCH",result.errors)

    def test_duplicate_event_id_is_rejected(self):
        first=append_genesis()
        candidate=raw(event("evt-1",2,first.next_head_hash,"submit_for_review","DRAFT","PROPOSED"))
        result=append_event(first.snapshot,candidate,first.next_head_hash,first.next_head_hash,1,SCHEMA)
        self.assertFalse(result.accepted)
        self.assertTrue(any("DUPLICATE_EVENT_ID" in error for error in result.errors))

    def test_event_hash_tampering_is_rejected(self):
        first=append_genesis()
        candidate_event=event("evt-2",2,first.next_head_hash,"submit_for_review","DRAFT","PROPOSED")
        candidate_event["event_hash"]="0"*64
        result=append_event(first.snapshot,raw(candidate_event),first.next_head_hash,first.next_head_hash,1,SCHEMA)
        self.assertFalse(result.accepted)
        self.assertTrue(any("EVENT_HASH_MISMATCH" in error for error in result.errors))

    def test_event_schema_failure_is_rejected(self):
        first=append_genesis()
        candidate_event=event("evt-2",2,first.next_head_hash,"submit_for_review","DRAFT","PROPOSED")
        candidate_event.pop("actor_id")
        candidate_event["event_hash"]=compute_event_hash(candidate_event)
        result=append_event(first.snapshot,raw(candidate_event),first.next_head_hash,first.next_head_hash,1,SCHEMA)
        self.assertFalse(result.accepted)
        self.assertTrue(any("actor_id" in error for error in result.errors))

    def test_non_byte_candidate_is_rejected(self):
        first=append_genesis()
        result=append_event(first.snapshot,"not bytes",first.next_head_hash,first.next_head_hash,1,SCHEMA)
        self.assertFalse(result.accepted)
        self.assertIn("CANDIDATE_EVENT_NOT_RAW_BYTES",result.errors)

    def test_invalid_existing_snapshot_blocks_append(self):
        broken=EventStoreSnapshot("NAGAPLAS-CGF-001","0.3.2",SPEC_HASH,(b'{"broken":',))
        result=append_event(broken,b"{}",None,None,0,SCHEMA)
        self.assertFalse(result.accepted)
        self.assertTrue(any(error.startswith("EXISTING_STORE_INVALID:") for error in result.errors))

    def test_event_collection_must_be_an_immutable_tuple(self):
        with self.assertRaises(TypeError):
            EventStoreSnapshot("NAGAPLAS-CGF-001","0.3.2",SPEC_HASH,[b"event"])


if __name__=="__main__":
    unittest.main(verbosity=2)
