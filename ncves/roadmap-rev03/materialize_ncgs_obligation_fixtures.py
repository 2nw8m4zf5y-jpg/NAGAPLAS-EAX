"""Materialize 138 source-grounded NCGS obligation fixtures without inventing verdicts."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

REGISTER_REL = Path("ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json")
ATOMIZATION_REL = Path("ncves/roadmap-rev03/NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.4.json")
SOURCE_REL = Path("ncves/roadmap-rev03/sources/SRC-NCGS-REV0.3.2.md")
EXPECTED_REGISTER_BLOB = "d741c5604ab8c32c03fa821eda8a22b6624bafe9"
EXPECTED_ATOMIZATION_BLOB = "b423e6754103ccbbb1cc0f067bca36095e8f08e8"
EXPECTED_SOURCE_BLOB = "2eab2b84e087d60aba96e736aa000d7ae119d95d"

def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def build_fixtures(repo_root: Path, fixture_root: Path) -> list[Path]:
    repo_root = repo_root.resolve()
    register_bytes = (repo_root / REGISTER_REL).read_bytes()
    atomization_bytes = (repo_root / ATOMIZATION_REL).read_bytes()
    source_bytes = (repo_root / SOURCE_REL).read_bytes()
    actual = {"register": git_blob_sha(register_bytes), "atomization": git_blob_sha(atomization_bytes), "source": git_blob_sha(source_bytes)}
    expected = {"register": EXPECTED_REGISTER_BLOB, "atomization": EXPECTED_ATOMIZATION_BLOB, "source": EXPECTED_SOURCE_BLOB}
    if actual != expected:
        raise ValueError(f"pinned input Git blob mismatch: {actual}")
    register = json.loads(register_bytes.decode("utf-8"))
    atomization = json.loads(atomization_bytes.decode("utf-8"))
    tests = {item["test_id"]: item for item in register.get("tests", [])}
    candidates = {item["test_id"]: item for item in atomization.get("candidates", [])}
    if len(candidates) != 138:
        raise ValueError(f"expected 138 unique atomization candidates, found {len(candidates)}")
    source_lines = source_bytes.decode("utf-8").splitlines()
    output_root = fixture_root.resolve()
    materialized: list[Path] = []
    obligation_ids = sorted(tid for tid in tests if tid.startswith("NCVES-RM-NCGS-OBL-"))
    if len(obligation_ids) != 138:
        raise ValueError(f"expected 138 frozen NCGS obligation tests, found {len(obligation_ids)}")
    for test_id in obligation_ids:
        record = tests[test_id]
        candidate = candidates.get(test_id)
        if candidate is None:
            raise ValueError(f"missing atomization candidate for {test_id}")
        line_number = candidate.get("source_locator", {}).get("line")
        if not isinstance(line_number, int) or not 1 <= line_number <= len(source_lines):
            raise ValueError(f"invalid source line for {test_id}")
        exact_line = source_lines[line_number - 1]
        if exact_line != candidate.get("exact_source_line"):
            raise ValueError(f"source line differs from candidate for {test_id}")
        binding = next((item for item in record.get("source_bindings", []) if item.get("source_id") == "SRC-NCGS-REV0.3.2"), None)
        if not binding or binding.get("blob_sha") != EXPECTED_SOURCE_BLOB:
            raise ValueError(f"frozen test lacks exact NCGS source binding: {test_id}")
        payload = {
            "source_id": "SRC-NCGS-REV0.3.2",
            "source_snapshot_path": str(SOURCE_REL),
            "source_blob_sha": actual["source"],
            "source_line": line_number,
            "exact_source_line": exact_line,
            "context_range": candidate.get("context_range"),
            "atomization_artifact_path": str(ATOMIZATION_REL),
            "atomization_blob_sha": actual["atomization"],
            "candidate": candidate
        }
        fixture = {
            "fixture_id": f"FIXTURE-{test_id}-SUT-STRUCTURAL-ANALYSIS-001",
            "test_id": test_id,
            "source_revision": record["source_revision"],
            "purpose": "Execute the NCVES obligation structural-analysis SUT against the exact pinned NCGS source and engineering atomization candidate. Structural output only; no semantic verdict is created.",
            "preconditions": [
                "Frozen successor register and exact source binding verified by Git blob identity",
                "NCGS source snapshot and atomization artifact match their pinned Git blob identities",
                "Candidate source line and context match the exact source snapshot"
            ],
            "expected_observation": {
                "observation_scope": "NCGS_OBLIGATION_STRUCTURAL_ANALYSIS_ONLY",
                "observation_type": "SUT_EXECUTION",
                "execution_class": "SUT_EXECUTED",
                "semantic_verdict": "NOT_ISSUED",
                "independent_oracle": "INDEPENDENT_AUDITOR_REQUIRED"
            },
            "oracle_id": "NCVES-INDEPENDENT-AUDITOR-NCGS-ATOMIZATION",
            "payload": payload,
            "payload_sha256": hashlib.sha256(canonical_json_bytes(payload)).hexdigest()
        }
        destination = output_root / Path(record["fixture"])
        destination.parent.mkdir(parents=True, exist_ok=True)
        data = (json.dumps(fixture, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        destination.write_bytes(data)
        if destination.read_bytes() != data:
            raise IOError(f"fixture read-back mismatch: {test_id}")
        materialized.append(destination)
    return materialized

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--fixture-root", default="ncves/roadmap-rev03")
    args = parser.parse_args()
    paths = build_fixtures(Path(args.repo_root), Path(args.fixture_root))
    print(json.dumps({"materialized_fixture_payloads": len(paths), "first": str(paths[0]) if paths else None, "last": str(paths[-1]) if paths else None, "classification": "SUT_STRUCTURAL_ANALYSIS_EXECUTED_PENDING_INDEPENDENT_ORACLE"}, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
