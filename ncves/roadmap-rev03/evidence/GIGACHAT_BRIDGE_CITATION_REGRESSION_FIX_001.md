# GigaChat bridge citation-regression correction 001

Classification: ENGINEERING TOOLING FIX / NOT AN NCVES RUNTIME CHANGE

## Observed failure

Fallback Run #71 / 50450486308, exact SHA e9dfdbc0142b1ee4b550f1240dd48c144c86930f, failed during the bridge regression suite before invoking GigaChat.

Seven tests failed because `contract_citation_integrity_issues` treated packet-local four-digit source labels as physical file line numbers. For example, a PART file containing one physical line `0026 | ...` validly uses citation `PART-003.md:26-26`, but the validator compared 26 to physical line_count=1 and rejected it.

Affected regression cases included valid citations to local lines 18, 26, 28, 29, 70, 71, 80 and 85. The failure was in bridge validation, not NCVES runtime.

## Correction

At branch commit `fbd28da54d13ae9a8133cf32b4044125f7cfc439`:
- citation bounds are validated against the exact four-digit local line-prefix manifest;
- every integer in a cited range must exist in that local manifest;
- numbered canonical source excerpt detection uses the same local labels;
- two regression tests were added: sparse valid local label acceptance and nonexistent local label rejection.

Changed files:
- `.github/scripts/gigachat_issue_runner.py`
- `.github/scripts/test_gigachat_issue_runner.py`

Read-back verified the new source/test blob SHAs:
- runner: `3ecada08b9f69c3f87b0c2ab2979a6809687ee99`
- tests: `dde8e7972e74d2ef5d05dcf36ed8382dc5005785`

## Verification status

- Static source/read-back: VERIFIED.
- Regression tests on commit fbd28da: NOT YET EXECUTED.
- NCVES runtime: unchanged.
- GigaChat semantic verdict for NCGS-OBL-0002: NOT ACCEPTED / PENDING CORRECTIVE AUDIT.
