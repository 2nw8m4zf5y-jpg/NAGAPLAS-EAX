from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--register", required=True)
    parser.add_argument("--level2-report", required=True)
    parser.add_argument("--locator-crosswalk", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    root = Path(args.repo_root).resolve()
    level2_report = root / args.level2_report
    output = root / args.output
    if level2_report.exists():
        print("UNEXPECTED_LEVEL2_REPORT_PRESENT: do not infer Level-2 evidence after trust rejection")
        return 1

    verifier = root / "ncves" / "roadmap-rev03" / "verify_level3_oracle_boundary.py"
    command = [
        sys.executable, str(verifier),
        "--repo-root", str(root),
        "--report", args.report,
        "--manifest", args.manifest,
        "--register", args.register,
        "--level2-report", args.level2_report,
        "--locator-crosswalk", args.locator_crosswalk,
        "--output", args.output,
    ]
    completed = subprocess.run(command, cwd=root, text=True, capture_output=True, check=False)
    combined = completed.stdout + "\n" + completed.stderr

    if completed.returncode == 0:
        print("UNEXPECTED_LEVEL3_ACCEPTANCE: Level-3 must not run without an issued Level-2 report")
        return 1
    expected = "Level-2 report: missing or out-of-root file"
    if expected not in combined:
        print(json.dumps({
            "status": "UNEXPECTED_LEVEL3_FAILURE",
            "returncode": completed.returncode,
            "stdout_tail": completed.stdout[-2000:],
            "stderr_tail": completed.stderr[-4000:],
        }, ensure_ascii=False))
        return 1
    if output.exists():
        print("FAIL_CLOSED_OUTPUT_VIOLATION: Level-3 report was written without Level-2 evidence")
        return 1

    report = json.loads((root / args.report).read_text(encoding="utf-8"))
    if report.get("auditor_trust_model_status") != "UNAVAILABLE_FAIL_CLOSED":
        print("TRUST_STATUS_MISMATCH: expected unavailable fail-closed Auditor trust model")
        return 1

    print(json.dumps({
        "status": "EXPECTED_LEVEL3_BLOCK",
        "blocker": "LEVEL2_REPORT_NOT_ISSUED_AFTER_TRUST_GATE_REJECTION",
        "level2_report_present": False,
        "level3_report_written": False,
        "normative_state_changed": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
