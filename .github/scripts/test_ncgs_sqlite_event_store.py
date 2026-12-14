import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

from ncgs_event_chain_oracle import compute_event_hash
from ncgs_sqlite_event_store import (
    SQLiteEventStore,
    EventStoreError,
    StaleWriteError,
    StoreIntegrityError,
)

ROOT=Path(__file__).resolve().parents[2]
SCHEMA=json.loads((ROOT/"docs"/"ncgs"/"candidate"/"contract-transition-event-owner-decision-candidate.schema.json").read_text(encoding="utf-8"))
CONTRACT_ID="NAGAPLAS-CGF-001"
REVISION="0.3.2"
SPEC_HASH="a"*64


def event(event_id, sequence, previous_hash, event_type, from_state, to_state, **extra):
    value={
        "event_id":event_id,"contract_id":CONTRACT_ID,"contract_revision":REVISION,
        "spec_hash":SPEC_HASH,"sequence":sequence,"from_state":from_state,
        "event_type":event_type,"to_state":to_state,"actor_id":"owner-1",
        "actor_type":"HUMAN","occurred_at":"2026-12-14T05:40:00Z",
        "previous_event_hash":previous_hash,
    }
    value.update(extra)
    value["event_hash"]=compute_event_hash(value)
    return value


def raw(value):
    return json.dumps(value,ensure_ascii=False,separators=(",",":")).encode("utf-8")


class SQLiteEventStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.path=os.path.join(self.temp.name,"lifecycle.sqlite")
        self.store=SQLiteEventStore(
            self.path,CONTRACT_ID,REVISION,SPEC_HASH,SCHEMA,None,0
        )

    def tearDown(self):
        try:
            self.store.close()
        except Exception:
            pass
        self.temp.cleanup()

    def append_genesis(self, store=None):
        store=store or self.store
        genesis=raw(event("evt-1",1,None,"INITIALIZE",None,"DRAFT"))
        result=store.append(genesis,None,0)
        return genesis,result

    def append_submit(self, store, head):
        submit=raw(event("evt-2",2,head,"submit_for_review","DRAFT","PROPOSED"))
        result=store.append(submit,head,1)
        return submit,result

    def test_persistent_store_accepts_genesis_and_next_event(self):
        first,one=self.append_genesis()
        second,two=self.append_submit(self.store,one.event_hash)
        self.assertEqual((one.sequence,two.sequence),(1,2))
        self.assertEqual(self.store.read_raw_events(),(first,second))

    def test_raw_event_bytes_survive_close_and_reopen_exactly(self):
        first,one=self.append_genesis()
        second,two=self.append_submit(self.store,one.event_hash)
        self.store.close()
        self.store=SQLiteEventStore(
            self.path,CONTRACT_ID,REVISION,SPEC_HASH,SCHEMA,two.event_hash,2
        )
        self.assertEqual(self.store.read_raw_events(),(first,second))

    def test_event_rows_reject_update_and_delete(self):
        self.append_genesis()
        with self.assertRaises(sqlite3.IntegrityError):
            self.store._connection.execute(
                "UPDATE lifecycle_events SET raw_event=? WHERE sequence=1",(b"tamper",)
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.store._connection.execute("DELETE FROM lifecycle_events WHERE sequence=1")

    def test_store_identity_metadata_rejects_update_and_delete(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.store._connection.execute(
                "UPDATE store_meta SET contract_revision='0.3.3' WHERE singleton=1"
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.store._connection.execute("DELETE FROM store_meta WHERE singleton=1")

    def test_stale_second_connection_cannot_append_after_winner(self):
        second=SQLiteEventStore(
            self.path,CONTRACT_ID,REVISION,SPEC_HASH,SCHEMA,None,0
        )
        try:
            self.append_genesis(self.store)
            loser=raw(event("evt-loser",1,None,"INITIALIZE",None,"DRAFT"))
            with self.assertRaises(StaleWriteError):
                second.append(loser,None,0)
        finally:
            second.close()

    def test_failed_metadata_update_rolls_back_inserted_event(self):
        first,one=self.append_genesis()
        self.store._connection.execute(
            """CREATE TRIGGER force_meta_failure BEFORE UPDATE OF head_hash ON store_meta
               BEGIN SELECT RAISE(ABORT,'FORCED_META_FAILURE'); END"""
        )
        candidate=raw(event("evt-2",2,one.event_hash,"submit_for_review","DRAFT","PROPOSED"))
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.append(candidate,one.event_hash,1)
        count=self.store._connection.execute(
            "SELECT COUNT(*) AS n FROM lifecycle_events"
        ).fetchone()["n"]
        sequence=self.store._connection.execute(
            "SELECT sequence FROM store_meta WHERE singleton=1"
        ).fetchone()["sequence"]
        self.assertEqual((count,sequence),(1,1))
        self.assertEqual(self.store.read_raw_events(),(first,))

    def test_truncation_after_trigger_bypass_is_detected_by_external_anchor(self):
        first,one=self.append_genesis()
        second,two=self.append_submit(self.store,one.event_hash)
        self.store._connection.execute("DROP TRIGGER lifecycle_events_no_delete")
        self.store._connection.execute("DELETE FROM lifecycle_events WHERE sequence=2")
        with self.assertRaises(StoreIntegrityError):
            self.store.validate_current()
        self.assertEqual(self.store.trusted_head_hash,two.event_hash)
        self.assertEqual(self.store.trusted_sequence,2)

    def test_reopening_with_stale_checkpoint_is_rejected(self):
        _,one=self.append_genesis()
        self.store.close()
        with self.assertRaises(StaleWriteError):
            SQLiteEventStore(
                self.path,CONTRACT_ID,REVISION,SPEC_HASH,SCHEMA,None,0
            )

    def test_invalid_candidate_does_not_change_persistent_store(self):
        first,one=self.append_genesis()
        candidate=raw(event("evt-2",2,"f"*64,"submit_for_review","DRAFT","PROPOSED"))
        with self.assertRaises(EventStoreError):
            self.store.append(candidate,one.event_hash,1)
        self.assertEqual(self.store.read_raw_events(),(first,))

    def test_schema_invalid_candidate_rolls_back(self):
        first,one=self.append_genesis()
        candidate_event=event("evt-2",2,one.event_hash,"submit_for_review","DRAFT","PROPOSED")
        candidate_event.pop("actor_id")
        candidate_event["event_hash"]=compute_event_hash(candidate_event)
        with self.assertRaises(EventStoreError):
            self.store.append(raw(candidate_event),one.event_hash,1)
        self.assertEqual(self.store.read_raw_events(),(first,))

    def test_duplicate_event_id_is_rejected_without_database_mutation(self):
        first,one=self.append_genesis()
        duplicate=raw(event("evt-1",2,one.event_hash,"submit_for_review","DRAFT","PROPOSED"))
        with self.assertRaises(EventStoreError):
            self.store.append(duplicate,one.event_hash,1)
        self.assertEqual(self.store.read_raw_events(),(first,))

    def test_changed_raw_event_row_metadata_is_detected(self):
        first,one=self.append_genesis()
        self.store._connection.execute("DROP TRIGGER lifecycle_events_no_update")
        tampered=raw(event("evt-1",1,None,"INITIALIZE",None,"DRAFT",reason="changed"))
        self.store._connection.execute(
            "UPDATE lifecycle_events SET raw_event=? WHERE sequence=1",(tampered,)
        )
        with self.assertRaises(StoreIntegrityError):
            self.store.validate_current()

    def test_generation_increments_once_per_committed_append(self):
        self.assertEqual(self.store._connection.execute(
            "SELECT generation FROM store_meta WHERE singleton=1"
        ).fetchone()["generation"],0)
        _,one=self.append_genesis()
        self.assertEqual(self.store._connection.execute(
            "SELECT generation FROM store_meta WHERE singleton=1"
        ).fetchone()["generation"],1)
        self.append_submit(self.store,one.event_hash)
        self.assertEqual(self.store._connection.execute(
            "SELECT generation FROM store_meta WHERE singleton=1"
        ).fetchone()["generation"],2)

    def test_store_rejects_wrong_contract_identity_on_reopen(self):
        _,one=self.append_genesis()
        self.store.close()
        with self.assertRaises(StoreIntegrityError):
            SQLiteEventStore(
                self.path,CONTRACT_ID,"0.3.3",SPEC_HASH,SCHEMA,one.event_hash,1
            )


if __name__=="__main__":
    unittest.main(verbosity=2)
