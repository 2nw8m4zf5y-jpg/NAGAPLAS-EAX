"""Regression tests for NCVES-AUD-DEF-001 lifecycle concurrency and crash recovery."""
from __future__ import annotations

import multiprocessing
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from ncves.engine import lifecycle_atomic
from ncves.engine.lifecycle import append_finding_event, replay_finding_events

TEST_ID = "NCVES-AUD-DEF-001"
SOURCE_SHA = "a" * 40


def make_request(root: Path, suffix: str):
    event = {
        "event_id": "event-" + suffix,
        "test_id": TEST_ID,
        "finding_id": "NCVES-AUD-DEF-001",
        "from_state": "NEW",
        "to_state": "ACKNOWLEDGED",
        "actor": "ENGINEERING",
        "source_blob_sha": SOURCE_SHA,
        "evidence_path": "evidence/" + suffix + ".json",
        "evidence_class": "SYNTHETIC_TEST_HARNESS_ONLY",
        "scenario_variant": "concurrency",
    }
    import json
    evidence = json.dumps({
        "test_id": TEST_ID,
        "finding_id": event["finding_id"],
        "source_blob_sha": SOURCE_SHA,
        "evidence_class": event["evidence_class"],
        "scenario_variant": event["scenario_variant"],
        "attempt": suffix,
    }, sort_keys=True, separators=(",", ":")).encode()
    return event, evidence


def process_append(root_text: str, suffix: str, start, output):
    root = Path(root_text)
    event, evidence = make_request(root, suffix)
    start.wait()
    result = append_finding_event(
        root / "events.jsonl", event, evidence, TEST_ID, SOURCE_SHA, "NEW", True
    )
    output.put(result)


class LifecycleAtomicTests(unittest.TestCase):
    def test_two_threads_cannot_commit_conflicting_transitions(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            start = threading.Barrier(2)
            results = []
            result_lock = threading.Lock()

            def worker(suffix):
                event, evidence = make_request(root, suffix)
                start.wait()
                result = append_finding_event(
                    root / "events.jsonl", event, evidence, TEST_ID, SOURCE_SHA, "NEW", True
                )
                with result_lock:
                    results.append(result)

            threads = [threading.Thread(target=worker, args=(name,)) for name in ("a", "b")]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(10)
            self.assertTrue(all(not thread.is_alive() for thread in threads))
            self.assertEqual([x["decision"] for x in results].count("PASS"), 1, results)
            self.assertEqual([x["decision"] for x in results].count("FAIL"), 1, results)
            replay = replay_finding_events(root / "events.jsonl", TEST_ID, SOURCE_SHA, "NEW")
            self.assertEqual(replay["decision"], "PASS", replay)
            self.assertEqual(replay["event_count"], 1)

    def test_two_processes_cannot_commit_conflicting_transitions(self):
        with tempfile.TemporaryDirectory() as temp:
            ctx = multiprocessing.get_context("spawn")
            start = ctx.Event()
            output = ctx.Queue()
            processes = [
                ctx.Process(target=process_append, args=(temp, name, start, output))
                for name in ("proc-a", "proc-b")
            ]
            for process in processes:
                process.start()
            start.set()
            for process in processes:
                process.join(15)
            self.assertTrue(all(process.exitcode == 0 for process in processes))
            results = [output.get(timeout=3), output.get(timeout=3)]
            self.assertEqual([x["decision"] for x in results].count("PASS"), 1, results)
            self.assertEqual([x["decision"] for x in results].count("FAIL"), 1, results)
            replay = replay_finding_events(Path(temp) / "events.jsonl", TEST_ID, SOURCE_SHA, "NEW")
            self.assertEqual(replay["decision"], "PASS", replay)
            self.assertEqual(replay["event_count"], 1)

    def test_retry_recovers_matching_orphan_evidence_after_precommit_crash(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            event, evidence = make_request(root, "recovery")
            real_replace = lifecycle_atomic.os.replace
            calls = {"count": 0}

            def crash_once(source, target):
                calls["count"] += 1
                if calls["count"] == 1:
                    raise OSError("simulated process interruption before event-log commit")
                return real_replace(source, target)

            with patch.object(lifecycle_atomic.os, "replace", side_effect=crash_once):
                first = append_finding_event(
                    root / "events.jsonl", event, evidence, TEST_ID, SOURCE_SHA, "NEW", True
                )
            self.assertEqual(first["decision"], "FAIL", first)
            self.assertTrue((root / event["evidence_path"]).exists())
            self.assertFalse((root / "events.jsonl").exists())

            second = append_finding_event(
                root / "events.jsonl", event, evidence, TEST_ID, SOURCE_SHA, "NEW", True
            )
            self.assertEqual(second["decision"], "PASS", second)
            replay = replay_finding_events(root / "events.jsonl", TEST_ID, SOURCE_SHA, "NEW")
            self.assertEqual(replay["decision"], "PASS", replay)
            self.assertEqual(replay["event_count"], 1)

    def test_same_event_id_and_same_payload_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            event, evidence = make_request(root, "same")
            first = append_finding_event(
                root / "events.jsonl", event, evidence, TEST_ID, SOURCE_SHA, "NEW", True
            )
            second = append_finding_event(
                root / "events.jsonl", event, evidence, TEST_ID, SOURCE_SHA, "NEW", True
            )
            self.assertEqual(first["decision"], "PASS", first)
            self.assertEqual(second["decision"], "PASS", second)
            self.assertTrue(second["idempotent_replay"])
            replay = replay_finding_events(root / "events.jsonl", TEST_ID, SOURCE_SHA, "NEW")
            self.assertEqual(replay["event_count"], 1)


if __name__ == "__main__":
    unittest.main()
