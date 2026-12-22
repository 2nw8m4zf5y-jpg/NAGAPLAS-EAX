from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
ORACLE_PATH = REPO_ROOT / "ncves" / "roadmap-rev03" / "l4_reference_oracle.py"
EXPECTED_ORACLE_GIT_BLOB = "70f1068d6d51b220c510917e541e2f8f7e9db6e6"

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def load_oracle():
    source = ORACLE_PATH.read_bytes()
    actual_blob = git_blob_sha(source)
    if actual_blob != EXPECTED_ORACLE_GIT_BLOB:
        raise RuntimeError(f"oracle source blob mismatch: {actual_blob}")
    spec = importlib.util.spec_from_file_location("ncves_l4_reference_oracle_exact", ORACLE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load exact Engineering reference oracle module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, source, actual_blob

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, help="NCVES Rev0.3 roadmap root containing generated-preflight and fixtures")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.root).resolve()
    report_path = root / "generated-preflight" / "NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json"
    report_bytes = report_path.read_bytes()
    report = json.loads(report_bytes)

    oracle, oracle_bytes, oracle_blob = load_oracle()
    results: list[dict[str, Any]] = []
    for item in report["results"]:
        if item.get("execution_class") != "SUT_EXECUTED" or item.get("test_id") == "NCVES-RM-DEP-01":
            continue
        fixture_path = root / item["fixture_path_used"]
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        evidence_path = root / "generated-preflight" / "functional-evidence" / item["run_id"] / f"{item['test_id']}.json"
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        observation = evidence["observation"]
        result = oracle.verify_remaining_candidate({"test_id": item["test_id"]}, fixture, observation)
        results.append({
            "test_id": item["test_id"],
            "family": fixture.get("payload", {}).get("family"),
            "sut_case_decision": item.get("case_decision"),
            "sut_evidence_sha256": item.get("evidence_sha256"),
            "fixture_sha256": item.get("fixture_file_sha256"),
            **result,
        })

    summary = {
        "sut_cases_selected": len(results),
        "engineering_reference_matches": sum(1 for item in results if item["matched"]),
        "engineering_reference_mismatches": sum(1 for item in results if not item["matched"]),
        "validation_errors": sum(len(item["validation_errors"]) for item in results),
        "family_counts": {},
    }
    for item in results:
        family = item.get("family") or "UNSPECIFIED"
        summary["family_counts"][family] = summary["family_counts"].get(family, 0) + 1

    output = {
        "schema_version": "0.1.0",
        "artifact_id": "NCVES-L4-84-ENGINEERING-ORACLE-REPLAY-001",
        "classification": "NON_NORMATIVE_ENGINEERING_REFERENCE_ORACLE_REPLAY",
        "status": "ENGINEERING_REPLAY_COMPLETE_PENDING_INDEPENDENT_AUDITOR",
        "execution_source": {
            "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
            "github_workflow_run_id": os.environ.get("GITHUB_RUN_ID"),
            "github_workflow_run_number": os.environ.get("GITHUB_RUN_NUMBER"),
            "source_commit_sha": os.environ.get("GITHUB_SHA"),
            "functional_report_path": "ncves/roadmap-rev03/generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json",
            "functional_report_sha256": sha256(report_bytes),
            "functional_run_id": report.get("run_id"),
            "frozen_register_blob_sha": report.get("register_blob_sha"),
            "adapter_manifest_blob_sha": report.get("adapter_manifest_blob_sha"),
            "fixture_authority_manifest_sha256": report.get("fixture_authority_manifest_sha256"),
        },
        "oracle_source": {
            "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
            "path": "ncves/roadmap-rev03/l4_reference_oracle.py",
            "git_blob_sha": oracle_blob,
            "oracle_function": "verify_remaining_candidate",
            "imports_production_engine": False,
            "imports_functional_adapter": False,
            "authority": "ENGINEERING_REFERENCE_CANDIDATE_ONLY",
        },
        "summary": summary,
        "common_mode_risks": [
            "The Engineering reference oracle consumes the same frozen fixture and captured SUT observation as the Engineering runner.",
            "The oracle source is Engineering-authored and is not an Independent Auditor oracle.",
            "The replay does not independently retrieve and interpret every normative source document.",
            "A match is a differential Engineering cross-check, not an independent functional PASS or semantic verdict.",
        ],
        "independent_verdicts": 0,
        "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
        "owner_acceptance": "NOT_REQUESTED",
        "results": results,
    }
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_bytes = (json.dumps(output, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    output_path.write_bytes(output_bytes)
    print("PRR_84_ORACLE_REPLAY_JSON=" + json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    print("PRR_84_ORACLE_REPLAY_SHA256=" + sha256(output_bytes))
    if len(results) != 84 or summary["engineering_reference_mismatches"] != 0:
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
