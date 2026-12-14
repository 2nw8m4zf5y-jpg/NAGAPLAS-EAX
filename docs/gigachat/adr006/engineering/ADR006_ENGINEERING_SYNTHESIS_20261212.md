# ADR-006 — Five-stage independent engineering synthesis

**Date:** 2026-12-12  
**Mode:** repository engineering research / design synthesis  
**Method:** direct review of all 19 source PART files and existing mathematical research artifacts; no GigaChat execution  
**Source repository/ref:** 2nw8m4zf5y-jpg/NAGAPLAS-EAX, main snapshot  
**Source manifest SHA-256:** 4e441480c853f6fd9930b50bcc6d484d1a259b2b05432d7c473533ec597a9f78  
**Source lines:** 1–1649  
**Disposition:** five source batches reviewed by Engineering; candidate contract produced; formal acceptance remains blocked by owner decisions and unverified implementation evidence.

## 1. Executive result

The five source batches have now been independently reviewed without GigaChat. The earlier GigaChat reports remain rejected and are not retroactively accepted.

The review separates:
1. mathematical statements that can be proven from the candidate assumptions;
2. candidate engineering rules that can be formalized but still require owner adoption;
3. product/ownership semantics that cannot be derived from mathematics;
4. numerical and platform obligations that require implementation evidence.

The most important result is that R-08 is no longer treated as one sector-miter problem. The coherent candidate is a bounded local physical-footprint union with explicit endpoint ownership, interface ports, EPC, a coupled station-feasibility problem and a verifier over exported geometry. The global half-strip union theorem does not establish local junction ownership.

The consolidated candidate is in ADR006_CANDIDATE_CONTRACT_REV2.1.md. This synthesis does not declare the contract approved, does not authorize implementation and does not claim production conformance.

## 2. Source coverage and provenance

The current EAX source mirror contains:
- SOURCE-ADR-006_Rev2.1_working_copy.md;
- PART-001.md through PART-019.md;
- manifest.json.

The manifest states 19 line-boundary parts, 1,649 source lines, 148,267 Unicode characters and source SHA-256 4e441480c853f6fd9930b50bcc6d484d1a259b2b05432d7c473533ec597a9f78. The source itself is marked RECOVERY WORKING COPY / NON-NORMATIVE / NOT APPROVED. That provenance label is preserved.

The exact stage map is:
| Stage | Files | Original source lines | Engineering review |
|---|---|---:|---|
| 1/5 | PART-001…PART-004 | 1–399 | Reviewed; prior GigaChat report remains rejected |
| 2/5 | PART-005…PART-008 | 400–785 | Reviewed |
| 3/5 | PART-009…PART-012 | 786–1111 | Reviewed |
| 4/5 | PART-013…PART-016 | 1112–1411 | Reviewed |
| 5/5 | PART-017…PART-019 | 1412–1649 | Reviewed |

The parts are the complete source decomposition according to manifest.json. The byte-for-byte concatenation of all 19 files was not independently recomputed in this turn; therefore the manifest identity is VERIFIED as repository metadata, while a fresh concatenation digest is NOT EXECUTED.

## 3. Stage 1 — PART-001…PART-004: requirements and initial mathematical contradictions

### 3.1 Requirement register

All 23 working IDs R-07…R-29 are present in PART-001. They remain working traceability anchors, not historically verified normative IDs. The stable register is in ADR006_STAGE1_STABLE_WORKING_RID_REGISTER_20261212.md.

### 3.2 Mathematical findings

**F-001 / MAJOR — asymmetric convex miter universal claim is false.**  
Source: PART-003.md:7-28.  
A convex-sector example with unequal positive half-thicknesses produces a negative intersection parameter. Exact rational substitution gives lambda = -5/8 for the cited fixture. Therefore positive half-thicknesses and convexity do not imply positive miter parameters.

