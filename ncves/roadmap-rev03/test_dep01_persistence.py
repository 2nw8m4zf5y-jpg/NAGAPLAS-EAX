"""Adversarial and cross-process tests for the NCVES dependency snapshot store."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from ncves.engine.dependency_store import read_snapshot, write_snapshot

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


def sample_records():
    return [
        {"relation_id": "edge-a-b", "source": {"node_id": "A"}, "target": {"node_id": "B"}, "strict_prerequisite": True},
        {"relation_id": "edge-b-a", "source": {"node_id": "B"}, "target": {"node_id": "A"}, "strict_prerequisite": True},
    ]


class DependencySnapshotStoreTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="ncves-dependency-store-")
        self.root = Path(self.temporary.name)
        self.database = self.root / "dependency-graph.sqlite3"
        self.graph_id = "NCVES-RM-DEP-01:test-graph"

    def tearDown(self):
        self.temporary.cleanup()

    def _run(self, *arguments):
        return subprocess.run(
            [sys.executable, "-m", "ncves.engine.dependency_store", *arguments],
            cwd=REPOSITORY_ROOT,
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )

    def test_writer_process_terminates_before_distinct_reader_reloads_exact_records(self):
        input_path = self.root / "writer-input.json"
        input_path.write_text(
            json.dumps({"graph_id": self.graph_id, "records": sample_records()}, ensure_ascii=False),
            encoding="utf-8",
        )
        writer = self._run("write", "--db", str(self.database), "--input", str(input_path))
        self.assertEqual(writer.returncode, 0, writer.stderr)
        writer_result = json.loads(writer.stdout)
        self.assertTrue(self.database.is_file())

        # subprocess.run has returned: the writer process has terminated before this reader starts.
        reader = self._run("read", "--db", str(self.database), "--graph-id", self.graph_id)
        self.assertEqual(reader.returncode, 0, reader.stderr)
        reader_result = json.loads(reader.stdout)
        self.assertNotEqual(writer_result["writer_pid"], reader_result["reader_pid"])
        self.assertEqual(reader_result["records"], sample_records())
        self.assertEqual(reader_result["record_count"], 2)
        self.assertEqual(
            reader_result["payload_sha256"],
            hashlib.sha256(
                json.dumps(
                    {"graph_id": self.graph_id, "records": sample_records(), "schema_version": 1},
                    ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                ).encode("utf-8")
            ).hexdigest(),
        )

    def test_exact_duplicate_write_is_idempotent(self):
        first = write_snapshot(self.database, self.graph_id, sample_records())
        second = write_snapshot(self.database, self.graph_id, sample_records())
        self.assertTrue(first["created"])
        self.assertFalse(second["created"])
        self.assertEqual(read_snapshot(self.database, self.graph_id)["records"], sample_records())

    def test_conflicting_rewrite_of_existing_graph_identity_is_rejected(self):
        write_snapshot(self.database, self.graph_id, sample_records())
        changed = sample_records()
        changed[0]["rationale"] = "changed"
        with self.assertRaisesRegex(ValueError, "identity is immutable"):
            write_snapshot(self.database, self.graph_id, changed)

    def test_tampered_payload_is_rejected_on_reload(self):
        write_snapshot(self.database, self.graph_id, sample_records())
        connection = sqlite3.connect(self.database)
        try:
            connection.execute(
                "UPDATE dependency_snapshots SET payload = ? WHERE graph_id = ?",
                (sqlite3.Binary(b'{"tampered":true}'), self.graph_id),
            )
            connection.commit()
        finally:
            connection.close()
        with self.assertRaisesRegex(ValueError, "payload SHA-256 mismatch"):
            read_snapshot(self.database, self.graph_id)

    def test_duplicate_record_identity_is_rejected(self):
        records = sample_records()
        records.append(dict(records[0]))
        with self.assertRaisesRegex(ValueError, "duplicate record identities"):
            write_snapshot(self.database, self.graph_id, records)

    def test_unsupported_schema_version_is_rejected(self):
        write_snapshot(self.database, self.graph_id, sample_records())
        connection = sqlite3.connect(self.database)
        try:
            connection.execute("PRAGMA user_version = 99")
            connection.commit()
        finally:
            connection.close()
        with self.assertRaisesRegex(ValueError, "unsupported dependency snapshot database schema"):
            read_snapshot(self.database, self.graph_id)


if __name__ == "__main__":
    unittest.main()
