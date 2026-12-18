# NCVES Rev0.3 — CI Evidence Report Run #14 v0.1

**Workflow:** NCVES Rev0.3 Automated Source Preflight  
**Run ID:** 50066092414  
**Run number:** 14  
**Event:** push  
**Branch:** `research/ncves-roadmap-rev02-20261217`  
**Exact head SHA:** `ca2123afe4815ec556e1de90788b91bbe6574758`  
**Conclusion:** FAILURE (expected strict-preflight rejection; not green CI)

## 1. Job and step outcomes

Single job: Structural, identity and regression preflight.

- Checkout exact source revision: SUCCESS.
- Python 3.14 setup: SUCCESS.
- Preflight regression suite: SUCCESS, 18/18 PASS.
- Functional readiness-only report: SUCCESS, 250 BLOCKED, 0 executed, 0 independently verified.
- Strict 250-record preflight: FAILURE, 246 PASS / 4 FAIL.
- Artifact upload: SUCCESS.

## 2. Exact strict-preflight failures

The only four failures are:
- `NCVES-RM-GOV-001`
- `NCVES-RM-GOV-002`
- `NCVES-RM-GOV-003`
- `NCVES-RM-GOV-004`

Each fails because the frozen record is missing `independent_oracle_required`. The preflight error explicitly requires an approved Change Request before frozen-register correction. No bypass or acceptance weakening was applied.

## 3. Machine-readable result summary

- Declared tests: 250.
- Preflight cases discovered/executed: 250/250.
- Preflight PASS/FAIL: 246/4.
- Skipped: 0.
- Functional procedures executed: 0/250.
- Functional procedures not executed: 250/250.
- Locator content integrity: 17/17.
- Locator semantic support independently verified: 0/17.
- Auditor packet navigation excerpts: 250/250.
- Fixture payloads materialized: 0.

## 4. Artifact provenance and independent integrity check

Artifact:
- ID: `17121953903`
- Name: `ncves-rev03-preflight-ca2123afe4815ec556e1de90788b91bbe6574758`
- Size: 53,429 bytes
- GitHub Actions ZIP SHA-256: `6acb69c8d96a0dce35aab346127238c8ff8334c770abeeefedcc0d8b4b5a3bf8`
- Independently downloaded ZIP SHA-256: same value; exact match.

Extracted member SHA-256 values:
- `NCVES_REV03_AUDITOR_REVIEW_PACKET_v0.2.json`: `5c92fe56eb99586e15413fea7a977222829d09e4f0b7f3a0b3a978a49e0e5649`
- `NCVES_REV03_AUTOMATED_PREFLIGHT_REPORT_v0.2.json`: `3f623b769c4a6b1d1b950f5d48925fb55ffbf58da54b42df852b4854801d29dc`
- `NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.1.json`: `5237b6a870e05f52e34b9804c5d90bdd9c8e727f8e7cb1b65c3c474a6f0c6e97`
- `NCVES_REV03_LOCATOR_SEMANTIC_REVIEW_v0.1.json`: `7e7396b8a2cce27a3fad01dfa48fc472c190b3c67a810def961f1f0a5df85172`

All four members were extracted and their JSON contents checked. The Auditor packet reports 250 tests and 250 navigation excerpts; the functional report reports 250 BLOCKED and 0 executed; the locator workpaper reports 17/17 content-integrity checks and 0/17 semantic-support decisions.

## 5. Interpretation and limits

This run confirms the configured regression and strict-preflight checks executed on exact EAX HEAD `ca2123afe4815ec556e1de90788b91bbe6574758`. It is not a green CI result. It does not prove functional execution, semantic locator support, NCGS conformance, roadmap phase/Gate PASS or owner acceptance.

The four GOV records remain frozen and unchanged pending approved CR/new controlled register revision. AC-018 remains BLOCKED / AMBIGUOUS, ODR-NCVES-002 remains BLOCKED and Normative Mode remains OFF.
