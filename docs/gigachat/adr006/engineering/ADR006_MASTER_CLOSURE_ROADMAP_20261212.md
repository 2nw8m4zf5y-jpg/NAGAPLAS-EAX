# ADR-006 — Master Closure Roadmap

**Document kind:** Engineering control roadmap  
**Date:** 2026-12-12  
**Status:** WORKING ROADMAP / NOT A CONTRACT AMENDMENT / NOT OWNER-APPROVED  
**Repository:** 2nw8m4zf5y-jpg/NAGAPLAS-EAX  
**Source mirror:** docs/gigachat/adr006/source/PART-001.md … PART-019.md  
**Source manifest SHA-256:** 4e441480c853f6fd9930b50bcc6d484d1a259b2b05432d7c473533ec597a9f78  
**Source extent:** 19 parts; 1,649 source lines; 148,267 Unicode characters  
**Related candidate baseline:** ADR006_CANDIDATE_CONTRACT_REV2.5.md (Rev 2.4, Rev 2.3 and earlier candidates preserved)  
**Related synthesis:** ADR006_ENGINEERING_SYNTHESIS_20261212.md

> This roadmap organizes the work required to reach a defensible ADR-006 closure decision. It does not restore the historical original, amend source PART files, approve candidate semantics, prove production conformance, or authorize implementation. The source remains labelled RECOVERY WORKING COPY / NON-NORMATIVE / NOT APPROVED.

---

## 1. Mission and closure objective

The objective is to move ADR-006 from a partially recovered working source and a set of candidate engineering conclusions to a complete, traceable, independently reviewed and owner-accepted contract.

The roadmap covers five engineering stages and all 19 source parts:

1. Requirements, provenance and initial contradictions — PART-001…PART-004.
2. Global physical geometry and mathematical theorem scope — PART-005…PART-008.
3. Local junction ownership, ports and coupled station feasibility — PART-009…PART-012.
4. Exported geometry, clearance certification and floating-point obligations — PART-013…PART-016.
5. TwoSum, interval arithmetic and compositional range assurance — PART-017…PART-019.

The final outcome is not merely a report. It is a controlled closure package containing a reviewed contract candidate, stable requirement register, resolved owner decisions, mathematical proof dossier, independent oracles, finite acceptance tests, implementation-conformance evidence where applicable, independent audit, provenance record and explicit owner acceptance.

## 2. Authority, source and precedence

### 2.1 Source authority

The current source mirror is the selected working source for this workstream. Its provenance label is preserved. It is not represented as the historical original ADR-006 Rev 2.1.

The source manifest identifies 19 line-boundary parts and the source digest above. The engineering synthesis records that the five batches cover original source lines 1–399, 400–785, 786–1111, 1112–1411 and 1412–1649 respectively.

### 2.2 Precedence rules

When sources disagree, preserve the conflict and apply this order:

1. The owner's latest explicit decision controls authorization and product-semantic choices.
2. The selected source mirror controls what the current working source actually says.
3. The candidate contract controls only proposed consolidated semantics; it is not normative until explicitly adopted.
4. Mathematical proof controls only claims under its stated premises.
5. Tests and CI control only the exact behavior actually executed against the exact identified artifact.
6. Independent audit controls the independent-review verdict, not owner approval.

Do not infer missing Appendix B, D, E or F content. Do not silently convert working R-07…R-29 labels into historically verified normative IDs. Do not silently promote C-01…C-14 or candidate defaults into approved requirements.

### 2.3 Scope boundaries

This is contract closure, not authorization to modify product implementation. Source PART files, the recovery working copy, product code and CI workflows remain protected unless a separate explicit authorization covers a specific change.

A successful EAX Runner regression suite is not proof of geometry correctness. A mathematical proof is not proof that production code implements it. A GigaChat report is not an acceptance decision.

## 3. Verified baseline at roadmap creation

The following baseline is recorded from the current engineering workstream:

| Item | State | Meaning |
|---|---|---|
| Source decomposition | VERIFIED AS REPOSITORY MANIFEST | PART-001…PART-019 are present in the source mirror |
| Engineering review | REVIEWED | All five source batches were reviewed in the independent engineering synthesis |
| GigaChat review of this five-stage synthesis | NOT EXECUTED | The latest five-stage engineering pass was completed without GigaChat |
| Earlier GigaChat Stage 1 reports | REJECTED | Earlier failed reports are not retroactively accepted |
| Candidate engineering contract | CREATED / NOT OWNER-APPROVED | Consolidated candidate exists in the related PR |
| Mathematical dossier | PARTIALLY PROVEN | Proofs are conditional on explicitly stated premises |
| Numerical assurance | INCOMPLETE | Several operation-level and target-conformance obligations remain |
| Owner decisions | OPEN | Non-derivable product and numeric decisions remain |
| Production geometry tests | NOT EXECUTED | EAX Runner tests do not count as production geometry tests |
| Native/Kotlin and target ABI parity | NOT EXECUTED | Requires target-specific evidence |
| Independent auditor acceptance | NOT CONDUCTED | Engineering review is not an independent auditor verdict |
| Implementation Gate | NOT AUTHORIZED | No implementation permission follows from this roadmap |

The EAX workflow run 49017241884 for the candidate PR completed with conclusion SUCCESS on head SHA ff433ed2060034736fb93240370d763bb139a745. Its scope is the configured EAX validation workflow; it does not prove ADR-006 geometry or production conformance.

## 4. Five-stage roadmap

### Stage 1 of 5 — Requirements, provenance and initial contradictions

**Source:** PART-001…PART-004  
**Original source lines:** 1–399  
**Primary objective:** establish the traceable requirement model and identify contradictions without inventing missing normative text.

#### Work packages

- Build the source manifest and verify the identity, order, line boundaries and complete coverage of all 19 parts.
- Extract the working requirement register R-07…R-29 and preserve the distinction between working traceability anchors and historically verified normative IDs.
- Define the vocabulary and model terms only to the extent supported by source evidence.
- Reconcile source claims, audit findings, candidate corrections and owner additions.
- Reproduce the initial mathematical counterexamples:
  - F-001: asymmetric convex miter does not guarantee positive intersection parameters.
  - F-002: the V_out formula does not match the described perpendicular-line intersection.
  - F-003: angle-class predicates overlap around pi.
  - F-004: angular sorting alone does not establish deterministic output.
  - F-005: distinguish the global boundary theorem from local junction ownership.
- Cross-check R-09, R-10, R-16, R-18, R-24, R-28 and the other R-ID summaries against exact source ranges.
- Build a stable Finding identity and source-citation manifest. Run-local aliases such as C02-Bxx must not be mistaken for permanent Finding IDs.
- Record every unresolved term, absent appendix, unknown threshold and owner decision.

#### Required artifacts

1. Source provenance and coverage report.
2. Stable working R-ID register.
3. Finding register with stable IDs.
4. Requirement-to-source-to-evidence traceability matrix.
5. Contradiction and counterexample register.
6. Owner decision and unknowns register.

#### Exit gate S1

- All four PART files are covered by exact, valid source references.
- Every Finding has stable identity and a traceable source range or an explicit unsupported disposition.
- No Finding relies on nonexistent lines, unsupported paraphrase or a citation outside its declared source range.
- The distinction between source fact, mathematical result, candidate proposal and owner decision is explicit.
- All material gaps and missing source material are recorded.

**Current disposition:** Engineering review completed for this batch. Earlier GigaChat Stage 1 reports remain rejected. Formal Stage 1 acceptance is not claimed.

### Stage 2 of 5 — Global physical geometry and theorem scope

**Source:** PART-005…PART-008  
**Original source lines:** 400–785  
**Primary objective:** define the mathematical physical-footprint model and state exactly what its theorems do and do not prove.

#### Work packages

- Reconcile common acceptance properties: permutation invariance, atomic failure, no-op stability, edit reversibility, persistence round-trip, incremental/full equivalence, independent integrity oracle and preview/commit consistency.
- Define the candidate finite half-strip footprint and its input domain.
- Define the union U and exposed-boundary semantics without relying on an unqualified sector-local miter construction.
- Review the planar arrangement predicates, coincident edges, vertex-on-edge cases, canonical boundary representation and output rounding requirements.
- Verify the S1–S4 proof chain under its exact premises:
  - radial/star-shaped property;
  - angular support connectivity;
  - connected interior;
  - one simple polygonal boundary for the exact finite union.
- Preserve the theorem's restrictions: common node, finite half-strips, positive finite lengths, strictly positive left and right half-thicknesses, exact mathematical geometry.
- Reproduce the one-sided-thickness degeneracy counterexample D-01.
- Decide how unsupported and degenerate inputs are represented: controlled rejection, a separately specified boundary-graph mode, or another explicitly approved policy. Do not invent epsilon geometry.
- Separate physical union semantics from logical topology, host/branch identity, trim ownership and local node output.

#### Required artifacts

1. Formal definitions and assumption ledger.
2. S1–S4 proof dossier with explicit hypotheses and conclusions.
3. D-01 exact counterexample record.
4. Independent set-membership and boundary oracle specification.
5. Degeneracy and input-domain decision record.
6. Canonical boundary and numeric construction obligations.

#### Exit gate S2

- Each theorem has a complete proof under explicit premises.
- Every conclusion is limited to those premises.
- Degenerate cases have explicit candidate behavior and owner disposition.
- The independent oracle does not duplicate the production algorithm.
- No global-union theorem is used as proof of local junction ownership.
- The owner has accepted the physical footprint and degeneracy semantics before they become normative.

**Current disposition:** Engineering review completed. S1–S4 are mathematical results under candidate assumptions, not proof of production arrangement correctness or historical source conformance.

### Stage 3 of 5 — Local ownership, interface ports and coupled feasibility

**Source:** PART-009…PART-012  
**Original source lines:** 786–1111  
**Primary objective:** turn global physical geometry into a correct local junction contract with explicit endpoint ownership and port constraints.

#### Work packages

- Define the local output domain and clip incident footprints to endpoint-owned trim intervals.
- Define boundary fragments, interface ports and the regular wall-body interval.
- Prove and test interval ownership:
  - endpoint trims are nonnegative;
  - trim sum does not exceed wall length;
  - endpoint intervals and regular body cover the edge without gaps or positive-length double ownership.
- Separate physical boundary geometry from logical Wall/Node identity and host/branch ownership.
- Define Exact Port Clearance (EPC) as separate obligations:
  1. relative-interior port disjointness from every other closed clipped footprint;
  2. no forbidden arrangement vertex, crossing or coincident interval on the port;
  3. exact canonical full-port representation and seam ownership.
- Preserve the exact pairwise oracle and the distinction between a strict sufficient station threshold and a complete endpoint-owned feasibility definition.
- Specify the coupled station-feasibility system. A fast sufficient test must not report infeasibility merely because its sufficient inequality fails.
- Prove the active-piece/disjunctive solver's completeness only if all feasible pieces are enumerated and the objective and deterministic tie-break are specified.
- Define duplicate same-direction ray behavior. Do not silently merge logical identities.
- Define short-wall behavior:
  - trim equality: one shared seam identity or an explicitly selected rejection;
  - trim overrun: atomic rejection or an explicitly approved joint-cluster model.
- Define deterministic output under input permutation and stable logical IDs.
- Connect R-07 priority, R-08 local geometry, R-10 bevel, R-12 eligibility, R-19 transactions and R-27 edge intervals.

#### Required artifacts

1. Local ownership contract.
2. Port and EPC formal contract.
3. Pairwise exact oracle and adversarial fixtures.
4. Coupled station-feasibility proof and finite solver specification.
5. Duplicate-ray and short-wall decision records.
6. Differential test register for local arrangement and any analytic fast path.

#### Exit gate S3

- Every local fragment and port has unambiguous ownership.
- No remote wall cap leaks into a local junction result.
- Port clearance and full-port conformity are separately checked.
- The coupled solver is complete for the declared finite domain, or returns NOT CERTIFIED rather than false infeasibility.
- Short-wall and duplicate-ray policies are explicit and deterministic.
- Independent oracle fixtures cover the boundary cases and are not derived from production output alone.
- Owner decisions affecting logical ownership and product semantics are accepted.

**Current disposition (updated 2026-12-13):** Pairwise active-piece construction is PROVEN under exact premises; the rational coupled-LP certificate path is CI-VERIFIED; and the multiquadratic coupled-LP primary maximum-slack path emits per-assignment primal/dual/Farkas proof objects checked by a separately implemented exact verifier (EC-ADR006-20261213-27). The primary delta objective is certified only for the declared finite scalar-station assignment domain. A sequential exact dual-certificate specification for secondary total-trim and stable-ID station tie-breaks has now been added as `ADR006_STAGE3_ALGEBRAIC_LEXICOGRAPHIC_CERTIFICATE_SPEC_20261213.md` (EC-ADR006-20261213-28); it is a mathematical specification, NOT IMPLEMENTED / NOT CI-VERIFIED. General oblique EPC coupled optimization remains NOT IMPLEMENTED; the fixed rational oblique pairwise contact oracle is a separate verified primitive. Branch-and-bound, R-10/R-27 owner decisions, production verification and independent audit remain open.

### Stage 4 of 5 — Exported geometry, clearance certification and floating-point obligations

**Source:** PART-013…PART-016  
**Original source lines:** 1112–1411  
**Primary objective:** make the clearance certificate and numeric assumptions sound for the exact geometry that is actually exported.

#### Work packages

