#!/usr/bin/env python3
"""Run F-022 adversarial cases separately and persist one hash-addressed record per test."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

from test_level2_api_trust import F022ApiTrustTests

ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = ROOT.parents[1]
REGISTER = ROOT / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
TEST_SOURCE = ROOT / "test_level2_api_trust.py"
IMPLEMENTATION_SOURCE = ROOT / "github_oidc_context.py"
OUTPUT = ROOT / "generated-preflight" / "f022-api-evidence"
REGISTER_BLOB_SHA = "d741c5604ab8c32c03fa821eda8a22b6624bafe9"
TESTS = (
    ("F022-T01", "test_f022_t01_direct_verify_without_trusted_host_context_fails_closed"),
    ("F022-T02", "test_f022_t02_report_execution_context_cannot_be_passed_as_expected_context"),
    ("F022-T03", "test_f022_t03_caller_created_dictionary_is_not_a_host_capability"),
    ("F022-T04", "test_f022_t04_forged_repository_identity_cannot_enter_verify"),
    ("F022-T05", "test_f022_t05_forged_ref_and_ref_name_cannot_enter_verify"),
    ("F022-T06", "test_f022_t06_stale_commit_sha_cannot_enter_verify"),
    ("F022-T07", "test_f022_t07_stale_host_run_id_cannot_enter_verify"),
    ("F022-T08", "test_f022_t08_stale_run_attempt_cannot_enter_verify"),
    ("F022-T09", "test_f022_t09_partial_host_context_cannot_enter_verify"),
    ("F022-T10", "test_f022_t10_contradictory_host_context_cannot_enter_verify"),
    ("F022-T11", "test_f022_t11_offline_acceptance_attempt_fails_closed"),
    ("F022-T12", "test_f022_t12_non_acceptance_mode_never_emits_level2_pass"),
    ("F022-T13", "test_f022_t13_cryptographically_valid_github_oidc_claims_are_accepted"),
    ("F022-T14", "test_f022_t14_missing_github_actions_environment_fields_fail_closed"),
    ("F022-T15", "test_f022_t15_no_public_api_wrapper_accepts_caller_host_context"),
    ("F022-T16", "test_f022_t16_context_change_between_acquisition_and_verification_is_rejected"),
    ("F022-T17", "test_f022_t17_artifact_from_another_workflow_run_is_rejected"),
    ("F022-T18", "test_f022_t18_artifact_from_another_repository_or_commit_is_rejected"),
    ("F022-T19", "test_f022_t19_prior_workflow_attempt_replay_is_rejected"),
    ("F022-T20", "test_f022_t20_exact_authenticated_context_matches_report"),
    ("F022-T21", "test_f022_t21_cross_host_redirect_is_rejected_before_forwarding_bearer"),
    ("F022-T22", "test_f022_t22_same_host_https_redirect_remains_within_pinned_origin"),
    ("F022-T23", "test_f022_t23_fetch_json_installs_pinned_redirect_handler"),
    ("F022-T24", "test_f022_t24_fetch_json_rejects_untrusted_initial_origin_before_open"),
    ("F022-T25", "test_f022_t25_http_redirect_callback_never_opens_untrusted_target"),
    ("F022-T26", "test_f022_t26_rejects_http_scheme_downgrade"),
    ("F022-T27", "test_f022_t27_rejects_non_default_port"),
    ("F022-T28", "test_f022_t28_rejects_userinfo_redirect"),
    ("F022-T29", "test_f022_t29_rejects_malformed_port"),
    ("F022-T30", "test_f022_t30_accepts_explicit_default_https_port"),
    ("F022-T31", "test_f022_t31_rejects_hostname_suffix_confusion"),
)


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def canonical_bytes(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def load_manifest_identity(path: Path) -> tuple[str, str, str, str, str]:
    resolved = path.resolve()
    root = ROOT.resolve()
    if not resolved.is_file() or not resolved.is_relative_to(root):
        raise ValueError("F-022 evidence manifest must be an existing file inside the NCVES roadmap directory")
    data = resolved.read_bytes()
    manifest = json.loads(data)
    revision = manifest.get("revision")
    manifest_id = manifest.get("manifest_id")
    if not isinstance(revision, str) or not re.fullmatch(r"\d+\.\d+", revision):
        raise ValueError("F-022 evidence manifest revision is missing or malformed")
    if resolved.name != f"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v{revision}.json":
        raise ValueError("F-022 evidence manifest filename does not match its revision")
    if not isinstance(manifest_id, str) or not manifest_id.startswith("NCVES-REV03-EXECUTION-ADAPTER-MANIFEST-"):
        raise ValueError("F-022 evidence manifest identity is missing or malformed")
    return (
        revision,
        manifest_id,
        git_blob_sha(data),
        hashlib.sha256(data).hexdigest(),
        resolved.relative_to(REPOSITORY_ROOT).as_posix(),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run F-022 adversarial tests with exact manifest-bound evidence.")
    parser.add_argument("--manifest", required=True, type=Path)
    args = parser.parse_args(argv)
    manifest_path = args.manifest if args.manifest.is_absolute() else REPOSITORY_ROOT / args.manifest
    manifest_revision, manifest_id, manifest_blob_sha, manifest_sha256, manifest_relative_path = load_manifest_identity(manifest_path)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    env = os.environ
    source_sha = env.get("GITHUB_SHA", "")
    repository = env.get("GITHUB_REPOSITORY", "")
    ref = env.get("GITHUB_REF", "")
    run_id = env.get("GITHUB_RUN_ID", "")
    run_attempt = env.get("GITHUB_RUN_ATTEMPT", "")
    job_id = env.get("GITHUB_JOB", "")
    test_blob = git_blob_sha(TEST_SOURCE.read_bytes())
    implementation_blob = git_blob_sha(IMPLEMENTATION_SOURCE.read_bytes())
    results = []
    failed = 0

    for test_id, method_name in TESTS:
        stream = io.StringIO()
        suite = unittest.TestSuite([F022ApiTrustTests(method_name)])
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        outcome = "PASS" if result.wasSuccessful() else "FAIL"
        if outcome != "PASS":
            failed += 1
        raw = {
            "schema_revision": "NCVES-F022-TEST-EVIDENCE-0.1",
            "test_id": test_id,
            "execution_id": f"ncves-f022-{run_id}-{run_attempt}-{test_id.lower()}",
            "repository": repository,
            "ref": ref,
            "commit_sha": source_sha,
            "workflow_run_id": run_id,
            "run_attempt": run_attempt,
            "job_id": job_id,
            "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "manifest_path": manifest_relative_path,
            "manifest_id": manifest_id,
            "manifest_revision": manifest_revision,
            "manifest_blob_sha": manifest_blob_sha,
            "manifest_sha256": manifest_sha256,
            "register_blob_sha": REGISTER_BLOB_SHA,
            "register_path": "ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json",
            "fixture_path": None,
            "fixture_sha256": None,
            "fixture_status": "NOT_APPLICABLE_NO_REGISTER_FIXTURE",
            "adapter_identity": f"F022ApiTrustTests.{method_name}",
            "execution_class": "ENGINEERING_ADVERSARIAL_API_TEST",
            "oracle_status": "NOT_AN_ORACLE",
            "verification_status": outcome,
            "test_source_git_blob_sha": test_blob,
            "implementation_source_git_blob_sha": implementation_blob,
            "test_output": stream.getvalue(),
            "failure_count": len(result.failures) + len(result.errors),
            "error_details": [item[1] for item in result.failures + result.errors],
        }
        raw["evidence_sha256"] = hashlib.sha256(canonical_bytes(raw)).hexdigest()
        destination = OUTPUT / f"{test_id}.json"
        payload = json.dumps(raw, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        destination.write_text(payload, encoding="utf-8")
        results.append({
            "test_id": test_id,
            "verification_status": outcome,
            "evidence_path": str(destination.relative_to(REPOSITORY_ROOT)),
            "evidence_sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
        })

    summary = {
        "schema_revision": "NCVES-F022-TEST-SUMMARY-0.1",
        "repository": repository,
        "ref": ref,
        "commit_sha": source_sha,
        "workflow_run_id": run_id,
        "run_attempt": run_attempt,
        "job_id": job_id,
        "manifest_path": manifest_relative_path,
        "manifest_id": manifest_id,
        "manifest_revision": manifest_revision,
        "manifest_blob_sha": manifest_blob_sha,
        "manifest_sha256": manifest_sha256,
        "register_blob_sha": REGISTER_BLOB_SHA,
        "test_count": len(TESTS),
        "passed": len(TESTS) - failed,
        "failed": failed,
        "results": results,
    }
    summary["summary_sha256"] = hashlib.sha256(canonical_bytes(summary)).hexdigest()
    (OUTPUT / "SUMMARY.json").write_text(
        json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({key: summary[key] for key in ("test_count", "passed", "failed", "summary_sha256")}, indent=2))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
