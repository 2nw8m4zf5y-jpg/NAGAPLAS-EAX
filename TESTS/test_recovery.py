from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from test_issue_handoff import ProtocolFixture, transition
from recovery import recover_exchange


class RecoveryCheckpointTests(ProtocolFixture):
    def git(self, root: Path, *args: str) -> bytes:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(
            result.returncode, 0,
            result.stderr.decode("utf-8", errors="replace"),
        )
        return result.stdout

    def commit(self, root: Path, message: str) -> str:
        self.git(root, "add", "-A")
        self.git(root, "commit", "-m", message)
        return self.git(root, "rev-parse", "HEAD").decode().strip()

    def checkpointed_repo(self, root: Path):
        directory = self.make_repo(root)
        (root / "GOVERNANCE").mkdir(exist_ok=True)
        self.git(root, "init", "-q")
        self.git(root, "config", "user.name", "EAX Recovery Test")
        self.git(root, "config", "user.email", "eax-recovery-test@example.invalid")

        files = []
        for path in sorted(p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts):
            rel = path.relative_to(root).as_posix()
            files.append({"path": rel, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        manifest = {"schema_version": "1.0.0", "files": files}
        manifest_bytes = (json.dumps(manifest, sort_keys=True, separators=(",", ":")) + "\n").encode()
        (root / "GOVERNANCE" / "MANIFEST.json").write_bytes(manifest_bytes)
        verified_commit = self.commit(root, "test: create verified baseline and manifest")

        checkpoint = {
            "schema_version": "1.0.0",
            "verified_commit_sha": verified_commit,
            "manifest_path": "GOVERNANCE/MANIFEST.json",
            "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
            "verification": {
                "workflow_run_id": "fixture-run-001",
                "workflow_url": "https://example.invalid/fixture-run-001",
                "head_sha": verified_commit,
                "conclusion": "SUCCESS",
            },
        }
        (root / "GOVERNANCE" / "CHECKPOINT.json").write_text(
            json.dumps(checkpoint, sort_keys=True) + "\n", encoding="utf-8"
        )
        checkpoint_commit = self.commit(root, "test: anchor checkpoint to verified baseline")
        return directory, verified_commit, checkpoint_commit

    def manifest_bytes_for(self, root: Path) -> bytes:
        protected = (
            "CORE/", "SCHEMAS/", "PROTOCOL/", "ORCHESTRATOR/", "REGISTRIES/",
            "EXCHANGE/", "GOVERNANCE/", "TESTS/", ".github/workflows/",
        )
        files = []
        for path in sorted(p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts):
            rel = path.relative_to(root).as_posix()
            if rel == "GOVERNANCE/MANIFEST.json" or not (
                rel.startswith(protected) or rel == "requirements-ci.txt"
            ):
                continue
            files.append({"path": rel, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        manifest = {"schema_version": "1.0.0", "files": files}
        return (json.dumps(manifest, sort_keys=True, separators=(",", ":")) + "\\n").encode()

    def test_checkpoint_recovers_valid_post_checkpoint_issue_events(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory, verified_commit, checkpoint_commit = self.checkpointed_repo(root)
            event = transition("EAX-TRANS-RECOVERY-001", 1, "OPEN", "DISPUTED")
            self.add_transition(directory, event, "RECOVERY-001")
            self.commit(root, "test: append post-checkpoint ISSUE event")

            result = recover_exchange(root)
            self.assertEqual(result["status"], "RECOVERED", result)
            self.assertEqual(result["verified_commit_sha"], verified_commit)
            self.assertEqual(result["checkpoint_commit_sha"], checkpoint_commit)
            self.assertEqual(
                result["derived_state"]["issues"]["EAX-ISSUE-PROTOCOL-001"],
                "DISPUTED",
            )
            self.assertIn(
                "EXCHANGE/ISSUES/EAX-DOC-TRANS-RECOVERY-001.md",
                result["post_checkpoint_additions"],
            )

    def test_corrupted_post_checkpoint_event_is_registered_and_blocked(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory, _, _ = self.checkpointed_repo(root)
            event = transition("EAX-TRANS-RECOVERY-002", 1, "OPEN", "DISPUTED")
            self.add_transition(directory, event, "RECOVERY-002")
            self.commit(root, "test: append ISSUE event")
            metadata_path = directory / "EAX-DOC-TRANS-RECOVERY-002.meta.json"
            metadata_path.write_text("{corrupted", encoding="utf-8")
            self.commit(root, "test: record corrupted event metadata")

            result = recover_exchange(root)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("invalid UTF-8 JSON" in item for item in result["discrepancies"]))

    def test_rewriting_a_verified_baseline_file_blocks_recovery(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.checkpointed_repo(root)
            schema_path = root / "SCHEMAS" / "issue-transition.schema.json"
            schema_path.write_bytes(schema_path.read_bytes() + b"\n")
            self.commit(root, "test: tamper with verified baseline schema")

            result = recover_exchange(root)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("not append-only/allowed" in item for item in result["discrepancies"]))

    def test_manifest_hash_mismatch_blocks_recovery(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _, _, _ = self.checkpointed_repo(root)
            manifest_path = root / "GOVERNANCE" / "MANIFEST.json"
            manifest_path.write_bytes(manifest_path.read_bytes() + b" ")
            self.commit(root, "test: alter manifest after checkpoint")

            result = recover_exchange(root)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("not append-only/allowed" in item for item in result["discrepancies"]))

    def test_new_immutable_checkpoint_supersedes_an_older_baseline(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _, first_verified, _ = self.checkpointed_repo(root)

            # A new baseline may change protected files, but it must carry a
            # fresh complete manifest and a new checkpoint in the next commit.
            schema_path = root / "SCHEMAS" / "issue-transition.schema.json"
            schema_path.write_bytes(schema_path.read_bytes() + b"\\n")
            manifest_bytes = self.manifest_bytes_for(root)
            (root / "GOVERNANCE" / "MANIFEST.json").write_bytes(manifest_bytes)
            second_verified = self.commit(root, "test: create second verified baseline")
            candidate = recover_exchange(root, allow_baseline_candidate=True)
            self.assertEqual(candidate["status"], "BASELINE_CANDIDATE", candidate)
            self.assertEqual(candidate["head_commit_sha"], second_verified)

            checkpoint_path = root / "GOVERNANCE" / "CHECKPOINTS" / f"{second_verified}.json"
            checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
            checkpoint = {
                "schema_version": "1.0.0",
                "verified_commit_sha": second_verified,
                "manifest_path": "GOVERNANCE/MANIFEST.json",
                "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
                "verification": {
                    "workflow_run_id": "fixture-run-002",
                    "workflow_url": "https://example.invalid/fixture-run-002",
                    "head_sha": second_verified,
                    "conclusion": "SUCCESS",
                },
            }
            checkpoint_path.write_text(json.dumps(checkpoint, sort_keys=True) + "\\n", encoding="utf-8")
            self.commit(root, "test: append second immutable checkpoint")

            result = recover_exchange(root)
            self.assertEqual(result["status"], "RECOVERED", result)
            self.assertEqual(result["verified_commit_sha"], second_verified)
            self.assertNotEqual(result["verified_commit_sha"], first_verified)
            self.assertEqual(result["checkpoint_path"], f"GOVERNANCE/CHECKPOINTS/{second_verified}.json")

    def test_untracked_python_bytecode_does_not_block_recovery(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _, _, _ = self.checkpointed_repo(root)
            cache = root / "ORCHESTRATOR" / "__pycache__"
            cache.mkdir(parents=True)
            (cache / "ephemeral.cpython-312.pyc").write_bytes(b"cache")
            result = recover_exchange(root)
            self.assertEqual(result["status"], "RECOVERED", result)

    def test_missing_checkpoint_is_blocked_not_guessed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            self.git(root, "init", "-q")
            self.git(root, "config", "user.name", "EAX Recovery Test")
            self.git(root, "config", "user.email", "eax-recovery-test@example.invalid")
            self.commit(root, "test: baseline without checkpoint")

            result = recover_exchange(root)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("checkpoint or Git HEAD unavailable" in item for item in result["discrepancies"]))


if __name__ == "__main__":
    unittest.main()