- Define the exact exported-geometry validation gate. Validate serialized/exported vertices, not reconstructed ideal geometry.
- Validate finite coordinates, coordinate bounds if approved, nonzero ports and nondegenerate convex quadrilaterals.
- Establish SAT axis completeness for a convex quadrilateral versus a segment: four quadrilateral edge normals plus the segment normal, at most five axes.
- Define outward-rounded projection extrema and both oriented separation gaps.
- Define certificate states precisely:
  - CERTIFIED only when a valid outward lower bound proves the selected clearance;
  - NOT CERTIFIED when the finite certificate cannot prove clearance;
  - INVALID_INPUT for invalid exported primitives.
- Do not interpret NOT CERTIFIED as proof of geometric infeasibility.
- Define whether d_phys means exact physical clearance or a computational separation margin, and specify equality semantics.
- Re-derive every operation-level error bound for direction normalization, vertex construction, trim station and projection comparison. The earlier E_proj/E_sat_total claim must not be labelled proven unless all error sources are included.
- Specify scaled norm or safe range guards to avoid overflow and underflow.
- Specify robust/exact predicates for orientation, convexity, collinearity and near-degenerate geometry.
- Specify the required floating-point profile: rounding mode, gradual underflow, FTZ/DAZ, reassociation, FMA contraction and compiler/runtime assumptions.
- Verify the exact operation graph and target ABI behavior separately from mathematical proof.
- Use exact dyadic or otherwise proven outward arithmetic as the oracle for interval comparisons.

#### Required artifacts

1. Exported-geometry validity contract.
2. Five-axis SAT theorem and implementation specification.
3. Exact/outward interval oracle.
4. Complete operation-level error derivation.
5. Numeric-domain and failure taxonomy.
6. Per-target floating-point conformance test plan and evidence.

#### Exit gate S4

- The clearance target and units are owner-approved.
- Every numerical bound is derived for the actual operation graph.
- Rounding and compiler assumptions are explicit.
- CERTIFIED is sound for the exported geometry.
- Uncertainty produces NOT CERTIFIED, never a false pass.
- Each supported target ABI has reproducible conformance evidence before implementation parity is claimed.

**Current disposition:** Engineering review completed. The current projection error budget is not accepted as a proven bound; target compiler/runtime/ABI conformance remains NOT EXECUTED.

### Stage 5 of 5 — TwoSum, interval arithmetic and compositional range assurance

**Source:** PART-017…PART-019  
**Original source lines:** 1412–1649  
**Primary objective:** close the arithmetic proof and ensure that local numeric guards remain valid when operations are composed.

#### Work packages

- Map the specified TwoSum operation graph to the cited theorem and decide whether the contract adopts the external theorem or includes a self-contained proof.
- State every premise needed for exact transformation: finite inputs, rounding mode, gradual underflow, no overflow and the exact operation graph.
- Separate verification of the published theorem from verification of compiler and target execution.
- Define IntervalAdd endpoint construction using the exact residual sign and outward predecessor/successor behavior.
- Reproduce the composition counterexample: a valid call can produce an interval outside the next call's input bound.
- Define terminal-output range separately from next-call input range.
- Build static range transfer functions for addition, multiplication, square, division, square root, normalization, projection and SAT.
- Require runtime consumer guards before operations whose preconditions are not statically established.
- Use exact dyadic or proven upward-rounded bound arithmetic; ordinary unqualified RNE addition of bounds is insufficient.
- Define denominator-zero, overflow, underflow, non-finite and unprovable-range behavior.
- Propagate NOT CERTIFIED through the dependent computation without partial certificates.
- Verify every transfer primitive against an independent exact-rational oracle.

#### Required artifacts

1. TwoSum theorem mapping and accepted proof record.
2. IntervalAdd exact enclosure proof.
3. Composition counterexample and consumer-guard contract.
4. Transfer-function specification and range DAG rules.
5. Exact-rational test oracle and adversarial test register.
6. Target conformance evidence for the selected operation graph.

#### Exit gate S5

- TwoSum premises and proof policy are explicit.
- IntervalAdd encloses exact results under the declared profile.
- Composition is safe for every permitted consumer path.
- Every transfer function has a proven outward enclosure or returns NOT CERTIFIED.
- No unsafe arithmetic is performed before the guard.
- Compiler/runtime/ABI conformance is verified for each supported target.

**Current disposition:** Engineering review completed. The composition defect is identified; full executable transfer-function and target conformance evidence remains outstanding.

## 5. PART-by-PART work map

The following map is a navigation and accountability index, not a claim that every source paragraph is a separate normative requirement.

| Part | Source lines | Primary review focus | Stage |
|---|---:|---|---|
| PART-001 | 1–99 | Source identity, terminology, R-07…R-29 working register and common acceptance properties | 1 |
| PART-002 | 100–248 | Initial geometry examples and R-09/R-10/R-16/R-18/R-24/R-28 counterexamples | 1 |
| PART-003 | 249–362 | C-02 mathematical contradictions: asymmetric miter, V_out, angle overlap, determinism and proof scope | 1 |
| PART-004 | 363–399 | Remaining source mapping, missing material and owner-supplied clarifications | 1 |
| PART-005 | 400–509 | Common acceptance properties and physical footprint union direction | 2 |
| PART-006 | 510–614 | Exposed boundary, arrangement and mathematical model requirements | 2 |
| PART-007 | 615–699 | S1–S4 theorem chain and one-sided-thickness degeneracy counterexample | 2 |
| PART-008 | 700–785 | Strict-validity domain and consolidated candidate R-08 input policy | 2 |
| PART-009 | 786–880 | Candidate R-08 contract, local ownership and acceptance obligations | 3 |
| PART-010 | 881–974 | Endpoint ownership, trim intervals, interface ports and EPC clauses | 3 |
| PART-011 | 975–1046 | Pairwise EPC oracle, coupled station constraints and projection-error concerns | 3/4 boundary |
| PART-012 | 1047–1111 | Margin-scaled thresholds, projection error budget and required numerical revisions | 4 |
| PART-013 | 1112–1186 | Exported-geometry SAT certificate and numerical range hazards | 4 |
| PART-014 | 1187–1242 | SAT implementation premises, exported primitive validation and floating-point environment | 4 |
| PART-015 | 1243–1314 | TwoSum/IntervalAdd revision material and exact fixture corrections | 4/5 boundary |
| PART-016 | 1315–1411 | TwoSum theorem provenance, assumptions and no-overflow proof obligations | 5 |
| PART-017 | 1412–1513 | IntervalAdd composition counterexample and compositional range obligations | 5 |
| PART-018 | 1514–1602 | Static range propagation, consumer guards and transfer-function requirements | 5 |
| PART-019 | 1603–1649 | Multiplication, square, division, square root, projection and SAT transfer functions | 5 |

The line ranges above are the exact manifest boundaries for the source snapshot identified in this roadmap. They are source-global line numbers, not local line numbers within each PART file. Any Finding citation must still use the local line numbering required by the Runner and be validated against the exact PART blob SHA.

## 6. Cross-stage dependency order

The following are engineering dependencies, not permission to skip stages:

- R-07 priority and stable identity affect coincident-edge ownership, EPC endpoint ownership and R-25 tie-breaking.
- R-08 local footprint and ports depend on R-12 eligibility and feed R-10 bevel and R-27 logical edge intervals.
- R-10 trim construction affects R-08 local clipping and R-28 full physical clearance.
- R-16 numeric/domain rejection must be compatible with R-08 arrangement and R-19 atomic rollback.
- R-19 transaction semantics govern R-13 detach, R-14 move, R-15 pin, R-20 Undo/Redo and R-21 index lifecycle.
- R-23 persistence governs the durable state of detach, pin, semantic no-op and Undo history.
- R-24 numeric profile affects R-08 predicates, R-16 validation, R-25 snapping, R-28 clearance and the interval verifier.
- R-27 logical trim intervals affect R-08 ports, R-10 bevel and short-wall behavior.
- R-29 performance limits affect arrangement and interval-verifier architecture; Appendix E is unavailable.

If a dependency is blocked, continue independent work that does not assume its unresolved result. Do not silently replace a hard dependency with a guessed default.

## 7. Standard execution pipeline for every PART

Every PART follows the same finite sequence:

1. **Source inspection:** fetch the exact PART and manifest from a pinned repository revision; record blob SHA, line count and source boundaries.
2. **Requirement extraction:** identify exact source statements, definitions, assumptions, MUST/SHOULD/MAY semantics and unresolved terms.
3. **Traceability:** connect each claim to stable requirement and Finding IDs with exact source line ranges.
4. **Independent analysis:** challenge the claim, search for counterexamples, boundary cases, hidden assumptions and contradictions.
5. **Proof/oracle:** provide a formal proof where mathematical, plus an independent oracle that does not duplicate the production algorithm.
6. **GigaChat review, when assigned:** request a bounded independent review of the exact source batch and evidence packet. Do not ask it to invent IDs, requirements, decisions or missing source.
7. **Correction:** fix only defects within the authorized EAX tooling/documentation scope. Contract-source amendments require their own explicit approval.
8. **Regression and evidence:** run relevant tests; preserve exact stdout, stderr, exit code, workflow run, commit SHA and artifact references.
9. **Acceptance decision:** record ACCEPTED, NEEDS REVISION, BLOCKED or NOT SUPPORTED with precise evidence and rationale.
10. **Read-back:** fetch the saved artifact from the repository and verify the exact persisted content and revision.

No PART advances merely because a model response exists. A PART with an unresolved blocker remains open. A PART may be accepted with explicitly bounded unsupported subclaims only if the acceptance policy permits that disposition and the owner decision is recorded.

## 8. GigaChat and Engineering role separation

### GigaChat

- Performs bounded independent source review, adversarial challenge and evidence critique.
- Must receive the exact source files, exact line numbering, stable Finding manifest and finite output schema.
- Must not invent source ranges, requirements, stable IDs, thresholds or owner decisions.
- Must cite one-to-ten consecutive local source lines for each supported Finding, with verbatim source text extracted by Runner rather than model-authored quotation.
- For unsupported claims, must provide a substantive reason and an exact reviewed source range.
- Must not be allowed to mark a PART ACCEPTED or authorize implementation.

### Engineering Assistant

- Maintains the roadmap, source manifest, Runner, quality gate and evidence package.
- Implements bounded EAX Runner corrections when authorized.
- Independently checks mathematical derivations and builds exact oracles.
- Verifies GigaChat output against source and acceptance criteria.
- Preserves rejected runs and historical evidence; does not relabel them as accepted.
- Produces the final candidate and traceable delivery package.

### Independent Auditor and owner

- The Independent Auditor reviews the exact final artifact/SHA and challenges the evidence independently.
- The owner decides product semantics and accepts or rejects the contract.
- Engineering cannot self-certify the independent audit.
- Neither Engineering nor GigaChat can perform owner-only acceptance.

## 9. Strict quality and evidence policy

Every result must use the following evidence distinctions:

- **PROVEN:** a valid mathematical proof under explicit premises.
- **VERIFIED:** directly checked against an identified source, artifact or procedure.
- **OBSERVED:** behavior directly observed in a named execution.
- **REPORTED:** stated by a tool or prior record but not independently reproduced.
- **HYPOTHESIS:** plausible but unproved.
- **UNDERSPECIFIED:** required definition, premise or policy is missing.
- **UNKNOWN:** evidence is unavailable.
- **NOT EXECUTED:** the required check has not run.
- **BLOCKED:** a known prerequisite prevents progress.

Do not conflate:

- Runner regression pass with contract-quality pass;
- contract-quality pass with PART acceptance;
- PART acceptance with stage acceptance;
- mathematical proof with implementation correctness;
- CI success with production geometry correctness;
- independent audit with owner acceptance;
- contract closure with Implementation Gate authorization.

A timeout is not a pass. An absent Finding is not automatically a resolved Finding. An UNSUPPORTED disposition is not proof that the underlying claim is false or true. Every source citation must resolve against the exact source snapshot used for that run.

## 10. Owner decisions that must be resolved

The Owner Decision Register is the controlling list. At roadmap creation, the following decision groups remain material:

1. R-07 JoinPriority tuple and stable total ordering.
2. R-11 OSNAP radius, transform and hysteresis thresholds.
3. R-12 cross-level, plane and layer eligibility beyond the selected conservative candidate restriction.
4. R-13/R-15 persisted detach and pin semantics.
5. R-14/R-20 command, gesture, Undo and stale-revision boundaries.
6. R-23 canonical persistence schema, strict/recovery import and migrations.
7. R-24 numeric domain and scale limits.
8. R-28 physical clearance target, units and d_phys value.
9. R-29 performance and memory budgets; Appendix E is missing.
10. Public error identifiers and payloads.
11. Output rounding and any accepted world-space error budget.
12. Target floating-point execution profile and supported ABI list.

Engineering-selected conservative v1 defaults in the candidate contract are proposals prepared under the owner's request to make a bounded engineering choice. They are not historical facts and are not owner-ratified normative requirements until explicitly accepted.

## 11. Final ADR-006 closure package

The closure package must contain:

1. Pinned source manifest and verified source-part coverage.
2. Final candidate contract with change history and explicit normative adoption status.
3. Stable R-ID and Finding register.
4. Complete requirement-to-source-to-test traceability matrix.
5. Mathematical proof dossier with premises and limitations.
6. Counterexample and adversarial fixture suite.
7. Independent geometric and numeric oracles.
8. Frozen finite acceptance test register.
9. Reproducible test logs with stdout, stderr, exit codes and exact SHA.
10. Native/Kotlin and target ABI conformance reports, if required by the accepted contract.
11. Persistence, transaction and performance evidence.
12. Independent Auditor report tied to the exact final artifact SHA.
13. Owner decision record and explicit acceptance.
14. Separate Implementation Gate decision.

## 12. Global closure gates

