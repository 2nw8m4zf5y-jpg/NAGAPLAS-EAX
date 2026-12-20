# Exact source snapshot

Original source: `ncves/roadmap-rev03/run_f022_adversarial_tests.py`
Original Git blob SHA: `5ff8541c7aa8714e675ca46ea53040bd1e962508`
Original source line range: 1-190
Source commit: `1c50ee41a019aeff3e2c5edbde2b141312a22bcc`

The numbered lines below preserve original source line numbers. The snapshot is a review transport artifact; cite both the original source path/line range and this snapshot's local line range. No runtime source was changed.

```text
0001 | #!/usr/bin/env python3
0002 | """Run F-022 adversarial cases separately and persist one hash-addressed record per test."""
0003 | from __future__ import annotations
0004 | 
0005 | import argparse
0006 | import hashlib
0007 | import io
0008 | import json
0009 | import os
0010 | import re
0011 | import sys
0012 | import unittest
0013 | from datetime import datetime, timezone
0014 | from pathlib import Path
0015 | 
0016 | from test_level2_api_trust import F022ApiTrustTests
0017 | 
0018 | ROOT = Path(__file__).resolve().parent
0019 | REPOSITORY_ROOT = ROOT.parents[1]
0020 | REGISTER = ROOT / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
0021 | TEST_SOURCE = ROOT / "test_level2_api_trust.py"
0022 | IMPLEMENTATION_SOURCE = ROOT / "github_oidc_context.py"
0023 | OUTPUT = ROOT / "generated-preflight" / "f022-api-evidence"
0024 | REGISTER_BLOB_SHA = "d741c5604ab8c32c03fa821eda8a22b6624bafe9"
0025 | TESTS = (
0026 |     ("F022-T01", "test_f022_t01_direct_verify_without_trusted_host_context_fails_closed"),
0027 |     ("F022-T02", "test_f022_t02_report_execution_context_cannot_be_passed_as_expected_context"),
0028 |     ("F022-T03", "test_f022_t03_caller_created_dictionary_is_not_a_host_capability"),
0029 |     ("F022-T04", "test_f022_t04_forged_repository_identity_cannot_enter_verify"),
0030 |     ("F022-T05", "test_f022_t05_forged_ref_and_ref_name_cannot_enter_verify"),
0031 |     ("F022-T06", "test_f022_t06_stale_commit_sha_cannot_enter_verify"),
0032 |     ("F022-T07", "test_f022_t07_stale_host_run_id_cannot_enter_verify"),
0033 |     ("F022-T08", "test_f022_t08_stale_run_attempt_cannot_enter_verify"),
0034 |     ("F022-T09", "test_f022_t09_partial_host_context_cannot_enter_verify"),
0035 |     ("F022-T10", "test_f022_t10_contradictory_host_context_cannot_enter_verify"),
0036 |     ("F022-T11", "test_f022_t11_offline_acceptance_attempt_fails_closed"),
0037 |     ("F022-T12", "test_f022_t12_non_acceptance_mode_never_emits_level2_pass"),
0038 |     ("F022-T13", "test_f022_t13_cryptographically_valid_github_oidc_claims_are_accepted"),
0039 |     ("F022-T14", "test_f022_t14_missing_github_actions_environment_fields_fail_closed"),
0040 |     ("F022-T15", "test_f022_t15_no_public_api_wrapper_accepts_caller_host_context"),
0041 |     ("F022-T16", "test_f022_t16_context_change_between_acquisition_and_verification_is_rejected"),
0042 |     ("F022-T17", "test_f022_t17_artifact_from_another_workflow_run_is_rejected"),
0043 |     ("F022-T18", "test_f022_t18_artifact_from_another_repository_or_commit_is_rejected"),
0044 |     ("F022-T19", "test_f022_t19_prior_workflow_attempt_replay_is_rejected"),
0045 |     ("F022-T20", "test_f022_t20_exact_authenticated_context_matches_report"),
0046 |     ("F022-T21", "test_f022_t21_cross_host_redirect_is_rejected_before_forwarding_bearer"),
0047 |     ("F022-T22", "test_f022_t22_same_host_https_redirect_remains_within_pinned_origin"),
0048 |     ("F022-T23", "test_f022_t23_fetch_json_installs_pinned_redirect_handler"),
0049 |     ("F022-T24", "test_f022_t24_fetch_json_rejects_untrusted_initial_origin_before_open"),
0050 |     ("F022-T25", "test_f022_t25_http_redirect_callback_never_opens_untrusted_target"),
0051 |     ("F022-T26", "test_f022_t26_rejects_http_scheme_downgrade"),
0052 |     ("F022-T27", "test_f022_t27_rejects_non_default_port"),
0053 |     ("F022-T28", "test_f022_t28_rejects_userinfo_redirect"),
0054 |     ("F022-T29", "test_f022_t29_rejects_malformed_port"),
0055 |     ("F022-T30", "test_f022_t30_accepts_explicit_default_https_port"),
0056 |     ("F022-T31", "test_f022_t31_rejects_hostname_suffix_confusion"),
0057 | )
0058 | 
0059 | 
0060 | def git_blob_sha(data: bytes) -> str:
0061 |     return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
0062 | 
0063 | 
0064 | def canonical_bytes(value) -> bytes:
0065 |     return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
0066 | 
0067 | 
0068 | def load_manifest_identity(path: Path) -> tuple[str, str, str, str, str]:
0069 |     resolved = path.resolve()
0070 |     root = ROOT.resolve()
0071 |     if not resolved.is_file() or not resolved.is_relative_to(root):
0072 |         raise ValueError("F-022 evidence manifest must be an existing file inside the NCVES roadmap directory")
0073 |     data = resolved.read_bytes()
0074 |     manifest = json.loads(data)
0075 |     revision = manifest.get("revision")
0076 |     manifest_id = manifest.get("manifest_id")
0077 |     if not isinstance(revision, str) or not re.fullmatch(r"\d+\.\d+", revision):
0078 |         raise ValueError("F-022 evidence manifest revision is missing or malformed")
0079 |     if resolved.name != f"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v{revision}.json":
0080 |         raise ValueError("F-022 evidence manifest filename does not match its revision")
0081 |     if not isinstance(manifest_id, str) or not manifest_id.startswith("NCVES-REV03-EXECUTION-ADAPTER-MANIFEST-"):
0082 |         raise ValueError("F-022 evidence manifest identity is missing or malformed")
0083 |     return (
0084 |         revision,
0085 |         manifest_id,
0086 |         git_blob_sha(data),
0087 |         hashlib.sha256(data).hexdigest(),
0088 |         resolved.relative_to(REPOSITORY_ROOT).as_posix(),
0089 |     )
0090 | 
0091 | 
0092 | def main(argv: list[str] | None = None) -> int:
0093 |     parser = argparse.ArgumentParser(description="Run F-022 adversarial tests with exact manifest-bound evidence.")
0094 |     parser.add_argument("--manifest", required=True, type=Path)
0095 |     args = parser.parse_args(argv)
0096 |     manifest_path = args.manifest if args.manifest.is_absolute() else REPOSITORY_ROOT / args.manifest
0097 |     manifest_revision, manifest_id, manifest_blob_sha, manifest_sha256, manifest_relative_path = load_manifest_identity(manifest_path)
0098 |     OUTPUT.mkdir(parents=True, exist_ok=True)
0099 |     env = os.environ
0100 |     source_sha = env.get("GITHUB_SHA", "")
0101 |     repository = env.get("GITHUB_REPOSITORY", "")
0102 |     ref = env.get("GITHUB_REF", "")
0103 |     run_id = env.get("GITHUB_RUN_ID", "")
0104 |     run_attempt = env.get("GITHUB_RUN_ATTEMPT", "")
0105 |     job_id = env.get("GITHUB_JOB", "")
0106 |     test_blob = git_blob_sha(TEST_SOURCE.read_bytes())
0107 |     implementation_blob = git_blob_sha(IMPLEMENTATION_SOURCE.read_bytes())
0108 |     results = []
0109 |     failed = 0
0110 | 
0111 |     for test_id, method_name in TESTS:
0112 |         stream = io.StringIO()
0113 |         suite = unittest.TestSuite([F022ApiTrustTests(method_name)])
0114 |         result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
0115 |         outcome = "PASS" if result.wasSuccessful() else "FAIL"
0116 |         if outcome != "PASS":
0117 |             failed += 1
0118 |         raw = {
0119 |             "schema_revision": "NCVES-F022-TEST-EVIDENCE-0.1",
0120 |             "test_id": test_id,
0121 |             "execution_id": f"ncves-f022-{run_id}-{run_attempt}-{test_id.lower()}",
0122 |             "repository": repository,
0123 |             "ref": ref,
0124 |             "commit_sha": source_sha,
0125 |             "workflow_run_id": run_id,
0126 |             "run_attempt": run_attempt,
0127 |             "job_id": job_id,
0128 |             "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
0129 |             "manifest_path": manifest_relative_path,
0130 |             "manifest_id": manifest_id,
0131 |             "manifest_revision": manifest_revision,
0132 |             "manifest_blob_sha": manifest_blob_sha,
0133 |             "manifest_sha256": manifest_sha256,
0134 |             "register_blob_sha": REGISTER_BLOB_SHA,
0135 |             "register_path": "ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json",
0136 |             "fixture_path": None,
0137 |             "fixture_sha256": None,
0138 |             "fixture_status": "NOT_APPLICABLE_NO_REGISTER_FIXTURE",
0139 |             "adapter_identity": f"F022ApiTrustTests.{method_name}",
0140 |             "execution_class": "ENGINEERING_ADVERSARIAL_API_TEST",
0141 |             "oracle_status": "NOT_AN_ORACLE",
0142 |             "verification_status": outcome,
0143 |             "test_source_git_blob_sha": test_blob,
0144 |             "implementation_source_git_blob_sha": implementation_blob,
0145 |             "test_output": stream.getvalue(),
0146 |             "failure_count": len(result.failures) + len(result.errors),
0147 |             "error_details": [item[1] for item in result.failures + result.errors],
0148 |         }
0149 |         raw["evidence_sha256"] = hashlib.sha256(canonical_bytes(raw)).hexdigest()
0150 |         destination = OUTPUT / f"{test_id}.json"
0151 |         payload = json.dumps(raw, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
0152 |         destination.write_text(payload, encoding="utf-8")
0153 |         results.append({
0154 |             "test_id": test_id,
0155 |             "verification_status": outcome,
0156 |             "evidence_path": str(destination.relative_to(REPOSITORY_ROOT)),
0157 |             "evidence_sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
0158 |         })
0159 | 
0160 |     summary = {
0161 |         "schema_revision": "NCVES-F022-TEST-SUMMARY-0.1",
0162 |         "repository": repository,
0163 |         "ref": ref,
0164 |         "commit_sha": source_sha,
0165 |         "workflow_run_id": run_id,
0166 |         "run_attempt": run_attempt,
0167 |         "job_id": job_id,
0168 |         "manifest_path": manifest_relative_path,
0169 |         "manifest_id": manifest_id,
0170 |         "manifest_revision": manifest_revision,
0171 |         "manifest_blob_sha": manifest_blob_sha,
0172 |         "manifest_sha256": manifest_sha256,
0173 |         "register_blob_sha": REGISTER_BLOB_SHA,
0174 |         "test_count": len(TESTS),
0175 |         "passed": len(TESTS) - failed,
0176 |         "failed": failed,
0177 |         "results": results,
0178 |     }
0179 |     summary["summary_sha256"] = hashlib.sha256(canonical_bytes(summary)).hexdigest()
0180 |     (OUTPUT / "SUMMARY.json").write_text(
0181 |         json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
0182 |         encoding="utf-8",
0183 |     )
0184 |     print(json.dumps({key: summary[key] for key in ("test_count", "passed", "failed", "summary_sha256")}, indent=2))
0185 |     return 0 if failed == 0 else 1
0186 | 
0187 | 
0188 | if __name__ == "__main__":
0189 |     raise SystemExit(main())
0190 | 
```