**F-002 / MAJOR — V_out formula and described perpendicular-line intersection disagree.**  
Source: PART-003.md:30-47.  
Direct substitution into the two described perpendicular lines gives intersection N, while the proposed formula gives a distinct point. The formula is contradicted as written.

**F-003 / MAJOR — angle class predicates overlap.**  
Source: PART-003.md:49-63.  
For any positive eps_straight, values just below and above pi can satisfy STRAIGHT and respectively CONVEX or REFLEX. The contract needs a disjoint partition or explicit precedence.

**F-004 / MAJOR — determinism is not established by angular sorting alone.**  
Source: PART-003.md:78-87.  
Stable unique IDs, duplicate-ray handling, canonical traversal, numeric comparison and serialization rules are separate premises. The source demonstrates missing premises, not a universal counterexample to every possible deterministic algorithm.

**F-005 / MAJOR — missing global proof was initially stated too broadly.**  
Source: PART-003.md:65-76, later reconciled with PART-007.md:34-67.  
The later S4 theorem proves one simple boundary for the exact finite common-node half-strip union under strictly positive two-sided thickness and positive finite length. It does not prove local junction ownership, trim locality or production arrangement correctness. The earlier proof gap is therefore narrowed, not simply erased.

### 3.3 R-09…R-29 cross-check

- R-09: parallel direction plus projected overlap is insufficient without transverse-distance validation; PART-002.md:13-25.
- R-10: radial bevel endpoint scaling breaks offset-line membership; PART-002.md:27-41.
- R-16: minimum-angle validation must account for reflex complement; numeric threshold remains open; PART-002.md:43-51.
- R-18: unique Wall count can differ from incident half-edge degree; PART-002.md:53-57.
- R-24: Double.compare is not numeric equality for signed zero; PART-002.md:59-66.
- R-28: attachment-point clearance does not prove full physical trim-zone clearance; PART-002.md:68-72.
- R-17/R-19: no-op and transaction properties are mathematical/semantic candidate properties, but exact canonical state and revision rules remain open; PART-001.md:80-83 and PART-005.md:5-12.
- R-26/R-27/R-29: source map and detail are in PART-001.md:89-92 and PART-004.md:21,34; historical priority and performance limits remain unverified.

## 4. Stage 2 — PART-005…PART-008: global physical boundary and theorem scope

### 4.1 Acceptance properties

PART-005.md:1-37 records candidate properties for permutation invariance, atomic failure, no-op stability, edit reversibility, persistence round-trip, incremental/full equivalence, independent integrity oracle and preview/commit consistency. These are appropriate candidate acceptance obligations, but the owner must still choose revision, persistence and gesture semantics.

### 4.2 Physical union

PART-005.md:40-100 and PART-006.md:1-39 replace sector-local cap/miter construction with the candidate union U = union(P_i) and exposed-boundary extraction from a planar arrangement. The two-side membership rule is mathematically sound under a correct arrangement and exact side classification.

### 4.3 S1–S4 theorem results

PART-006.md:90-106 and PART-007.md:1-67 establish:
- each non-degenerate half-strip is star-shaped with respect to common node N;
- the angular support of each footprint is a closed semicircle;
- any two such semicircles intersect, so their finite union is connected;
- the interior of the union is connected under the stated positive-thickness assumptions;
- the exact finite union has one simple polygonal boundary under those assumptions.

These are mathematical claims about the idealized set model only. They do not establish numerical arrangement correctness, local node ownership or source conformance.

### 4.4 Degenerate counterexample

PART-007.md:74-84 proves that one-sided thickness can produce two lobes touching only at N, so the simple Jordan boundary guarantee fails. A strict positive two-sided thickness domain is therefore a sufficient candidate domain for the S4 theorem. Whether the product rejects, supports a boundary graph or regularizes degeneracies is an owner decision.

## 5. Stage 3 — PART-009…PART-012: local ownership, EPC and coupled station constraints

### 5.1 Local output correction

