# NCVES-AUDIT-014-CR-001 — Post-freeze Level-4 verifier hardening

- Change Request ID: NCVES-AUDIT-014-CR-001
- Classification: NON-NORMATIVE ENGINEERING CHANGE CONTROL
- Status: ENGINEERING-RECORDED / IMPLEMENTED UNDER OWNER MISSION AUTHORIZATION / INDEPENDENT REVIEW PENDING
- Audit source: NCVES-AUDIT-014, Documents blob `87f8c81edb8c2521f726188fdfeb53f20ed56090`
- Audit freeze: NCVES-AUDIT-014-MTR v1.0, frozen before its final verdict
- Owner authorization: NCVES Engineering mission supplied 2026-12-20, authorizing full Level-4 investigation, implementation, regression and delivery
- Implementation repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Branch: `engineering/ncves-audit014-f019-level4-20261220`
- Frozen register: `NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json`, unchanged

## 1. Why this CR exists

NCVES-AUDIT-014 §10 states that checks discovered after the frozen Master Audit Register require a Change Request and must not be silently added. During the owner's broader Level-4 implementation mission, source inspection identified two additional fail-closed/schema-consistency defects beyond the audit's F-019. This record explicitly tracks those post-freeze findings and their corrective tests. It does not rewrite the frozen audit register or the 250-case Master Test Register.

The implementation and tests were committed in successive engineering increments as the counterexamples were found. This CR records their provenance and governs the successor implementation state; it does not pretend the CR preceded those commits, and it does not create normative approval.

## 2. F-020 — malformed trust inputs can raise instead of returning fail-closed state

- Severity: MEDIUM.
- Affected module: `ncves/roadmap-rev03/auditor_provenance.py`.
- Counterexamples:
  1. `trust_root_revision` is a string or null. The validator records a type error, then compares the malformed value to an integer key introduction revision, raising `TypeError`.
  2. `trust_root is None` and `events is None`. The unavailable-trust branch calls `len(events)`, raising `TypeError`.
  3. An expected source/manifest/register SHA argument is a non-string value. Direct regex matching raises `TypeError`.
- Correction: compute a safe record count; validate expected SHA/revision types before regex evaluation; compare a signing revision to the key introduction revision only when it is an actual integer. Invalid inputs return zeroed counters and an explicit fail-closed status.
- Regression tests:
  - `test_41_malformed_trust_root_revision_values_fail_closed_without_crashing`
  - `test_42_missing_trust_root_with_none_events_returns_fail_closed_without_crashing`
  - `test_43_non_string_expected_source_sha_returns_rejected_without_crashing`

## 3. F-021 — runtime trust validation did not fully enforce lifecycle schema v0.2

- Severity: MEDIUM.
- Affected module/schema: `auditor_provenance.py` and `NCVES_REV03_AUDITOR_LIFECYCLE_SCHEMA_v0.2.json`.
- Counterexamples: runtime accepted identifier/boundary values that the declared JSON Schema rejects or constrains more tightly, including short trust-root/event identifiers, out-of-range JSON-safe integers, non-RFC3339 timestamps, invalid evidence locator forms, excessive event sequence numbers, and non-byte evidence read-back values.
- Correction: align runtime checks with schema patterns and bounds for trust-root/event IDs, manifest revision, JSON-safe revisions, RFC3339 timestamps, content-addressed evidence locators and sequence maximum; reject non-byte evidence inputs without throwing.
- Regression tests:
  - `test_44_trust_root_id_must_match_schema_pattern`
  - `test_45_event_id_must_match_schema_pattern`
  - `test_46_manifest_revision_must_match_schema_pattern`
  - `test_47_evidence_locator_must_match_content_addressed_schema`
  - `test_48_trust_root_revision_is_bounded_by_json_safe_integer`
  - `test_49_event_sequence_cannot_exceed_schema_maximum`
  - `test_50_non_rfc3339_timestamps_are_rejected`
  - `test_51_non_byte_artifact_readback_fails_closed_without_crashing`

## 4. Scope and invariants

- F-019 remains the primary NCVES-AUDIT-014 finding and is tracked separately in the defect register.
- F-015 through F-018 remain source/history-level resolved as recorded by NCVES-AUDIT-014; no prior finding is reopened without new evidence.
- The frozen 250-case register and execution classes remain unchanged: 85 SUT_EXECUTED, 17 CONTROL_OBSERVED, 148 SOURCE_CAPTURE_ONLY.
- No fixtures or expected results are rewritten.
- No deterministic test key is represented as production trust.
- No independent Auditor verdict, semantic acceptance, locator verdict or Owner acceptance is created by Engineering.
- Production trust root, private-key custody, external evidence registry, ACL/WORM and monotonic checkpoint remain separate external gates.

## 5. Verification state

The initial integrated implementation at `c74c8f98109ef188e291a279420540c9485497ea` was executed by Engineering CI Run #277. The run reported success for regression, registry integration, 250-case preflight, Level-2 replay and Level-3 boundary. The artifact was downloaded and independently inspected; its ZIP digest matched GitHub's published digest and all 250 report/evidence/fixture identity checks matched. This is Engineering CI plus independent artifact-integrity inspection, not independent Auditor semantic acceptance.

This CR remains subject to independent review. The CR itself is non-normative and does not approve any NCVES contract or program-level acceptance.
