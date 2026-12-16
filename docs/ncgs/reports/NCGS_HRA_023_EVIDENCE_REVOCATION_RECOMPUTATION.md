# HRA-023 — Evidence revocation recomputation and dependent gate blocking

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-023
Change request: NCGS-CHG-042
Normative source: Documents PR #4, Rev0.3.2, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d
Status: INDEPENDENT REFERENCE MODEL AND REGISTER VERIFIED BY E-090 / NOT A PRODUCTION REVOCATION SERVICE

## 1. Normative behavior

NCGS §24.5 requires:
- evidence records remain immutable;
- revocation creates a separate record and derived REVOKED status;
- historical evidence result and bytes are preserved;
- requirement verification is recomputed from remaining valid evidence;
- if no remaining evidence is sufficient, the requirement becomes UNVERIFIED;
- dependent approval, activation, release or acceptance gates are blocked until sufficient replacement evidence is accepted.

## 2. Research gap

The source contract states these behaviors, but the EAX research tree had no independent executable reference model that covered the full chain from revocation effective time through evidence validity, requirement recomputation and dependent gate blocking.

This is an evidence/verification gap, not a claim that the normative rule itself is incorrect.

## 3. EAX independent reference model

Added:
- `.github/scripts/ncgs_evidence_revocation_oracle.py`
- `.github/scripts/test_ncgs_evidence_revocation.py`

The model:
1. validates evidence IDs and uniqueness;
2. assumes revocation issuer/authenticity checks have already passed;
3. applies an evidence revocation at or after its `effective_from`;
4. leaves the original evidence record, historical result and artifact references unchanged;
5. recomputes requirement status using a caller-supplied `is_sufficient(record)` predicate;
6. returns VERIFIED only when at least one remaining valid record satisfies that predicate;
7. returns UNVERIFIED when no remaining valid record is sufficient;
8. blocks a dependent gate if any required requirement is missing or not VERIFIED;
9. returns EVIDENCE_SUFFICIENT, not APPROVED, when all required evidence dependencies are verified.

The sufficiency predicate is injected. The oracle does not invent an evidence sufficiency policy or threshold.

## 4. Adversarial and regression coverage

Fourteen tests cover:
- active revocation and future effective_from;
- preservation of historical PASS and artifact references;
- alternative valid evidence retaining VERIFIED status;
- no remaining sufficient evidence producing UNVERIFIED;
- failed evidence not satisfying the injected predicate;
- dependent gate blocking;
- evidence-sufficient state when all dependencies are verified;
- replacement evidence restoring verification without deleting the revoked record;
- unknown revocation targets;
- duplicate evidence IDs;
- malformed and timezone-naive timestamps;
- delegation revocation not being misapplied to evidence records.

## 5. Exact-head test evidence — E-088

Candidate code HEAD:
`4953002e23011659426d926b48220c7d571e7080`

- Push run 49269067337 / job 151582318642: SUCCESS; 541 tests in 3.953s; exact branch HEAD checked out.
- NCGS PR run 49269076815 / job 151582349727: SUCCESS; 569 tests in 4.904s; merge checkout `4627d683354df3e61da62193c7918c426005a9a9`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + candidate HEAD.
- GigaChat Runner PR validation run 49269076795 / job 151582350111: SUCCESS; 569 tests in 3.853s; analyze skipped.
- All 14 new revocation-recomputation tests passed in all three suites.

## 6. Oracle independence and limitations

ORACLE INDEPENDENCE: ESTABLISHED FOR DERIVED VALIDITY, RECOMPUTATION AND GATE-STATE TRANSITIONS. The model uses a separate procedural implementation and an injected sufficiency predicate.

NOT ESTABLISHED for:
- issuer authority and authenticity;
- cryptographic signatures;
- complete discovery of all affected requirements/decisions/baselines;
- atomic and durable persistence of revocation events;
- rollback resistance and independent witness custody;
- production integration with approval, activation, release or acceptance gates.

The model assumes revocation records are already authorized and authenticated. It does not claim to implement a production revocation service.

## 7. Disposition

- NCGS-F-023: MEDIUM / REQUIRED.
- Reference model: VERIFIED in EAX research only.
- Documents normative source: NOT MODIFIED.
- NCGS source revision and spec_hash: unchanged.
- AC-019: NOT SATISFIED; remains NOT EXECUTED end-to-end.
- MTR: T-285..T-289 added under NCGS-CHG-042; MTR remains DRAFT / NOT FROZEN.

The oracle provides an independent testable model for the stated §24.5 transitions, while authentication, persistence and production integration remain separate obligations.


## 8. Register synchronization exact-head CI — E-089

EAX HEAD `9097469c4a5eba8e17a7fe2b9003e5e56c41010f` passed push run 49269508557/job 151583822365 (541 tests in 6.040s), NCGS PR run 49269517022/job 151583853349 (569 tests in 7.738s) on merge checkout `6e832559f87172048dd5ba54e20ddd7e5e556afd`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD, and GigaChat Runner validation 49269516964/job 151583851250 (569 tests in 4.090s; analyze skipped). All 14 new tests passed. HRA-023/MTR synchronization VERIFIED; AC-019 remains open.


## 9. Final register synchronization — E-090

EAX HEAD `1fa6ca8f785427a9d5814230f4332554357ef4fd` passed push run 49269912980/job 151585203647 (541 tests in 3.771s), NCGS PR run 49269920706/job 151585229841 (569 tests in 8.203s) on merge checkout `7a3404157ab4a10803e5cc5d2cbd4e0cb1eb7afd`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD, and GigaChat Runner validation 49269920677/job 151585235647 (569 tests in 4.677s; analyze skipped). All 14 new revocation-recomputation tests passed. HRA-023/MTR/evidence synchronization VERIFIED; AC-019 remains open.