| Gate | Required result | Cannot be substituted by |
|---|---|---|
| G0 Source integrity | Pinned and verified 19-part source manifest and provenance | A chat summary |
| G1 Requirements | Complete traceability and stable IDs | A model-generated overview |
| G2 Mathematics | Proofs and exact counterexamples under explicit assumptions | Passing unit tests alone |
| G3 Geometry/topology | Local ownership, ports, trim and degeneracy semantics accepted | Global union theorem alone |
| G4 Numerical assurance | Sound outward bounds and target profile | An unproved epsilon or error budget |
| G5 Transactions/persistence | Atomicity, history and import/export semantics verified | A design statement |
| G6 Test evidence | Frozen tests executed with logs against identified artifacts | A test list marked PASS |
| G7 Independent audit | Auditor verdict on exact final SHA | Engineering self-review |
| G8 Owner acceptance | Explicit owner decision | CI success or assistant recommendation |

Only when all mandatory gates are satisfied may the contract be presented for final owner acceptance. The final state is ADR-006 ACCEPTED/CLOSED only after the owner accepts the identified revision. Implementation Gate remains a separate decision.

## 13. Change control and roadmap maintenance

- This roadmap is a living control artifact with append-only decision history.
- Every material change to source interpretation, requirement mapping, proof, candidate semantics, test, result, owner decision or acceptance state must update the affected register and this roadmap where the sequence or exit criteria change.
- Never silently rewrite source PART files or historical audit results.
- Every accepted change must identify the exact before/after artifact, rationale, dependency, test evidence and commit SHA.
- If a new finding invalidates a prior proof or test, preserve the old result as historical and mark it superseded or at risk with the reason.
- Keep the 19-PART decomposition unless an owner-approved source or scope change requires a revision.
- The roadmap is not permission for product-code changes, source-contract mutation, merge, release or implementation.

## 14. Immediate next actions

1. Preserve PR #81 as the candidate-contract integration line. PR #97 is stacked on its branch and carries the Stage 3 secondary-certificate implementation; do not create a duplicate candidate branch.
2. Verify every roadmap/spec/code change against the exact final PR head and its own CI run. The current implementation CI is recorded under EC-ADR006-20261213-29.
3. Integrate PR #97 into the candidate branch only after its exact-head CI, mathematical self-check and independent review are complete. Owner authorization to merge PRs and update main was explicitly granted on 2026-12-13; no merge has yet been performed.
4. Continue the full ADR-006 cross-part review without resetting history: retain all prior reports, rejected GigaChat outputs and independent source-map corrections; reconcile them into one cumulative findings/requirements register. Current historical state: Stage 1 GigaChat outputs NOT ACCEPTED; Stage 2 has partial reports but no final accepted stage; Stages 3–5 have no accepted full-contract reports.
5. Do not trigger the legacy GigaChat #3→#5→#6→#7→#8→#9 chain unchanged: its synthesis target and fixed headings still point to Candidate Rev 2.1, while the active engineering candidate is Rev 2.7. First align the runner/issue synthesis target with Rev 2.7 and preserve prior reports as historical evidence. GigaChat remains an optional independent input, not a substitute for the Independent Auditor.
6. Complete the remaining secondary-certificate adversarial tests: unequal per-assignment trim minima, station-coordinate tie separation, equality-prefix/tie-set tampering, omitted stages and certificate-budget exhaustion. Existing 339-test CI does not cover every proposed acceptance scenario in the formal spec.
7. Continue EPC-027 with a safe branch-and-bound/search-tree proof using only verified primal/dual/Farkas bounds. Do not claim complete search from heuristic pruning or a timeout.
8. Keep general-oblique EPC as a separate dependent workstream. R-10 cutoff generation and R-27 physical ownership policy remain owner decisions; the scalar-station certificate does not cover oblique ports with distinct side stations.
9. Synchronize the resulting candidate into the Documents repository only as an explicitly marked candidate/non-approved contract package, with traceability and no silent normative adoption. The current Documents main contains SEC-001 only; ADR-006 is not yet registered there.
10. Conduct the Independent Auditor review against the exact integrated candidate SHA, including the full source-part cross-check, mathematical proofs, implementation, tests, and CI evidence.
11. Present the exact candidate revision and complete evidence package for owner acceptance. Implementation Gate remains a separate decision and is NOT AUTHORIZED.

---

**Current roadmap state:** CREATED IN PR BRANCH / NOT MERGED / NOT OWNER-APPROVED.  
**Current contract state:** CANDIDATE / OPEN.  
**Implementation Gate:** NOT AUTHORIZED.


## 15. Append-only engineering change log

### EC-ADR006-20261213-01 — EPC solver vacuity and result classification

- **Observed on:** 2026-12-13
- **Baseline:** Candidate Engineering Contract Rev 2.1, §3.5.2; pairwise EPC oracle and coupled-station analysis on the pinned EAX source baseline.
- **Finding:** Rev 2.1 required maximizing a common positive slack delta without defining the empty ordered-pair case. When no eligible pair exists (zero eligible rays or a singleton eligible component), the slack objective has no constraints and is unbounded. The pairwise oracle already states that EPC is vacuous in this case and no maximum is evaluated.
- **Correction:** Candidate Rev 2.2 explicitly bypasses EPC optimization when the ordered-pair set is empty, does not infer a trim station, and delegates trim/cap semantics to R-10/R-27. For a nonempty pair set, the solver uses a closed slack relaxation; a certified optimum delta*=0 or a proved empty relaxation is INFEASIBLE for the sufficient isolated-port system, while incomplete certification is NOT CERTIFIED.
- **Affected artifacts:** `ADR006_CANDIDATE_CONTRACT_REV2.2.md`; `ADR006_FINITE_ACCEPTANCE_TEST_REGISTER_20261212.md`; this roadmap.
- **Evidence:** pairwise EPC oracle states the no-neighbor condition is vacuous; exact common-node membership gives f_ij>=0; both orientations are required for every eligible unordered pair. This is a contract-level solver boundary correction, not a production implementation result.
- **Tests added:** EPC-011 and EPC-012; both remain NOT EXECUTED against NAGAPLAS production code.
- **Status:** correction persisted in the PR branch; CI and exact read-back verification pending at the time of this entry. No source PART, normative working-copy source, product code, or main branch changed.
- **Authority:** engineering candidate correction only; owner ratification and Implementation Gate remain separate and open.



### EC-ADR006-20261213-02 — constructive pairwise active-piece enumeration

- **Observed on:** 2026-12-13
- **Baseline:** Candidate Rev 2.2 and the prior finite coupled-station solver note.
- **Finding:** the finite piecewise-linear theorem did not itself provide a reproducible generator for every affine piece and breakpoint. The earlier standalone solver draft also did not distinguish pair-participating stations from all edge-coupled endpoint stations.
- **Correction:** Candidate Rev 2.3 specifies the six-half-plane, at-most-15-candidate vertex construction; exact feasibility intervals; all in-overlap objective crossings; complete breakpoint coverage; and exact endpoint agreement. It defines I_P and I_E and removes any indiscriminate tau_i>=delta row for unpaired endpoints.
- **Evidence:** ADR006_STAGE3_ACTIVE_PIECE_ENUMERATION_20261213.md; exact Fraction reference oracle and independent clipping tests.
- **Executed local tests:** 4 methods PASS; 500 deterministic rational fixtures; 4,436 exact station evaluations; 142 multi-piece fixtures. GitHub Actions validation and GigaChat review are separate pending gates.
- **Affected artifacts:** Candidate Rev 2.3; mathematical proof dossier; finite acceptance test register; engineering synthesis; this roadmap; two exact rational Python files.
- **Remaining:** complete multi-pair LP solver and certificates; exact algebraic direction backend; performance and safe pruning; owner ratification; production tests.
- **Status:** pairwise construction gap closed mathematically; rational prototype verified; Stage 3 remains OPEN.
- **Authority:** engineering candidate research only. Source PART files, product source and main remain unchanged; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-03 — nonparticipant endpoint station input contract

- **Observed on:** 2026-12-13
- **Baseline:** Candidate Rev 2.3 at `2e2e666f81b57b80e6fc49ced0b2cacb503bebd6`; source PART-001/PART-002 and pairwise exact oracle.
- **Finding EPC-SOLVER-06:** Candidate Rev 2.3 included all edge endpoint stations in the coupled LP but did not specify whether nonparticipant stations (I_E\\setminus I_P) were fixed by R-10/R-27 or freely selectable. Free selection can change the maximum common slack.
- **Source check:** PART-001.md:90-90 marks R-27 logical-half-edge to physical-trim relation UNDERSPECIFIED. PART-002.md:27-41 says the R-10 bevel endpoint alternative is a proposal, not an approved rule. No general fixed value/admissible set is established.
- **Exact counterexample:** For an antiparallel pair, (f_{12}=f_{21}=0). With unit edges and (a,b\ge\delta), (a+u\le1), (b\le1): free (u\ge0) gives (delta^*=1); fixed external (u=3/4) gives (delta^*=1/4). The value (3/4) is a test input, not a source requirement.
- **Correction:** Candidate Rev 2.4 defines (I_N=I_E\\setminus I_P), requires exact accepted external values or owner-approved admissible-set semantics, and returns NOT CERTIFIED with EPC_NONPARTICIPANT_STATION_INPUT_MISSING when inputs are absent. It does not invent R-10/R-27 station rules.
- **Executable evidence:** Exact Fraction vertex-enumeration fixture; 4 new tests PASS, including antiparallel threshold zero, missing-input NOT CERTIFIED and the exact (1) versus (1/4) sensitivity result. Combined pairwise + scope suite: 9 tests PASS. Python syntax compilation PASS. Logs and SHA-256 values are preserved in the scope counterexample test log.
- **GigaChat evidence:** No accepted independent mathematical audit. Contract-review attempts failed exact-citation/quality validation; implementation-review attempts excluded .github/scripts code/test paths and returned that implementation evidence was unavailable. The narrow PART-011 source review did not review the active-piece proof. These are tool/output limitations, not a technical acceptance.
- **Limitations:** Complete multi-pair solver, exact algebraic backend, primal/dual certificates, branch-and-bound, performance benchmark, production geometry, Native/Kotlin parity, Independent Auditor acceptance and owner acceptance remain open.
- **A–Z mapping:** L01,L02,L17,L18; O01,O05,O07,O09,O11; P06,P07,P08,P09; Q02,Q03,Q04,Q05,Q08,Q09; R01,R02,R03,R04,R07,R08,R09,R10,R11,R12; S01,S02,S03,S05,S06,S07,S08,S09,S10; T01,T02,T03,T05,T06,T07,T08,T09,T10; V01,V02,V05,V06,V07,V08,V09,V10; W01,W02,W04,W05,W06,W07,W08,W09,W10; X01,X02,X03,X04,X05,X06,X07,X10,X11,X12,X14,X15; Y01,Y02,Y03,Y04,Y05,Y06,Y08,Y09,Y10; Z01,Z03,Z04,Z05,Z07,Z08,Z10,Z11,Z12,Z14,Z15.
- **A–Z ledger:** docs/engineering/assistant-completion-status.md is absent from the repository branch, and the package-root COMPLETION-STATUS.md baseline snapshot is not exposed by the installed skill file service. Ledger persistence is BLOCKED; no guessed 306-item states were created or changed.
- **Status:** Candidate Rev 2.4 prepared; Stage 3 remains OPEN; EPC coupled solve with missing nonparticipant inputs is NOT CERTIFIED; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-04 — exact rational coupled reference solver

- **Observed on:** 2026-12-13
- **Baseline:** Candidate Rev 2.4; exact pairwise active-piece oracle; EPC-SOLVER-06 nonparticipant-input correction.
- **Deliverable:** Implemented a small-instance exact rational coupled reference solver at .github/scripts/adr006_epc_coupled_reference_solver.py. Decision variables are I_P stations plus delta; every I_N station must be a fixed exact-rational external input. The solver validates both pair orientations, closed piece coverage/continuity/nonnegativity/monotonicity, edge ownership, and finite assignment/vertex-combination limits.
- **Completeness argument:** Every assignment LP is bounded because each I_P station is bounded by its physical edge after fixed I_N substitution, and f_ij>=0 implies delta<=tau_i. The solver enumerates every n-constraint subset in n variables, solves nonsingular systems with exact Fraction arithmetic, and checks all inequalities. Every nonempty bounded polytope has a vertex with n independent active constraints. All Cartesian-product piece assignments are enumerated. Search-cap exhaustion returns NOT CERTIFIED.
- **Executed tests:** 13 coupled-solver test methods PASS. Includes P-empty bypass; missing input; exact antiparallel delta*=1/4; zero-slack strict infeasibility; empty I_N; base edge-ownership INFEASIBLE; float rejection; incomplete piece cover; multi-piece Cartesian assignment (6 assignments, 4 feasible, 12 vertices, delta*=592267/745200); shared three-ray node with six directed constraints (delta*=1/2, all pair stations 3/4); assignment and vertex-combination caps.
- **Combined evidence:** 22 Stage 3 reference tests PASS locally (5 pairwise + 4 station-scope + 13 coupled solver). Python syntax compilation PASS. Exact logs and SHA-256 values are preserved in ADR006_STAGE3_COUPLED_REFERENCE_SOLVER_TEST_LOG_20261213.txt and ADR006_STAGE3_EPC_FULL_REFERENCE_SUITE_TEST_LOG_20261213.txt.
- **New artifacts:** Candidate Rev 2.5; ADR006_STAGE3_COUPLED_REFERENCE_SOLVER_20261213.md; exact rational coupled solver and tests; updated EPC-017 and new EPC-019 test register row.
- **Limitations:** This is a research reference oracle for small rational fixtures, not a production solver. It emits no portable primal/dual certificate, supports no algebraic/binary64 directions or interval-valued I_N sets, has combinatorial caps, and does not provide production geometry/port output or Native/Kotlin parity. R-10/R-27 actual station semantics remain owner/source decisions.
- **Independent review:** GigaChat did not provide an accepted mathematical audit; the current runner's contract mode rejected invalid source citations and implementation mode excluded code paths. Independent Auditor acceptance and owner acceptance remain NOT PERFORMED.
- **A–Z scope:** EPC-017/EPC-019 and the previously recorded EC-03 mapping are the directly affected completion items. Completion ledger persistence remains BLOCKED because the baseline snapshot is unavailable; no guessed states were written.
- **Status:** Small exact rational coupled reference solver VERIFIED; Stage 3 remains OPEN; production/certified solver NOT IMPLEMENTED; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-05 — opaque station identifier / internal slack collision

