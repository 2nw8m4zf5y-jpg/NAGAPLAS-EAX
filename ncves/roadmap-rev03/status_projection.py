"""Evidence-derived Level-4 status projection for exact Run artifacts.

This module computes a non-normative status projection from one exact GitHub
Actions artifact. It never grants Auditor or Owner authority and fails closed
when artifact identity, per-case evidence, or cross-report counts disagree.
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from collections import Counter
from pathlib import PurePosixPath
from pathlib import Path
from typing import Any


class ProjectionError(ValueError):
    pass


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json_from_zip(archive: zipfile.ZipFile, path: str) -> tuple[dict[str, Any], str]:
    try:
        raw = archive.read(path)
    except KeyError as exc:
        raise ProjectionError(f"required artifact member missing: {path}") from exc
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProjectionError(f"invalid JSON artifact member: {path}") from exc
    if not isinstance(value, dict):
        raise ProjectionError(f"artifact member must be a JSON object: {path}")
    return value, _sha(raw)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ProjectionError(message)


def build_level4_status_projection(
    archive_path: Path | str,
    *,
    expected_archive_sha256: str,
    expected_source_commit_sha: str,
    expected_manifest_blob_sha: str,
    expected_register_blob_sha: str,
    expected_host_run_id: str,
    expected_case_count: int = 250,
    reported_artifact_file_count: int | None = None,
) -> dict[str, Any]:
    """Verify exact artifact and return a derived, non-acceptance status view."""
    archive_path = Path(archive_path)
    archive_bytes = archive_path.read_bytes()
    actual_archive_sha = _sha(archive_bytes)
    _require(actual_archive_sha == expected_archive_sha256,
             "workflow artifact ZIP SHA-256 differs from external pin")

    with zipfile.ZipFile(archive_path) as archive:
        members = [x for x in archive.infolist() if not x.is_dir()]
        member_names = {x.filename for x in members}
        required = {
            "generated-preflight/NCVES_REV03_FIXTURE_AUTHORITY_MANIFEST_v0.1.json",
            "generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json",
            "generated-preflight/NCVES_REV03_LEVEL2_REPLAY_REPORT_v0.1.json",
            "generated-preflight/NCVES_REV03_LEVEL3_ORACLE_BOUNDARY_REPORT_v0.1.json",
            "generated-preflight/NCVES_REV03_LOCATOR_SEMANTIC_REVIEW_v0.3.json",
            "generated-preflight/NCVES_REV03_AUDITOR_REVIEW_PACKET_v0.6.json",
        }
        _require(required.issubset(member_names), "required canonical report set incomplete")

        fixture_manifest, fixture_manifest_sha = _json_from_zip(
            archive, "generated-preflight/NCVES_REV03_FIXTURE_AUTHORITY_MANIFEST_v0.1.json")
        functional, functional_sha = _json_from_zip(
            archive, "generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json")
        readiness, readiness_sha = _json_from_zip(
            archive, "generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.1.json")
        level2, level2_sha = _json_from_zip(
            archive, "generated-preflight/NCVES_REV03_LEVEL2_REPLAY_REPORT_v0.1.json")
        level3, level3_sha = _json_from_zip(
            archive, "generated-preflight/NCVES_REV03_LEVEL3_ORACLE_BOUNDARY_REPORT_v0.1.json")
        locator, locator_sha = _json_from_zip(
            archive, "generated-preflight/NCVES_REV03_LOCATOR_SEMANTIC_REVIEW_v0.3.json")
        packet, packet_sha = _json_from_zip(
            archive, "generated-preflight/NCVES_REV03_AUDITOR_REVIEW_PACKET_v0.6.json")
        supplemental, supplemental_sha = _json_from_zip(
            archive, "generated-preflight/NCVES_REV03_L4_MULTIVECTOR_SUPPLEMENTAL_EXECUTION_v0.2.json")

        context = functional.get("execution_context", {})
        _require(context.get("commit_sha") == expected_source_commit_sha,
                 "functional report source commit mismatch")
        _require(context.get("host_run_id") == expected_host_run_id,
                 "functional report host run ID mismatch")
        _require(fixture_manifest.get("adapter_manifest_blob_sha") == expected_manifest_blob_sha,
                 "fixture manifest does not bind expected adapter manifest blob")
        _require(functional.get("register_blob_sha") == expected_register_blob_sha,
                 "functional report frozen register blob mismatch")
        _require(functional.get("fixture_authority_manifest_sha256") == fixture_manifest_sha,
                 "functional report fixture manifest SHA mismatch")
        _require(fixture_manifest.get("register_blob_sha") == expected_register_blob_sha,
                 "fixture authority manifest frozen register mismatch")

        for label, report, source_field, manifest_field, register_field in (
            ("Level-2", level2, "source_commit", "manifest_blob_sha", "register_blob_sha"),
            ("Level-3", level3, "source_commit", "manifest_git_blob_sha", "register_git_blob_sha"),
        ):
            _require(report.get(source_field) == expected_source_commit_sha,
                     f"{label} source commit mismatch")
            _require(report.get(manifest_field) == expected_manifest_blob_sha,
                     f"{label} adapter manifest blob mismatch")
            _require(report.get(register_field) == expected_register_blob_sha,
                     f"{label} frozen register blob mismatch")
            _require(report.get("case_count") == expected_case_count,
                     f"{label} case count mismatch")

        tests = packet.get("tests")
        results = functional.get("results")
        _require(isinstance(tests, list) and isinstance(results, list),
                 "auditor packet tests and functional results must be arrays")
        _require(len(tests) == expected_case_count and len(results) == expected_case_count,
                 "case count does not equal expected frozen register size")
        test_ids = [x.get("test_id") for x in tests]
        result_ids = [x.get("test_id") for x in results]
        _require(all(isinstance(x, str) and x for x in test_ids + result_ids),
                 "missing Test ID")
        _require(len(set(test_ids)) == expected_case_count, "duplicate packet Test ID")
        _require(len(set(result_ids)) == expected_case_count, "duplicate result Test ID")
        _require(set(test_ids) == set(result_ids), "packet/result Test ID sets differ")

        packet_by_id = {x["test_id"]: x for x in tests}
        result_by_id = {x["test_id"]: x for x in results}
        evidence_verified = 0
        fixtures_verified = 0
        requirement_ids = set()
        function_ids = set()
        for test_id, item in packet_by_id.items():
            result = result_by_id[test_id]
            _require(item.get("execution_class") == result.get("execution_class"),
                     f"{test_id}: packet/result execution class mismatch")
            _require(item.get("execution_scope") == result.get("execution_scope"),
                     f"{test_id}: packet/result execution scope mismatch")
            _require(item.get("functional_disposition") == result.get("disposition"),
                     f"{test_id}: packet/result disposition mismatch")
            _require(item.get("oracle_status") == result.get("oracle_status"),
                     f"{test_id}: packet/result oracle status mismatch")
            _require(item.get("requirement_id"), f"{test_id}: Requirement ID missing")
            requirement_ids.add(item["requirement_id"])
            if item.get("function_id"):
                function_ids.add(item["function_id"])
            _require(item.get("evidence_path") and item.get("evidence_sha256"),
                     f"{test_id}: evidence locator or digest missing")
            evidence_path = item["evidence_path"]
            prefix = "ncves/roadmap-rev03/"
            _require(evidence_path.startswith(prefix), f"{test_id}: evidence path outside run root")
            evidence_member = evidence_path[len(prefix):]
            _require(evidence_member in member_names, f"{test_id}: evidence file absent from ZIP")
            _require(_sha(archive.read(evidence_member)) == item["evidence_sha256"],
                     f"{test_id}: evidence digest mismatch")
            _require(result.get("evidence_sha256") == item["evidence_sha256"],
                     f"{test_id}: packet/result evidence digest mismatch")
            evidence_verified += 1

            fixture_path = item.get("fixture_reference")
            fixture_sha = item.get("fixture_file_sha256")
            _require(isinstance(fixture_path, str) and fixture_path in member_names,
                     f"{test_id}: concrete fixture missing from ZIP")
            _require(isinstance(fixture_sha, str) and _sha(archive.read(fixture_path)) == fixture_sha,
                     f"{test_id}: fixture digest mismatch")
            fixtures_verified += 1

        classes = Counter(x.get("execution_class") for x in results)
        dispositions = Counter(x.get("disposition") for x in results)
        scopes = Counter(x.get("execution_scope") for x in results)
        oracle_statuses = Counter(x.get("oracle_status") for x in tests)
        _require(classes == Counter(functional.get("execution_class_counts", {})),
                 "functional execution class aggregate differs from per-case results")
        _require(dispositions == Counter(functional.get("summary", {})),
                 "functional disposition aggregate differs from per-case results")
        _require(functional.get("executed_count") == classes.get("SUT_EXECUTED", 0),
                 "functional executed_count differs from per-case records")
        _require(functional.get("control_observation_count") == classes.get("CONTROL_OBSERVED", 0),
                 "control count differs from per-case records")
        _require(functional.get("oracle_evaluated_count") == level3.get("engineering_reference_oracle_count", 1),
                 "functional and Level-3 engineering reference oracle counts differ")

        locator_count = locator.get("locator_count")
        locator_independent = locator.get("independent_semantic_support_verified")
        _require(locator_count == 17, "expected 17 locator semantic records")
        _require(locator_independent == 0, "unexpected independent locator semantic verdicts")

        _require(level2.get("status") == "PASS" and level2.get("case_pass_count") == expected_case_count,
                 "Level-2 replay is not a complete engineering PASS")
        _require(level3.get("status") == "PASS" and level3.get("case_pass_count") == expected_case_count,
                 "Level-3 boundary is not a complete engineering PASS")

        independent_verdicts = int(level3.get("independent_verdicts_issued_count", 0))
        owner_acceptances = int(level3.get("owner_acceptance_count", 0))
        _require(independent_verdicts == 0, "projection expected zero Independent Auditor verdicts")
        _require(owner_acceptances == 0, "projection expected zero Owner acceptances")

        entry_count = len(members)
        return {
            "projection_schema": "NCVES-LEVEL4-STATUS-PROJECTION-0.1",
            "classification": "NON_NORMATIVE_EVIDENCE_DERIVED_STATUS",
            "source": {
                "artifact_sha256": actual_archive_sha,
                "artifact_entry_count": entry_count,
                "reported_artifact_file_count": reported_artifact_file_count,
                "artifact_entry_count_delta": (entry_count - reported_artifact_file_count)
                    if reported_artifact_file_count is not None else None,
                "source_commit_sha": expected_source_commit_sha,
                "host_run_id": expected_host_run_id,
                "adapter_manifest_blob_sha": expected_manifest_blob_sha,
                "adapter_manifest_revision": fixture_manifest.get("adapter_manifest_revision"),
                "register_blob_sha": expected_register_blob_sha,
                "fixture_authority_manifest_sha256": fixture_manifest_sha,
                "runner_id": context.get("runner_id"),
                "runner_run_id": context.get("run_id"),
            },
            "canonical_report_hashes": {
                "functional_v0_3": functional_sha,
                "readiness_v0_1_historical": readiness_sha,
                "level2": level2_sha,
                "level3": level3_sha,
                "locator_semantic_review": locator_sha,
                "auditor_review_packet": packet_sha,
                "multivector_supplemental_v0_2": supplemental_sha,
            },
            "cases": {
                "test_ids": expected_case_count,
                "unique_requirement_ids": len(requirement_ids),
                "function_ids": len(function_ids),
                "execution_class_counts": dict(sorted(classes.items())),
                "disposition_counts": dict(sorted(dispositions.items())),
                "blocked_test_ids": sorted(x["test_id"] for x in results if x.get("disposition") == "BLOCKED"),
                "sut_executed": classes.get("SUT_EXECUTED", 0),
                "control_observed": classes.get("CONTROL_OBSERVED", 0),
                "source_capture_only": classes.get("SOURCE_CAPTURE_ONLY", 0),
                "dispositions": dict(dispositions),
                "execution_scopes": [
                    {"scope": key, "count": count}
                    for key, count in sorted(scopes.items(), key=lambda item: (item[0] is not None, str(item[0])))
                ],
                "evidence_hashes_verified": evidence_verified,
                "fixture_hashes_verified": fixtures_verified,
            },
            "oracle": {
                "per_case_statuses": dict(oracle_statuses),
                "independent_verdicts": independent_verdicts,
                "locator_count": locator_count,
                "locator_independent_semantic_verdicts": locator_independent,
                "owner_acceptances": owner_acceptances,
            },
            "report_lineage": {
                "authoritative_functional_report": "NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json",
                "historical_readiness_report": "NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.1.json",
                "supplemental_manifest_revision": supplemental.get("active_manifest", {}).get("revision"),
                "supplemental_is_authoritative_for_current_projection": False,
            },
            "engineering_execution_status": "EXECUTED_PENDING_INDEPENDENT_ORACLE",
            "level4_status": "NOT_ACCEPTED",
            "level5_status": "CLOSED",
            "owner_acceptance": "NOT_GRANTED",
        }


__all__ = ["ProjectionError", "build_level4_status_projection"]
