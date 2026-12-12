# ADR-006 Stage 1 — independent engineering cross-check and execution baseline

**Date:** 2026-12-12  
**Mode:** DESIGN ONLY / READ-ONLY with respect to ADR source and product implementation  
**Disposition:** `PRELIMINARY CROSS-CHECK / STAGE 1 NOT ACCEPTED`  
**Master mission:** [Issue #9](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/9)  
**Stage 1:** [Issue #3](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/issues/3)  
**Runner correction:** [PR #60](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/pull/60)

## 1. Authority, source identity, and scope

The only source used for this cross-check is the ADR-006 working document and its 19 split PART files in `NAGAPLAS-EAX`. The working document is not silently promoted to an approved normative contract. This report does not search for or require a separate historical file.

Source identity recorded by the Stage 1 issue:

- Source file: `ADR-006_Rev2.1_working_copy.md`
- SHA-256: `4e441480c853f6fd9930b50bcc6d484d1a259b2b05432d7c473533ec597a9f78`
- Size: 187,685 bytes
- Declared source length: 1,649 lines
- Read-only source branch: `data/adr006-source`
- Commit used by the failed Stage 1 run: `9605858e5eeaabcd611b8c28835841541011b283`

The source file and all 19 PART files remain unchanged by this work. This cross-check covers Stage 1 only (PART-001…PART-004), then records cross-part dependencies found in the later sections of the same working document. It is not a complete review of all five batches.

### 1.1 Roadmap alignment

### 1.2 Repository integrity note

During authoring, one GitHub contents-API update unexpectedly created a single documentation-only commit on `main` (`629b0a013abe5db8d0614aae64525b49acb6e567`) instead of the work branch. The only changed path was `docs/gigachat/reports/ADR006_C02_EPC_PAIRWISE_ORACLE_20261212.md`; no ADR source, PART file, Runner, CI, secret, or product file was changed. The commit was immediately reverted by normal fast-forward commit `ed71fda357cc2e9c1a908595b9d45834afc4eb7f`, whose tree SHA `33f3d2c7c6615ec27e09d2dbf4739da2155e2ee2` exactly matches the pre-incident main tree. The EPC note now resides on this work branch. Main's content tree is restored; its history retains the transparent add/revert pair.


The latest located roadmap artifact is `NAGAPLAS_MASTER_ROADMAP_v2.1_2026-12-07_PARTIALLY_UPDATED.docx`. It labels itself `PARTIALLY UPDATED / NOT FINAL` and records acceptance as `NOT ACCEPTED`. It defines a Stage 0 called “Contract & Geometry Evidence” around PC-018.2, but a text search of this artifact found no explicit `ADR-006` or `C-02/R-08` mapping.

Accordingly, this task is treated as the owner's explicitly assigned **AUDIT / DESIGN ONLY** work in NAGAPLAS-EAX. I do not invent a roadmap stage, axis, group, or function mapping for ADR-006. Roadmap alignment for this exact contract is `BLOCKED / NOT VERIFIED` until an owner-approved roadmap source explicitly maps it. This does not block the bounded read-only contract review; it blocks claims of product-roadmap alignment or product execution.

## 2. Execution evidence and current batch state

### Stage 1

Two recent live attempts are recorded:

| Run | Result | Evidence |
|---|---|---|
| [48967727495](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/48967727495) | `FAIL / NOT ACCEPTED` | Source-coverage quote for PART-001 differed in exact case (`Bimob` vs `BIMOB`). |
| [48968256131](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/48968256131) | `FAIL / NOT ACCEPTED` | Finding IDs in severity groups were not parsed; PART-003 ranges 114–118 and 119–127 were outside the actual local source range. |

The repository-secret preflight step succeeded in both runs. The workflow did not print the secret value. Therefore the observed failures are not evidence of a missing API key.

PR #59 was merged and addressed exact source-coverage case normalization. The second attempt's diagnostics show the source-coverage addenda for PART-001, PART-002, and PART-004 passed. The remaining second-run failures were Finding parsing and invalid local citations.

PR #60 addresses the observed bold-ID parser form and routes invalid citations to bounded evidence repair using the original PART source. Its validation run [48972740449](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/48972740449) passed Python syntax and the complete regression suite (187 tests). The `analyze` job was skipped because this was a pull-request validation run; no live GigaChat analysis was performed after the fix. PR #60 remains open and Draft.

**Conclusion:** Stage 1 has not passed the GigaChat quality gate on the corrected Runner, and it has not passed independent engineering acceptance.

### Stage 2

Issue #5 contains an earlier rejected attempt for a missing separate Clause Register, followed by a GigaChat report comment for PART-005…PART-008 (comment ID `7647037854`; reported usage 12,223 tokens). The report was generated before Stage 1 had been accepted, so execution was out of the master mission's required sequence. No independent acceptance artifact for Stage 2 is recorded in the repository.

**Disposition:** preserve the report as preliminary evidence; do not count Stage 2 as accepted or complete.

### Stages 3–5

Issues #6, #7, and #8 remain held. No accepted GigaChat report or independent acceptance record was found for PART-009…PART-019.

### Batch status

| Stage | Source | Current disposition |
|---|---|---|
| 1 | PART-001…004 | Rejected attempts; corrected Runner PR pending; independent acceptance not passed |
| 2 | PART-005…008 | Report comment exists; out of sequence; independent acceptance absent |
| 3 | PART-009…012 | Not run |
| 4 | PART-013…016 | Not run |
| 5 | PART-017…019 | Not run |

The master status remains `INCOMPLETE / NOT ACCEPTED`.

## 3. Stage 1 source cross-check

### 3.1 Clause register completeness

PART-001 contains 23 rows, R-07 through R-29, at local lines 68–92. The older committed report `ADR006_STAGE_1_GIGACHAT_REPORT_20261211.md` omitted R-17 and R-22, which are present at PART-001 lines 80 and 85. The accompanying independent acceptance correctly rejected that report.

The later live attempt (run 48968256131) included both R-17 and R-22 and contained all 23 rows. This corrects the old report's omission, but does not make the later attempt accepted: its quality gate failed for separate parser and citation defects.

### 3.2 C02-B01 — convex sector with unequal positive half-thicknesses

The older committed report incorrectly described B01 as a reflex-sector finding and cited PART-003 lines 1–3. That is a different example: the 0°/6°/12° fan has sectors 6°, 6°, and 348°.

The actual B01 counterexample is the **convex** 170° sector with unequal positive half-thicknesses, PART-003 lines 7–28. Under the line equations stated in the source:

`s_i = (h_{i+1}^R + h_i^L cos θ) / sin θ`.

For `θ=170°`, `h_i^L=1.0`, and `h_{i+1}^R=0.01`, the numerator is negative while `sin θ` is positive. Thus `s_i<0`; numerically `s_i≈−5.613694 m` and `s_{i+1}≈5.702058 m`. This verifies the counterexample under the stated candidate geometry. It does not establish which fallback the product must choose; that remains a contract/owner decision.

The later live attempt corrected the B01 description and cited PART-003 lines 9–28. That correction is substantively appropriate.

### 3.3 C02-B02 — V_out construction

PART-003 lines 30–47 describe the inconsistency. If `C_i^L=N+h_i^L n_i^L`, then the line through `C_i^L` perpendicular to the supporting line has direction `n_i^L` and passes through `N`. The corresponding line through `C_{i+1}^R` also passes through `N`. For non-parallel normals, their unique intersection is `N`, not the stated vector sum `V_out`. The finding is valid under the geometry described in the source.

### 3.4 C02-B03 — sector classification around π

PART-003 lines 49–63 describe overlapping predicates when `eps_straight>0`: angles just below π can satisfy both CONVEX and STRAIGHT; angles just above π can satisfy both REFLEX and STRAIGHT. The predicates need mutually exclusive domains or an explicit canonicalization rule. A report citation ending at line 62 omits the source's final warning at line 63.

### 3.5 C02-B04 — global simple boundary and local ownership

The Stage 1 finding is valid as a warning that the local sector rules in the reviewed proposal do not, by themselves, prove a correct global physical boundary.

However, the full working document later adds a conditional theorem: §16 (source lines 648–686) claims a single simple polygonal boundary for the exact finite common-node half-strip union under strictly positive left/right thicknesses and positive finite lengths. That later theorem must be independently audited; it cannot be ignored or treated as already accepted.

More importantly, §19 (source lines 815–916) corrects the scope: the boundary of the whole-edge footprint union is not itself a junction-owned output because it can include remote wall caps and geometry owned by neighboring nodes. The local solver's proposed output is exposed boundary fragments plus exact interface ports, not a closed standalone polygon. Therefore final synthesis must distinguish:
- the mathematical boundary theorem for the full common-node union;
- the local junction ownership/trim partition;
- the open port and regular-wall-body conformity obligations.

A Stage 1 report that merely repeats “global simple polygon not proven” without reconciling §§16 and 19 is incomplete as a full-document conclusion.

### 3.6 C02-B05 — determinism

PART-003 lines 78–87 states that angular sorting alone does not prove bitwise determinism and lists additional requirements: stable unique IDs, duplicate/coincident-ray policy, canonical cycle start, orientation, vertex normalization, serialization, and a defined numeric reproducibility profile. The latest live report cited lines 78–85, which omit the direct conclusion at line 87. A complete citation should include lines 78–87.

Later §18.3 defines a candidate canonical output ordering, but later numerical sections still leave compiler/FENV/FTZ/DAZ/ABI conformance unknown. Therefore bitwise cross-platform determinism is not closed.

### 3.7 B06–B08 and mathematical review citations

The latest live report's local citations need the following correction before any acceptance:

| Finding | Reported citation | Cross-check |
|---|---|---|
| C02-B06, additional test obligations | PART-003:103–113 | The actual test proposals are PART-003:91–100. |
| C02-B07, physical model/global oracle | PART-003:114–118 | Invalid local range; PART-003 has only 115 local lines. The relevant discussion is PART-003:65–76. |
| C02-B08, unresolved thresholds | PART-003:119–127 | Invalid local range. The relevant source is PART-003:89–100, especially line 100. |
| M01, bevel radial scaling | PART-003:29–39 | Wrong PART. The source is PART-002:27–41. |
| M02, minimum angle/reflex complement | PART-003:48–51 | Wrong PART. The source is PART-002:43–51. |

The strict gate correctly rejects the out-of-range B07/B08 references. The M01/M02 errors are semantic source-attribution defects: their cited PART-003 lines exist, but they do not contain the claimed bevel/minimum-angle material. A line-existence validator alone cannot establish semantic relevance.

## 4. Corrected local evidence map for a Stage 1 rerun

The following ranges were checked against the actual local PART files. They are evidence guidance, not a replacement for the model's substantive reasoning:

| Finding/topic | Correct source range |
|---|---|
| C02-B01 — convex 170° unequal-thickness counterexample | PART-003.md:7–28 |
| C02-B02 — V_out / perpendicular-line inconsistency | PART-003.md:30–47 |
| C02-B03 — overlapping sector classifications | PART-003.md:49–63 |
| C02-B04 — missing premises for global boundary claim | PART-003.md:65–76 |
| C02-B05 — limits of angular sorting / determinism | PART-003.md:78–87 |
| C02-B06 — required R08-09…R08-14 test additions | PART-003.md:91–100 |
| C02-B07 — physical model and independent union oracle | PART-003.md:65–76 |
| C02-B08 — owner-controlled thresholds | PART-003.md:89–100 |
| M01 — bevel radial scaling | PART-002.md:27–41 |
| M02 — minimum angle and reflex complement | PART-002.md:43–51 |

Do not cite PART-003.md:114–127. Those ranges exceed the file's local line count and cannot support any finding.

## 5. Current whole-document closure blockers discovered in the same source

The later sections of the working document show that C-02/R-08 is not merely waiting for a better Stage 1 report. The current candidate has several independent closure obligations:

1. **Local ownership and trim stations (§19.2):** the partition invariant `τ_A+τ_B≤ℓ_e` is stated, but the exact rule computing/limiting each `τ` remains underspecified and must reconcile R-07, R-10, and R-27.
2. **Interface ports (§19.3, §20.2–20.3):** exact port clearance, unsplit exposure, canonical segment identity, and exact conformity with the regular wall body remain proposed, not accepted.
3. **Short-wall regime (§20.4):** strict atomic fail-fast versus super-junction clustering is an explicit owner decision. Blind clamping is prohibited by the candidate.
4. **Projection error (§21.2):** the proposed operation-level binary64 projection error bound is explicitly not proven.
5. **SAT error budget (§22.3–22.4):** the submitted `eps_dir`, `eps_cs`, and `E_sat_total` expressions were rejected as proven bounds; operation-level derivation is required.
6. **TwoSum and IntervalAdd (§23.10–23.13):** the proof provenance and composition/range transfer obligations remain conditional or open; a single-call endpoint bound is not automatically closed under arbitrary composition.
7. **Complete arithmetic/SAT DAG (§23.14):** transfer functions are proposed/formalized, but the complete SAT-DAG transfer table and exact outward binary64 primitives are not complete.
8. **Target conformance:** compiler, FENV, FMA/reassociation, gradual-underflow, FTZ/DAZ, ABI and runtime behavior remain `UNKNOWN / NOT VERIFIED`.
9. **Acceptance evidence:** candidate tests remain `NOT FROZEN` or `NOT EXECUTED`; production and Android ABI conformance evidence is absent.

The source's latest status at §23.14.9 is explicit: exact outward binary64 primitives are underspecified; the complete SAT-DAG transfer table is not complete; compiler/FENV/FTZ/DAZ/ABI conformance is unknown; tests are not executed; C-02/R-08 is `OPEN / BLOCKED`; Implementation Gate is `NOT AUTHORIZED`.

## 6. Required owner decisions versus engineering obligations

Do not ask the owner to decide matters that can be proven mathematically. Keep the following separate:

**Owner/source decisions still required**
- Approval of the physical wall-footprint and thickness semantics as the product contract.
- Acceptance of strict positive half-thickness inputs, or an explicit alternative for degenerate/one-sided footprints.
- Choice of short-wall behavior: strict fail-fast or a formally specified super-junction mode.
- Approval of the local trim/port ownership policy and the production algorithm family (bounded local arrangement or a proven analytic solver).
- Acceptance of world-space output/clearance budgets and any normative thresholds.
- Policy for the external TwoSum theorem and the approved numerical/compiler target profile.

**Engineering work that must be completed without delegating the proof to the owner**
- Derive and verify every arithmetic/SAT error bound against an explicit operation graph.
- Complete the interval transfer table for every consumer node and prove the composition rules.
- Specify exact outward binary64 enclosure primitives and all exceptional-range behavior.
- Prove local port isolation/conformity properties from the accepted definitions.
- Build independent finite oracles and adversarial fixtures; mark unexecuted tests honestly.
- Verify actual target compiler/runtime/FENV behavior before claiming conformance.

## 7. Execution sequence from this checkpoint

1. Keep the ADR working document and all 19 PART files read-only.
2. Complete human review of PR #60. Do not weaken source/citation validation. Its passing unit suite is not a live GigaChat pass.
3. After PR #60 is merged under the mission's authorization rules, rerun Stage 1 only. The corrected Stage 1 prompt must use the evidence map in §4 and preserve all 23 R-07…R-29 rows.
4. Independently review the corrected Stage 1 output. A GigaChat quality-gate pass is necessary but not sufficient.
5. Only after Stage 1 is accepted, rerun/reconcile the existing Stage 2 report and then execute Stages 3, 4, and 5 in order.
6. Produce a cross-part dependency matrix and one candidate consolidated contract only after all five accepted batch inputs exist.
7. Freeze the finite test/oracle register, close owner decisions, then conduct independent final review. Keep Implementation Gate `NOT AUTHORIZED` until the required evidence exists and the owner authorizes the next stage.

## 9. Additional algebraic cross-check — §23.14.8 SAT extrema

The interval-extrema statement in §23.14.8 needs a wording correction. Let each exact projection value satisfy `a_i∈[a_i^-,a_i^+]`. Then the exact minimum is safely enclosed by

`min_i(a_i) ∈ [min_i(a_i^-), min_i(a_i^+)]`,

and the exact maximum is safely enclosed by

`max_i(a_i) ∈ [max_i(a_i^-), max_i(a_i^+)]`.

**Proof for the minimum:** every `a_i≥a_i^-≥min_j(a_j^-)`, so `min_i(a_i)≥min_j(a_j^-)`. Choose an index `k` attaining `min_j(a_j^+)`; then `min_i(a_i)≤a_k≤a_k^+=min_j(a_j^+)`. The maximum proof is symmetric. These are valid conservative enclosures even when the projection intervals are correlated; correlation may make them wider, but cannot make them unsound.

The source first says that `A_min=[min_i a_i^-, min_i a_i^+]` “is not a correct formula” and then defines `minA_lo=min_i a_i^-`, `minA_hi=min_i a_i^+`, which is the same formula. The sentence is internally inconsistent. It should say that the two extrema must be computed independently from the lower and upper bounds, not selected from one common vertex index.

The subsequent lower gap formula `g_AB_lo=down(minB_lo-maxA_hi)` is a sound lower enclosure of `min(B)-max(A)`, provided every projection interval is a genuine outward enclosure and `down` is a correctly directed primitive.

One additional semantics point remains: §22.2 states the physical-clearance target using `gap ≥ d_phys`, while §23.14.8 requires the strict inequality `g_lo > d_phys*norm_hi`. The latter is conservative and sound, but rejects the equality boundary. If exact equality is intended to satisfy “at least d_phys,” the comparison should use a proven outward upper bound for the threshold and a non-strict comparison; otherwise the contract must explicitly define strict separation. This is a contract-completeness issue, not evidence that the current strict test can falsely certify an unsafe result.

**Disposition:** extrema enclosure equations are `PROVEN SOUND` as conservative interval bounds; §23.14.8 wording is `NEEDS CLARIFICATION`; equality policy is `UNDERSPECIFIED`; actual directed-rounding primitives remain `NOT SPECIFIED / NOT IMPLEMENTED`.

## 10. Final disposition

- ADR-006 full review: `INCOMPLETE / NOT ACCEPTED`.
- Stage 1: `NOT ACCEPTED`; rerun required after PR #60 is merged.
- Stage 2: preliminary report exists, but no independent acceptance; rerun/reconcile after Stage 1.
- Stages 3–5: not run.
- C-02/R-08: `OPEN / BLOCKED`.
- Source PART files and working document: unchanged.
- Product implementation: not started or authorized by this work.
- Implementation Gate: `NOT AUTHORIZED`.

This report is an independent cross-check and workstream checkpoint. It is not an approval, a normative ADR amendment, a completed audit, or evidence that any production test ran.


## 6. EPC pairwise-oracle revision log (2026-12-12)

The EPC note received a documentation-only precision update after a second mathematical review.

- File: docs/gigachat/reports/ADR006_C02_EPC_PAIRWISE_ORACLE_20261212.md
- Previous blob SHA: bdee4a2d1705ad39b7e6871c37c0d539b0d3316c
- Updated blob SHA: e90eff14feebd0c9ecd000562b30e3ed01e5dfaf
- Commit: 2ac69507cc222d412f662284f789da6fb674ad18
- Branch: work/adr006-stage1-crosscheck-20261212

Exact delta: the pairwise derivation now states the finite-positive station domain explicitly; recognizes lower-dimensional feasible sets (segments/points) as well as polygons; requires exact/certified handling of parallel line-edge cases and objective comparisons rather than implying that a generic polygon clip is division-free; defines the all-pairs-empty case without taking a maximum over an empty set; and explicitly limits the proof to EPC clause 1 plus its sufficient station bound. EPC clauses 2–5, port conformity, local arrangement correctness, and global boundary correctness remain unproved by this note.

The updated file was fetched back from the same branch and compared byte-for-byte with the submitted content (readbackExact=true). This was a textual persistence check only; no executable geometric test suite was run. The update remains PROPOSED, is not owner-approved normative text, and does not change C-02/R-08 or Implementation Gate status.


## 7. EPC non-emptiness proof and exact-rational fixture log (2026-12-12)

The EPC pairwise oracle was refined again after deriving a consequence of its own stated domain assumptions.

- EPC note previous blob SHA: e90eff14feebd0c9ecd000562b30e3ed01e5dfaf
- EPC note updated blob SHA: 4db3f31f55dd9ca4003681e73a588b2a69024696
- EPC note commit: 7b8b5a7e6224c98a2b3a8603a2318a1b3b58c451
- EPC note read-back: exact content comparison succeeded.

New proof: for every eligible pair under 0<τ_j<∞ and strictly positive half-thicknesses, choose r=0 and sufficiently small v=δ>0 in the j-footprint coordinates. Then (v,r) lies strictly inside the rectangle and both strip inequalities. The basis transform is an invertible rotation, so F_ij has nonempty interior. Its t-axis projection is therefore a nondegenerate closed interval, and t_ij^max exists for every eligible pair. The earlier empty-pair-set branch was removed; the only vacuous case is when there is no other eligible incident primitive.

An exploratory exact-rational calculation also checked near-parallel and near-antiparallel Pythagorean direction pairs with asymmetric widths. It returned four clipped-region vertices in each fixture and exact t_max values 70193/50005 and 40/10001 respectively. These are recorded as two reproducible sanity fixtures only, not as a general proof or production test.

Status remains PROPOSED / NOT OWNER-APPROVED. The proof still covers only EPC clause 1 and the sufficient station bound; clauses 2–5 and production conformity remain open. No ADR source/PART file, product code, tests, or CI configuration was changed.


## 8. Stronger exact-rational EPC clipping fixtures (2026-12-12)

A second independent execution identified a limitation in the first §7.6 rational fixtures: their strip constraints were redundant, so those examples checked objective evaluation but did not exercise polygon clipping. The EPC note preserves them as historical sanity checks and adds nontrivial fixtures in §7.7.

- EPC note previous blob: 4db3f31f55dd9ca4003681e73a588b2a69024696
- EPC note current blob: 1cf0cb3642b007225080a68c5babcd409b4f722a
- EPC note update commit: 92c1bc70f10eaf2cee8e5cf81e6176d066fc1bea
- Exact rational reference implementation is embedded in §7.7; it uses only Python's standard-library Fraction type.
- The embedded reference was executed independently and both exact assertions passed: near-parallel t_max = 70057/49995; near-antiparallel t_max = 8/9999. Each clipped quadrilateral has four newly generated vertices; none of the original rectangle corners survives.
- EPC note was fetched back from the branch and matched the submitted content exactly.

This is a finite exact-arithmetic verification of the two listed fixtures only. It does not prove general clipping correctness, validate a production implementation, close EPC clauses 2–5, or change any acceptance/authorization state.


## 9. Exact six-vertex clipping bound fixture and oracle correction (2026-12-12)

The EPC note now includes an exact-rational fixture that attains six clipped vertices, exercising the upper bound stated in its linear-optimization section.

- EPC note previous blob: 1cf0cb3642b007225080a68c5babcd409b4f722a
- EPC note intermediate six-vertex blob: 1d109da17ecf83a1391df453cbd1cc94cfac5c98
- EPC note latest blob: 93886d8f31bafb190bc35cdad06d04fa4400a191
- Latest EPC note commit: 1c71dd91dc180bf8281c86a4e9a40510b2d5cd71
- Exact six-vertex fixture: c=-35/37, σ=12/37, τ_j=5/4, h_i^R=1/13, h_i^L=2/5, h_j^R=9/23, h_j^L=2/5. Exact clipping yields six vertices and t_max=108/851.
- The embedded Python reference oracle was generalized to accept per-fixture τ and thickness parameters. This corrects an intermediate documentation defect where the newly added six-vertex case had been inserted into the case list but the fixture function still hardcoded the §7.7 dimensions.
- The generalized exact-rational oracle was executed; all three assertions passed (two clipped quadrilaterals and one six-vertex polygon).
- Latest EPC note was fetched back and compared exactly with submitted content.

Evidence remains limited to these three exact rational fixtures. The general upper-bound proof still rests on the geometric argument that clipping a rectangle by two parallel half-planes yields at most six extreme points; the finite fixture demonstrates attainability, not the universal bound. No production tests or implementation were run.


## 10. Six-half-plane proof for the EPC clipping vertex bound (2026-12-12)

The EPC note now gives the general vertex-count argument explicitly: the clipped feasible set is the intersection of four rectangle half-planes and two strip half-planes. Under Lemma 2's positive-domain assumptions it has nonempty interior, so its bounded convex polygon has at most six sides and at most six vertices. If degeneracies outside those assumptions are admitted, a segment, point, or empty set has at most two extreme points.

- EPC note previous blob: 93886d8f31bafb190bc35cdad06d04fa4400a191
- EPC note latest blob: 69df7d62e5f06af9a8bfa8a84d61410fa21fc44c
- EPC note update commit: 17e4c9428c8ed8df775d840f627b3e7071a8b7b3
- Exact six-vertex fixture from §7.8 demonstrates that the bound is attainable; it is not used as a substitute for the six-half-plane proof.
- The updated EPC note was fetched back and matched exactly.

Current proof status: `PROVEN` for the at-most-six vertex bound under the stated half-plane model; the exact rational fixtures are `VERIFIED` for their listed inputs only. This still does not establish the coupled trim solver or EPC clauses 2–5.