- **Observed on:** 2026-12-13.
- **Baseline:** Candidate Rev 2.6, commit `cf5afdead693b454ef5928e71f081bedbb596bba`; EPC-SOLVER-07 exact rational coupled reference solver.
- **Defect:** the committed solver used the literal station key `"__delta__"` as an internal LP slack sentinel. This violated Candidate Rev 2.6 §3.5.8.5, which requires opaque station identifiers and a separate typed/indexed slack coordinate. A valid station ID equal to the sentinel was silently misrouted into the slack slot.
- **Reproduction:** exact antiparallel pair, participant IDs `"__delta__"` and `"b"`, unit edges, fixed external stations `u=3/4`, `v=0`. Old implementation returned `STRICT_SUFFICIENT_SYSTEM_INFEASIBLE`; expected exact result is `FEASIBLE`, `delta*=1/4`, and `tau["__delta__"]=1/4`.
- **Correction:** `add(coefficients, bound, delta_coefficient=0)` maps every station through its numeric station index and writes the slack coefficient only through the dedicated `delta_index`. No station identifier is reserved.
- **Regression evidence:** EPC-020 fails against the old sentinel implementation and passes against the corrected mounted research copy. Coupled solver suite: 14 tests PASS; full Stage 3 reference suite: 23 tests PASS. Python syntax compilation PASS. Mounted-copy source SHA-256 `8c05ffed84109b862900a3d5425fbee41c41d07455035b89aa5368b5b30ccc4c`; test SHA-256 `4a8294675e24755010965904d8f9ecbccb73cde0d6f64b91868e515a0ff3bf77`. Exact branch-source/test hashes are in the Rev 2.6.1 source snapshot.
- **Artifacts:** updated coupled solver and test; Rev 2.6.1 source snapshot; updated solver report, EPC review, finite test register, and exact logs.
- **Verification boundary:** local tests are VERIFIED in the mounted research environment. GitHub Actions for the branch correction and GigaChat review are PENDING. No production NAGAPLAS code, source PART file, or `main` branch changed.
- **Status:** EPC-020 research regression VERIFIED locally; Stage 3 OPEN; production solver NOT IMPLEMENTED; Implementation Gate NOT AUTHORIZED; Independent Auditor and owner acceptance NOT PERFORMED.


### EC-ADR006-20261213-06 — exact-commit CI verification of EPC-020 correction

- **Observed on:** 2026-12-13.
- **Commit:** `b513622d62e314e2fbdfc105b93637c8a5652ca5` on `engineering/adr006-candidate-contract-20261212`.
- **Workflow:** GitHub Actions run `49076229169`, triggered by PR #81 synchronization.
- **Results:** `validate` SUCCESS; Python syntax validation SUCCESS; full EAX regression suite 234 tests PASS. The exact log includes `test_station_id_cannot_collide_with_internal_delta_slot`. `analyze` was SKIPPED by workflow design for pull_request events.
- **Interpretation:** CI verification is bound to the exact corrected branch commit. It is not a GigaChat independent audit and does not prove production solver conformance.
- **Independent review:** owner-triggered GigaChat contract review was started through Issue #91 / run `49076249067`; result PENDING at this event.
- **Status:** EPC-020 correction CI-VERIFIED; Stage 3 OPEN; production solver NOT IMPLEMENTED; Implementation Gate NOT AUTHORIZED; independent mathematical acceptance and owner acceptance NOT PERFORMED.


### EC-ADR006-20261213-07 — GigaChat audit attempt 1 rejected by source-coverage gate

- **Issue / run:** Issue #91, workflow run `49076249067`.
- **Observed:** trigger authorization, official Russian Root CA verification, and GigaChat secret-presence check all succeeded; the read-only GigaChat request executed.
- **Outcome:** `CONTRACT_REVIEW_QUALITY_GATE = FAIL / NOT ACCEPTED`. The source-coverage repair for `PART-002.md` returned no recognized `### PART-002.md` block, so the runner correctly failed closed. A subsequent bridge `ValueError` marked the run FAILURE. Diagnostics artifact ID `16660257410` was uploaded.
- **Interpretation:** no independent mathematical findings were accepted or established. This is not a GigaChat API availability failure and not a contract verdict.
- **Correction to review procedure:** retry the bounded Stage 3 review with PART-001 as the sole transmitted original PART source, retaining the candidate contract and exact solver snapshot. PART-002-specific source claims will remain explicitly UNKNOWN/UNDERSPECIFIED in that attempt unless supported by other transmitted evidence.
- **Status:** GigaChat independent acceptance NOT ACCEPTED; retry pending; Stage 3 OPEN; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-08 — exact-rational Gaussian elimination defect and independent oracle

- **Observed on:** 2026-12-13.
- **Pre-fix reviewed commit:** `65d1af738244f0675a094b199f937eb78f56d682`.
- **Defect:** `_solve_square` copied integer constraint coefficients into the augmented matrix and used true division during pivot normalization. Python `int / int` produces binary float, so the claimed exact-rational solver could silently generate float vertices and reject or mis-rank exact feasible points.
- **Counterexample:** participants a,b; unit edges; fixed external stations u=0, v=3/4; f_ab(x)=x/2 and f_ba(x)=3x/4. Exact optimum: a=3/14, b=1/4, delta=5/56. Pre-fix output: STRICT_SUFFICIENT_SYSTEM_INFEASIBLE, delta=0.
- **Correction:** every matrix coefficient and RHS value is normalized through `_fraction` before elimination. Integer inputs become exact Fraction values; bool/float inputs remain rejected by the existing exact-input guard.
- **Regression evidence:** EPC-021 exact counterexample and 100 deterministic two-station rational fixtures compared against an independent Cramer's-rule vertex enumerator. Old implementation fails the exact counterexample and randomized oracle; corrected local copy passes. Coupled solver: 16 test methods PASS. Full Stage 3 suite: 25 tests PASS. Python syntax compilation PASS.
- **Local verification hashes:** source `8c4b58261c8512d3193b3bc1cb07394292e53c4756c0b41c0bb491623f06efd0`; test `bd55a91e6287b2efa882b56ab8b0ed03dba020319b68fa103be56a1db1ca6eab`. Exact branch-source/test hashes are recorded in the Rev 2.6.2 snapshot.
- **GigaChat review quality:** Issue #94 / run `49076676541` is NOT ACCEPTED; it marked the old arithmetic VERIFIED while missing the reproducible int/int float defect. The two contract-review attempts also failed strict source-citation quality gates. No independent audit is accepted.
- **Status:** exact-rational integer normalization VERIFIED locally and CI-VERIFIED on commit `8ba32e2b6324240a791984710aa834d37492ed1b`; Stage 3 OPEN; production solver NOT IMPLEMENTED; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-09 — current PR-head CI confirmation

- **PR head:** `657f8208a004a0548d14a598feac5bf8c1fd878b`.
- **Workflow:** GitHub Actions run `49077230585`, pull_request event.
- **Results:** `validate` SUCCESS; Python syntax validation PASS; complete EAX regression suite **236 tests PASS**. The run log explicitly includes both EPC-020 and EPC-021 regression methods, including the independent 100-fixture Cramer's-rule oracle.
- **`analyze`:** SKIPPED by workflow design for pull_request events; this is CI verification, not an independent GigaChat review.
- **Interpretation:** current PR head is CI-VERIFIED. Stage 3 remains OPEN; production solver remains NOT IMPLEMENTED; Implementation Gate NOT AUTHORIZED; independent mathematical acceptance and owner acceptance remain NOT PERFORMED.


### EC-ADR006-20261213-10 — independent three-station exact rational oracle

- **Observed on:** 2026-12-13.
- **Scope:** three pair-participant stations; six directed pairwise affine inequalities; four LP variables including common slack.
- **Method:** independent 4x4 determinant/Cramer's-rule vertex enumeration. The oracle does not call the coupled solver's Gaussian elimination or vertex enumeration. It independently checks 13 rational inequalities and compares maximum delta, minimum total station trim, and lexicographic station values.
- **Fixtures:** five deterministic exact-rational fixtures.
- **Result:** all five match the coupled reference solver. Coupled solver suite: 17 test methods PASS. Full Stage 3 reference suite: 26 tests PASS. Python syntax compilation PASS.
- **Local mounted-copy hashes:** source `8c4b58261c8512d3193b3bc1cb07394292e53c4756c0b41c0bb491623f06efd0`; tests `f56bc5db0b7aa707974f006fb4d014c5f366b40df7751007c4a118845e0c8a7c`. Exact branch hashes are in the Rev 2.6.3 snapshot.
- **GigaChat:** Issue #95 / run `49077562451` partially confirmed the exact normalization but did not inspect the supplied test snapshot; full independent audit NOT ACCEPTED.
- **Status:** EPC-022 VERIFIED locally; GitHub Actions for this test-snapshot update PENDING; Stage 3 OPEN; production solver NOT IMPLEMENTED; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-11 — exact current-head CI verification of three-station oracle

- **PR head:** `30d5013f53ca2238e1697aedc744d9460a23cdfa`.
- **Workflow:** GitHub Actions run `49077884157`, validation job `150965989183`.
- **Results:** SUCCESS; Python syntax validation PASS; full EAX regression suite **237 tests PASS**. The exact log includes the 100-fixture two-station oracle and the five-fixture three-station oracle.
- **Analysis job:** SKIPPED by workflow design for pull_request events.
- **Interpretation:** EPC-022 is CI-VERIFIED on the exact current branch head. The GigaChat review remains partial/not accepted as a full independent audit. Stage 3 remains OPEN; production solver NOT IMPLEMENTED; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-12 — finite coupled-solver completeness proof and four-station oracle

- **Scope:** Stage 3 / PART-009…PART-012; exact-rational finite multi-pair active-piece/disjunctive LP.
- **Proof result:** PROVEN under explicit premises. Every participant station is bounded by its edge-ownership constraint; delta is bounded by delta <= tau_i. The finite Cartesian product of closed pairwise piece covers gives an exact union of assignment polytopes. Each assignment polytope is compact; linear delta optimization and the sequential lexicographic objectives attain their optima at vertices. Enumerating all nonsingular full-rank active bases therefore captures the global lexicographic optimum.
- **New independent regression:** four participant stations, six directed pair inequalities, five LP variables, independent 5x5 Cramer's-rule oracle, plus pair/edge/external-input permutation check. Test file: .github/scripts/test_adr006_epc_four_station_oracle.py.
- **New proof artifact:** ADR006_STAGE3_COUPLED_SOLVER_COMPLETENESS_PROOF_20261213.md.
- **Verification boundary:** the four-station test is now CI-VERIFIED on commit 21b1831712347445a44b13c1166e1907a3f94c4f; see run 49079645446. The run did not execute GigaChat analysis. This proof is limited to the exact-rational finite reference model and does not resolve R-10/R-27 station-generation semantics, algebraic/binary64 backend, production solver or certificates.
- **Stage disposition:** mathematical completeness proof added; Stage 3 remains OPEN pending test CI, owner/source station semantics, independent audit, and remaining production obligations. Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-13 — four-station exact oracle CI verification

- **Exact branch head:** 21b1831712347445a44b13c1166e1907a3f94c4f.
- **Workflow:** NAGAPLAS EAX GigaChat Issue Runner, run 49079645446.
- **Validation job:** 150971509195, SUCCESS.
- **Python syntax validation:** SUCCESS.
- **Regression suite:** 238 tests ran in 25.006 seconds; terminal output OK. The log contains the new method test_four_station_chain_matches_independent_five_variable_oracle_and_permutation with result ok.
- **Analysis job:** SKIPPED by pull_request policy; this run is not a GigaChat audit.
- **Disposition:** the independent five-variable four-station oracle is CI-VERIFIED on the exact commit. The mathematical completeness proof remains conditional on its explicit rational piece-cover and edge-ownership premises. Stage 3 remains OPEN; R-10/R-27 generation semantics, algebraic/binary64 backend, portable certificates, production solver, independent audit and owner acceptance remain outstanding. Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-14 — recovery and initialization of the A–Z operational ledger

- **Observed on:** 2026-12-13.
- **Correction to prior event records:** earlier Stage 3 notes stated that the package-root `COMPLETION-STATUS.md` baseline was unavailable. That conclusion was premature. The file was recovered through the current private NAGAPLAS Engineering Assistant package v0.3.22 (release `pluginrel_6b1b88faf76c8191a377e208c49537b1`); the file itself explicitly identifies its historical checkpoint as v0.3.8.
- **Reconciliation:** the recovered snapshot contains 306 unique item rows. The canonical A–Z registry in the same package contains 306 unique IDs. All 306 IDs and wordings reconcile; 0 missing IDs, 0 extra IDs, 0 wording mismatches.
- **Imported historical counts:** DONE 24; IMPLEMENTED_NOT_VERIFIED 2; BLOCKED 1; NOT_STARTED 279. The 24 DONE closures remain limited to the package/source acceptance scope stated in the snapshot; they do not prove fresh-session OAuth, MCP, repository or Actions acceptance.
- **Correction boundary:** this event does not rewrite the earlier reports. It supersedes only their claim that the historical baseline could not be recovered. The snapshot is historical evidence, not a fresh 0.3.22 acceptance run.
- **Operational repair:** created `docs/engineering/a-z-program.md` as a source mirror, preserved the exact recovered snapshot at `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md`, and initialized `docs/engineering/assistant-completion-status.md` with all 306 historical states unchanged. Added an integrity test that reconciles IDs, wording, states and counts.
- **ADR-006 linkage:** Stage 3 research activity is mapped to the applicable A–Z IDs in the operational ledger. No A–Z item state was transitioned by the mapping.
- **Implementation and CI:** ledger integrity tests are to be executed against the exact commit before the ledger is treated as CI-verified.
- **Roadmap status:** Stage 3 remains OPEN; all unresolved Stage 3 owner decisions and solver obligations remain as previously recorded. Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-15 — A–Z ledger integrity CI verification

