import hashlib
import json
import multiprocessing
import os
import queue
import shutil
import sqlite3
import tempfile
import unittest

from ncgs_sqlite_witness_store import (
    EventIdConflict,
    SQLiteWitnessStore,
    StaleWitnessHead,
    WitnessIntegrityError,
    WitnessStoreError,
)


STREAM = "NAGAPLAS-CGF-001@0.3.2"


def make_event(event_id, sequence, previous_hash):
    event_hash = hashlib.sha256(
        f"sqlite-witness:{event_id}:{sequence}:{previous_hash}".encode("utf-8")
    ).hexdigest()
    value = {
        "event_id": event_id,
        "sequence": sequence,
        "previous_event_hash": previous_hash,
        "event_hash": event_hash,
    }
    raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return raw, value


def _concurrent_append_worker(path, stream_id, raw_event, barrier, result_queue):
    store = SQLiteWitnessStore(path, stream_id)
    try:
        barrier.wait(timeout=15)
        receipt = store.append(raw_event, 0, None)
        result_queue.put(("accepted", receipt.sequence))
    except StaleWitnessHead:
        result_queue.put(("stale", None))
    except Exception as exc:
        result_queue.put(("error", type(exc).__name__ + ":" + str(exc)))
    finally:
        store.close()


def _crash_append_worker(path, stream_id, raw_event, crash_stage, exit_code):
    store = SQLiteWitnessStore(path, stream_id)
    def hook(stage):
        if stage == crash_stage:
            os._exit(exit_code)
    store._fault_hook = hook
    store.append(raw_event, 0, None)
    os._exit(0)


class SQLiteWitnessStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp.name, "witness.sqlite")
        self.store = SQLiteWitnessStore(self.path, STREAM)

    def tearDown(self):
        try:
            self.store.close()
        except Exception:
            pass
        self.temp.cleanup()

    def append_genesis(self, store=None, event_id="evt-1"):
        store = store or self.store
        raw, _ = make_event(event_id, 1, None)
        receipt = store.append(raw, 0, None)
        return raw, receipt

    def test_initial_store_has_empty_genesis_head(self):
        self.assertEqual(self.store.head, (0, None))
        self.assertEqual(self.store.events, ())

    def test_append_and_reopen_preserves_exact_raw_bytes(self):
        first, one = self.append_genesis()
        self.store.close()
        self.store = SQLiteWitnessStore(self.path, STREAM)
        self.assertEqual(self.store.head, (1, one.event_hash))
        self.assertEqual(self.store.events, (first,))

    def test_next_event_advances_sequence_and_hash_head(self):
        _, one = self.append_genesis()
        second, two = make_event("evt-2", 2, one.event_hash)
        receipt = self.store.append(second, 1, one.event_hash)
        self.assertEqual(receipt.event_hash, two["event_hash"])
        self.assertEqual(self.store.head, (2, two["event_hash"]))

    def test_exact_retry_returns_original_receipt_after_head_advanced(self):
        raw, first = self.append_genesis()
        retry = self.store.append(raw, 0, None)
        self.assertEqual(first, retry)
        self.assertEqual(self.store.head, (1, first.event_hash))

    def test_event_id_reuse_with_different_bytes_is_rejected(self):
        raw, _ = self.append_genesis()
        altered = raw + b" "
        with self.assertRaises(EventIdConflict):
            self.store.append(altered, 0, None)

    def test_stale_expected_head_is_rejected(self):
        self.append_genesis()
        raw, _ = make_event("evt-2", 1, None)
        with self.assertRaises(StaleWitnessHead):
            self.store.append(raw, 0, None)

    def test_sequence_gap_is_rejected_without_mutation(self):
        raw, _ = make_event("evt-2", 2, None)
        with self.assertRaises(WitnessStoreError):
            self.store.append(raw, 0, None)
        self.assertEqual(self.store.head, (0, None))
        self.assertEqual(self.store.events, ())

    def test_wrong_previous_hash_is_rejected_without_mutation(self):
        raw, _ = make_event("evt-1", 1, "wrong")
        with self.assertRaises(WitnessStoreError):
            self.store.append(raw, 0, None)
        self.assertEqual(self.store.head, (0, None))

    def test_duplicate_json_keys_are_rejected(self):
        raw = b'{"event_id":"evt-1","event_id":"evt-x","sequence":1,"previous_event_hash":null,"event_hash":"x"}'
        with self.assertRaises(WitnessStoreError):
            self.store.append(raw, 0, None)

    def test_non_bytes_event_is_rejected(self):
        with self.assertRaises(WitnessStoreError):
            self.store.append("not-bytes", 0, None)

    def test_event_update_and_delete_are_blocked_by_triggers(self):
        self.append_genesis()
        with self.assertRaises(sqlite3.IntegrityError):
            self.store._connection.execute(
                "UPDATE witness_events SET raw_event=? WHERE sequence=1",(b"tamper",)
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.store._connection.execute("DELETE FROM witness_events WHERE sequence=1")

    def test_event_tampering_after_trigger_bypass_fails_verification(self):
        self.append_genesis()
        self.store._connection.execute("DROP TRIGGER witness_events_no_update")
        self.store._connection.execute(
            "UPDATE witness_events SET raw_event=? WHERE sequence=1",(b"tamper",)
        )
        with self.assertRaises(WitnessStoreError):
            self.store.verify()

    def test_metadata_head_tampering_fails_verification(self):
        self.append_genesis()
        self.store._connection.execute(
            "UPDATE witness_meta SET head_hash=? WHERE singleton=1",("forged",)
        )
        with self.assertRaises(WitnessIntegrityError):
            self.store.verify()

    def test_external_anchor_detects_consistent_database_rollback(self):
        _, first = self.append_genesis()
        self.store.close()
        backup = self.path + ".backup"
        with sqlite3.connect(self.path) as source, sqlite3.connect(backup) as destination:
            source.backup(destination)
        self.store = SQLiteWitnessStore(self.path, STREAM)
        second_raw, second_event = make_event("evt-2", 2, first.event_hash)
        self.store.append(second_raw, 1, first.event_hash)
        self.store.close()
        # A database-file restore must not reuse WAL/SHM sidecars from the newer image.
        for suffix in ("-wal", "-shm"):
            sidecar = self.path + suffix
            if os.path.exists(sidecar):
                os.remove(sidecar)
        os.replace(backup, self.path)
        self.store = SQLiteWitnessStore(self.path, STREAM)
        with self.assertRaises(WitnessIntegrityError):
            self.store.verify_anchor(2, second_event["event_hash"])

    def test_wrong_stream_identity_on_reopen_is_rejected(self):
        self.append_genesis()
        self.store.close()
        with self.assertRaises(WitnessIntegrityError):
            SQLiteWitnessStore(self.path, "OTHER-CONTRACT")

    def test_process_crash_after_event_insert_rolls_back_transaction(self):
        raw, _ = make_event("evt-1", 1, None)
        ctx = multiprocessing.get_context("spawn")
        process = ctx.Process(
            target=_crash_append_worker,
            args=(self.path, STREAM, raw, "after_event_insert", 71),
        )
        process.start()
        process.join(20)
        if process.is_alive():
            process.terminate()
            process.join()
            self.fail("crash worker did not terminate")
        self.assertEqual(process.exitcode, 71)
        self.store.close()
        self.store = SQLiteWitnessStore(self.path, STREAM)
        self.assertEqual(self.store.head, (0, None))
        self.assertEqual(self.store.events, ())

    def test_process_crash_after_meta_update_before_commit_rolls_back_both(self):
        raw, _ = make_event("evt-1", 1, None)
        ctx = multiprocessing.get_context("spawn")
        process = ctx.Process(
            target=_crash_append_worker,
            args=(self.path, STREAM, raw, "after_meta_update", 72),
        )
        process.start()
        process.join(20)
        if process.is_alive():
            process.terminate()
            process.join()
            self.fail("crash worker did not terminate")
        self.assertEqual(process.exitcode, 72)
        self.store.close()
        self.store = SQLiteWitnessStore(self.path, STREAM)
        self.assertEqual(self.store.head, (0, None))
        self.assertEqual(self.store.events, ())

    def test_process_crash_after_commit_retry_returns_existing_receipt(self):
        raw, expected = make_event("evt-1", 1, None)
        ctx = multiprocessing.get_context("spawn")
        process = ctx.Process(
            target=_crash_append_worker,
            args=(self.path, STREAM, raw, "after_commit", 73),
        )
        process.start()
        process.join(20)
        if process.is_alive():
            process.terminate()
            process.join()
            self.fail("crash worker did not terminate")
        self.assertEqual(process.exitcode, 73)
        receipt = self.store.append(raw, 0, None)
        self.assertEqual(receipt.event_hash, expected["event_hash"])
        self.assertEqual(self.store.head, (1, expected["event_hash"]))

    def test_two_processes_competing_for_same_head_have_one_winner(self):
        first, _ = make_event("evt-a", 1, None)
        second, _ = make_event("evt-b", 1, None)
        ctx = multiprocessing.get_context("spawn")
        barrier = ctx.Barrier(2)
        result_queue = ctx.Queue()
        processes = [
            ctx.Process(target=_concurrent_append_worker,
                        args=(self.path, STREAM, first, barrier, result_queue)),
            ctx.Process(target=_concurrent_append_worker,
                        args=(self.path, STREAM, second, barrier, result_queue)),
        ]
        for process in processes:
            process.start()
        results = [result_queue.get(timeout=25), result_queue.get(timeout=25)]
        for process in processes:
            process.join(25)
            if process.is_alive():
                process.terminate()
                process.join()
                self.fail("concurrent writer process did not terminate")
            self.assertEqual(process.exitcode, 0)
        self.assertEqual(sorted(x[0] for x in results), ["accepted", "stale"])
        self.assertEqual(self.store.head[0], 1)
        self.assertEqual(len(self.store.events), 1)
        result_queue.close()

    def test_external_anchor_accepts_current_head(self):
        _, receipt = self.append_genesis()
        self.store.verify_anchor(1, receipt.event_hash)

    def test_lookup_event_returns_receipt_bound_to_exact_record(self):
        _, receipt = self.append_genesis()
        self.assertEqual(self.store.lookup_event("evt-1"), receipt)
        self.assertIsNone(self.store.lookup_event("missing"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
