"""Cross-process regression tests for append-only finding lifecycle serialization."""
from __future__ import annotations

import json
import multiprocessing
import tempfile
import unittest
from pathlib import Path

from ncves.engine.lifecycle import append_finding_event, replay_finding_events

TEST_ID = "NCVES-SYNTHETIC-LIFECYCLE-RACE"
SOURCE_SHA = "a" * 40


def _append_from_process(root: str, index: int, barrier, output) -> None:
    store = Path(root) / "finding.jsonl"
    evidence = {
        "test_id": TEST_ID,
        "source_blob_sha": SOURCE_SHA,
        "finding_id": "NCVES-AUD-DEF-001-SYNTHETIC",
        "evidence_class": "SYNTHETIC_TEST_HARNESS_ONLY",
        "scenario_variant": "concurrent-same-transition",
        "writer": index,
    }
    evidence_bytes = json.dumps(evidence, sort_keys=True, separators=(",", ":")).encode()
    event = {
        "event_id": f"synthetic-event-{index}",
        "test_id": TEST_ID,
        "source_blob_sha": SOURCE_SHA,
        "finding_id": evidence["finding_id"],
        "from_state": "NEW",
        "to_state": "ACKNOWLEDGED",
        "actor": "ENGINEERING",
        "evidence_path": f"evidence-{index}.json",
        "evidence_class": "SYNTHETIC_TEST_HARNESS_ONLY",
        "scenario_variant": "concurrent-same-transition",
    }
    barrier.wait(timeout=10)
    result = append_finding_event(
        store, event, evidence_bytes, TEST_ID, SOURCE_SHA, "NEW", test_harness=True
    )
    output.put(result)


class FindingLifecycleConcurrencyTests(unittest.TestCase):
    def test_two_processes_cannot_append_the_same_transition_twice(self):
        # Linux CI uses fork so both children execute the same checked-out source.
        # The test is intentionally process-based: a thread lock alone is insufficient.
        if "fork" not in multiprocessing.get_all_start_methods():
            self.skipTest("POSIX process-lock test requires fork; run on Linux CI")
        context = multiprocessing.get_context("fork")
        for iteration in range(10):
            with self.subTest(iteration=iteration), tempfile.TemporaryDirectory() as directory:
                barrier = context.Barrier(2)
                output = context.Queue()
                processes = [
                    context.Process(
                        target=_append_from_process,
                        args=(directory, index, barrier, output),
                    )
                    for index in range(2)
                ]
                for process in processes:
                    process.start()
                for process in processes:
                    process.join(15)
                    self.assertEqual(process.exitcode, 0)
                results = [output.get(timeout=3), output.get(timeout=3)]
                decisions = sorted(item["decision"] for item in results)
                self.assertEqual(decisions, ["CONFLICT", "PASS"])
                replay = replay_finding_events(
                    Path(directory) / "finding.jsonl", TEST_ID, SOURCE_SHA, "NEW"
                )
                self.assertEqual(replay["decision"], "PASS")
                self.assertEqual(replay["event_count"], 1)
                self.assertEqual(replay["current_state"], "ACKNOWLEDGED")
                self.assertTrue(replay["readback_verified"])
                self.assertTrue((Path(directory) / "finding.jsonl.lock").exists())


if __name__ == "__main__":
    unittest.main()