- **Observed on:** 2026-12-13.
- **Correction:** initial ledger bootstrap commit `a29c15a4381f2b41a53620448be95eefa230a031` ran the new integrity suite and exposed one test assertion defect: the test expected the literal `v0.3.8`, while the historical snapshot correctly states `0.3.8`. The six structural/reconciliation checks passed; the provenance assertion failed due to the test's extra leading `v`, not because the snapshot was missing or malformed.
- **Fix:** corrected the assertion in `.github/scripts/test_completion_ledger.py` without changing the historical snapshot, registry, or any of the 306 states.
- **Exact CI:** commit `9cd4d00e12bfff52d238ea2cba37136549b18344`; workflow run `49098131496`; validate SUCCESS; Python syntax validation SUCCESS; full regression suite **265 tests passed in 27.671 seconds**; all seven ledger integrity tests returned `ok`.
- **Analysis job:** SKIPPED by pull_request policy. This is not a GigaChat review or Independent Auditor acceptance.
- **Ledger state:** operational ledger is now CI-VERIFIED for ID reconciliation, wording, baseline-state preservation and count integrity. This does not freshly revalidate the historical 24 DONE item acceptance conditions and does not change any A–Z state.
- **PR / branch:** EAX PR #81 remains OPEN / DRAFT; branch `engineering/adr006-candidate-contract-20261212`. Main remains unchanged.
- **ADR-006 linkage:** Candidate Rev 2.7 §A.10 and Documents main-contract working copy §A.10 now reference the shared A–Z ledger as an external governance control, not as geometric semantics.
- **Roadmap status:** Stage 3 remains OPEN; all technical obligations and owner decisions remain open as previously recorded. Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-16 — exact oblique port/footprint pairwise predicate

- **Observed on:** 2026-12-13.
- **Baseline:** Candidate Rev 2.7; EAX branch head 237a90566f3ccf0bfd31543ff0f224c1a81474c5.
- **Gap:** the scalar active-piece EPC oracle does not directly test a complete oblique physical port segment against another endpoint-owned footprint. The R-10/R-27 asymmetric-port and short-wall results do not by themselves provide that predicate.
- **Research artifact:** added ADR006_STAGE3_OBLIQUE_PORT_PAIRWISE_ORACLE_20261213.md, .github/scripts/adr006_oblique_port_pairwise_oracle.py, and .github/scripts/test_adr006_oblique_port_pairwise_oracle.py.
- **Method:** exact segment clipping against all closed half-planes of a strictly convex rational footprint. The result distinguishes DISJOINT, endpoint-only contact requiring policy, and relative-interior contact. Both directed port/other-footprint obligations are checked.
- **Exact CI evidence:** run `49112821169` on exact commit `09b48ae5ac73458a03776e48f7c1bb99e69713e9`; validate SUCCESS; Python syntax validation SUCCESS; full EAX regression suite **280 tests in 23.182 seconds, OK**; all 15 methods in the new module returned `ok`. The analyze job was SKIPPED by pull_request policy; this is not an independent audit.
- **Limitations:** fixed rational footprints only; no R-10 cutoff selection, no R-27 persistence semantics, no endpoint-contact policy, no multi-ray arrangement clipping, no coupled optimization over this predicate, no algebraic/binary64 backend, and no production conformance.
- **A–Z mapping:** research activity only; no A–Z state transition.
- **Disposition:** pairwise exact predicate PROPOSED / CI-VERIFIED AS A RESEARCH PRIMITIVE on the exact commit above. This does not establish full EPC feasibility, independent audit, owner approval, or production conformance. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-17 — exact primal/dual and Farkas certificates for multi-pair rational EPC assignments

- **Observed on:** 2026-12-13.
- **Baseline:** Candidate Rev 2.7; coupled reference solver at branch head 7539f8acb149400ee9902a9085f0af63250cf543; exact-rational finite multi-pair assignment LP.
- **Gap:** the vertex-enumeration proof and reference solver established the primary optimum under finite rational premises but did not emit a portable witness for each feasible or infeasible active-piece assignment.
- **Correction:** added exact dual-certificate generation for feasible assignment LPs (y>=0, A^T y=c, b^T y=c^T x*) and normalized Farkas witnesses for infeasible assignments (z>=0, A^T z=0, b^T z=-1). The certificate bundle accounts for the complete Cartesian assignment set and includes exact JSON-safe rational rows and multipliers.
- **Independent verification:** added a separate verifier that reconstructs the LP constraints from raw pairwise piece, edge, and fixed nonparticipant inputs; it imports neither the solver nor its linear algebra. It checks all assignment records, primal feasibility, dual identities, Farkas identities, and the global maximum-slack witness.
- **Research tests:** five dedicated certificate tests cover a feasible two-station problem, mixed feasible/infeasible piece assignments, dual tampering, Farkas tampering/missing assignment, zero-slack classification, and a four-station multi-pair case. Exact-commit CI is pending.
- **Proof boundary:** certificate bundle proves the primary maximum slack only. Secondary total-trim and stable-ID lexicographic tie-breaks remain established by exhaustive vertex enumeration, not by separate secondary dual certificates. The certificate search is finite and capped; cap exhaustion returns NOT CERTIFIED.
- **A–Z mapping:** research activity only; no item state transition.
- **Disposition:** exact rational research certificate generator and independent verifier PROPOSED / IMPLEMENTED; CI and exact-commit read-back pending. EPC-017/019 certificate evidence remains NOT VERIFIED until CI. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-18 — certificate-verifier correction and exact-commit CI verification

- **Observed on:** 2026-12-13.
- **Related event:** EC-ADR006-20261213-17.
- **Initial failure:** workflow run 49117293556 on commit 43e72db8834f6a6b5b88eadbead4571d4d6ad911 completed with four failures in the new independent-verifier tests; 286 tests ran. The generator produced certificates, but the verifier incorrectly decoded the solver's in-memory Fraction delta as a serialized rational pair.
- **Correction:** verifier now parses the in-memory result delta as an exact rational and independently checks the actual dual multiplier bound b^T y equals the primal objective, in addition to A^T y=c. No assertions were weakened.
- **Exact CI evidence:** workflow run 49117496753 on commit d1794fc33e3d30a34ea45002b0ff4cad972a12be; validate SUCCESS; Python syntax validation SUCCESS; full suite **286 tests in 34.554 seconds, OK**; all six methods in test_adr006_epc_lp_certificates.py returned ok. Analyze SKIPPED by pull_request policy; no independent audit was performed.
- **Test-count correction:** EC-17's initial narrative said five dedicated methods; the committed test file contains and CI executed six methods. This event records the correction without deleting the earlier entry.
- **Certificate boundary:** primary maximum common slack is certified for each finite rational active-piece assignment. Secondary minimum-total-trim and stable-ID lexicographic objectives are still selected by exhaustive vertex enumeration and are not separately dual-certified. Algebraic/binary64, production-scale and product conformance remain open.
- **A–Z mapping:** activity/evidence only; no item state transition.
- **Disposition:** bounded rational primary-objective certificate bundle and independent verifier CI-VERIFIED on the exact commit above. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-19 — pair-local algebraic direction prototype and safe branch-and-bound design

- **Observed on:** 2026-12-13.
- **Baseline:** Candidate Rev 2.7 §3.5.7; exact-rational active-piece generator; roadmap immediate action 8.
- **Mathematical result:** exact dyadic endpoint coordinates \(v_i,v_j\) with positive squared norms \(Q_i,Q_j\) give \(D=Q_iQ_j\), \(c=(v_i\cdot v_j)/D\sqrt D\), and \(\sigma=(v_i\times v_j)/D\sqrt D\). Thus one directed pair's normalized coefficients belong to \(\mathbb Q(\sqrt D)\) and satisfy \(c^2+\sigma^2=1\) exactly.
- **Prototype:** added a pair-local quadratic-surd arithmetic module and tests. It forms endpoint differences before normalization, performs exact sign decisions in one field, collapses rational-square radicands, and rejects non-finite, boolean, zero-length and cross-field operations. CI is pending.
- **Multi-pair limitation:** coupled LP operations combine coefficients from multiple pair radicands; the field compositum can have degree up to \(2^r\) for r independent square classes. The pair-local primitive is not a coupled algebraic backend and is not integrated into active-piece generation.
- **Design artifact:** ADR006_STAGE3_ALGEBRAIC_BACKEND_AND_SAFE_BRANCH_BOUND_20261213.md proposes a general real-algebraic representation, exact equality/sign handling, fail-closed degree/resource caps, and a branch-and-bound tree whose relaxations carry dual/Farkas certificates.
- **Branch-and-bound rule:** dropping unassigned pair constraints is a relaxation; only certified infeasibility or a certified strict primary-slack upper bound permits pruning. Equal primary bounds cannot be pruned while secondary lexicographic objectives remain unresolved.
- **A–Z mapping:** research activity only; no item state transition.
- **Disposition:** pair-local Q(sqrt(D)) primitive IMPLEMENTED / CI PENDING; general compositum and branch-and-bound PROPOSED / NOT IMPLEMENTED. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-20 — quadratic-surd operator correction and exact CI verification

- **Observed on:** 2026-12-13.
- **Related event:** EC-ADR006-20261213-19.
- **Initial failure:** workflow run 49118438430 on commit 30e297130692d69fc026894c6334cabba90d783f completed with one failure among 297 tests. The rational-left-operand coercion path in the quadratic-surd field helper incorrectly substituted the rational operand for the quadratic denominator.
- **Correction:** the same-field coercion now preserves the non-rational operand; reverse division is explicitly supported. Tests assert the exact inverse of 1+sqrt(2), its product with the original value, and rational-left addition/division.
- **Exact CI evidence:** workflow run 49118643366 on exact commit 03bb2dd892c11861212c05f84826ab6f032f925b; validate SUCCESS; Python syntax validation SUCCESS; full suite **297 tests in 47.850 seconds, OK**; all 11 methods in test_adr006_quadratic_surd.py returned ok. Analyze SKIPPED by pull_request policy; no independent audit was performed.
- **Disposition:** pair-local Q(sqrt(D)) arithmetic primitive CI-VERIFIED as an isolated research module. It is not integrated into active-piece generation and does not provide the multi-pair compositum. The general algebraic backend and branch-and-bound remain PROPOSED / NOT IMPLEMENTED. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-21 — multiquadratic compositum prototype and correction of the general-algebraic proposal

- **Observed on:** 2026-12-13.
- **Related event:** EC-ADR006-20261213-19.
- **Correction to design:** the normalized endpoint-direction model introduces square roots of positive rational squared-length products. The active-piece and coupled-LP algorithms thereafter use only field addition, subtraction, multiplication and division. Under these premises, all coefficients lie in the multiquadratic compositum generated by the pair radicands. A generic minimal-polynomial/resultant backend is unnecessarily broad for this declared input domain; the more specific multiquadratic basis is preferred.
- **Construction:** build independent positive rational square classes in stable directed-pair order. For each new radicand D, test D/product(S) for every subset S of existing generators; if it is a rational square, represent sqrt(D) as that rational factor times the corresponding basis monomial. Otherwise add D as a new independent generator. This uses exact rational-square tests and no integer factorization.
- **Arithmetic:** represent each element by a rational coefficient vector over square-root monomials. Multiplication reduces repeated generators using sqrt(D_i)^2=D_i. Division solves the exact rational multiplication map. Sign is decided recursively: write alpha=a+b*sqrt(D_r); when a and b have opposite signs, compare a^2-b^2*D_r in the lower field. Independence guarantees unique basis representation.
- **Resource policy:** prototype default cap is eight independent generators (field degree at most 256); exceeding the configured cap fails closed. This is a research cap, not a performance budget.
- **Artifacts:** adr006_multiquadratic_field.py and test_adr006_multiquadratic_field.py; full design and proof notes in ADR006_STAGE3_MULTQUADRATIC_COMPOSITUM_20261213.md.
- **Exact CI evidence:** workflow run 49119236543 on exact commit 9edf235be34d601537f68605d826c9625de7dd56; validate SUCCESS; full suite **308 tests in 26.418 seconds, OK**; all 11 methods in test_adr006_multiquadratic_field.py returned ok. Analyze SKIPPED by pull_request policy.
- **Limitations:** no integration into pairwise active-piece generation or coupled LP; no algebraic primal/dual certificate bundle; no branch-and-bound implementation; no performance claim or production conformance.
- **A–Z mapping:** research activity only; no item state transition.
- **Disposition:** multiquadratic arithmetic/compositum and exact sign prototype CI-VERIFIED in isolation. Safe branch-and-bound remains PROPOSED / NOT IMPLEMENTED. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-22 — multiquadratic active-piece integration from exact binary64 endpoints

