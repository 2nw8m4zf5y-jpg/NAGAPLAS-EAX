from __future__ import annotations

import hashlib
import io
import json
import os
import subprocess
import sys
import time
from contextlib import redirect_stderr
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3
import tempfile
import threading
import unittest
from unittest import mock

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
        if not self.path.exists():
            return SQLiteEventStore.create_new(self.path, **kwargs)
        return SQLiteEventStore.open_existing(self.path, **kwargs)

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
            connection.execute("DROP TRIGGER events_no_update")
            connection.execute("UPDATE events SET payload_json = ? WHERE event_id = ?", ('{"value":999}', "evt-001"))
            connection.execute("""CREATE TRIGGER events_no_update BEFORE UPDATE ON events
                BEGIN SELECT RAISE(ABORT, 'NCVES event history is immutable'); END""")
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
            connection.execute("DROP TRIGGER events_no_delete")
            connection.execute("DELETE FROM events WHERE event_id = ?", ("evt-001",))
            connection.execute("""CREATE TRIGGER events_no_delete BEFORE DELETE ON events
                BEGIN SELECT RAISE(ABORT, 'NCVES event history is immutable'); END""")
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




    def test_existing_unrecognized_databases_fail_closed_without_mutation(self):
        def prepare_zero(path): path.write_bytes(b"")
        def prepare_arbitrary(path):
            db=sqlite3.connect(path); db.execute("CREATE TABLE unrelated(value TEXT)"); db.commit(); db.close()
        def prepare_missing_tables(path):
            db=sqlite3.connect(path); db.execute("CREATE TABLE unrelated(value TEXT)"); db.execute("PRAGMA application_id = 1313033797"); db.execute("PRAGMA user_version = 1"); db.commit(); db.close()
        def prepare_missing_events(path):
            db=sqlite3.connect(path); db.execute("CREATE TABLE streams(stream_id TEXT PRIMARY KEY, version INTEGER NOT NULL, head_hash TEXT NOT NULL, state_json TEXT NOT NULL, updated_at TEXT NOT NULL)"); db.execute("PRAGMA application_id = 1313033797"); db.execute("PRAGMA user_version = 1"); db.commit(); db.close()
        def prepare_missing_streams(path):
            db=sqlite3.connect(path); db.execute("CREATE TABLE events(stream_id TEXT, sequence INTEGER, event_id TEXT, event_type TEXT, payload_json TEXT, state_after_json TEXT, previous_hash TEXT, event_hash TEXT, created_at TEXT)"); db.execute("PRAGMA application_id = 1313033797"); db.execute("PRAGMA user_version = 1"); db.commit(); db.close()
        def prepare_wrong_app(path):
            db=sqlite3.connect(path); db.execute("CREATE TABLE unrelated(value TEXT)"); db.execute("PRAGMA application_id = 7"); db.commit(); db.close()
        def prepare_wrong_version(path):
            db=sqlite3.connect(path); db.execute("CREATE TABLE unrelated(value TEXT)"); db.execute("PRAGMA application_id = 1313033797"); db.execute("PRAGMA user_version = 99"); db.commit(); db.close()
        def prepare_malformed(path):
            db=sqlite3.connect(path); db.execute("CREATE TABLE streams(wrong TEXT)"); db.execute("CREATE TABLE events(wrong TEXT)"); db.execute("PRAGMA application_id = 1313033797"); db.execute("PRAGMA user_version = 1"); db.commit(); db.close()
        def prepare_uninitialized_looking(path):
            db=sqlite3.connect(path); db.execute("CREATE TABLE streams(stream_id TEXT PRIMARY KEY, version INTEGER NOT NULL, head_hash TEXT NOT NULL, state_json TEXT NOT NULL, updated_at TEXT NOT NULL)"); db.execute("CREATE TABLE events(stream_id TEXT, sequence INTEGER, event_id TEXT, event_type TEXT, payload_json TEXT, state_after_json TEXT, previous_hash TEXT, event_hash TEXT, created_at TEXT)"); db.execute("PRAGMA application_id = 0"); db.execute("PRAGMA user_version = 0"); db.commit(); db.close()
        cases=[("zero-byte",prepare_zero),("arbitrary-sqlite",prepare_arbitrary),
            ("missing-tables",prepare_missing_tables),("missing-events",prepare_missing_events),
            ("missing-streams",prepare_missing_streams),("wrong-application-id",prepare_wrong_app),
            ("unsupported-version",prepare_wrong_version),("malformed-schema",prepare_malformed),
            ("empty-uninitialized",prepare_uninitialized_looking)]
        for label,prepare in cases:
            with self.subTest(database=label):
                path=Path(self.temp.name)/f"{label}.sqlite3"; prepare(path); before=path.read_bytes()
                for command in ("event-store-verify","event-store-recover"):
                    error=io.StringIO()
                    with redirect_stderr(error): result=cli_main([command,"--db",str(path)])
                    self.assertEqual(result,2,(label,command,error.getvalue()))
                    self.assertTrue(error.getvalue().startswith("NCVES_EVENT_STORE_ERROR"))
                    self.assertEqual(path.read_bytes(),before,(label,command,"database mutated"))
        valid=Path(self.temp.name)/"valid-empty.sqlite3"
        created=SQLiteEventStore.create_new(valid)
        self.assertEqual(created.verify(),{"streams_checked":0,"events_checked":0})
        with self.assertRaises(FileExistsError): SQLiteEventStore.create_new(valid)

    def test_append_and_idempotent_retry_reject_corrupt_existing_history(self):
        mutations={
            "payload":("UPDATE events SET payload_json = ? WHERE event_id = ?",('{"value":999}',"evt-001")),
            "event-hash":("UPDATE events SET event_hash = ? WHERE event_id = ?",("f"*64,"evt-001")),
            "previous-hash":("UPDATE events SET previous_hash = ? WHERE event_id = ?",("e"*64,"evt-001")),
            "sequence":("UPDATE events SET sequence = 2 WHERE event_id = ?",("evt-001",)),
            "event-type":("UPDATE events SET event_type = ? WHERE event_id = ?",("ALTERED","evt-001")),
            "event-id":("UPDATE events SET event_id = ? WHERE event_id = ?",("evt-altered","evt-001")),
            "stream-head":("UPDATE streams SET head_hash = ? WHERE stream_id = ?",("d"*64,"finding:FND-001")),
        }
        for label,(sql,args) in mutations.items():
            with self.subTest(tampering=label):
                path=Path(self.temp.name)/f"tamper-{label}.sqlite3"
                store=SQLiteEventStore.create_new(path)
                store.append_event(stream_id="finding:FND-001",event_id="evt-001",event_type="TEST_EVENT",
                    payload={"value":1},state_after={"status":"OPEN"},expected_version=0,initial_state={"status":"NEW"})
                db=sqlite3.connect(path)
                try:
                    db.execute("DROP TRIGGER events_no_update"); db.execute(sql,args)
                    db.execute("""CREATE TRIGGER events_no_update BEFORE UPDATE ON events
                        BEGIN SELECT RAISE(ABORT,'NCVES event history is immutable'); END""")
                    db.commit()
                finally: db.close()
                before=sqlite3.connect(path)
                try:
                    rows_before=before.execute("SELECT stream_id,sequence,event_id,event_type,payload_json,state_after_json,previous_hash,event_hash FROM events").fetchall()
                    streams_before=before.execute("SELECT stream_id,version,head_hash,state_json FROM streams").fetchall()
                finally: before.close()
                opened=SQLiteEventStore.open_existing(path)
                for event in ("evt-001","evt-002"):
                    with self.assertRaises(StoreCorruptionError):
                        opened.append_event(stream_id="finding:FND-001",event_id=event,event_type="TEST_EVENT",
                            payload={"value":1 if event=="evt-001" else 2},
                            state_after={"status":"OPEN" if event=="evt-001" else "NEXT"},
                            expected_version=1,initial_state={"status":"NEW"})
                after=sqlite3.connect(path)
                try:
                    self.assertEqual(after.execute("SELECT stream_id,sequence,event_id,event_type,payload_json,state_after_json,previous_hash,event_hash FROM events").fetchall(),rows_before)
                    self.assertEqual(after.execute("SELECT stream_id,version,head_hash,state_json FROM streams").fetchall(),streams_before)
                finally: after.close()

    @staticmethod
    def _independent_oracle(path):
        prefix=b"NCVES_EVENT_V1\x00"
        db=sqlite3.connect(f"file:{path}?mode=ro",uri=True)
        try:
            streams=db.execute("SELECT stream_id,version,head_hash,state_json FROM streams ORDER BY stream_id").fetchall()
            events=db.execute("SELECT stream_id,sequence,event_id,event_type,payload_json,state_after_json,previous_hash,event_hash,created_at FROM events ORDER BY stream_id,sequence").fetchall()
            by_stream={}
            for row in events: by_stream.setdefault(row[0],[]).append(row)
            assert set(by_stream).issubset({row[0] for row in streams})
            for stream_id,version,head_hash,state_json in streams:
                rows=by_stream.get(stream_id,[])
                previous=hashlib.sha256(b"NCVES_EVENT_STORE_V1_GENESIS").hexdigest()
                last_state=None
                for expected,row in enumerate(rows,1):
                    _,sequence,event_id,event_type,payload_json,state_after_json,previous_hash,event_hash,created_at=row
                    assert sequence==expected and previous_hash==previous
                    envelope={"stream_id":stream_id,"sequence":sequence,"event_id":event_id,
                        "event_type":event_type,"payload":json.loads(payload_json),
                        "state_after":json.loads(state_after_json),"previous_hash":previous_hash,"created_at":created_at}
                    canonical=json.dumps(envelope,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
                    actual=hashlib.sha256(prefix+canonical).hexdigest()
                    assert actual==event_hash
                    previous=actual; last_state=state_after_json
                assert version==len(rows) and head_hash==previous
                if last_state is not None: assert state_json==last_state
                else: assert version==0
            return len(events)
        finally: db.close()

    def test_independent_raw_sqlite_oracle_detects_common_mode_digest_defect(self):
        valid=Path(self.temp.name)/"oracle-valid.sqlite3"
        self.append(SQLiteEventStore.create_new(valid))
        self.assertEqual(self._independent_oracle(valid),1)
        defective_path=Path(self.temp.name)/"oracle-common-mode.sqlite3"
        with mock.patch("ncves.engine.event_store._event_digest",return_value="0"*64):
            defective=SQLiteEventStore.create_new(defective_path)
            defective.append_event(stream_id="finding:FND-001",event_id="evt-001",event_type="TEST_EVENT",
                payload={"value":1},state_after={"status":"OPEN"},expected_version=0,initial_state={"status":"NEW"})
            defective.append_event(stream_id="finding:FND-001",event_id="evt-002",event_type="TEST_EVENT",
                payload={"value":2},state_after={"status":"NEXT"},expected_version=1)
            self.assertEqual(defective.verify()["events_checked"],2)
        with self.assertRaises(AssertionError): self._independent_oracle(defective_path)

    def test_process_termination_recovers_sqlite_wal_and_lost_acknowledgement(self):
        root=Path(__file__).resolve().parents[2]
        script=r'''
import os,sys
from ncves.engine.event_store import SQLiteEventStore
db,stop_stage=sys.argv[1],sys.argv[2]
def terminate(stage):
    if stage==stop_stage: os._exit(73)
store=SQLiteEventStore.open_existing(db,fault_hook=terminate)
store.append_event(stream_id="crash-stream",event_id="crash-event",event_type="CRASH_TEST",
    payload={"v":1},state_after={"status":"COMMITTED"},expected_version=0,initial_state={"status":"EMPTY"})
'''
        for stage in ("after_event_insert","after_stream_update","before_commit","after_commit"):
            with self.subTest(kill_stage=stage):
                path=Path(self.temp.name)/f"crash-{stage}.sqlite3"; SQLiteEventStore.create_new(path)
                result=subprocess.run([sys.executable,"-c",script,str(path),stage],cwd=root,
                    env={**os.environ,"PYTHONPATH":str(root)},capture_output=True,text=True,timeout=15)
                self.assertEqual(result.returncode,73,result.stderr)
                reopened=SQLiteEventStore.open_existing(path); verified=reopened.verify()
                if stage=="after_commit":
                    self.assertEqual(verified["events_checked"],1)
                    retry=reopened.append_event(stream_id="crash-stream",event_id="crash-event",
                        event_type="CRASH_TEST",payload={"v":1},state_after={"status":"COMMITTED"},
                        expected_version=0,initial_state={"status":"EMPTY"})
                    self.assertTrue(retry["idempotent"])
                else: self.assertEqual(verified["events_checked"],0)
                db=sqlite3.connect(path)
                try: self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0],"ok")
                finally: db.close()

    def test_independent_process_writers_conflict_and_busy_timeout_is_bounded(self):
        root=Path(__file__).resolve().parents[2]
        path=Path(self.temp.name)/"process-race.sqlite3"
        seed=SQLiteEventStore.create_new(path)
        seed.append_event(stream_id="race",event_id="seed",event_type="SEED",payload={"v":0},
            state_after={"v":0},expected_version=0,initial_state={"v":0})
        script=r'''
import sys,time
from pathlib import Path
from ncves.engine.event_store import SQLiteEventStore,ConcurrencyConflict,StoreBusyError
db,ready,gate,event_id=sys.argv[1:]
Path(ready).write_text("ready")
deadline=time.monotonic()+10
while not Path(gate).exists():
    if time.monotonic()>deadline: raise SystemExit(4)
    time.sleep(0.005)
try:
    SQLiteEventStore.open_existing(db,busy_timeout_ms=3000).append_event(
        stream_id="race",event_id=event_id,event_type="RACE",
        payload={"event":event_id},state_after={"winner":event_id},expected_version=1)
    print("PASS")
except ConcurrencyConflict: print("CONFLICT")
except StoreBusyError: print("BUSY")
'''
        gate=Path(self.temp.name)/"race-gate"; processes=[]
        for label in ("left","right"):
            ready=Path(self.temp.name)/f"{label}.ready"
            processes.append(subprocess.Popen([sys.executable,"-c",script,str(path),str(ready),str(gate),label],
                cwd=root,env={**os.environ,"PYTHONPATH":str(root)},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True))
        deadline=time.monotonic()+10
        while not all((Path(self.temp.name)/f"{label}.ready").exists() for label in ("left","right")):
            if time.monotonic()>deadline:
                for process in processes: process.kill()
                self.fail("writer subprocesses did not reach the barrier")
            time.sleep(0.01)
        gate.touch()
        results=[process.communicate(timeout=15) for process in processes]
        outcomes=[stdout.strip() for stdout,_ in results]
        self.assertEqual(sorted(outcomes),["CONFLICT","PASS"],results)
        self.assertEqual(SQLiteEventStore.open_existing(path).verify()["events_checked"],2)
        lock=sqlite3.connect(path,timeout=1,isolation_level=None)
        try:
            lock.execute("BEGIN IMMEDIATE")
            busy_script=r'''
import sys
from ncves.engine.event_store import SQLiteEventStore,StoreBusyError
try:
    SQLiteEventStore.open_existing(sys.argv[1],busy_timeout_ms=50).append_event(
        stream_id="race",event_id="busy",event_type="BUSY",payload={},state_after={"v":3},expected_version=2)
except StoreBusyError: print("BUSY")
'''
            busy=subprocess.run([sys.executable,"-c",busy_script,str(path)],cwd=root,
                env={**os.environ,"PYTHONPATH":str(root)},capture_output=True,text=True,timeout=10)
            self.assertEqual(busy.returncode,0,busy.stderr); self.assertEqual(busy.stdout.strip(),"BUSY")
        finally: lock.rollback(); lock.close()
        self.assertEqual(SQLiteEventStore.open_existing(path).verify()["events_checked"],2)

    def test_normal_runtime_path_persists_registry_and_finding_state(self):
        root=Path(__file__).resolve().parents[2]
        fixture=root/"ncves"/"fixtures"/"valid"/"registry.json"
        path=Path(self.temp.name)/"runtime.sqlite3"
        self.assertEqual(cli_main(["event-store-create","--db",str(path)]),0)
        from contextlib import redirect_stdout
        first=io.StringIO()
        with redirect_stdout(first): self.assertEqual(cli_main(["validate",str(fixture),"--event-store",str(path)]),0)
        store=SQLiteEventStore.open_existing(path)
        snapshot=store.get_stream("evidence-freshness:NCVES")
        self.assertEqual(snapshot["version"],1)
        self.assertTrue(snapshot["state"]["evidence_freshness"])
        self.assertIn("NCVES_RUNTIME_PERSISTED",first.getvalue())
        second=io.StringIO()
        with redirect_stdout(second): self.assertEqual(cli_main(["validate",str(fixture),"--event-store",str(path)]),0)
        self.assertIn("idempotent=true",second.getvalue())
        self.assertEqual(store.get_stream("evidence-freshness:NCVES")["version"],1)
        store.verify()
        from ncves.engine.runtime import NCVESRuntimeService
        runtime=NCVESRuntimeService(store)
        allowed,event=runtime.transition_finding(stream_id="finding:FND-RUNTIME-001",
            event_id="runtime-transition-001",current="NEW",target="ACKNOWLEDGED",actor="ENGINEERING",
            actor_identity={"provider":"github","user_id":42},authority_resolver=lambda *args:True)
        self.assertTrue(allowed); self.assertEqual(event["event_type"],"FINDING_TRANSITION")
        self.assertEqual(store.get_stream("finding:FND-RUNTIME-001")["version"],1)
        store.verify()

if __name__ == "__main__":
    unittest.main()