PART-009.md:34-55 and PART-010.md:1-39 establish that a whole-wall union boundary is not a local junction output. The candidate local solver must clip incident footprints to endpoint-owned trim intervals and emit exposed boundary fragments plus interface ports.

### 5.2 Ownership invariants

For each edge e=(A,B), endpoint trims tau_A and tau_B must be nonnegative and satisfy tau_A+tau_B<=L_e. Endpoint intervals plus regular-body interval cover the edge without gaps or positive-length double ownership. Source: PART-009.md:44-55 and PART-009.md:78-90.

### 5.3 EPC findings

PART-010.md:42-84 and PART-011.md:1-25 introduce Exact Port Clearance. The three key distinctions are:
1. relative-interior port disjointness from every other closed clipped footprint;
2. arrangement/vertex non-subdivision, which follows from clause 1 only under a restricted arrangement primitive inventory;
3. canonical full-port representation and seam ownership, which are not consequences of set disjointness.

The exact pairwise oracle report proves the last-collision-station construction under the exact orthonormal model. The strict condition tau_i>f_ij(tau_j) is sufficient for closed-port disjointness but not necessary for endpoint-owned EPC. See ADR006_C02_EPC_PAIRWISE_ORACLE_20261212.md.

### 5.4 Coupled feasibility

ADR006_C02_EPC_COUPLED_STATION_CONSTRAINTS_20261212.md establishes monotonicity and piecewise-linear structure. ADR006_STAGE3_ACTIVE_PIECE_ENUMERATION_20261213.md now gives a constructive finite generator: at most 15 candidate affine vertices, exact feasibility intervals, every in-overlap objective crossing, and complete breakpoint checks. The Fraction reference oracle passes four local test methods across 500 rational fixtures and 4,436 exact comparisons against independent polygon clipping. This verifies the rational pairwise generator only; the complete multi-pair LP, exact certificates and algebraic coefficient backend remain open. The solver index set must distinguish pair participants I_P from edge-coupled endpoints I_E; isolated endpoints must not receive an EPC slack row.

### 5.5 Duplicate and short-wall cases

Same-direction duplicate rays make strict independent-port inequalities mutually inconsistent under positive thickness. This is a geometric infeasibility witness, not a tolerance problem.

If tau_A+tau_B=L_e, the regular body is empty and the coincident port requires one shared seam identity. If the sum exceeds L_e, isolated endpoint ownership is infeasible. Strict rejection versus a super-junction cluster is an owner decision. See ADR006_C02_EPC_CLAUSES_2_5_AND_SHORT_WALL_20261212.md.

## 6. Stage 4 — PART-013…PART-016: exported geometry, SAT and floating-point obligations

### 6.1 SAT axis completeness

For a convex quadrilateral and a segment, the candidate separating-axis set is all four quadrilateral edge normals plus the segment normal, up to five axes. The verifier must project all vertices, compute outward extrema and both oriented gaps. Source: PART-013.md:23-52 and PART-014.md:1-35.

### 6.2 Certificate semantics

A rigorous lower projection gap on one valid axis can certify a physical distance lower bound after scaling by the axis norm. Failure to certify on the finite axis set returns NOT CERTIFIED, not infeasibility. The exact comparison at equality and clearance target remain owner decisions.

### 6.3 Numerical findings

- Naive dx*dx+dy*dy can overflow or underflow even when the true norm is representable; specify a scaled norm or reject before unsafe squaring. PART-013.md:54-60.
- Strict convexity and orientation need robust/exact predicates; ordinary binary64 cross products are insufficient near zero. PART-014.md:13-23.
- Candidate coordinate caps and minimum dimensions are not normative; they require owner approval and scale review. PART-014.md:17-23.
- FENV, compiler flags, FMA, reassociation, FTZ/DAZ and target ABI are implementation conformance obligations, not facts proven by the mathematical source. PART-014.md:23-41.
- The submitted E_sat_total / projection error formula is not a proven operation-level bound. PART-011.md:51-71 and PART-012.md:22-45 identify omitted error sources and unclear clearance semantics.