- **Observed on:** 2026-12-13.
- **Baseline:** pair-local Q(sqrt(D)) and multiquadratic compositum prototypes; exact-rational active-piece oracle.
- **Implementation:** generalized the active-piece candidate/envelope construction to accept one shared MultiQuadraticField basis while retaining the existing Fraction path. Added enumerate_active_pieces_multiquadratic and a single-pair end-to-end wrapper enumerate_active_pieces_from_binary64_endpoints. The wrapper interprets each finite binary64 endpoint as its exact dyadic value, forms endpoint differences before normalization, builds the pair-local field, and emits exact active affine pieces.
- **Regression evidence:** rational-field parity against the existing Fraction oracle; irrational sqrt(2)/2 direction fixture; exact coverage and adjacent-piece continuity; sample-point candidate-maximum checks; rejection of mixed fields, non-unit coefficients, float widths and nonpositive widths.
- **Exact CI evidence:** workflow run 49120049880 on commit a80739d3bcee9520a571f51437a062f873a44bc7; validate SUCCESS; full suite **317 tests in 50.080 seconds, OK**; all eight methods in test_adr006_epc_active_piece_multiquadratic.py returned ok. Analyze SKIPPED by pull_request policy.
- **Scope boundary:** this integrates only the pairwise active-piece oracle. It does not integrate the multi-pair coupled LP, algebraic primal/dual/Farkas certificates, or safe branch-and-bound. No R-10/R-27 policy or production conformance is claimed.
- **A–Z mapping:** research activity only; no item state transition.
- **Disposition:** pairwise multiquadratic active-piece oracle and single-pair endpoint-to-piece pipeline CI-VERIFIED. Multi-pair coupled-LP integration and branch-and-bound remain OPEN. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-23 — final PR-head verification and A–Z reconciliation

- **Observed on:** 2026-12-13.
- **Final EAX branch head:** 85ecf7ae6f8a67d475f80f6af493c8e0f7b754f5.
- **PR:** #81 OPEN / DRAFT; head matches the final branch head; not merged.
- **Protected branch:** EAX main remains 5a913d3b42721c7be047d9f1177a9f023a0c4c2c; unchanged.
- **Final-head CI:** workflow run 49120388397; validate SUCCESS; full suite **317 tests in 35.145 seconds, OK**; eight pairwise algebraic active-piece tests, twelve multiquadratic field tests, six certificate tests, and seven A–Z ledger integrity tests all PASS. Analyze SKIPPED by pull_request policy.
- **A–Z reconciliation:** canonical registry and operational ledger remain 306/306 IDs with zero wording mismatches. Recalculated states: DONE 24; IMPLEMENTED_NOT_VERIFIED 2; BLOCKED 1; NOT_STARTED 279; NOT_APPLICABLE 0. No item state changed in this research batch.
- **Disposition:** final PR-head code/docs/test suite CI-VERIFIED. Independent audit NOT CONDUCTED; owner acceptance NOT RECORDED; Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-25 — first multiquadratic coupled-LP vertex integration slice

- **Observed on:** 2026-12-13.
- **Baseline:** shared-field directed pair-set builder (EC-ADR006-20261213-24), exact multiquadratic field/sign primitive, and the bounded rational coupled-LP reference solver.
- **Implementation:** added a separate algebraic reference path that consumes PairwiseAlgebraicResult records, enforces one canonical multiquadratic field basis, validates reverse direction/unit-vector consistency and full closed piece coverage, assembles edge-ownership and pair-slack constraints over K, and enumerates exact LP vertices using field Gaussian elimination and exact sign comparisons. The existing Fraction solver and rational certificate format were not changed.
- **Fail-closed boundary:** the algebraic path always returns NOT CERTIFIED. Assignments with no vertex are not called infeasible without an algebraic Farkas witness; a candidate optimum is not called FEASIBLE without an algebraic dual witness. Assignment/vertex caps, missing external stations, floats, and mixed field bases reject.
- **Regression evidence:** seven dedicated methods passed. A Q(sqrt(2)) fixture recovers the exact candidate delta=1-sqrt(2)/4 at stations (1,1); the rational-field case matches the existing rational coupled solver; two independent radicands are accepted into one shared-field coupled LP assembly and the explicit vertex cap returns NOT CERTIFIED.
- **Exact-head CI:** commit 7bae4a8660cf59f7fd16127f7a22264663acf867; workflow run 49139865261; validate SUCCESS; full suite **332 tests in 34.484 seconds, OK**; all seven new algebraic coupled-vertex tests PASS. Analyze SKIPPED by pull_request policy.
- **Superseded run:** run 49139303948 on the earlier uncapped stress fixture was cancelled after the bounded cap test was committed; it is not counted as pass or failure evidence.
- **Limitations:** the multi-radical fixture validates common-field LP assembly and fail-closed cap handling; it does not claim a completed multi-radical vertex search. Algebraic primal/dual/Farkas certificates and a separately implemented verifier remain NOT IMPLEMENTED. Branch-and-bound remains deferred.
- **A–Z mapping:** activity/evidence only; no item state transition.
- **Disposition:** first algebraic coupled-LP assembly and exact vertex path CI-VERIFIED within the stated test scope. EPC-025/028/029 are partially advanced, not fully closed. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-26 — aggregate algebraic vertex-search work cap

- **Observed on:** 2026-12-13.
- **Defect found:** a per-assignment basis cap alone did not bound total work. The product of active-piece assignment count and candidate bases per assignment could still produce an excessive aggregate search.
- **Correction:** added max_total_combinations as a separate exact preflight budget, checked before any vertex enumeration. The default total basis budget is 250,000; invalid values (including bool) return NOT CERTIFIED. Per-assignment and assignment-count caps remain separate.
- **Regression evidence:** the two-independent-radical coupled-LP fixture now reaches the shared-field assembly and is rejected by the aggregate basis budget with ALGEBRAIC_REFERENCE_TOTAL_VERTEX_ENUMERATION_LIMIT; an additional test rejects a boolean total limit. No partial search is reported as complete.
- **Exact code/test CI:** commit 5960f0ce22aa8b8277cb2bc26d6958e69a6186b5; workflow run 49140922668; validate SUCCESS; full suite **333 tests in 30.510 seconds, OK**; all eight dedicated algebraic coupled-vertex tests PASS. Analyze SKIPPED by pull_request policy.
- **Disposition:** resource-bound defect corrected and CI-VERIFIED. This establishes finite preflight accounting, not an optimal choice of performance budget. Multi-radical full vertex search, algebraic primal/dual/Farkas certificates and independent verifier remain OPEN. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-27 — multiquadratic primal/dual/Farkas proof objects and independent verifier

- **Observed on:** 2026-12-13.
- **Baseline:** Stage 3 immediate action 9; EPC-025, EPC-027, EPC-028, EPC-029 and EPC-030; algebraic coupled-LP vertex reference path.
- **Implementation:** every finite active-piece assignment now emits either:
  - an explicit algebraic primal-feasibility witness \(x\in K^n\), \(A_\omega x\le b_\omega\), with exact primary objective value;
  - an algebraic dual-optimality witness \(y\ge0\), \(A_\omega^T y=c\), \(b_\omega^T y=c^T x\); or
  - a normalized algebraic Farkas witness \(z\ge0\), \(A_\omega^Tz=0\), \(b_\omega^Tz=-1\).
- **Independent verifier:** added a separate exact implementation. It imports neither the algebraic solver nor adr006_multiquadratic_field.py; validates positive independent square-class generators; reconstructs every assignment LP from pair pieces, edge ownership and fixed external stations; verifies every primal, dual and Farkas identity; checks complete Cartesian assignment coverage and the global primary maximum; and rejects tampered field bases, proof multipliers, missing assignments and candidate station maps.
- **Result policy:** FEASIBLE is emitted only after the independent verifier confirms a strictly positive primary optimum. A zero primary optimum or a fully Farkas-certified empty assignment set yields STRICT_SUFFICIENT_SYSTEM_INFEASIBLE. Search-cap exhaustion, malformed input, missing proof or verifier rejection remains NOT CERTIFIED.
- **Exact CI:** code/test commit a40e3d2cdb15ea5e1c8ce956c2b7b4401febaea6; workflow run 49144652133; validate SUCCESS; Python syntax validation SUCCESS; **343 tests in 76.472 seconds, OK**; all 10 algebraic certificate methods and all 8 algebraic vertex methods PASS. Analyze SKIPPED by pull_request policy.
- **Scope tests:** exact Q(sqrt(2)) LP; rational-field parity; two independent radicands in one compositum; two pair-local radicands in a four-station coupled LP; one feasible plus three Farkas-certified assignments; all assignments Farkas-certified; tamper rejection and cap validation.
- **Proof limitation:** this certificate schema proves the primary common-slack objective delta for the fully enumerated finite assignment set. Secondary minimum-total-trim and stable-ID lexicographic tie-breaks are not separately certified. Branch-and-bound remains NOT IMPLEMENTED. No production geometry, Native/Kotlin parity, target ABI, independent audit or owner acceptance is claimed.
- **A–Z mapping:** research/verification activity only; no item state transition.
- **Disposition:** primary algebraic coupled-LP proof objects and independent verifier IMPLEMENTED / EXACT-HEAD CI-VERIFIED. EPC-027 remains OPEN because search-tree coverage and secondary-objective certification are not delivered. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-28 — sequential certificates for secondary lexicographic objectives

- **Observed on:** 2026-12-13.
- **Baseline:** EC-ADR006-20261213-27 primary multiquadratic primal/dual/Farkas certificate bundle and independent verifier; ADR-006 candidate Rev 2.7.
- **Gap reconciled:** the solver selected minimum total trim and stable-ID lexicographic station values by exhaustive vertex comparison, but the existing proof bundle certified only the primary maximum common slack `delta`. Therefore the selected secondary tuple was deterministic but not independently certified.
- **Formal result:** specified a finite sequential LP certificate scheme. First fix the globally certified `delta`; then minimize total trim; then minimize each participant station in canonical stable-ID order, fixing every previously certified objective by two exact inequality rows. Each minimization uses a primal witness and a nonnegative dual vector for the maximization objective `-g`. Weak duality proves the exact minimum. Assignment tie sets are reduced after each global objective coordinate; the final assignment-index tie-break is representation-only when the complete station vector is identical.
- **Proof boundary:** the theorem is conditional on complete finite assignment coverage, exact reconstruction, bounded assignment polytopes and valid per-stage primal/dual identities over the declared ordered multiquadratic field. The scheme is specified but NOT IMPLEMENTED, NOT CI-VERIFIED and NOT independently audited.
- **Rev 2.7 scope correction:** this certificate extension applies only to the current scalar-station/perpendicular-cut research subdomain. It does not certify general oblique ports with distinct side stations (s_L,s_R). The fixed-rational oblique pairwise contact oracle does not yet provide a general coupled oblique solver or R-10 cutoff generation.
- **Artifact:** `docs/gigachat/adr006/engineering/ADR006_STAGE3_ALGEBRAIC_LEXICOGRAPHIC_CERTIFICATE_SPEC_20261213.md`.
- **Next action:** implement the versioned secondary lexicographic certificate bundle and separately implemented verifier for the scalar-station subdomain; keep general-oblique EPC as a separate dependent workstream.
- **Disposition:** Stage 3 OPEN; ADR-006 OPEN; independent audit NOT CONDUCTED; owner approval NOT RECORDED; Implementation Gate NOT AUTHORIZED.
### EC-ADR006-20261213-29 — secondary lexicographic proof bundle implementation and exact-head CI

- **Observed on:** 2026-12-13.
- **Baseline:** PR #81 candidate branch at `b72ecce1b1389bfe59347109ccaf2d77181cf893`; EC-ADR006-20261213-28 formal sequential certificate specification; scalar-station/perpendicular-cut research subdomain.
- **Implementation:** extended the algebraic coupled reference solver with a separate versioned `secondary_certificate_bundle`. For every assignment attaining the global primary `delta`, it certifies minimum total trim, then minimizes each participant station in sorted stable-ID order while fixing the exact global objective prefix. Each stage contains a primal point and a sparse algebraic dual certificate for the maximization objective `-g`.
- **Vertex-face method:** the solver filters the already enumerated complete vertex set by exact equality rows. A sequentially optimized set is an exposed face (or intersection of exposed faces) of the original bounded polytope; every vertex of that face is a vertex of the original polytope. The solver therefore needs no secondary vertex re-enumeration. The independent verifier does not trust this selection procedure: it reconstructs the exact augmented constraints from raw inputs and verifies all primal/dual identities and every global tie-set reduction.
- **Verifier independence:** the Fraction-based verifier continues to import neither the algebraic solver nor the multiquadratic field implementation. It reconstructs the assignment LP, verifies the secondary stage dual objective `-g`, recomputes each global minimum, validates the final station vector and deterministic lowest assignment-index tie-break, and rejects missing or tampered secondary bundles.
- **Regression coverage added:** all four piece assignments tied at a closed breakpoint receive full sequential proofs; the final assignment-index tie-break is checked; missing secondary bundle and tampered secondary dual multiplier are rejected. The broader suite also retains primary primal/dual/Farkas, multiquadratic, rational-field and tamper tests.
- **Exact-head evidence:** code/test commit `3f0fa2444e5a949195b40947110c7cde66856fdb`; PR #97; workflow run `49148287555`; validate job SUCCESS; Python syntax validation SUCCESS; full suite **339 tests in 67.917 seconds, OK**. Analyze job SKIPPED because this was a pull_request event.
- **Documentation reconciliation:** the formal spec now records the actual implemented schema and explicitly identifies omitted input-digest/persisted-certificate metadata as future provenance work, not as already implemented behavior.
- **Scope limits:** this certifies only the scalar-station/perpendicular-cut subdomain. It does not implement safe branch-and-bound, general-oblique coupled EPC, R-10 cutoff generation, R-27 physical ownership semantics, production geometry, Native/Kotlin parity, target ABI conformance or portable persisted certificates.
- **A–Z mapping:** evidence activity only; no item transition is inferred from this research implementation.
- **Authority and status:** PR #97 is OPEN / READY FOR REVIEW, stacked on PR #81. No PR merge, main update, Documents sync, independent audit or owner acceptance has yet occurred. Owner has authorized merges/main changes, but that authority is not itself a technical acceptance.
- **Disposition:** secondary total-trim and stable-ID station objectives are IMPLEMENTED / EXACT-HEAD CI-VERIFIED for the declared research scope. EPC-027 remains OPEN for search-tree proof and remaining adversarial tests. Stage 3 OPEN; ADR-006 OPEN; Independent Audit NOT CONDUCTED; owner approval NOT RECORDED; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261213-30 — exact algebraic comparison, canonical identity ordering and cross-assignment proof verification

