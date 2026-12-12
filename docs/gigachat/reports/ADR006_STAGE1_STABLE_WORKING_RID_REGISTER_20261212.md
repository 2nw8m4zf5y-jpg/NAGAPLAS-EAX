# ADR-006 Stage 1 — stable working R-ID register and GigaChat finding reconciliation

**Date:** 2026-12-12  
**Mode:** READ-ONLY / DESIGN REVIEW  
**Disposition:** Non-normative research artifact; not owner-approved; no implementation authorization  
**Baseline:** Library working-copy v7 mirrored in data/adr006-source; the sole selected working baseline for this workstream

## 1. Purpose

Stage 1 GigaChat reports have not produced a stable finding registry. Across runs, the same C02-Bxx identifier has referred to different claims, and several findings have been assigned source ranges from the wrong PART file. The latest run (#335) also failed source-coverage validation and included a reference to a nonexistent local range.

This document establishes a **working traceability index** anchored to the existing R-07…R-29 labels in PART-001. It is not a reconstruction of historical ADR-006 normative text. It provides a stable basis for independent review and a safe precondition for any later GigaChat run.

## 2. Source provenance and limits

PART-001 explicitly states:
- the complete historical ADR-006 Rev 2.1 text was not present in the audit source;
- the R-07…R-29 names are taken from the audit report's traceability matrix;
- detailed mathematical counterexamples are established only for the candidate rules explicitly described in that report;
- proposed corrections remain proposals until approved by the owner;
- Appendices B, D, E and F are missing and are not reconstructed.

Therefore:

1. R-07…R-29 are stable **working traceability anchors**, not verified historical normative IDs.
2. The table below describes the current recovery working copy and its audit material only.
3. No new R-ID is inferred for missing R-01…R-06.
4. Candidate corrections C-01…C-14 and GigaChat labels C02-Bxx do not become normative merely because they appear in the working copy or an audit report.
5. The source baseline remains RECOVERY WORKING COPY / NON-NORMATIVE / NOT APPROVED.

Primary source: PART-001.md:12-23,64-92,122-139. Additional source context: PART-002.md:74-109, PART-004.md:7-38.

## 3. Stable working requirement register

The Primary source column points to the working-copy register entry. Evidence/source points to the relevant detailed material. Statuses are independent review classifications, not accepted normative dispositions.

| Working R-ID | Requirement label | Primary source | Evidence / clarification source | Independent working disposition |
|---|---|---|---|---|
| R-07 | JoinPriority tuple | PART-001:70 | PART-004:20 | **UNDERSPECIFIED.** Tuple fields, canonical values, unique stable IDs, non-finite value policy and total tie-break order are not defined. |
| R-08 | X-junction & multi-ray topology | PART-001:71 | PART-002:1-11, 78-85; PART-003:7-100; PART-004:21 | **MIXED.** Candidate mathematical contradictions and proof gaps exist; keep each claim separate. See §4. |
| R-09 | Collinear continuation/overlap | PART-001:72 | PART-002:13-25, 78; PART-004:22 | **COUNTEREXAMPLE PROVEN.** Parallel direction plus projection overlap does not prove collinearity without transverse-distance validation. Tolerance and classification policy remain owner/specification decisions. |
| R-10 | Bevel construction | PART-001:73 | PART-002:27-41, 80; PART-004:22 | **COUNTEREXAMPLE PROVEN.** Radial endpoint scaling with scale s ≠ 1 does not preserve the offset supporting line. Replacement construction is not approved. |
| R-11 | OSNAP radius & hysteresis | PART-001:74 | PART-004:24 | **UNDERSPECIFIED.** Units, screen/world transform, zoom/rotation/non-uniform scaling, entry/exit thresholds and candidate tie-break are unresolved. |
| R-12 | Level & JoinPolicy filtering | PART-001:75 | PART-004:25 | **UNDERSPECIFIED.** Vertical overlap/touch semantics, elevation intervals and required filters are unresolved. |
| R-13 | Detach & explicit Attach | PART-001:76 | PART-004:26 | **UNDERSPECIFIED.** Detach lifetime, AutoJoin exclusion, explicit Attach, persistence and Undo/Redo semantics are unresolved. |
| R-14 | MoveWallEndpoint / MoveTopologyNode / MoveWall | PART-001:77 | PART-004:27 | **UNDERSPECIFIED.** Operation scope, affected objects, internal attachments, overconstraint handling and rollback are unresolved. |
| R-15 | Pinned nodes & geometry | PART-001:78 | PART-004:28 | **UNDERSPECIFIED.** Pin scope, blocked/allowed edits, persistence, release and overconstraint behavior are unresolved. |
| R-16 | Model validation | PART-001:79 | PART-002:43-51, 84-85 | **MIXED.** The one-sided oriented-angle check has a counterexample; minimum-angle value, reflex complement and boundary policy remain owner decisions. |
| R-17 | Semantic no-op | PART-001:80 | PART-004:30 | **PROPERTY PROVEN AS STATED / CONTRACT UNKNOWN.** Canonical state equivalence, revision behavior, derived state and persistence-byte criteria are not historically established. |
| R-18 | Node deletion & degradation | PART-001:81 | PART-002:53-57, 86; PART-004:21,31 | **CONDITIONAL COUNTEREXAMPLE PROVEN.** Graph degree can differ from unique Wall count when internal host attachment is permitted. Whether that topology is normative remains unresolved. |
| R-19 | Atomic editing & transactions | PART-001:82 | PART-004:29,32 | **PROPERTY PROVEN AS STATED / CONTRACT UNKNOWN.** Exact transaction boundary, commit, revision and Undo semantics remain unresolved. |
| R-20 | Undo/Redo & gesture rollback | PART-001:83 | PART-004:32-33 | **UNDERSPECIFIED.** Gesture boundaries, preview coalescing, Cancel restoration and external invalidation are unresolved. |
| R-21 | Spatial index lifecycle | PART-001:84 | PART-004:34 | **UNDERSPECIFIED / POTENTIAL CONCURRENCY CONFLICT.** Snapshot revision and external index invalidation behavior are unresolved. |
| R-22 | Visual snap indicators | PART-001:85 | PART-004:35 | **UNDERSPECIFIED.** Candidate/active/locked/detached/rejected states and preview/Native commit parity are unresolved. |
| R-23 | Canonical persistence | PART-001:86 | PART-004:36 | **UNDERSPECIFIED.** Explicit versus derived topology source of truth, Strict/Recovery import, migration and save/reopen invariants are unresolved. |
| R-24 | Float64 precision parity | PART-001:87 | PART-002:59-66, 88 | **NUMERIC COUNTEREXAMPLE PROVEN.** Double.compare(-0.0,+0.0) differs from numeric equality. Finite-domain validation and signed-zero canonicalization remain policy decisions. |
| R-25 | Anchor-based group snapping | PART-001:88 | PART-002:89 | **UNDERSPECIFIED.** Equal-candidate tie-break and canonical anchor identity are unresolved. |
| R-26 | OSNAP / ORTHO / GRID priority | PART-001:89 | — | **PROPERTY STATED / HISTORICAL NORMATIVE TEXT UNKNOWN.** The working report states OSNAP > ORTHO > GRID; this does not establish historical normative wording. |
| R-27 | T-junction logical topology edge intervals | PART-001:90 | PART-004:21 | **UNDERSPECIFIED.** Mapping from logical half-edge/ray intervals to physical trim intervals and endpoint ownership is unresolved. |
| R-28 | Opening clearance | PART-001:91 | PART-002:68-72, 90 | **COUNTEREXAMPLE PROVEN.** Attachment-point clearance does not establish full trim-zone clearance if the full physical interval is the protected object. Exact expansion and clearance remain unspecified. |
| R-29 | Spatial index performance & memory | PART-001:92 | PART-002:93-109; PART-004:34 | **UNKNOWN / OWNER DECISION.** Appendix E is missing; no numeric performance or memory threshold may be invented. |

## 4. R-08 subclaim separation

R-08 is a broad working requirement. Its subclaims must not be collapsed into one pass/fail Finding.

| Claim area | Exact working source | Independent disposition |
|---|---|---|
| Convex-sector asymmetric miter positivity | PART-003:7-28 | **CONTRADICTED by exact rational counterexample** under the stated arbitrary positive asymmetric half-thickness assumptions. |
| V_out / perpendicular-line construction | PART-003:30-47 | **FORMULA/DESCRIPTION INCONSISTENCY PROVEN** by direct substitution. |
| CONVEX / STRAIGHT / REFLEX classification | PART-003:49-63 | **OVERLAP PROVEN** when eps_straight > 0; a disjoint partition or precedence is missing. |
| Global simple-contour guarantee | PART-003:65-76 | **NOT PROVEN / UNDERSPECIFIED**, not disproven by the cited argument. |
| Bitwise determinism | PART-003:78-87 | **NOT ESTABLISHED.** Stable IDs, duplicate-ray handling, canonical traversal and numeric profile are missing premises. |
| Test inventory | PART-003:89-100 | **TEST-COVERAGE ACTION**, not itself a mathematical contradiction. |
| Physical-model / independent-oracle gap | PART-003:65-76 | **VERIFICATION GAP.** |
| Numeric thresholds and near-degenerate policy | PART-003:89-100 | **OWNER DECISION REQUIRED.** |

The exact rational counterexamples and their derivations are documented in ADR006_STAGE1_INDEPENDENT_SOURCE_MAP_AND_MATH_CROSSCHECK_20261212.md. This register does not restate them as new proofs.

## 5. GigaChat run-local IDs are not stable keys

Observed Stage 1 runs:
- Run #284: source-map errors began at C02-B09; the report was rejected.
- Run #48990362530: the meaning of C02-B04…B10 changed relative to run #284; report rejected for non-verbatim evidence.
- Run #48990817093: report generated a different set of Finding claims and failed source-quote/range validation.
- Run #48991712996 (#335): report generated C02-B01…B08 plus M01/M02/U01/O01 labels; source-coverage validation failed. It included PART-003.md:114-127, a range absent from the current source snapshot, and failed to provide acceptable source coverage for PART-001/PART-004.

The same C02-Bxx value must therefore be treated as a **run-local alias only**. Never infer that C02-B09 means R-09, or that C02-B10 means R-10, solely from the suffix. The source-map cross-check for run #284 is valid only for that run and must not be mechanically applied to later reports.

### 5.1 Required finding identity tuple

Every future Finding record must carry:

- working_requirement_id: R-07…R-29 (or UNKNOWN if no supported mapping)
- run_id: exact GitHub Actions run ID
- run_local_finding_id: exact model-generated label, if any
- claim_text: one stable, concise proposition
- source_part: exact PART-NNN.md
- source_range: exact local line-line range
- verbatim_quote: exact source excerpt
- classification: CONTRADICTION | UNDERSPECIFIED | OWNER_DECISION | VERIFICATION_GAP | TEST_ACTION | UNKNOWN
- independent_disposition: PROVEN | NOT_PROVEN | DISPROVEN | NEEDS_REVIEW | NOT_APPLICABLE

A run-local Finding ID must not be reused for a different claim. If a later run changes the claim attached to an ID, record it as a new claim and reconcile by R-ID plus source anchor, not by the model's suffix.

## 6. Source-coverage gate requirements before another GigaChat run

Run #335 demonstrates that a valid Finding quote alone is insufficient if the report does not cover every transmitted source part.

For Stage 1, the source manifest is exactly:
- PART-001.md
- PART-002.md
- PART-003.md
- PART-004.md

Before another run:
1. Each of the four files must have an explicit source-coverage entry.
2. Each coverage range must resolve to existing local numbered lines.
3. Each range must respect the Runner's 30-line limit; use multiple bounded ranges for larger files.
4. Coverage must not cite only a heading when substantive content is required.
5. No citation may refer to a line absent from the selected source snapshot.
6. Every Finding must map to a stable working R-ID or remain explicitly unmapped.
7. The exact quote must be present in its cited source range.
8. The report must preserve one-to-one Finding ID / claim / source mapping across the whole run.

The strict gate must not be weakened to accept broad, missing or synthesized citations.

## 7. GigaChat pause and re-entry criteria

**Current operating decision:** pause new GigaChat Stage 1 runs until the stable working R-ID register, source map and source-coverage manifest are reconciled.

Re-entry requires all of the following:
- stable R-ID-to-source map reviewed;
- all run-local C02-Bxx aliases reconciled or explicitly left unmapped;
- Stage 1 source coverage for all four PART files prepared in bounded ranges;
- owner-facing unresolved decisions separated from mathematical contradictions;
- retry prompt and Runner schema tested against the exact failure fixtures from runs #284, #48990362530, #48990817093, #48991712996;
- a fresh run's output must be independently reviewed before any Stage 1 acceptance.

No Stage 2 execution, candidate contract synthesis, or implementation follows from these partial Stage 1 results.

## 8. Status

- Working R-ID index R-07…R-29: **STABILIZED AS A NON-NORMATIVE TRACEABILITY REGISTER**.
- Historical normative status of R-07…R-29: **NOT VERIFIED**.
- GigaChat C02-Bxx labels: **RUN-LOCAL / UNSTABLE**.
- Stage 1 source-map corrections: **DOCUMENTED; CLAIMS REQUIRE INDIVIDUAL REVIEW**.
- Stage 1 GigaChat: **REJECTED / NOT ACCEPTED**.
- Stage 2 report: **OUT-OF-SEQUENCE / NOT ACCEPTED**.
- Stages 3–5: **NOT STARTED**.
- ADR-006 working baseline: **INCOMPLETE / NOT ACCEPTED**.
- C-02/R-08: **OPEN / BLOCKED**.
- Implementation Gate: **NOT AUTHORIZED**.

No normative source, PART file, product code, test register or implementation was modified.