## 7. Stage 5 — PART-017…PART-019: TwoSum, IntervalAdd and range composition

### 7.1 TwoSum

The candidate six-operation graph is mapped to Knuth Algorithm 2.4 and equation (2.11) in the supplied paper. The source mapping is verified, but the contract still needs either an accepted external lemma or a self-contained proof. Source: PART-015.md:65-71 and PART-016.md:1-18.

### 7.2 IntervalAdd

Given an exact TwoSum decomposition x+y=s+e, the residual-directed predecessor/successor rule is sound under the theorem and floating-point premises:
- lower endpoint: nextDown(s) iff e<0, otherwise s;
- upper endpoint: nextUp(s) iff e>0, otherwise s.

This is conditional on the exact-transform theorem, no overflow and target arithmetic conformance. Source: PART-015.md:30-42 and PART-016.md:1-16.

### 7.3 Composition defect

A one-call input guard |a|,|b|<=M does not make the output closed under repeated calls. The exact counterexample [M,M]+[M,M]=[2M,2M] is finite but outside the next call's input domain. Source: PART-016.md:66-92 and PART-017.md:1-50.

The correction is a consumer-specific static range analysis plus runtime guard on actual endpoints before the next TwoSum call. Static B>M means NOT PROVEN for that consumer, not necessarily actual runtime overflow. Terminal-output range is separate from the next-call input range. Source: PART-017.md:1-66 and PART-018.md:1-50.

### 7.4 Transfer functions

MulI, SquareI, DivI, SqrtI, projection and SAT transfer equations are formalized as proposals. They still require exact outward binary64 primitives, dependency handling, denominator guards, finite-range proofs and compiler/runtime conformance. Source: PART-018.md:72-90 and PART-019.md:1-47.

## 8. Consolidated findings register

| Finding | Severity | Result | Primary evidence |
|---|---|---|---|
| F-001 asymmetric convex miter | MAJOR | PROVEN counterexample; reject universal positive-parameter claim | PART-003.md:7-28 |
| F-002 V_out mismatch | MAJOR | PROVEN formula/description inconsistency | PART-003.md:30-47 |
| F-003 angle-class overlap | MAJOR | PROVEN overlap; require disjoint partition/precedence | PART-003.md:49-63 |
| F-004 incomplete determinism premises | MAJOR | UNDERSPECIFIED; stable IDs and duplicate policy needed | PART-003.md:78-87 |
| F-005 global vs local boundary scope | BLOCKER | global union boundary is not local node-owned output | PART-009.md:34-55 |
| F-006 one-sided thickness degeneracy | MAJOR | PROVEN non-Jordan counterexample | PART-007.md:74-84 |
| F-007 EPC clause 2 inventory dependency | MAJOR | conditional implication only | PART-010.md:62-84 |
| F-008 strict EPC threshold not necessary for endpoint-owned mode | MAJOR | PROVEN exact rational counterexample | EPC clauses report §4 |
| F-009 duplicate same-direction rays | BLOCKER | independent-port strict system infeasible | EPC coupled constraints report §5 |
| F-010 short-wall overlap | BLOCKER | tau_A+tau_B>L makes isolated ownership infeasible; policy owner-owned | PART-010.md:84-90 |
| F-011 fast pairwise threshold incompleteness | MAJOR | sufficient only; complete coupled fallback required | PART-011.md:38-49 |
| F-012 projection error budget | BLOCKER | current E_proj/E_sat_total not proven | PART-011.md:51-71; PART-012.md:22-45 |
| F-013 SAT axis reduction risk | MAJOR | use four edge normals plus segment normal | PART-013.md:23-52 |
| F-014 norm/convexity predicate robustness | MAJOR | naive norm and ordinary cross products insufficient | PART-013.md:54-60; PART-014.md:13-23 |
| F-015 TwoSum external theorem adoption | MAJOR | theorem source verified; applicability/proof policy open | PART-015.md:65-71; PART-016.md:1-18 |
| F-016 IntervalAdd composition domain | BLOCKER | local input guard not closed under composition | PART-016.md:66-92; PART-017.md:1-50 |
| F-017 exact outward interval primitives | BLOCKER | transfer rules proposed; implementation primitives unverified | PART-018.md:72-90; PART-019.md:1-47 |