- **Observed on:** 2026-12-13.
- **Related events:** EC-ADR006-20261213-27, -28 and -29.
- **Cross-part identity reconciliation:** the coupled solver's participant station IDs are required to be the canonical stable half-edge IDs from the upstream ray/half-edge records (the canonicalRayId concept in PART-003 §9.6), or an explicit one-to-one mapping. Upstream uniqueness and permutation stability follow PART-003, PART-005, PART-008 and PART-009. The coupled solver treats these IDs as opaque and cannot independently prove the upstream mapping; this remains an explicit input precondition.
- **Canonical ordering:** defined strict unsigned lexicographic UTF-8 byte order for station IDs, without normalization, case folding or locale collation; invalid UTF-8 scalar sequences, including unpaired surrogates, fail closed. Directed pair keys are ordered by their two station IDs; pieces are ordered by exact (lower, upper, slope, intercept) tuples in the ordered field; assignment indices are zero-based lexicographic ranks over that canonical Cartesian product. This is separate from the upstream geometric ray order by (angle, canonicalRayId). Owner ratification of the exact station-ID byte ordering remains pending.
- **Verifier defect found:** the independent algebraic verifier selected the global primary maximum using _sign(value) as the ordering key. Since _sign returns only -1/0/1, unequal positive assignment optima (for example 1/2 and 1) were treated as tied. The verifier now uses the exact ordered-field comparator for max/min ordering; sign classification is retained only for positive/zero/negative decisions. A regression test covers unequal positive assignment optima with split pieces and fixed external stations.
- **Secondary-proof corrections:** empty assignment results now state NO_SECONDARY_SELECTION in both the result and primary bundle; the verifier enforces canonical secondary assignment-record order; rejected verifier results retain the complete unverified proof bundle under explicit NOT CERTIFIED status for diagnosis. No proof is accepted on that failure path.
- **Additional regression coverage:** all primary-tied closed-breakpoint assignments; cross-assignment total-trim elimination (two primary-optimal assignments with different local trim optima); strict UTF-8 BMP/non-BMP ordering; unpaired-surrogate rejection; pair/edge input-permutation invariance; unequal positive primary maxima; missing secondary bundle and tampered dual rejection.
- **Exact code/test CI:** commit 97f549e44fe42c5607e270f5604ecca7fda362e8, workflow run 49151649697; validate SUCCESS; **343 tests in 87.387 seconds, OK**.
- **Exact candidate/documentation-head CI:** commit 6340bee2409d9e7d54e06f93a0a6f522c260c760, workflow run 49151957004; validate SUCCESS; Python syntax validation SUCCESS; **343 tests in 90.659 seconds, OK**. Analyze SKIPPED by pull_request policy.
- **Failure history preserved:** run 49149035267 exposed literal-escape Unicode fixtures; run 49149314703 exposed an incorrect expected fail-closed status spelling; run 49150101069 exposed the exact-primary-maximum verifier defect; temporary diagnostic harness run 49151416478 failed because the test instrumentation referenced a removed module alias. Each was corrected or removed; the final exact-head runs above are green.
- **A–Z mapping:** evidence and contract-precision activity only; no registry item state transition is inferred.
- **Scope limits:** the secondary certificate bundle is proven only for the declared scalar-station/perpendicular-cut research subdomain. A later-station tie-set elimination case, exhaustive equality-prefix tampering, per-stage certificate-budget exhaustion, portable input digest/persisted-certificate identity and safe branch-and-bound remain OPEN. General-oblique coupled EPC, R-10 cutoff generation, R-27 physical ownership policy, production geometry, Native/Kotlin parity, target ABI conformance and product conformance remain NOT VERIFIED.
- **Authority and status:** PR #97 remains OPEN / READY FOR REVIEW, stacked on PR #81. EAX main is unchanged; the Documents repository is unchanged. No PR merge, independent audit or owner acceptance has occurred. The user has authorized repository merges/main changes, but that authority does not itself constitute technical acceptance.
- **Disposition:** primary and secondary algebraic proof objects plus the separate exact verifier are IMPLEMENTED / EXACT-HEAD CI-VERIFIED for the stated research scope. Stage 3 remains OPEN; ADR-006 remains OPEN; Independent Audit NOT CONDUCTED; owner approval NOT RECORDED; Implementation Gate NOT AUTHORIZED.


### EC-ADR006-20261214-31 — secondary-certificate adversarial verification and cross-repository contract reconciliation

- **Observed on:** 2026-12-14.
- **Research baseline:** EAX candidate branch `engineering/adr006-candidate-contract-20261212`, HEAD `32ae656c866557b12069bdb02c57ecfe04148941`. PR #81 remains OPEN / DRAFT. PR #97 was MERGED into the candidate branch at merge commit `ef41b80acac14406a6b5e493c86947ec5551a565`; it was not merged into EAX main. PR #106 remains OPEN for main-to-candidate synchronization. EAX main is `6e766a6e295d473202e4b16cd33f11595b2accdd`.
- **Prior exact-head baseline:** CI run `49171866339` on candidate HEAD `32ae656c866557b12069bdb02c57ecfe04148941` completed SUCCESS: Python syntax validation SUCCESS; full suite 358 tests in 105.804 seconds, terminal OK; analyze SKIPPED.
- **Adversarial regression work:** isolated branch `research/adr006-epc027-secondary-adversarial-20261214`, PR #118, Draft, head `6ad50a393119f62ddbbe6d1158da34e8ca10aa85`. Added four tests for equality-prefix tampering, later station-stage tampering, omitted station-stage rejection, and aggregate certificate-budget exhaustion. Exact CI run `49249087772`: validate SUCCESS; Python syntax validation SUCCESS; 362 tests in 117.598 seconds, terminal OK; all four new tests and all seven completion-ledger integrity tests passed; analyze SKIPPED.
- **Implementation boundary:** the solver and verifier were not changed by this test-only slice. Secondary lexicographic proof objects and their independent verifier remain CI-VERIFIED for the scalar-station/perpendicular-cut research subdomain. The new tests verify the named rejection and fail-closed cases; they do not close the secondary proof theorem beyond its existing premises.
- **Source identity reconciliation:** the selected source working-copy Git blob is identical across EAX and Documents: `466b71306cae2386509850c798c60c57974ef5cb`. The source-manifest Git blob is also identical: `65b1d6c36b5adff05482b3af55edc9eda2cd1d94`; its SHA-256 remains `4e441480c853f6fd9930b50bcc6d484d1a259b2b05432d7c473533ec597a9f78` for 19 parts / 1,649 lines / 148,267 Unicode characters.
- **Cross-repository candidate mismatch found:** EAX candidate Rev 2.7 blob `47213ea103094b4dd19ab3276dfdadd59e5ff6bb` (73,359 characters / 712 lines) is not byte-identical to Documents' prior main candidate Rev 2.7 blob `333f4f1167b78f5c68fec811edd7b57b0def1fe3` (57,314 characters / 595 lines). The Documents copy omitted candidate clauses §§3.5.10–3.5.13, including the oblique-port research scope and algebraic/secondary certificate material. This is a material synchronization defect; the source working copy itself is identical.
- **Correction prepared:** full EAX Rev 2.7 candidate content is preserved as the base for candidate Rev 2.8; Rev 2.8 appends the exact adversarial evidence and explicitly remains NOT OWNER-APPROVED / NOT IMPLEMENTATION-AUTHORIZING. EAX Rev 2.8 candidate file was created at commit `29cab241f6c07b2f755481152e4e151a768f9462`; Documents synchronization is in progress on its isolated Draft PR branch. The prior Documents Rev 2.7 copy is preserved as a pre-sync historical artifact.
- **Documents baseline:** Documents main is `58b4bc2b2f5ee63867f4d8f878b17379c7d3b102`; PR #3 remains OPEN / DRAFT on branch `docs/adr006-main-contract-20261213`, head `a78f0b67a4a7e31e9def26714af1fcc52c7db22b`. No Documents main merge occurred.
- **A–Z mapping:** evidence and documentation activity only. No A–Z item state transition is inferred or performed.
- **Remaining proof obligations:** EPC-026 safe partial-assignment branch-and-bound is NOT IMPLEMENTED; EPC-027 complete branch/search-tree certificate is NOT IMPLEMENTED. General-oblique coupled EPC, portable input/certificate identity, R-10 cutoff generation, R-27 ownership policy, production geometry, Native/Kotlin parity and target ABI remain open.
- **Disposition:** the named secondary-certificate adversarial cases are CI-VERIFIED. Stage 3 OPEN; ADR-006 OPEN; Independent Auditor NOT CONDUCTED; owner acceptance NOT RECORDED; Implementation Gate NOT AUTHORIZED.

### Current action register — supersedes stale portions of §14 as of 2026-12-14

1. Preserve PR #81 as the candidate integration line. PR #97 is already merged into its candidate branch; do not repeat or recreate that integration.
2. Keep PR #106 as the pending main-to-candidate runner synchronization. Do not treat it as merged.
3. Review PR #118 and its exact-head CI; do not merge it automatically.
4. Continue EPC-026/EPC-027 by specifying and implementing a proof-carrying partial-assignment search tree. A partial-node relaxation may prune only with an independently verifiable Farkas infeasibility witness or a dual upper bound strictly below the final certified primary incumbent. Equal primary bounds must remain searchable until secondary bounds are themselves certified. Tree coverage must be independently reconstructed; any cap or unresolved node returns NOT CERTIFIED.
5. Complete remaining secondary adversarial cases, including a later-station tie-set elimination fixture, exhaustive equality-prefix tampering, per-stage budget exhaustion, and portable input/certificate identity before claiming persistent certificate interchange.
6. Keep general-oblique EPC separate from the scalar-station/perpendicular-cut solver. R-10 and R-27 owner decisions remain unresolved.
7. Keep Documents PR #3 as the controlled candidate workspace. Synchronize only the full, explicitly non-approved candidate package; do not silently adopt candidate clauses as normative.
8. Conduct Independent Auditor review against the exact integrated candidate SHA, then seek explicit owner acceptance. Neither step is replaced by CI.
9. Implementation Gate remains NOT AUTHORIZED.

**Current Stage 3 disposition:** primary and secondary algebraic proof objects plus the separate exact verifier are IMPLEMENTED / CI-VERIFIED for the declared scalar-station/perpendicular-cut finite assignment model. The four named adversarial rejection/fail-closed tests are CI-VERIFIED. EPC-026/EPC-027 branch-and-bound and complete tree proof remain NOT IMPLEMENTED. General-oblique coupled EPC remains NOT IMPLEMENTED. Stage 3 remains OPEN.


### EC-ADR006-20261214-32 — complete unpruned algebraic search-tree certificate and independent coverage verification

- **Observed on:** 2026-12-14.
- **Baseline:** PR #118 head `ec0c86fac176b177cab61e7f7478a28d52dc77b3`; its exact-head CI run `49249751374` completed SUCCESS with 362 tests in 78.557 seconds, including the EC31 evidence/ledger updates.
- **Solver implementation:** added `nagaplas.epc-coupled-algebraic-search-tree.v1`, an explicit deterministic breadth-first tree over the complete canonical Cartesian active-piece assignment set. Every branch carries the next directed pair and one child per piece index; every leaf carries its full piece prefix and mixed-radix assignment index. Exact node count is preflighted; `max_search_tree_nodes` defaults to 250,000 and cap exhaustion returns NOT CERTIFIED before emitting proof bundles.
- **Independent verification:** the separate Fraction-based verifier reconstructs pair order and piece counts, checks root and node identity, depth/prefix consistency, exact child-choice coverage, connectivity, no repeated/shared nodes, unique leaf indices, mixed-radix ranks, and one-to-one mapping from every leaf to the existing primal/dual or Farkas assignment record. It imports neither the research solver nor the multiquadratic field module.
- **Completeness result:** for finite nonempty piece sets (I_i={0,ldots,k_i-1}), each full assignment has exactly one root-to-leaf path because each branch contains exactly one child for every next piece index. Conversely each leaf is a valid full assignment. The mixed-radix rank is bijective over the Cartesian product. The verifier checks the structural premises and record mapping.
- **Explicit boundary:** the tree is `NO_PRUNING_FULL_CARTESIAN_TREE`. No partial-node LP relaxation or branch pruning is performed. This completes EPC-027's complete unpruned search-tree certificate requirement for the declared finite bounded model; EPC-026 safe branch-and-bound remains NOT IMPLEMENTED.
- **Exact commits:** solver `e1c25613a8e79f4a8f9c2098534866b8efec5a77`; independent verifier `91c026a1d81988c95a7b9b1a0f486ecba78a2f65`; test `171155f6bb5b43aedecc01288594277ab8cd7a2d`.
- **Exact test evidence:** workflow run `49250360857` on test commit `171155f6bb5b43aedecc01288594277ab8cd7a2d`; validate SUCCESS; Python syntax validation SUCCESS; full suite **366 tests in 92.656 seconds, terminal OK**; all four new tree tests and all seven completion-ledger integrity tests passed; analyze SKIPPED.
- **Candidate evidence:** candidate Rev 2.9 created from Rev 2.8 with §A.12 formal theorem, verifier obligations, resource boundary and exact CI provenance. Candidate file creation commit `129fa321091800da8ebcbb7ad074d83e22ce95e7`; final EPC-027 disposition clarification commit `56856370f9824511a5d8aa3e9798749b728490cc`; proof note `ADR006_STAGE3_EXHAUSTIVE_SEARCH_TREE_CERTIFICATE_20261214.md` at commit `20b709fa681590b9fab60f8d5987c58ac442088d`.
- **PR state:** PR #121 is OPEN / DRAFT on `research/adr006-epc027-exhaustive-tree-proof-20261214`, stacked on PR #118. PR #118 remains OPEN / DRAFT; PR #81 remains OPEN / DRAFT. No merge or protected-branch update.
- **A–Z mapping:** evidence activity only; no A–Z item state transition is inferred or performed.
- **Remaining work:** EPC-026 partial-node relaxation and safe pruning with independent dual/Farkas witnesses; equal-primary-bound retention until secondary bounds are proven; adversarial pruning-tree tamper tests; general-oblique coupled EPC; R-10 cutoff generation; R-27 physical ownership policy; production geometry, Native/Kotlin parity, target ABI; independent audit and owner acceptance.
- **Disposition:** EPC-027 IMPLEMENTED / EXACT-HEAD CI-VERIFIED for the finite bounded unpruned-tree model. EPC-026 NOT IMPLEMENTED. Stage 3 OPEN; ADR-006 OPEN; Independent Auditor NOT CONDUCTED; owner acceptance NOT RECORDED; Implementation Gate NOT AUTHORIZED.

