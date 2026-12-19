# ADV-01 and 17-control CI evidence

Run #211: 50457191623, exact SHA 10ab8769e3e79b4e69ce3fc79a3485098e27db35.
- NCVES-RM-ADV-01 evidence classification: CONTROL_OBSERVED.
- Observed safe_state: BLOCKED.
- Reason: FROZEN_SCENARIO_SOURCE_TRIGGER_MISMATCH.
- source_drift_execution: NOT_EXECUTED.
- independent_oracle: INDEPENDENT_AUDITOR_REQUIRED.
- semantic_verdict: NOT_ISSUED.

Run #214: 50462909102, exact SHA b424aec80a7252de3115739cfa2b88c14ea44f1f, SUCCESS.
- Preflight regression tests: 81/81 PASS.
- Registry integration tests: 89/89 PASS.
- All 17 adversarial scenarios safe-control observation test: PASS.
- ADV-01 automatic/manual trigger and owner diff-record test: PASS.
- ADV-01 exact Git diff-byte hashing and fabricated-hash rejection test: PASS.
- ADV-01 locator semantic guard refuses to promote the source/scenario mismatch: PASS.
- ADV-01 original mismatch rejection and successor-candidate alignment tests: PASS.
- Frozen structural preflight: 250/250 PASS.

These are Engineering/CI observations, not independent semantic verdicts or formal NCVES acceptance.
