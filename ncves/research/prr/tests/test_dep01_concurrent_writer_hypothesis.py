from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from ncves.engine.dependency_store import read_snapshot

REPOSITORY_ROOT = Path(__file__).resolve().parents[4]


class DependencyStoreConcurrentWriterHypothesisTests(unittest.TestCase):
    def test_two_independent_processes_commit_distinct_graphs_without_lost_writes(self):
        # New experiment: prior DEP-01 tests covered sequential writer termination/reload,
        # but not simultaneous writers contending for the same SQLite database.
        for round_number in range(10):
            with self.subTest(round=round_number), tempfile.TemporaryDirectory(prefix="ncves-dep01-concurrent-") as tmp:
                root = Path(tmp)
                database = root / "shared.sqlite3"
                processes = []
                expected = {}
                for writer_number in (1, 2):
                    graph_id = f"NCVES-RM-DEP-01:concurrent:{round_number}:{writer_number}"
                    records = [{
                        "relation_id": f"edge-{round_number}-{writer_number}",
                        "source": {"node_id": f"S{writer_number}"},
                        "target": {"node_id": f"T{writer_number}"},
                        "strict_prerequisite": True,
                        "writer": writer_number,
                    }]
                    input_path = root / f"writer-{writer_number}.json"
                    input_path.write_text(json.dumps({"graph_id": graph_id, "records": records}), encoding="utf-8")
                    expected[graph_id] = records
                    processes.append(subprocess.Popen(
                        [sys.executable, "-m", "ncves.engine.dependency_store",
                         "write", "--db", str(database), "--input", str(input_path)],
                        cwd=REPOSITORY_ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                    ))
                outcomes = [process.communicate(timeout=20) for process in processes]
                for process, (stdout, stderr) in zip(processes, outcomes):
                    self.assertEqual(process.returncode, 0, f"writer failed: {stderr}; stdout={stdout}")
                    result = json.loads(stdout)
                    self.assertTrue(result["created"])
                for graph_id, records in expected.items():
                    observed = read_snapshot(database, graph_id)
                    self.assertEqual(observed["records"], records)
                    self.assertEqual(observed["record_count"], 1)


if __name__ == "__main__":
    unittest.main()
