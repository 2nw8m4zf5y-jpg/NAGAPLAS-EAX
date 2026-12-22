from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

REPO_ROOT = Path(__file__).resolve().parents[3]
ORACLE_PATH = REPO_ROOT / "ncves" / "roadmap-rev03" / "l4_reference_oracle.py"
EXPECTED_ORACLE_GIT_BLOB = "70f1068d6d51b220c510917e541e2f8f7e9db6e6"
EXPECTED_NCGS_GIT_BLOB = "2eab2b84e087d60aba96e736aa000d7ae119d95d"
EXPECTED_ATOMIZATION_GIT_BLOB = "3d906d58ecfb42e1aee48a48d3686554c4047d10"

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
    return module, actual_blob

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.root).resolve()
    report_path = root / "generated-preflight" / "NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json"
    report_bytes = report_path.read_bytes()
    report = json.loads(report_bytes)

    ncgs_path = root / "sources" / "SRC-NCGS-REV0.3.2.md"
    atomization_path = root / "NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.4.json"
    ncgs_bytes = ncgs_path.read_bytes()
    atomization_bytes = atomization_path.read_bytes()
    ncgs_blob = git_blob_sha(ncgs_bytes)
    atomization_blob = git_blob_sha(atomization_bytes)
    if ncgs_blob != EXPECTED_NCGS_GIT_BLOB:
        raise RuntimeError(f"canonical NCGS source blob mismatch: {ncgs_blob}")
    if atomization_blob != EXPECTED_ATOMIZATION_GIT_BLOB:
        raise RuntimeError(f"NCGS atomization v0.4 blob mismatch: {atomization_blob}")
    source_lines = ncgs_bytes.decode("utf-8").splitlines()
    atomization = json.loads(atomization_bytes)

    oracle, oracle_blob = load_oracle()
    manifest_path = root / "NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.24.json"
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    manifest_blob = git_blob_sha(manifest_bytes)
    if report.get("adapter_manifest_blob_sha") != manifest_blob:
        raise RuntimeError("functional report adapter manifest blob does not match v4.24")
    semantic_binding = manifest["locator_semantic_assessment"]
    expected_semantic_crosswalk_blob = semantic_binding["crosswalk_blob_sha"]
    expected_candidate_roadmap_blob = semantic_binding["candidate_roadmap_source"]["blob_sha"]
    if expected_semantic_crosswalk_blob != "ef07bedf183e941233f5c99b6dd19a209e768e23":
        raise RuntimeError("manifest semantic crosswalk pin is not v0.9")
    if expected_candidate_roadmap_blob != "8744b28b6f9d0a246e82a2b40c255fb685d7ab6a":
        raise RuntimeError("manifest candidate roadmap pin mismatch")
    results: list[dict[str, Any]] = []

    for item in report["results"]:
        test_id = item["test_id"]
        execution_class = item.get("execution_class")
        if execution_class not in {"SUT_EXECUTED", "CONTROL_OBSERVED", "SOURCE_CAPTURE_ONLY"}:
            continue
        if test_id == "NCVES-RM-DEP-01":
            continue

        fixture_path = root / item["fixture_path_used"]
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        evidence_path = root / "generated-preflight" / "functional-evidence" / item["run_id"] / f"{test_id}.json"
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        observation = evidence["observation"]
        payload = fixture.get("payload", {})

        if execution_class == "SUT_EXECUTED":
            reference = oracle.verify_remaining_candidate({"test_id": test_id}, fixture, observation)
            matched = reference["matched"]
            case_class = "SUT_ENGINEERING_REFERENCE"
            result = {
                "matched": matched,
                "reference_scope": reference["reference_scope"],
                "reference_status": reference["reference_status"],
                "validation_errors": reference["validation_errors"],
                "semantic_verdict": "NOT_ISSUED",
            }
        elif execution_class == "CONTROL_OBSERVED":
            scenario = payload.get("adversarial_input", {}).get(test_id, {})
            reference = oracle.verify_adversarial_candidate(test_id, scenario)
            actual = observation.get("adversarial_control_observation", {}).get("safe_state")
            expected = reference.get("expected_safe_state")
            source_binding_errors = []
            if observation.get("semantic_crosswalk_blob_sha_verified") != expected_semantic_crosswalk_blob:
                source_binding_errors.append("SEMANTIC_CROSSWALK_BLOB_MISMATCH")
            if observation.get("candidate_roadmap_blob_sha_verified") != expected_candidate_roadmap_blob:
                source_binding_errors.append("CANDIDATE_ROADMAP_BLOB_MISMATCH")
            if observation.get("semantic_crosswalk_revision_verified") != "0.9":
                source_binding_errors.append("SEMANTIC_CROSSWALK_REVISION_MISMATCH")
            matched = actual == expected and not source_binding_errors
            case_class = "CONTROL_SAFE_STATE_REFERENCE_ONLY"
            result = {
                "matched": matched,
                "expected_safe_state": expected,
                "actual_safe_state": actual,
                "normative_status": reference.get("normative_status"),
                "reference_authority": reference.get("authority"),
                "semantic_support_verified": observation.get("semantic_support_verified"),
                "semantic_crosswalk_blob_sha_verified": observation.get("semantic_crosswalk_blob_sha_verified"),
                "candidate_roadmap_blob_sha_verified": observation.get("candidate_roadmap_blob_sha_verified"),
                "source_binding_verified": not source_binding_errors,
                "validation_errors": ([] if actual == expected else ["CONTROL_SAFE_STATE_REFERENCE_MISMATCH"]) + source_binding_errors,
                "semantic_verdict": "NOT_ISSUED",
            }
        elif test_id.startswith("NCVES-RM-NCGS-OBL-"):
            candidate = payload.get("candidate")
            reference = oracle.verify_obligation_candidate({"test_id": test_id}, candidate or {}, source_lines)
            matched = reference["decision"] == "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW" and not reference["validation_errors"]
            case_class = "NCGS_OBLIGATION_STRUCTURAL_REFERENCE_ONLY"
            result = {
                "matched": matched,
                "reference_decision": reference["decision"],
                "candidate_id": reference.get("candidate_id"),
                "atom_count": reference.get("atom_count"),
                "validation_errors": reference["validation_errors"],
                "semantic_verdict": "NOT_ISSUED",
            }
        elif test_id.startswith("NCVES-RM-CG-"):
            start, end = payload.get("line_start"), payload.get("line_end")
            captured = payload.get("source_lines", [])
            reference = oracle.verify_principle_coverage(
                test_id, payload.get("principle_id", ""), start, end,
                captured, source_lines, atomization.get("coverage_targets", []),
            )
            matched = reference["decision"] == "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW" and not reference["validation_errors"]
            case_class = "NCGS_PRINCIPLE_STRUCTURAL_REFERENCE_ONLY"
            result = {
                "matched": matched,
                "reference_decision": reference["decision"],
                "principle_id": reference.get("principle_id"),
                "coverage_target_count": reference.get("coverage_target_count"),
                "validation_errors": reference["validation_errors"],
                "semantic_verdict": "NOT_ISSUED",
            }
        else:
            continue

        results.append({
            "test_id": test_id,
            "execution_class": execution_class,
            "case_class": case_class,
            "fixture_sha256": item.get("fixture_file_sha256"),
            "evidence_sha256": item.get("evidence_sha256"),
            "observation_scope": observation.get("observation_scope"),
            "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
            **result,
        })

    classes: dict[str, dict[str, int]] = {}
    for item in results:
        bucket = classes.setdefault(item["case_class"], {"count": 0, "matched": 0, "mismatched": 0})
        bucket["count"] += 1
        bucket["matched" if item["matched"] else "mismatched"] += 1

    summary = {
        "candidate_cases_replayed": len(results),
        "total_matched": sum(1 for item in results if item["matched"]),
        "total_mismatched": sum(1 for item in results if not item["matched"]),
        "classes": classes,
        "independent_verdicts": 0,
    }
    output = {
        "schema_version": "0.1.0",
        "artifact_id": "NCVES-L4-249-ENGINEERING-REFERENCE-REPLAY-001",
        "classification": "NON_NORMATIVE_ENGINEERING_REFERENCE_REPLAY",
        "status": "ENGINEERING_REPLAY_COMPLETE_PENDING_INDEPENDENT_AUDITOR" if summary["total_mismatched"] == 0 else "ENGINEERING_REPLAY_WITH_MISMATCHES_PENDING_INDEPENDENT_AUDITOR",
        "execution_source": {
            "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
            "github_workflow_run_id": __import__("os").environ.get("GITHUB_RUN_ID"),
            "github_workflow_run_number": __import__("os").environ.get("GITHUB_RUN_NUMBER"),
            "source_commit_sha": __import__("os").environ.get("GITHUB_SHA"),
            "functional_report_path": "ncves/roadmap-rev03/generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json",
            "functional_report_sha256": sha256(report_bytes),
            "functional_run_id": report.get("run_id"),
            "frozen_register_blob_sha": report.get("register_blob_sha"),
            "adapter_manifest_blob_sha": report.get("adapter_manifest_blob_sha"),
            "adapter_manifest_revision": manifest.get("revision"),
            "semantic_crosswalk_blob_sha": expected_semantic_crosswalk_blob,
            "candidate_roadmap_blob_sha": expected_candidate_roadmap_blob,
            "fixture_authority_manifest_sha256": report.get("fixture_authority_manifest_sha256"),
            "ncgs_source_blob_sha": ncgs_blob,
            "atomization_v0_4_blob_sha": atomization_blob,
        },
        "oracle_source": {
            "path": "ncves/roadmap-rev03/l4_reference_oracle.py",
            "git_blob_sha": oracle_blob,
            "authority": "ENGINEERING_REFERENCE_CANDIDATE_ONLY",
            "imports_production_engine": False,
            "imports_functional_adapter": False,
        },
        "summary": summary,
        "excluded": {
            "DEP-01": "Tracked separately; this replay covers 84 SUT cases, 17 control safe-state checks and 148 NCGS structural checks.",
            "independent_verdicts": 0,
        },
        "common_mode_risks": [
            "The Engineering reference oracle is Engineering-authored, not an Independent Auditor oracle.",
            "The 17 control observations now bind to manifest v4.24 and semantic crosswalk v0.9, but the adapter and semantic review remain Engineering-authored and are not independent.",
            "The replay consumes the same fixture bytes and captured observations as the Engineering functional runner.",
            "The 17 control checks compare safe-state outputs only; they do not establish semantic locator sufficiency.",
            "The 138 obligation and 10 principle checks are structural/source-reference checks only; they do not establish normative semantic correctness or applicability.",
            "No independent source retrieval or Auditor-authored expected results are included.",
        ],
        "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
        "owner_acceptance": "NOT_REQUESTED",
        "results": results,
    }

    expected_counts = {
        "SUT_ENGINEERING_REFERENCE": 84,
        "CONTROL_SAFE_STATE_REFERENCE_ONLY": 17,
        "NCGS_OBLIGATION_STRUCTURAL_REFERENCE_ONLY": 138,
        "NCGS_PRINCIPLE_STRUCTURAL_REFERENCE_ONLY": 10,
    }
    actual_counts = {key: value["count"] for key, value in classes.items()}
    test_ids = [item["test_id"] for item in results]
    if len(results) != 249 or len(set(test_ids)) != 249 or actual_counts != expected_counts or summary["total_matched"] != 249 or summary["total_mismatched"] != 0:
        return 1

    schema_path = Path(__file__).with_name("PRR_249_ENGINEERING_REFERENCE_REPLAY_SCHEMA.json")
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    schema_errors = sorted(
        f"{'/'.join(map(str, error.absolute_path))}:{error.message}"
        for error in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(output)
    )
    if schema_errors:
        print("PRR_249_SCHEMA_ERRORS=" + json.dumps(schema_errors, ensure_ascii=False))
        return 1

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_bytes = (json.dumps(output, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    output_path.write_bytes(output_bytes)
    print("PRR_249_ORACLE_REPLAY_JSON=" + json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    print("PRR_249_ORACLE_REPLAY_SHA256=" + sha256(output_bytes))
    print("PRR_249_SCHEMA_VALIDATION=PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
