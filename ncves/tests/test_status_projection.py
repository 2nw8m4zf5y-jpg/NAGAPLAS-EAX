"""Tests for fail-closed evidence-derived Level-4 status projection."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "roadmap-rev03" / "status_projection.py"
SPEC = importlib.util.spec_from_file_location("ncves_status_projection", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


class StatusProjectionTests(unittest.TestCase):
    def make_archive(self, folder: Path):
        source_sha = "a" * 40
        manifest_sha = "b" * 40
        register_sha = "c" * 40
        host_run = "123456789"
        members = {}
        evidence = {}
        fixtures = {}
        tests = []
        results = []
        for i in range(3):
            test_id = f"TEST-{i+1:03d}"
            evidence_path = f"ncves/roadmap-rev03/generated-preflight/functional-evidence/{test_id}.json"
            fixture_path = f"fixtures/concrete/{test_id}.json"
            evidence_bytes = canonical({"test_id": test_id, "observation": "synthetic"})
            fixture_bytes = canonical({"test_id": test_id, "input": i})
            evidence[evidence_path] = evidence_bytes
            fixtures[fixture_path] = fixture_bytes
            digest = hashlib.sha256(evidence_bytes).hexdigest()
            fixture_digest = hashlib.sha256(fixture_bytes).hexdigest()
            tests.append({
                "test_id": test_id, "requirement_id": f"REQ-{i+1}",
                "evidence_path": evidence_path, "evidence_sha256": digest,
                "execution_class": "SUT_EXECUTED",
                "execution_scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY" if i == 1 else None,
                "functional_disposition": "BLOCKED" if i == 2 else "EXECUTED_PENDING_INDEPENDENT_ORACLE",
                "fixture_reference": fixture_path, "fixture_file_sha256": fixture_digest,
                "oracle_status": "ENGINEERING_REFERENCE_EXECUTED" if i == 2 else "NOT_REGISTERED",
            })
            results.append({
                "test_id": test_id, "execution_class": "SUT_EXECUTED",
                "disposition": "BLOCKED" if i == 2 else "EXECUTED_PENDING_INDEPENDENT_ORACLE",
                "execution_scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY" if i == 1 else None, "evidence_sha256": digest,
                "oracle_status": "ENGINEERING_REFERENCE_EXECUTED" if i == 2 else "NOT_REGISTERED",
            })
        fixture_manifest = {
            "adapter_manifest_blob_sha": manifest_sha,
            "register_blob_sha": register_sha,
            "adapter_manifest_revision": "4.30",
            "fixture_count": 3,
        }
        fixture_manifest_bytes = canonical(fixture_manifest)
        fixture_manifest_sha = hashlib.sha256(fixture_manifest_bytes).hexdigest()
        functional = {
            "register_blob_sha": register_sha,
            "fixture_authority_manifest_sha256": fixture_manifest_sha,
            "execution_context": {
                "commit_sha": source_sha, "host_run_id": host_run,
                "run_id": "runner-run-001", "runner_id": "TEST-RUNNER",
            },
            "execution_class_counts": {"SUT_EXECUTED": 3},
            "summary": {"EXECUTED_PENDING_INDEPENDENT_ORACLE": 2, "BLOCKED": 1},
            "executed_count": 3, "control_observation_count": 0,
            "oracle_evaluated_count": 1, "results": results,
        }
        level2 = {
            "source_commit": source_sha, "manifest_blob_sha": manifest_sha,
            "register_blob_sha": register_sha, "case_count": 3,
            "case_pass_count": 3, "status": "PASS",
        }
        level3 = {
            "source_commit": source_sha, "manifest_git_blob_sha": manifest_sha,
            "register_git_blob_sha": register_sha, "case_count": 3,
            "case_pass_count": 3, "status": "PASS",
            "engineering_reference_oracle_count": 1,
            "independent_verdicts_issued_count": 0, "owner_acceptance_count": 0,
        }
        packet = {"tests": tests}
        locator = {"locator_count": 17, "independent_semantic_support_verified": 0}
        readiness = {"historical": True}
        supplemental = {"active_manifest": {"revision": "4.29"}}
        def put(name, obj):
            members[name] = canonical(obj)
        put("generated-preflight/NCVES_REV03_FIXTURE_AUTHORITY_MANIFEST_v0.1.json", fixture_manifest)
        put("generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json", functional)
        put("generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.1.json", readiness)
        put("generated-preflight/NCVES_REV03_LEVEL2_REPLAY_REPORT_v0.1.json", level2)
        put("generated-preflight/NCVES_REV03_LEVEL3_ORACLE_BOUNDARY_REPORT_v0.1.json", level3)
        put("generated-preflight/NCVES_REV03_LOCATOR_SEMANTIC_REVIEW_v0.3.json", locator)
        put("generated-preflight/NCVES_REV03_AUDITOR_REVIEW_PACKET_v0.6.json", packet)
        put("generated-preflight/NCVES_REV03_L4_MULTIVECTOR_SUPPLEMENTAL_EXECUTION_v0.2.json", supplemental)
        for key, value in evidence.items():
            put(key.removeprefix("ncves/roadmap-rev03/"), json.loads(value))
        for key, value in fixtures.items():
            members[key] = value
        archive_path = folder / "run.zip"
        with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for name, value in sorted(members.items()):
                z.writestr(name, value)
        return archive_path, {
            "source": source_sha, "manifest": manifest_sha, "register": register_sha,
            "host": host_run, "archive_sha": hashlib.sha256(archive_path.read_bytes()).hexdigest(),
            "artifact_entry_count": len(members),
        }

    def test_valid_artifact_derives_not_accepted_status(self):
        with tempfile.TemporaryDirectory() as temp:
            archive, pins = self.make_archive(Path(temp))
            result = MODULE.build_level4_status_projection(
                archive, expected_archive_sha256=pins["archive_sha"],
                expected_source_commit_sha=pins["source"],
                expected_manifest_blob_sha=pins["manifest"],
                expected_register_blob_sha=pins["register"],
                expected_host_run_id=pins["host"], expected_case_count=3,
                reported_artifact_file_count=pins["artifact_entry_count"],
            )
            self.assertEqual(result["level4_status"], "NOT_ACCEPTED")
            self.assertEqual(result["cases"]["evidence_hashes_verified"], 3)
            self.assertEqual(result["cases"]["fixture_hashes_verified"], 3)
            self.assertEqual(result["cases"]["function_ids"], 0)
            self.assertEqual(result["cases"]["sut_executed"], 3)
            self.assertEqual(result["cases"]["execution_class_counts"]["SUT_EXECUTED"], 3)
            self.assertEqual(result["cases"]["disposition_counts"]["BLOCKED"], 1)
            self.assertEqual(result["cases"]["blocked_test_ids"], ["TEST-003"])
            self.assertEqual(result["cases"]["execution_scopes"], [
                {"scope": None, "count": 2},
                {"scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY", "count": 1},
            ])
            self.assertEqual(result["oracle"]["independent_verdicts"], 0)
            self.assertEqual(result["source"]["artifact_entry_count_delta"], 0)

    def test_reported_artifact_file_count_delta_is_observational(self):
        with tempfile.TemporaryDirectory() as temp:
            archive, pins = self.make_archive(Path(temp))
            result = MODULE.build_level4_status_projection(
                archive, expected_archive_sha256=pins["archive_sha"],
                expected_source_commit_sha=pins["source"],
                expected_manifest_blob_sha=pins["manifest"],
                expected_register_blob_sha=pins["register"],
                expected_host_run_id=pins["host"], expected_case_count=3,
                reported_artifact_file_count=99,
            )
            self.assertEqual(result["source"]["artifact_entry_count_delta"], pins["artifact_entry_count"] - 99)
            self.assertEqual(result["level4_status"], "NOT_ACCEPTED")

    def test_packet_disposition_mismatch_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            archive, pins = self.make_archive(Path(temp))
            tampered = Path(temp) / "tampered-packet.zip"
            with zipfile.ZipFile(archive) as source, zipfile.ZipFile(tampered, "w") as target:
                for item in source.infolist():
                    raw = source.read(item.filename)
                    if item.filename.endswith("NCVES_REV03_AUDITOR_REVIEW_PACKET_v0.6.json"):
                        packet = json.loads(raw)
                        packet["tests"][2]["functional_disposition"] = "EXECUTED_PENDING_INDEPENDENT_ORACLE"
                        raw = canonical(packet)
                    target.writestr(item.filename, raw)
            with self.assertRaises(MODULE.ProjectionError):
                MODULE.build_level4_status_projection(
                    tampered, expected_archive_sha256=hashlib.sha256(tampered.read_bytes()).hexdigest(),
                    expected_source_commit_sha=pins["source"],
                    expected_manifest_blob_sha=pins["manifest"],
                    expected_register_blob_sha=pins["register"],
                    expected_host_run_id=pins["host"], expected_case_count=3,
                )
    def test_wrong_archive_sha_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            archive, pins = self.make_archive(Path(temp))
            with self.assertRaises(MODULE.ProjectionError):
                MODULE.build_level4_status_projection(
                    archive, expected_archive_sha256="0" * 64,
                    expected_source_commit_sha=pins["source"],
                    expected_manifest_blob_sha=pins["manifest"],
                    expected_register_blob_sha=pins["register"],
                    expected_host_run_id=pins["host"], expected_case_count=3,
                )

    def test_changed_evidence_bytes_fail_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            archive, pins = self.make_archive(Path(temp))
            tampered = Path(temp) / "tampered.zip"
            with zipfile.ZipFile(archive) as source, zipfile.ZipFile(tampered, "w") as target:
                for item in source.infolist():
                    raw = source.read(item.filename)
                    if item.filename.endswith("TEST-001.json") and "functional-evidence" in item.filename:
                        raw += b"tampered"
                    target.writestr(item.filename, raw)
            with self.assertRaises(MODULE.ProjectionError):
                MODULE.build_level4_status_projection(
                    tampered, expected_archive_sha256=hashlib.sha256(tampered.read_bytes()).hexdigest(),
                    expected_source_commit_sha=pins["source"],
                    expected_manifest_blob_sha=pins["manifest"],
                    expected_register_blob_sha=pins["register"],
                    expected_host_run_id=pins["host"], expected_case_count=3,
                )


if __name__ == "__main__":
    unittest.main()