## 8.1 Exact evidence excerpts for the consolidated findings

The excerpts below are literal source text within the cited ranges. They are included to make the finding-to-source relation directly auditable.

| Finding | Exact excerpt | Source |
|---|---|---|
| F-001 | “Это опровергает универсальное утверждение s_i,s_{i+1}>0.” | PART-003.md:26 |
| F-002 | “При непараллельных нормалях их пересечение — N, а не приведённая сумма V_out.” | PART-003.md:43 |
| F-003 | “При eps_straight > 0 области CONVEX и STRAIGHT перекрываются слева от π, а STRAIGHT и REFLEX — справа.” | PART-003.md:56 |
| F-004 | “Одна сортировка не гарантирует побитово одинаковый результат при разных порядках суммирования, ветвлениях, платформах и реализациях atan2/тригонометрии.” | PART-003.md:87 |
| F-005 | “That set boundary is a valid physical-union semantic object, but it is not by itself the output contract of a local junction solver.” | PART-009.md:42 |
| F-006 | “The union has two interior components and two rectangular lobes touching at N; its boundary is not one simple Jordan curve.” | PART-007.md:82 |
| F-007 | “no arrangement vertex, crossing, or coincident boundary interval of another primitive lies in the relative interior of the port” | PART-010.md:65 |
| F-008 | “that strict test is not necessary for EPC when endpoint-only contact is permitted by clause 1” | ADR006_C02_EPC_CLAUSES_2_5_AND_SHORT_WALL_20261212.md:13 |
| F-009 | “This is a formal infeasibility result for independent-port decomposition of duplicate same-direction rays.” | ADR006_C02_EPC_COUPLED_STATION_CONSTRAINTS_20261212.md:74 |
| F-010 | “there is no regular-body interval that satisfies both isolated junction contracts.” | PART-010.md:90 |
| F-011 | “Failure of its inequality does not prove that the joint station-feasibility problem is infeasible.” | PART-011.md:49 |
| F-012 | “It is not currently PROVEN.” | PART-011.md:62 |
| F-013 | “the normals of all four quadrilateral edges plus the segment normal (at most five axes)” | PART-013.md:25 |
| F-014 | “G1's dx*dx + dy*dy may overflow or underflow even when the true edge length is finite and representable.” | PART-013.md:56 |
| F-015 | “The external theorem does not prove that implementation fact.” | PART-016.md:16 |
| F-016 | “результат не удовлетворяет тому же предусловию |endpoint|≤M и не может быть без дополнительного правила подан на следующий вызов IntervalAdd.” | PART-017.md:1 |
| F-017 | “формулы являются математическими transfer rules, но не исполнимой binary64-спецификацией.” | PART-018.md:82 |

## 9. Cross-part dependency map

- R-07 priority tuple -> R-08 coincident edges, EPC endpoint ownership, R-25 equal-candidate selection.
- R-08 local footprint/ports -> R-10 bevel trim, R-27 logical edge intervals, R-12 eligibility.
- R-10 trim construction -> R-08 local clipping and R-28 full physical clearance.
- R-12 level filtering -> every R-08 local union and EPC pair.
- R-16 numeric/domain rejection -> R-08 arrangement and R-19 atomic rollback.
- R-19 transaction semantics -> R-13 detach, R-14 move, R-15 pin, R-20 Undo, R-21 indexes.
- R-23 persistence -> R-13 detach, R-15 pin, R-17 no-op and R-20 Undo.
- R-24 numeric profile -> R-08 predicates, R-16 validation, R-25 snapping, R-28 clearance and interval verifier.
- R-27 logical trim interval -> R-08 ports, R-10 bevel and short-wall policy.
- R-29 performance limits -> arrangement and interval verifier; Appendix E missing.