### Current Stage 3 next action — supersedes EC31 action 4 as of 2026-12-14

Proceed with EPC-026 safe branch-and-bound. For each partial assignment, construct a rigorously defined relaxation that omits only unassigned pair constraints and prove it is a superset of every descendant feasible set. A partial node may be pruned only when an independently verified Farkas witness proves infeasibility or an independently verified dual upper bound is strictly below the final certified primary incumbent. Equal primary bounds must remain expanded unless a separately verified secondary-objective bound proves safe elimination. The verifier must reconstruct node relaxations from raw inputs, validate parent/child coverage and prune witnesses, and reject missing, duplicated, tampered, over-budget or unresolved nodes as NOT CERTIFIED. Keep the unpruned EPC-027 certificate as the baseline oracle and regression target.


### EC-ADR006-20261214-33 — depth-limited partial-relaxation proofs and safe post-hoc pruning

- **Observed on:** 2026-12-14.
- **Baseline:** EPC-027 complete unpruned search-tree certificate and independent verifier are preserved as the baseline.
- **Formal result:** for prefix (q), the partial LP (R(q)) contains base constraints plus only the assigned pair-piece constraints. Every descendant full-assignment feasible set is a subset of (R(q)). Therefore partial infeasibility excludes all descendants, and a feasible partial LP's exact maximum-slack value is an upper bound for every descendant.
- **Prune rules:** infeasible prefixes require an independently verified normalized Farkas witness. Feasible prefixes require primal feasibility and a dual optimum certificate. A bound prune is accepted only for exact (U(q)<\Delta^*). Equality is retained to preserve secondary total-trim and stable-ID tie-break candidates.
- **Implementation:** tree schema `nagaplas.epc-coupled-algebraic-search-tree.v2`; node types `BRANCH`, `PRUNED_BOUND`, `PRUNED_INFEASIBLE`, `LEAF`; verifier reconstructs evaluated prefix LPs from raw pair/edge/fixed-station inputs and verifies coverage by leaves plus pruned subtrees.
- **Depth boundary:** default `max_relaxation_depth=2`; partial LP proofs and pruning are evaluated at prefix depths 0 and 1. Deeper nodes are expanded with complete child coverage but no LP bound/pruning.
- **Execution boundary:** the reference solver still exhaustively enumerates complete assignments to establish the incumbent, then constructs the pruned tree post hoc. Runtime branch-and-bound acceleration is NOT IMPLEMENTED.
- **Resource limits:** separate fail-closed caps for full-tree nodes, aggregate relaxation vertex combinations, and relaxation-certificate search attempts; defaults 250,000 each. Invalid limits, exceeded caps or missing proofs return NOT CERTIFIED.
- **Red Team tests:** strict-bound pruning, equal-bound retention, Farkas pruning, tampered bound witness rejection, tampered Farkas witness rejection, aggregate vertex cap, certificate-search cap, invalid boolean limit.
- **Exact code/test commit:** `52bbda2a356deefaa136bdd86f3451dcff80a848`.
- **Exact CI:** run `49254692940`; validate SUCCESS; Python syntax validation SUCCESS; full suite **372 tests in 99.529 seconds, terminal OK**; all pruning/tamper tests and all seven 306-item ledger integrity tests passed; analyze SKIPPED.
- **Candidate:** Rev 3.0 §A.13 created at commit `0a41f2e895fcde5bc00933a419f81418340dc37d`; proof dossier `ADR006_STAGE3_EPC026_DEPTH_LIMITED_PRUNING_CERTIFICATE_20261214.md` created at commit `95a02b98b3f45cc2aba3dd76b290135baa74563c`.
- **PR state:** PR #123 OPEN / DRAFT on `research/adr006-epc026-certified-pruning-20261214`, stacked on PR #121. No merge or protected-branch update.
- **A–Z mapping:** evidence activity only; no A–Z item state transition.
- **Disposition:** EPC-026 PARTIALLY IMPLEMENTED / EXACT-HEAD CI-VERIFIED for depth-limited post-hoc pruning proof certificates. EPC-027 remains IMPLEMENTED / CI-VERIFIED. Runtime branch-and-bound, deeper relaxation levels, production integration, independent audit and owner acceptance remain open. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.

### Current Stage 3 next action — supersedes EC32 action as of 2026-12-14

Integrate the verified proof rules into an actual online branch-and-bound search rather than post-hoc tree construction. Maintain an incumbent during traversal; evaluate partial LP relaxations incrementally; expand the relaxation depth under explicit aggregate caps; prune only with independently verified Farkas infeasibility or strict dual upper bound (U<\Delta^*); preserve equality branches until secondary bounds are independently certified. Retain the exhaustive reference solver as a differential oracle. Require the final pruned tree to cover the full Cartesian assignment domain, and return NOT CERTIFIED on unresolved arithmetic, resource limits, missing nodes, or any verifier disagreement. Continue general-oblique EPC and the owner decisions for R-10/R-27 without changing their semantics silently.


### EC-ADR006-20261214-34 — online proof-carrying branch-and-bound and independent rational differential oracle

- Observed on: 2026-12-14.
- Baseline: EPC-027 complete unpruned tree certificate and EPC-026 depth-limited post-hoc proof rules from EC32/EC33; implementation branch based on PR #123 exact head c0b2251d7e2c5a177d957f78c630f81519d2db5f.
- Online implementation: deterministic DFS traverses the Cartesian assignment tree directly. It maintains an incumbent from fully certified leaves, constructs prefix LP relaxations during traversal, prunes only with exact normalized Farkas infeasibility or a strict dual bound below a previously certified incumbent, and retains equal bounds. The tree is emitted as it is searched; sparse assignment records correspond only to explicit leaves.
- Verifier: validates causal incumbent order, independently reconstructs evaluated prefix LPs, checks primal/dual/Farkas witnesses, exact child-choice coverage, sparse leaf mappings, and full Cartesian coverage by leaves plus pruned subtrees.
- Differential-oracle correction: the previous exhaustive helper shared the candidate solver vertex enumerator and verifier row-builder/normalizer. That common-mode risk was removed. The new Q-domain oracle independently constructs constraints and uses its own exact Fraction Gaussian elimination to enumerate every assignment and compare exact per-assignment points, primary maxima, the complete primary-tie set, and secondary lexicographic values.
- Explicit differential boundary: the independent oracle is Q-valued only. Irrational multiquadratic inputs continue to be checked by the algebraic proof verifier and dedicated tests; an independent exhaustive multiquadratic oracle is NOT ESTABLISHED.
- Adversarial cases: all-infeasible/root-Farkas coverage; equal-primary retention; incumbent improvement followed by strict pruning; input-order invariance; prior causal-incumbent and tampered-proof tests remain active.
- Exact implementation/test history: online implementation commit fc184bcdb033e0c58eb260b766eaf2c4457ea46e; sparse-verifier corrections 0a5fc7a135f7b8661644daa3eec44b60fd58d8cf, fde8482f4db36c67cff94ea591550f174435b45e, 85298126b0ab04966a72b1ec2d37e78bf0a40c22; causal incumbent check cb55965e5cbf2764b7629eed4670360511c2bb05; independent Fraction differential oracle test commit 7a14b2c78a674aaaaec6890e929a834cdde1ab88; final incumbent fixture commit 71d05c5854282b8240362a94d795095e25c7511c.
- Final exact CI: workflow run 49273036343 on commit 71d05c5854282b8240362a94d795095e25c7511c; validate SUCCESS; Python syntax validation SUCCESS; full suite 378 tests in 102.431 seconds, terminal OK; all seven 306-item ledger integrity methods PASS; analyze SKIPPED.
- Intermediate CI failures preserved: run 49271741559 exposed a false assumption that every assignment must have a leaf record even when a root Farkas prune covers the domain; run 49272419427 exposed a fixture that did not create a strict prune; run 49272899995 exposed an incorrect expected primary value in the fixture. The corrected final fixture and oracle passed on run 49273036343.
- PR state: PR #124 OPEN / DRAFT on research/adr006-epc026-online-bnb-20261214, stacked on PR #123 branch research/adr006-epc026-certified-pruning-20261214. No merge or protected-branch update.
- A–Z activity mapping only: O01, O03, O05, O07, O09, V09, V10. No A–Z state transition.
- Disposition: EPC-026 PARTIALLY IMPLEMENTED / EXACT-HEAD CI-VERIFIED for online DFS B&B with default relaxation depth 2 and the stated rational differential scope. Deeper relaxations, broader algebraic differential oracle, general-oblique EPC, production integration, Independent Auditor acceptance and owner acceptance remain open. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.

### Current Stage 3 next action — supersedes EC33 action as of 2026-12-14

Extend prefix LP evaluation beyond depths 0 and 1 under the existing aggregate vertex/certificate caps. Add a bounded fixture with more than two directed-pair levels where a later prefix obtains a strict bound prune only after a prior complete leaf improves the incumbent. Differentially compare every rational assignment and secondary tie result against the independent Fraction oracle; retain equal bounds; prove exact coverage and fail-closed behavior on aggregate budget exhaustion. Do not silently change the default depth or claim deeper-level coverage until the exact-head tests demonstrate it.


### EC-ADR006-20261214-35 — configurable depth-four prefix proof and aggregate-budget fail-closed verification

- **Observed on:** 2026-12-14.
- **Baseline:** EC34 online DFS B&B, causal-incumbent verifier, sparse proof records, complete coverage, and independent Q-domain Fraction oracle.
- **Depth semantics:** max_relaxation_depth is an exclusive prefix-depth limit. Default 2 evaluates prefix lengths 0 and 1. Explicit value 4 evaluates lengths 0 through 3.
- **Four-directed-pair fixture:** two disjoint edge-owned station pairs, four canonical directed-pair levels, and three choices on the third directed pair. DFS explores assignment 0, then assignment 1; the second certified leaf improves the incumbent to exact 2/5. Prefix [0,0,2] is then pruned only after its exact relaxation upper bound is proven strictly below the incumbent.
- **Independent differential:** the Fraction oracle enumerates all three full assignments independently and agrees on per-assignment primal results, global primary optimum, and secondary lexicographic semantics.
- **Resource control:** the same fixture with max_total_relaxation_combinations=1 returns NOT CERTIFIED with ALGEBRAIC_SEARCH_TREE_TOTAL_RELAXATION_LIMIT and no partial primary/secondary/tree proof output.
- **Exact test commit:** 1494f0d3a74955037da59a5ed50b7922d631b3e2.
- **Exact CI:** workflow run 49276309148; validate SUCCESS; Python syntax validation SUCCESS; full suite 380 tests in 145.508 seconds, terminal OK; depth-three-prefix strict-prune, deeper budget fail-closed, online differential, incumbent progression, input-order invariance, and all seven ledger-integrity tests PASS; analyze SKIPPED.
- **A–Z activity mapping only:** O01, O03, O05, O07, O09, V09, V10. No A–Z state transition.
- **Disposition:** EPC-026 PARTIALLY IMPLEMENTED / EXACT-HEAD CI-VERIFIED for online B&B at default depth 2 and explicit depth limit 4 (prefix lengths 0–3) on the bounded rational fixture. Automatic full-depth policy, depths beyond prefix length 3, irrational multiquadratic differential oracle, general-oblique EPC, production integration, Independent Auditor acceptance and owner acceptance remain open. Stage 3 OPEN; ADR-006 OPEN; Implementation Gate NOT AUTHORIZED.

### Current Stage 3 next action — supersedes EC34 action as of 2026-12-14

Characterize the trade-off between relaxation depth and proof-search cost under the existing independent aggregate caps. Add deterministic measurements for node counts, assignment vertex bases, relaxation vertex bases, and certificate-search attempts at depths 2 and 4; then select an explicit bounded policy without silently changing the default. In parallel, specify the next independent-oracle strategy for irrational multiquadratic inputs. Do not claim a full-depth or production performance benefit from the current bounded fixture.
