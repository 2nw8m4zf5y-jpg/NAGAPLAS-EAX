from __future__ import annotations

import io
import json
from contextlib import redirect_stderr
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3
import tempfile
import threading
import unittest

from ncves.engine.event_store import (
    ConcurrencyConflict,
    EventStoreError,
    GENESIS_HASH,
    IdempotencyConflict,
    SQLiteEventStore,
    StoreCorruptionError,
)
from ncves.engine.lifecycle import persist_finding_transition
from ncves.engine.freshness import persist_evidence_freshness
from ncves.engine.registry import load_json
from ncves.engine.cli import main as cli_main


class EventStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "ncves-events.sqlite3"

    def store(self, **kwargs):
        return SQLiteEventStore(self.path, **kwargs)

    def append(self, store, *, stream="finding:FND-001", event="evt-001",
               expected=0, payload=None, state=None, initial=None):
        return store.append_event(
            stream_id=stream,
            event_id=event,
            event_type="TEST_EVENT",
            payload=payload if payload is not None else {"value": 1},
            state_after=state if state is not None else {"status": "OPEN"},
            expected_version=expected,
            initial_state=initial if initial is not None else {"status": "NEW"},
        )

    def test_event_store_persists_hash_chained_events_and_reopens(self):
        first = self.append(self.store())
        reopened = self.store()
        events = reopened.read_events("finding:FND-001")
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["event_hash"], first["event_hash"])
        self.assertEqual(events[0]["previous_hash"], GENESIS_HASH)
        self.assertEqual(reopened.get_stream("finding:FND-001")["state"], {"status": "OPEN"})
        self.assertEqual(reopened.verify(), {"streams_checked": 1, "events_checked": 1})

    def test_event_store_duplicate_event_is_idempotent(self):
        store = self.store()
        first = self.append(store)
        retry = self.append(store)
        self.assertFalse(first["idempotent"])
        self.assertTrue(retry["idempotent"])
        self.assertEqual(first["event_hash"], retry["event_hash"])
        self.assertEqual(store.get_stream("finding:FND-001")["version"], 1)

    def test_event_store_rejects_reused_event_id_with_different_payload(self):
        store = self.store()
        self.append(store)
        with self.assertRaises(IdempotencyConflict):
            self.append(store, payload={"value": 2})

    def test_event_store_rejects_stale_expected_version(self):
        store = self.store()
        self.append(store)
        with self.assertRaises(ConcurrencyConflict):
            self.append(store, event="evt-002", expected=0,
                        payload={"value": 2}, state={"status": "CHANGED"})

    def test_event_store_serializes_concurrent_writers_with_compare_and_swap(self):
        first = self.append(self.store(), event="evt-seed", expected=0,
                            payload={"seed": True}, state={"count": 0},
                            initial={"count": 0})
        left, right = self.store(), self.store()
        barrier = threading.Barrier(2)

        def writer(store, event_id, value):
            barrier.wait(timeout=5)
            return store.append_event(
                stream_id="finding:FND-001",
                event_id=event_id,
                event_type="INCREMENT",
                payload={"value": value},
                state_after={"count": value},
                expected_version=first["sequence"],
            )

        def invoke(store, event_id, value):
            try:
                return ("PASS", writer(store, event_id, value))
            except ConcurrencyConflict:
                return ("CONFLICT", None)

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(
                lambda args: invoke(*args),
                [(left, "evt-left", 1), (right, "evt-right", 2)],
            ))
        self.assertEqual(sorted(item[0] for item in outcomes), ["CONFLICT", "PASS"])
        self.assertEqual(left.get_stream("finding:FND-001")["version"], 2)
        self.assertEqual(left.verify()["events_checked"], 2)

    def test_event_store_rolls_back_failure_after_event_insert(self):
        def fail(stage):
            if stage == "after_event_insert":
                raise RuntimeError("simulated interruption after insert")
        store = self.store(fault_hook=fail)
        with self.assertRaisesRegex(RuntimeError, "simulated interruption"):
            self.append(store)
        reopened = self.store()
        self.assertIsNone(reopened.get_stream("finding:FND-001"))
        self.assertEqual(reopened.read_events("finding:FND-001"), [])
        self.assertEqual(reopened.verify(), {"streams_checked": 0, "events_checked": 0})

    def test_event_store_rolls_back_failure_after_projection_update(self):
        def fail(stage):
            if stage == "after_stream_update":
                raise RuntimeError("simulated interruption after projection")
        store = self.store(fault_hook=fail)
        with self.assertRaisesRegex(RuntimeError, "simulated interruption"):
            self.append(store)
        reopened = self.store()
        self.assertIsNone(reopened.get_stream("finding:FND-001"))
        self.assertEqual(reopened.read_events("finding:FND-001"), [])

    def test_event_store_retry_recovers_commit_after_acknowledgement_loss(self):
        def fail(stage):
            if stage == "after_commit":
                raise RuntimeError("simulated lost acknowledgement")
        first_attempt = self.store(fault_hook=fail)
        with self.assertRaisesRegex(RuntimeError, "lost acknowledgement"):
            self.append(first_attempt)
        retry = self.append(self.store())
        self.assertTrue(retry["idempotent"])
        self.assertEqual(self.store().get_stream("finding:FND-001")["version"], 1)

    def test_event_store_recovery_rebuilds_stale_projection_from_valid_log(self):
        store = self.store()
        event = self.append(store)
        connection = sqlite3.connect(self.path)
        try:
            connection.execute(
                "UPDATE streams SET state_json = ? WHERE stream_id = ?",
                ('{"status":"CORRUPTED_PROJECTION"}', "finding:FND-001"),
            )
            connection.commit()
        finally:
            connection.close()
        with self.assertRaises(StoreCorruptionError):
            store.verify()
        report = store.recover()
        self.assertEqual(report["projections_rebuilt"], 1)
        self.assertEqual(store.get_stream("finding:FND-001")["state"], {"status": "OPEN"})
        self.assertEqual(store.read_events("finding:FND-001")[0]["event_hash"], event["event_hash"])
        store.verify()

    def test_event_store_fails_closed_on_hash_chain_tampering(self):
        store = self.store()
        self.append(store)
        connection = sqlite3.connect(self.path)
        try:
            connection.execute(
                "UPDATE events SET payload_json = ? WHERE event_id = ?",
                ('{"value":999}', "evt-001"),
            )
            connection.commit()
        finally:
            connection.close()
        with self.assertRaises(StoreCorruptionError):
            store.verify()
        with self.assertRaises(StoreCorruptionError):
            store.recover()

    def test_event_store_fails_closed_on_missing_event_sequence(self):
        store = self.store()
        self.append(store, event="evt-001", expected=0, state={"count": 1})
        self.append(store, event="evt-002", expected=1,
                    payload={"value": 2}, state={"count": 2})
        connection = sqlite3.connect(self.path)
        try:
            connection.execute("PRAGMA foreign_keys = OFF")
            connection.execute("DELETE FROM events WHERE event_id = ?", ("evt-001",))
            connection.commit()
        finally:
            connection.close()
        with self.assertRaises(StoreCorruptionError):
            store.recover()

    def test_event_store_rejects_nonfinite_json(self):
        store = self.store()
        with self.assertRaises(EventStoreError):
            self.append(store, payload={"not_a_number": float("nan")})

    def test_event_store_rejects_non_durable_memory_database(self):
        with self.assertRaises(ValueError):
            SQLiteEventStore(":memory:")

    def test_lifecycle_transition_is_authenticated_and_persisted_atomically(self):
        store = self.store()
        allowed, result = persist_finding_transition(
            store,
            stream_id="finding:FND-001",
            event_id="transition-001",
            current="NEW",
            target="ACKNOWLEDGED",
            actor="ENGINEERING",
            actor_identity={"provider": "github", "user_id": 42},
            authority_resolver=lambda *args: True,
        )
        self.assertTrue(allowed)
        self.assertEqual(result["sequence"], 1)
        snapshot = store.get_stream("finding:FND-001")
        self.assertEqual(snapshot["state"]["status"], "ACKNOWLEDGED")
        self.assertEqual(len(snapshot["state"]["lifecycle_history"]), 1)
        store.verify()

    def test_lifecycle_transition_rejects_unauthenticated_actor_without_persistence(self):
        store = self.store()
        allowed, reason = persist_finding_transition(
            store,
            stream_id="finding:FND-001",
            event_id="transition-unauthenticated",
            current="NEW",
            target="ACKNOWLEDGED",
            actor="ENGINEERING",
        )
        self.assertFalse(allowed)
        self.assertIn("not authenticated", reason)
        self.assertIsNone(store.get_stream("finding:FND-001"))

    def test_lifecycle_transition_retry_is_idempotent_after_lost_acknowledgement(self):
        def fail(stage):
            if stage == "after_commit":
                raise RuntimeError("acknowledgement lost")
        store = self.store(fault_hook=fail)
        args = dict(
            stream_id="finding:FND-001",
            event_id="transition-retry-001",
            current="NEW",
            target="ACKNOWLEDGED",
            actor="ENGINEERING",
            actor_identity={"provider": "github", "user_id": 42},
            authority_resolver=lambda *values: True,
        )
        with self.assertRaisesRegex(RuntimeError, "acknowledgement lost"):
            persist_finding_transition(store, **args)
        allowed, result = persist_finding_transition(self.store(), **args)
        self.assertTrue(allowed)
        self.assertTrue(result["idempotent"])
        self.assertEqual(self.store().get_stream("finding:FND-001")["version"], 1)

    def test_evidence_freshness_recomputation_is_persisted_as_an_event(self):
        root = Path(__file__).resolve().parents[1]
        registry = load_json(root / "fixtures" / "valid" / "registry.json")
        store = self.store()
        updated, event = persist_evidence_freshness(
            registry, store,
            stream_id="evidence-freshness:NCVES-BOOTSTRAP",
            event_id="freshness-001",
            expected_version=0,
        )
        self.assertEqual(event["event_type"], "EVIDENCE_FRESHNESS_RECOMPUTED")
        self.assertEqual(event["state_after"]["evidence_freshness"],
                         {item["id"]: item["freshness_status"] for item in updated["records"]["evidence"]})
        self.assertEqual(store.get_stream("evidence-freshness:NCVES-BOOTSTRAP")["version"], 1)
        store.verify()


    def test_event_store_recovery_rebuilds_malformed_projection_from_verified_log(self):
        store = self.store()
        self.append(store)
        connection = sqlite3.connect(self.path)
        try:
            connection.execute(
                "UPDATE streams SET state_json = ? WHERE stream_id = ?",
                ("{malformed-json", "finding:FND-001"),
            )
            connection.commit()
        finally:
            connection.close()
        with self.assertRaises(StoreCorruptionError):
            store.verify()
        report = store.recover()
        self.assertEqual(report["projections_rebuilt"], 1)
        self.assertEqual(store.get_stream("finding:FND-001")["state"], {"status": "OPEN"})
        store.verify()

    def test_event_store_event_id_is_global_across_streams(self):
        store = self.store()
        self.append(store)
        with self.assertRaises(IdempotencyConflict):
            store.append_event(
                stream_id="finding:FND-002",
                event_id="evt-001",
                event_type="TEST_EVENT",
                payload={"value": 1},
                state_after={"status": "OPEN"},
                expected_version=0,
                initial_state={"status": "NEW"},
            )
        self.assertIsNone(store.get_stream("finding:FND-002"))

    def test_event_store_cli_rejects_missing_database_instead_of_creating_empty_store(self):
        missing = Path(self.temp.name) / "missing.sqlite3"
        error = io.StringIO()
        with redirect_stderr(error):
            result = cli_main(["event-store-verify", "--db", str(missing)])
        self.assertEqual(result, 2)
        self.assertIn("database file does not exist", error.getvalue())
        self.assertFalse(missing.exists())


if __name__ == "__main__":
    unittest.main()
