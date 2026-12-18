# ADV-01 Change Request 001 — Engineering Addendum v0.1

**Classification:** NON-NORMATIVE ENGINEERING ADDENDUM  
**Status:** DRAFT / PENDING OWNER DECISION / NOT APPROVED / NOT APPLIED  
**Parent:** `NCVES_REV03_ADV01_CHANGE_REQUEST_001.md`  
**Finding:** `AUD-01 / AUD-ADV01-SOURCE-MISMATCH / LOCATOR-MISMATCH-ADV-01`

## 1. Why this addendum exists

The pinned audit locator at `SRC-NCVES-REV02-AUDIT-LOCATOR` §15 line 553 says:

`NCGS changes during active NCVES research`

The frozen Rev0.3.2 record `NCVES-RM-ADV-01` says:

`NCVES changes during active NCVES research`

The frozen procedure and expected output refer to an NCGS source change. The mismatch remains real and must remain fail-closed. The existing Change Request proposes a successor-only scenario correction, but the original required correction also demands an **automatic/manual change trigger** and an **exact source-diff acceptance record**. This addendum specifies those controls without changing the frozen register or claiming owner approval.

## 2. Required trigger contract

A source-change trigger must be explicit and typed as one of:

- `AUTOMATIC`: a detector observes a change between exact pinned and current source identities.
- `MANUAL`: an authorized actor declares a source change against exact pinned and current source identities.

Required trigger fields:

- `mode`: AUTOMATIC or MANUAL.
- `trigger_id`: stable unique identifier.
- `source_id`: source being changed.
- `previous_source_blob_sha`: exact predecessor Git blob SHA.
- `current_source_blob_sha`: exact current Git blob SHA.
- `diff_sha256`: SHA-256 of the exact source diff.
- `triggered_at`: timestamp.
- `actor_or_detector_id`: identity of the declaring actor or detector.

The trigger is invalid if any identity, blob, timestamp or diff-hash field is absent or mismatched.

## 3. Exact source-diff acceptance record

A changed source must not be updated, rebased or treated as accepted merely because a trigger exists. A separate owner-accepted diff record is required with:

- `acceptance_status = ACCEPTED`;
- `owner_authority_verified = true` (to be independently authenticated, not inferred from a fixture);
- `decision_id` and `owner_id`;
- exact `source_id`, predecessor blob SHA and current blob SHA;
- exact `diff_sha256`, matching the trigger;
- matching `change_trigger_id`;
- `impact_analysis_ref`;
- `accepted_at` timestamp.

Missing or mismatched fields produce BLOCKED. A structurally complete record permits only REVIEW_REQUIRED / rebaseline review; it does not automatically update the source, approve a contract, activate Normative Mode or close the test.

## 4. Implemented Engineering guard

The current EAX research branch adds a deterministic guard in:

- `ncves/engine/adversarial_controls.py`
- `ncves/roadmap-rev03/test_ncgs_review_adapter.py`

The guard:
1. preserves the original frozen scenario/source mismatch as BLOCKED;
2. rejects a missing or malformed automatic/manual trigger;
3. rejects a missing or mismatched owner diff-acceptance record;
4. requires trigger and acceptance records to bind the same source, predecessor/current blobs, diff hash and trigger ID;
5. returns REVIEW_REQUIRED only when the synthetic acceptance structure is complete;
6. never authorizes source update or normative activation.

The regression uses synthetic identities and is not proof of real owner authentication. Independent Auditor must reproduce the logic with independent fixtures and challenge malformed and replayed records.

## 5. Candidate roadmap correction still required

The Documents Rev0.3.3 candidate is not edited by this addendum. Its §22.11.3 row ADV-01 should remain PARTIAL until a successor candidate explicitly includes:
- automatic/manual source-change trigger;
- exact predecessor/current source identities;
- exact source-diff hash;
- owner acceptance record bound to the exact diff and trigger;
- impact analysis and successor-only correction;
- immutable historical register/evidence;
- explicit owner decision and Independent Auditor review.

## 6. Authority and non-claims

- Frozen Rev0.3.2 register: unchanged.
- Candidate successor register: not created or frozen by this addendum.
- Documents Rev0.3.3: unchanged.
- Owner decision: PENDING.
- Owner acceptance: NOT GRANTED.
- ADV-01: PARTIAL / BLOCKED on the actual frozen scenario mismatch.
- Independent verification: NOT EXECUTED.
- Normative Mode: OFF.
