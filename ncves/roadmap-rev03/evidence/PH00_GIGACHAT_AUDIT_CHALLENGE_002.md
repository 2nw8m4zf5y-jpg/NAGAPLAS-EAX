# PH-00 GigaChat forensic challenge 002 — input parser correction

Classification: NON-NORMATIVE AUDIT TRANSPORT RECORD / NO ACCEPTANCE EFFECT

Repository: 2nw8m4zf5y-jpg/NAGAPLAS-EAX
Branch: engineering/ncves-ph00-runner-fix-20261219
Parent branch HEAD: c4267c9b3738e12cb410ea04f7e9cd5042f4aa68
functional_runner.py blob: 13fc00efcc3234db1792d2c1ab9a7f0d87e8cdcf

## Failed attempt

- Workflow run #42, ID 50446889017, head SHA c4267c9b3738e12cb410ea04f7e9cd5042f4aa68.
- GigaChat bridge syntax and regression tests: SUCCESS.
- Trusted CA and repository secret checks: SUCCESS.
- Issue validation: FAILED before GigaChat invocation.
- Exact exception: `ValueError: issue must contain an explicit file list within the runner limit`.
- Root cause established by reading `.github/scripts/gigachat_issue_runner.py::requested_paths`: supported headings are `Files to analyze` or `Файлы для анализа`; the challenge used unsupported `Files for analysis`.
- GigaChat API analysis was NOT EXECUTED in run #42.

## Correction

Issue #171 was updated to use the exact supported heading `## Files to analyze` and retains exactly these two source paths:
- `ncves/roadmap-rev03/functional_runner.py`
- `ncves/roadmap-rev03/NCVES_REV03_250_CASE_ARTIFACT_INTEGRITY_REVIEW_v0.1.md`

The targeted challenge remains the adapter FAIL + oracle PASS aggregation case and adjacent decision/evidence paths. No NCVES runtime source or frozen contract was modified.

## Current status

- Bridge Python allowlist and 30,000-character per-file cap: IMPLEMENTED.
- Bridge regression tests: SUCCESS in run #42, but the workflow stopped before invoking GigaChat due to malformed issue heading.
- Corrected issue trigger: PENDING.
- Independent challenge verdict: NOT ISSUED.
- PH-00: OPEN / BLOCKED / NOT ACCEPTED.
- PR #165: OPEN / DRAFT / NOT MERGED.
