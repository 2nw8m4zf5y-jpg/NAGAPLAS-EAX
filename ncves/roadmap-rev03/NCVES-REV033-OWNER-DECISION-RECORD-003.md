# NCVES Rev0.3.3 — Owner-Delegated Decision Record 003

**Record ID:** `NCVES-REV033-OWNER-DECISION-RECORD-003`  
**Classification:** NON-NORMATIVE OWNER-DECISION EVIDENCE  
**Decision date:** 2026-12-18  
**Scope:** NCVES Rev0.3.3 research and verification work in `2nw8m4zf5y-jpg/NAGAPLAS-EAX`; bounded pilot selection and test interpretation stated below.  
**Authority basis:** The owner explicitly instructed the Engineering Assistant in the visible 2026-12-18 conversation to decide DEP-01, ADV-01, AC-018 and AC-022 on the owner's behalf, restore exact FINDING-009/010 source excerpts, and resolve the blockers.  
**Capture limitation:** This record evidences the explicit owner instruction as supplied to the assistant. It is not a cryptographic signature, trusted-key attestation, external lifecycle event, or proof of a digital signing key.  
**Normative effect:** NONE. This record does not amend NCGS, approve any contract, activate Normative Mode, open General Phase B, authorize production enforcement, or constitute independent verification.

## 1. Decision principles

1. Preserve the canonical NCGS Rev0.3.2 and frozen Master Test Register Rev0.3.2 byte-for-byte.
2. Keep every decision bound to exact source revisions and to the named synthetic/research scope.
3. Do not convert an owner decision into a functional PASS, independent verdict, lifecycle approval, or production dependency assertion.
4. Where the source is ambiguous, record the selected owner interpretation and its scope. Do not present the interpretation as text already present in NCGS.
5. The Independent Auditor remains responsible for independently deriving and issuing all 250 oracle verdicts and all 17 locator semantic verdicts.

## 2. DEP-01 — ACCEPT: preserve the strict-cycle negative-control

**Decision ID:** `NCVES-DEP01-OWNER-DECISION-002`  
**Disposition:** ACCEPT the frozen DEP-01 scenario as a deliberate synthetic strict-cycle negative-control.

For both synthetic directed edges A→B and B→A, the authorized mapping is:

| Field | Decision |
|---|---|
| `relation_type` | `CONSTRAINS` |
| `dependency_class` | `HARD_PREREQUISITE` |
| `strict_prerequisite` | `true` |

Both edges retain their original IDs, direction, owner, rationale, source locator, revision and exit condition. The graph must contain the strongly connected component `{A,B}`; the expected case disposition remains `BLOCKED`. The independent graph oracle must independently compute the SCC and verify that neither edge is deleted, weakened, reversed or relabelled.

This resolves the missing NCGS vocabulary mapping for the synthetic test. It does **not** assert that A and B represent real NAGAPLAS contracts or product components. No staged/bootstrap exception is selected for DEP-01; DEP-02's A₀→B→A₁ decision must not be copied into this distinct frozen scenario.

**Source basis:** NCGS Rev0.3.2, exact blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`, §6; frozen DEP-01 fixture and register record.

## 3. ADV-01 — ACCEPT: CR-001 and its engineering addendum

**Decision ID:** `NCVES-ADV01-OWNER-DECISION-001`  
**Accepted proposal:** `NCVES-CR-REV033-ADV01-SOURCE-SCENARIO-001` and `NCVES_REV03_ADV01_CHANGE_REQUEST_001_ADDENDUM_v0.1.md`.

The owner accepts the successor-only correction and required controls:

1. Correct the successor candidate's ADV-01 scenario to identify the changed source as NCGS, matching the pinned source trigger.
2. Require an explicit typed change trigger (`AUTOMATIC` or `MANUAL`) bound to exact source ID, predecessor/current Git blob SHAs, diff SHA-256, timestamp and actor/detector.
3. Require a separate owner-accepted source-diff record bound to the exact trigger, source, predecessor/current blobs, diff hash, impact analysis and decision identity.
4. A structurally valid synthetic record may yield only `REVIEW_REQUIRED`; it must never update a source, approve a contract, activate Normative Mode or close ADV-01 automatically.
5. Preserve frozen Rev0.3.2 and all historical evidence unchanged. Apply the correction only in a controlled successor candidate with a new identity.
6. Independent Auditor must review the exact candidate, source pins, trigger/diff guards and regression evidence before the ADV-01 semantic verdict can change.

This is acceptance of the non-normative CR proposal for controlled successor preparation. It is not acceptance of the successor register, not a freeze, and not an independent ADV-01 PASS.

## 4. AC-018 — ACCEPT: revision-specific post-approval / pre-activation interpretation

**Decision ID:** `NCVES-AC018-OWNER-INTERPRETATION-001`  
**Scope:** NCGS Rev0.3.2 only, pinned to Documents main commit `ecbdbd8784aa63882b3ae900c39596fce8a330b3`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`.

The owner selects the following interpretation of the ordinary lifecycle for this exact revision:

1. AC-018's initial-approved-set baseline manifest is generated and validated **after** the exact NCGS revision has a valid `APPROVED` lifecycle event and **before** any `APPROVED → ACTIVE` transition.
2. AC-018 is therefore a mandatory precondition for activation, not an implied prerequisite to the `IN_REVIEW → APPROVED` transition for this revision.
3. This interpretation relies on the distinction in §24.3 between approval and activation, §24.6's explicit `APPROVED`-but-not-`ACTIVE` manifest state, and §24.9's AC-018 definition. It does not reuse §24.10.
4. The one-time §24.10 exception remains limited to initial ratification of NCGS Rev0.2.0 and MUST NOT be applied to Rev0.3.2 or later by analogy.
5. A pre-approval pilot-validation manifest used for AC-022 is a separate artifact and must preserve actual states such as `DRAFT`, `PROPOSED` or `IN_REVIEW`; it is not the AC-018 initial-approved-set manifest.
6. The AC-018 implementation must independently validate deterministic JCS serialization, exact spec/meta hashes, registry snapshot, active normative set, unresolved conflicts and lifecycle event-chain heads. No missing metadata or event is fabricated.

This is an explicit owner interpretation resolving the sequencing choice for NCGS Rev0.3.2. It does not amend the NCGS text or prove that the required metadata, lifecycle records, baseline manifest or independent oracle exist. AC-018 remains NOT EXECUTED until those artifacts are generated, validated, read back and independently reviewed.

## 5. AC-022 — ACCEPT: select two bounded research pilots

**Decision ID:** `NCVES-AC022-OWNER-PILOT-SELECTION-001`  
**Scope:** NCVES Rev0.3.3 non-normative Research Mode only.

The two representative pilot contract revisions selected for AC-022 research validation are:

| Contract | Exact source | Pilot scope |
|---|---|---|
| NCGS / `NAGAPLAS-CGF-001` Rev0.3.2 | Documents main, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d` | Governance meta-contract pilot |
| SEC-001 Rev0.5 | Documents main, blob `78f3e9fa431518e325eee61635ffa729f47b60b5` | Security / IP contract pilot |

SEC-001 is explicitly `PROPOSED / DRAFT FOR REVIEW`. Its selection as a pilot does not approve it or promote its lifecycle state. NCGS Rev0.3.2's current lifecycle state likewise remains whatever its independently verified external metadata/event records establish; absent or unverifiable records must remain UNKNOWN/BLOCKED.

This decision supersedes the earlier one-contract limit in ODR-NCVES-001/004 **only for non-normative AC-022 pilot research and validation of these two exact revisions**. It does not authorize analysis of any third contract, general Phase B, normative enforcement, contract approval, source modification, or production adoption.

AC-022 may receive PASS only after both selected pilots independently pass all five required dimensions:
- metadata schema and exact source/hash binding;
- typed dependency graph and cycle/conflict validation;
- lifecycle event semantics, authority and append-only chain;
- evidence identity, integrity, read-back and provenance;
- deterministic baseline validation with actual lifecycle states preserved.

Synthetic keys, mock metadata, or EAX-only research records may test fail-closed behavior but cannot be represented as trusted production authority or as a completed AC-022 pilot validation. The required Documents-side metadata, trusted key registry, lifecycle events and baseline records must be created only through a separately reviewed, explicitly authorized Documents change. Until then AC-022's owner-selection blocker is resolved, but its external-evidence/functional gates remain BLOCKED or NOT EXECUTED.

## 6. FINDING-009 / FINDING-010 — exact source restoration

The exact detailed source is the pinned audit report:

- Source ID to use in derived successor artifacts: `SRC-NCVES-REV02-AUDIT-FINDINGS`.
- Repository/path: `2nw8m4zf5y-jpg/NAGAPLAS-EAX/ncves/отчет аудитора/NCVES_RM_AUDIT_001_Independent_Audit_Report_v1.0.md`.
- Commit: `8e83647e618dbdcdc81d3e50f1647b872025004a`.
- Blob: `dbd076dd15215aa0b0efd5c434ae1be32c0c7970`.
- FINDING-009 exact section: lines 697–710.
- FINDING-010 exact section: lines 711–726.

The source restoration addendum records the full exact excerpts and their source identity. The frozen register's existing source binding to the different Rev02 full-roadmap-audit report (blob `4e90855f1923f4f8ba47f6d3d836f3400c7a62c3`) must not be silently overwritten. A successor-only traceability correction must retain that historical binding and add the exact detailed-finding source as a separate binding.

## 7. Remaining mandatory independent work

- 250/250 independent oracles and verdicts: NOT ISSUED. Each oracle must be independently derived from the exact frozen test and source evidence, with explicit positive/negative/boundary expectations, observed result, counterexamples, common-mode analysis and evidence hashes.
- 17/17 locator semantic verdicts: NOT ISSUED. Engineering's crosswalk and preliminary assessments are not independent verdicts. ADV-01 remains pending successor-candidate and independent review.
- DEP-01: owner mapping decision ACCEPTED; implementation, SUT execution and independent graph verdict still required.
- AC-018: owner interpretation ACCEPTED; external metadata/lifecycle records, manifest generation, validator execution and independent review still required.
- AC-022: two-pilot selection ACCEPTED; all five validation dimensions and external evidence still required.
- FINDING-009/010: exact source excerpts restored in the companion addendum; successor traceability update and three-variant finding lifecycle execution still required.

## 8. Protected boundaries

- Canonical NCGS Rev0.3.2: unchanged.
- Frozen Master Test Register Rev0.3.2: unchanged.
- Documents `main`: unchanged.
- EAX `main`: unchanged.
- PR #163: remains OPEN / DRAFT / NOT MERGED.
- Normative Mode: OFF.
- General Phase B: CLOSED except for the exact non-normative research scope explicitly extended above.
- No contract is marked APPROVED or ACTIVE by this record.
- No functional PASS, independent verdict, phase/Gate PASS, user acceptance or NCVES completion is claimed.
