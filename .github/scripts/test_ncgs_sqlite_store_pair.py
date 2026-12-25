from __future__ import annotations

import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path

from ncgs_event_chain_oracle import compute_event_hash
from ncgs_sqlite_event_store import SQLiteEventStore
from ncgs_sqlite_witness_store import (
    EventIdConflict,
    SQLiteWitnessStore,
)
from ncgs_sqlite_store_pair import (
    EventAuthorizationRejected,
    ExternalCheckpointMismatch,
    LocalProjectionMismatch,
    SQLiteWitnessedEventStore,
)

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads(
    (ROOT / "docs/ncgs/candidate/contract-transition-event-owner-decision-candidate.schema.json")
    .read_text(encoding="utf-8")
)
CONTRACT_ID = "NAGAPLAS-CGF-001"
REVISION = "0.3.2"
SPEC_HASH = "a" * 64
STREAM_ID = f"{CONTRACT_ID}@{REVISION}"


def make_event(event_id, sequence, previous_hash, event_type, from_state, to_state):
    value = {
        "event_id": event_id,
        "contract_id": CONTRACT_ID,
        "contract_revision": REVISION,
        "spec_hash": SPEC_HASH,
        "sequence": sequence,
        "from_state": from_state,
        "event_type": event_type,
        "to_state": to_state,
        "actor_id": "owner-1",
        "actor_type": "HUMAN",
        "occurred_at": "2026-12-16T08:00:00Z",
        "previous_event_hash": previous_hash,
    }
    value["event_hash"] = compute_event_hash(value)
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


class SQLiteStorePairIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.event_path = os.path.join(self.temp.name, "events.sqlite")
        self.witness_path = os.path.join(self.temp.name, "witness.sqlite")
        self.event_store = SQLiteEventStore(
            self.event_path, CONTRACT_ID, REVISION, SPEC_HASH, SCHEMA, None, 0
        )
        self.witness_store = SQLiteWitnessStore(self.witness_path, STREAM_ID)
        self.verifier_calls = []

        def verify(raw):
            self.verifier_calls.append(raw)
            return True

        self.pair = SQLiteWitnessedEventStore(
            self.event_store,
            self.witness_store,
            stream_id=STREAM_ID,
            trusted_checkpoint_sequence=0,
            trusted_checkpoint_head_hash=None,
            event_verifier=verify,
        )

    def tearDown(self):
        try:
            self.event_store.close()
        except Exception:
            pass
        try:
            self.witness_store.close()
        except Exception:
            pass
        self.temp.cleanup()

    def test_append_commits_witness_before_local_projection(self):
        raw = make_event("evt-1", 1, None, "INITIALIZE", None, "DRAFT")
        result = self.pair.append(raw)
        self.assertEqual(result.receipt.event_id, "evt-1")
        self.assertEqual(result.projection.sequence, 1)
        self.assertEqual(self.witness_store.events, (raw,))
        self.assertEqual(self.event_store.read_raw_events(), (raw,))
        self.assertEqual((result.checkpoint_sequence, result.checkpoint_head_hash),
                         (1, result.receipt.event_hash))

    def test_recovery_replays_witness_commit_missing_from_local_projection(self):
        raw = make_event("evt-1", 1, None, "INITIALIZE", None, "DRAFT")
        receipt = self.witness_store.append(raw, 0, None)
        result = self.pair.recover()
        self.assertEqual((result.status, result.replayed), ("RECOVERED_WITH_REPLAY", 1))
        self.assertEqual(self.event_store.read_raw_events(), (raw,))
        self.assertEqual(result.head_hash, receipt.event_hash)

    def test_recovery_accepts_verified_witness_suffix_after_trusted_prefix(self):
        first = make_event("evt-1", 1, None, "INITIALIZE", None, "DRAFT")
        one = self.witness_store.append(first, 0, None)
        second = make_event("evt-2", 2, one.event_hash, "submit_for_review", "DRAFT", "PROPOSED")
        self.witness_store.append(second, 1, one.event_hash)
        self.pair.trusted_checkpoint_sequence = 1
        self.pair.trusted_checkpoint_head_hash = one.event_hash
        result = self.pair.recover()
        self.assertEqual(result.replayed, 2)
        self.assertEqual(self.event_store.read_raw_events(), (first, second))

    def test_checkpoint_must_match_an_exact_witness_prefix(self):
        raw = make_event("evt-1", 1, None, "INITIALIZE", None, "DRAFT")
        receipt = self.witness_store.append(raw, 0, None)
        self.pair.trusted_checkpoint_sequence = 1
        self.pair.trusted_checkpoint_head_hash = "f" * 64
        with self.assertRaises(ExternalCheckpointMismatch):
            self.pair.recover()
        self.assertEqual(self.event_store.read_raw_events(), ())
        self.assertEqual(self.witness_store.head, (1, receipt.event_hash))

    def test_local_projection_divergence_is_rejected(self):
        local = make_event("evt-local", 1, None, "INITIALIZE", None, "DRAFT")
        remote = make_event("evt-witness", 1, None, "INITIALIZE", None, "DRAFT")
        self.event_store.append(local, None, 0)
        self.witness_store.append(remote, 0, None)
        with self.assertRaises(LocalProjectionMismatch):
            self.pair.recover()

    def test_unverified_witness_suffix_fails_closed(self):
        raw = make_event("evt-1", 1, None, "INITIALIZE", None, "DRAFT")
        self.witness_store.append(raw, 0, None)
        self.pair.event_verifier = lambda _raw: False
        with self.assertRaises(EventAuthorizationRejected):
            self.pair.recover()
        self.assertEqual(self.event_store.read_raw_events(), ())

    def test_exact_retry_returns_original_witness_receipt(self):
        raw = make_event("evt-1", 1, None, "INITIALIZE", None, "DRAFT")
        first = self.pair.append(raw)
        retry = self.pair.append(raw)
        self.assertEqual(retry.receipt, first.receipt)
        self.assertEqual(self.witness_store.head, (1, first.receipt.event_hash))
        self.assertEqual(len(self.event_store.read_raw_events()), 1)

    def test_reusing_event_id_with_different_bytes_is_rejected(self):
        raw = make_event("evt-1", 1, None, "INITIALIZE", None, "DRAFT")
        self.pair.append(raw)
        altered = raw + b" "
        with self.assertRaises(EventIdConflict):
            self.pair.append(altered)

    def test_witness_suffix_is_checked_against_contract_schema(self):
        raw = make_event("evt-1", 1, None, "INITIALIZE", None, "DRAFT")
        value = json.loads(raw)
        value["unexpected"] = True
        value["event_hash"] = compute_event_hash({k: v for k, v in value.items() if k != "event_hash"})
        malformed = json.dumps(value, separators=(",", ":")).encode()
        self.witness_store.append(malformed, 0, None)
        with self.assertRaises(Exception):
            self.pair.recover()
        self.assertEqual(self.event_store.read_raw_events(), ())

    def test_authority_verifier_exception_fails_closed(self):
        raw = make_event("evt-1", 1, None, "INITIALIZE", None, "DRAFT")
        self.witness_store.append(raw, 0, None)
        def explode(_raw):
            raise RuntimeError("unavailable")
        self.pair.event_verifier = explode
        with self.assertRaises(EventAuthorizationRejected):
            self.pair.recover()
        self.assertEqual(self.event_store.read_raw_events(), ())


    def test_projection_failure_after_witness_commit_recovers_on_retry(self):
        raw = make_event("evt-1", 1, None, "INITIALIZE", None, "DRAFT")
        self.event_store._connection.execute(
            """CREATE TRIGGER force_projection_failure BEFORE UPDATE OF head_hash ON store_meta
               BEGIN SELECT RAISE(ABORT,'FORCED_PROJECTION_FAILURE'); END"""
        )
        from ncgs_sqlite_store_pair import ProjectionCommitPending
        with self.assertRaises(ProjectionCommitPending):
            self.pair.append(raw)
        self.assertEqual(self.witness_store.head[0], 1)
        self.assertEqual(self.event_store.trusted_sequence, 0)
        self.event_store._connection.execute("DROP TRIGGER force_projection_failure")
        recovered = self.pair.recover()
        self.assertEqual((recovered.replayed, recovered.sequence), (1, 1))
        self.assertEqual(self.event_store.read_raw_events(), (raw,))

    def test_unverified_new_event_is_rejected_before_witness_commit(self):
        raw = make_event("evt-1", 1, None, "INITIALIZE", None, "DRAFT")
        self.pair.event_verifier = lambda _raw: False
        with self.assertRaises(EventAuthorizationRejected):
            self.pair.append(raw)
        self.assertEqual(self.witness_store.head, (0, None))
        self.assertEqual(self.event_store.read_raw_events(), ())

if __name__ == "__main__":
    unittest.main(verbosity=2)