## 10. What is accepted in this engineering synthesis

The following are accepted as mathematical/engineering conclusions under their stated premises, not as owner-approved product semantics:
1. The three initial sector claims F-001…F-003 are contradicted as written.
2. The exact common-node positive two-sided half-strip model has the S1–S4 properties stated in PART-006/PART-007.
3. That global theorem does not define local node ownership.
4. EPC clause 1 has an exact pairwise oracle; the strict last-station threshold is a sufficient fast condition, not the complete endpoint-owned feasibility definition.
5. Duplicate same-direction rays cannot satisfy the strict independent-port inequalities.
6. Endpoint trim sum greater than wall length makes isolated endpoint ownership infeasible.
7. The five-axis SAT certificate is sound under convex quadrilateral/segment and outward interval premises.
8. The residual-directed IntervalAdd enclosure is sound conditional on exact TwoSum and the stated floating-point environment.
9. The one-call TwoSum input bound is not compositional without static/dynamic consumer guards.

These conclusions do not prove any production implementation.

## 10.1 Engineering-selected conservative v1 defaults

The user authorized Engineering to choose candidate defaults. The consolidated draft therefore now selects:
- strictly positive two-sided half-strips; unsupported degeneracies are rejected;
- local clipped arrangement output, not a whole-wall global contour;
- closed-port EPC; endpoint-only contact is rejected in v1;
- same-direction duplicate rays rejected before solving;
- a finite active-piece coupled solver, maximizing common positive slack, then minimizing total trim, then stable-ID lexicographic selection;
- exact trim equality represented by one shared seam identity; trim overrun rejected atomically;
- exact exported binary64 geometry as the clearance target, with physical minimum d_phys and conservative five-axis interval SAT;
- Knuth TwoSum theorem accepted as an external mathematical lemma, while target arithmetic conformance remains a separate gate;
- static range analysis plus runtime consumer guards;
- same-level/same-plane eligibility, stale-revision abort, atomic gesture transactions, and persisted detach/pin state.

These are Engineering-selected candidate defaults, not historical facts or owner-approved normative decisions. Remaining numeric parameters, schemas, R-07 priority and performance budgets are still open.

## 11. Remaining owner and evidence gates

The unresolved decisions are enumerated in ADR006_OWNER_DECISIONS_20261212.md. The finite verification obligations are in ADR006_FINITE_ACCEPTANCE_TEST_REGISTER_20261212.md.

Current readiness:
- five source batches: REVIEWED BY ENGINEERING;
- clause register R-07…R-29: present and reconciled as working IDs;
- mathematical proof dossier: pairwise active-piece construction added and proven under exact premises; multi-pair LP and algebraic backend remain open;
- numerical assurance: incomplete;
- candidate contract: produced, not approved;
- owner decisions: open;
- production code conformance: unknown;
- product tests: not executed;
- independent auditor acceptance: GigaChat Stage 3 review pending; prior source-batch review states remain separate;
- Implementation Gate: NOT AUTHORIZED.

No source PART, source working copy, product code or CI workflow was modified.


## 5.6 Stage 3 active-piece update — 2026-12-13

The previous synthesis treated complete active-piece generation as an open algorithmic premise. The new derivation enumerates all non-parallel intersections of six parameterized half-planes, restricts each affine candidate vertex to its exact feasible station interval, and adds every in-overlap objective crossing to the breakpoint set. The finite upper bound is 15 candidates, 137 breakpoints and 136 open cells per ordered pair.

The exact rational reference oracle is stored in .github/scripts/adr006_epc_active_piece_oracle.py and tested by .github/scripts/test_adr006_epc_active_piece_oracle.py. Local tests pass for 500 deterministic rational fixtures and 4,436 exact station evaluations. This does not close the complete coupled solver or production conformance. See the dedicated Stage 3 report and Candidate Rev 2.3.
