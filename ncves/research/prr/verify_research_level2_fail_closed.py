from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


EXPECTED_RESEARCH_WORKFLOW = ".github/workflows/ncves-prr-research-preflight.yml"
EXPECTED_RESEARCH_REF = "refs/heads/research/ncves-prr-history-import-20261222"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--fixture-root", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--register", required=True)
    parser.add_argument("--fixture-authority-manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    workflow_ref = os.environ.get("GITHUB_WORKFLOW_REF", "")
    expected_suffix = EXPECTED_RESEARCH_WORKFLOW + "@" + EXPECTED_RESEARCH_REF
    if not workflow_ref.endswith(expected_suffix):
        print(json.dumps({
            "status": "UNEXPECTED_RESEARCH_WORKFLOW_IDENTITY",
            "workflow_ref": workflow_ref,
            "expected_suffix": expected_suffix,
        }, sort_keys=True))
        return 1

    root = Path(args.repo_root).resolve()
    verifier = root / "ncves" / "roadmap-rev03" / "verify_level2_artifact_replay.py"
    command = [
        sys.executable, str(verifier),
        "--repo-root", str(root),
        "--report", args.report,
        "--fixture-root", args.fixture_root,
        "--manifest", args.manifest,
        "--register", args.register,
        "--fixture-authority-manifest", args.fixture_authority_manifest,
        "--output", args.output,
    ]
    completed = subprocess.run(command, cwd=root, text=True, capture_output=True, check=False)
    combined = completed.stdout + "\n" + completed.stderr

    if completed.returncode == 0:
        print("UNEXPECTED_LEVEL2_ACCEPTANCE: research workflow must not satisfy the protected workflow trust identity")
        return 1
    if "HostContextTrustError" not in combined or "workflow_ref" not in combined:
        print(json.dumps({
            "status": "UNEXPECTED_LEVEL2_FAILURE",
            "returncode": completed.returncode,
            "stdout_tail": completed.stdout[-2000:],
            "stderr_tail": completed.stderr[-4000:],
        }, ensure_ascii=False))
        return 1
    if Path(args.output).exists():
        print("FAIL_CLOSED_OUTPUT_VIOLATION: Level-2 report was written despite host workflow identity rejection")
        return 1

    report = json.loads((root / args.report).read_text(encoding="utf-8"))
    lifecycle = report.get("auditor_lifecycle")
    if report.get("auditor_trust_model_status") != "UNAVAILABLE_FAIL_CLOSED" or not isinstance(lifecycle, dict):
        print("FAIL_CLOSED_STATUS_MISMATCH: functional report does not preserve unavailable fail-closed trust state")
        return 1
    zero_fields = (
        "independent_oracle_authored_count",
        "independent_oracle_executed_count",
        "independent_oracle_verified_count",
        "independent_verdicts_issued_count",
        "independently_accepted_count",
        "owner_acceptance_count",
    )
    counts = {field: report.get(field) for field in zero_fields}
    if any(type(value) is not int or value != 0 for value in counts.values()):
        print(json.dumps({"status": "FAIL_CLOSED_COUNT_MISMATCH", "counts": counts}, sort_keys=True))
        return 1

    print(json.dumps({
        "status": "EXPECTED_FAIL_CLOSED",
        "workflow_ref": workflow_ref,
        "rejected_claim": "workflow_ref",
        "level2_acceptance": "NOT_GRANTED",
        "level2_report_written": False,
        "auditor_trust_model_status": report["auditor_trust_model_status"],
        "independent_counts": counts,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
