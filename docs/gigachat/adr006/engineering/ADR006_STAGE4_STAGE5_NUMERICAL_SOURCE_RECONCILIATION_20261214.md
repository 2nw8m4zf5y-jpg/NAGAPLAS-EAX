# ADR-006 Stage 4–5 Numerical Source Reconciliation

**Date:** 2026-12-14  
**Source:** exact 19-part mirror, commit 9605858e5eeaabcd611b8c28835841541011b283  
**Scope:** PART-013…PART-019  
**Candidate baseline:** Rev 2.8, branch research/adr006-epc027-secondary-adversarial-20261214, HEAD ec0c86fac176b177cab61e7f7478a28d52dc77b3  
**Status:** MANUAL SOURCE RECONCILIATION / PROPOSED / NOT NORMATIVE / NOT OWNER-APPROVED

## 1. Execution boundary

This is a manual reconciliation of exact source text against Rev 2.8. It is not a GigaChat Stage 4/5 report, independent audit, or implementation evidence.

| Batch | Source | Run | Status |
|---|---|---:|---|
| Stage 1 | PART-001…004 | 49228721746 | Report gate accepted; semantic reconciliation remains |
| Stage 2 | PART-005…008 | 49232252916 | Report gate accepted; not final acceptance |
| Stage 3 | PART-009…012 | 49247725738 | Report gate accepted; some unsupported dispositions conflict with explicit source statuses |
| Stage 4 | PART-013…016 | 49247855990, 49248758175, 49249303778 | NOT ACCEPTED; evidence repair failed |
| Stage 5 | PART-017…019 | Not run | NOT CONDUCTED |

PR #120 contains the latest Runner correction on branch fix/gigachat-unsupported-original-part-enforcement-20261214, exact head 36ab013d060f64ee84bee3ac68ac0fd00d6ddec5. CI run 49250092723 completed SUCCESS with 241 tests. PR #120 remains OPEN and is not in EAX main. Stage 4 has not been rerun with this correction.

A batch report gate is a structural/evidence check, not proof of mathematical correctness. A rejected report does not invalidate source facts that can be checked directly.

## 2. Stage 4 source findings

### 2.1 Exported-set SAT and convexity

PART-013 §23.1–23.6 supports candidate generation followed by a deterministic verifier over the exact exported binary64 vertices. The verifier must certify the exported set, not reconstruct an ideal rectangle from upstream parameters.

The SAT candidate axes are the normals of all four quadrilateral edges plus the port-segment normal, at most five axes. A rounded parallelogram need not retain only two unique edge-normal directions. All vertices of both sets must contribute to projection extrema. A single arbitrary vertex-pair projection is not a set-to-set gap unless that pair is independently proved extremal. Source: PART-013.md:23-36.

Rev 2.8 §4.2 adopts the architecture, but §4.2.1 only requires a robust/exact convexity predicate. PART-014.md:13 requires a complete strict-convexity oracle: deterministic canonical CCW order; for every directed edge, every non-edge vertex must lie strictly on the same side; zero orientation rejects; a filtered interval containing zero requires exact fallback, otherwise NOT CERTIFIED. Consecutive-turn signs alone are not the complete stated oracle.

### 2.2 Split TwoSum, D2 and D3

The composite Stage 4 blocker that groups TwoSum, D2 and D3 is materially inaccurate.

- **TwoSum:** PART-015.md:30-32 and PART-016.md:9-18 distinguish proven intermediate bounds from the final error-free-transform identity. For finite binary64 inputs with |a|,|b| ≤ 2^1020, RNE, gradual underflow and the exact six-operation graph, intermediate bounds through da/db are PROVEN. The final residual identity is CONDITIONALLY PROVEN by the classical TwoSum theorem. Graph correspondence to Knuth is VERIFIED in PART-016.md:20-24. A self-contained proof or owner acceptance of the external theorem remains OPEN. Target compiler, flags, ABI, runtime FENV and hardware graph preservation remain UNKNOWN / NOT VERIFIED.
- **IntervalAdd:** the residual-directed predecessor/successor rule is sound conditional on exact TwoSum and the required floating-point environment; it is not independently closed. PART-015.md:32.
- **D2:** PART-015.md:34 states the 3u norm error bound under its explicit numeric domain and exact operation DAG, including the absolute eta/2 subnormal term. A small square may underflow to zero without invalidating the bound. D2 is PROVEN UNDER STATED DOMAIN AND OPERATION GRAPH.
- **D3:** PART-015.md:36 supports 6.25u only for the exact local-origin-zero per-coordinate DAG. It excludes a nonzero origin addition and unrelated station/thickness/node/export errors. D3 is CONDITIONALLY ACCEPTABLE until the exact DAG and excluded errors are normative.
- **TwoProd:** PART-013.md:40-46 and PART-014.md:15 require a proven residual construction and overflow/subnormal/compiler preconditions, or a complete directed-rounding interval implementation. A coordinate cap alone does not exclude every near-zero product underflow.

Do not mark D2 unproven because TwoSum remains open, or mark the whole numerical package proven because D2 is proven conditionally.

### 2.3 Owner bounds, FENV and production evidence

PART-014.md:17-23 records proposed coordinate caps, lower bounds, scaled-hypot requirements and FENV/compiler conditions. Numeric caps, minimum edge/port lengths and physical clearance parameters remain owner decisions unless a canonical source decision exists.

Required target conformance includes RNE where required, gradual underflow, FTZ/DAZ disabled, no reassociation, no unapproved FMA contraction, explicit rounding-point preservation, finite-result checks, and exact compiler/version/target/ABI/build identity. The source says no live project toolchain was inspected. Status remains UNKNOWN / NOT VERIFIED until target compile-time and runtime tests execute.

PART-015.md:38 marks corrected TC-03-POS constants VERIFIED BY EXACT RATIONAL CALCULATION. That does not mean production SAT passed. Production SAT tests remain NOT EXECUTED.

## 3. Stage 5 range and SAT reconciliation

### 3.1 Single-call versus composition

PART-016.md:80-97 gives a concrete counterexample. With M=2^1020 and A=B=[M,M], one IntervalAdd returns [2M,2M], where 2M=2^1021. The result is finite and exact for that call, but exceeds the same M-bounded input domain required by a subsequent TwoSum call.

This proves the local input domain is not closed under composition. It does not refute single-call TwoSum/IntervalAdd correctness and does not show overflow in that call. Rev 2.8 §4.5 correctly distinguishes local bounds, downstream consumer domains and terminal-output policy.

### 3.2 Static and dynamic range rules

PART-017.md:23.12.2 and PART-018.md:23.13.1-23.13.4 propose:

\[
B_v=\operatorname{ceil}_{64}(B_i+B_j)
\]

where ceil64 is the least finite nonnegative binary64 value at least as large as the exact nonnegative sum. It must use exact dyadic arithmetic or a proven upward-rounding primitive. An unqualified RNE sum may round downward and is not a safe bound.

A static bound B_v>M means NOT PROVEN IN DOMAIN for the next consumer, not a proven runtime violation. A runtime guard may accept actual endpoints that remain within M. Before a downstream TwoSum call, validate actual finite endpoints and |endpoint|≤M. Compute into an unpublished temporary and publish no partial certificate on failure. A terminal output not consumed by another TwoSum call follows its own terminal-output contract and is not automatically restricted to M.

### 3.3 Conditional transfer functions

PART-018.md:23.14.1-23.14.5 and PART-019.md:23.14.3-23.14.5 provide a mathematical skeleton, not an executable binary64 specification. The outward primitives, subnormal/overflow behavior, FENV and compiler constraints remain underspecified.

| Node | Mathematical rule | Guard |
|---|---|---|
| AddI | [a_lo+b_lo, a_hi+b_hi] | finite inputs; outward endpoints |
| MulI | hull of four endpoint products | every product enclosed outward |
| SquareI | correlated square enclosure; exact +0 lower bound if interval crosses zero | do not use uncorrelated MulI(A,A) |
| DivI | hull of four endpoint quotients | denominator interval must exclude zero |
| SqrtI | [sqrt(a_lo),sqrt(a_hi)] | require a_lo≥0 |
| Normalize | exact D2 DAG and its proven domain | nonzero lower norm bound; eta/2 term |
| DotI | AddI(MulI(X,N_x),MulI(Y,N_y)) | outward product and sum |
| SAT | interval projection extrema and directed lower gap | complete axes, robust convexity, norm upper bound |

Useful conservative magnitude bounds are:

\[
\beta(A+B)\le\beta(A)+\beta(B),\quad
\beta(AB)\le\beta(A)\beta(B),\quad
\beta(A^2)\le\beta(A)^2
\]

\[
\beta(A/B)\le\beta(A)/m_B,\quad
m_B=\min(|b_{lo}|,|b_{hi}|)>0,\qquad
\beta(\sqrt A)\le\sqrt{\beta(A)}
\]

For a dot product:

\[
\beta(\operatorname{Dot}(P,N))
\le\beta(X)\beta(N_x)+\beta(Y)\beta(N_y)
\]

These equations do not prove that the required binary64 primitives exist or are correctly implemented. Correlation must be preserved, especially for SquareI and repeated operands. Conservative interval widening may produce NOT PROVEN; it must never produce false certification.

### 3.4 Two source corrections in SAT projection gap

PART-019.md:23.14.8 contains two defects.

For projection intervals A_i=[a_i^-,a_i^+] and B_j=[b_j^-,b_j^+], the correct enclosures are:

\[
\min A\in[\min_i a_i^-,\min_i a_i^+],\qquad
\max A\in[\max_i a_i^-,\max_i a_i^+]
\]

and likewise for B. The source first says the displayed minimum enclosure is not correct, then gives the same formula as the correction. Remove that contradictory sentence or state the actual incorrect alternative.

The directed lower gap is:

\[
g_{AB}^{lo}=\operatorname{down}(\min_j b_j^- - \max_i a_i^+)
\]

\[
g_{BA}^{lo}=\operatorname{down}(\min_i a_i^- - \max_j b_j^+)
\]

For a non-strict minimum physical-clearance requirement, the sufficient comparison on an unnormalized axis is:

\[
g_{lo}\ge\operatorname{up}(d_{phys}\cdot norm_{hi})
\]

Candidate Rev 2.8 §4.2.4 accepts equality. PART-019.md:23.14.8 uses strict greater-than. Strict > is unnecessarily conservative and contradicts the candidate's boundary semantics. Retain ≥ unless the actual requirement is explicitly strict separation.

## 4. Rev 2.8 reconciliation and acceptance work

| Topic | Rev 2.8 coverage | Required next action |
|---|---|---|
| Exported SAT architecture/five axes | §4.2 | Preserve exact exported-set semantics |
| Strict convexity | §4.2.1 is high-level | Freeze canonical order and complete orientation oracle |
| TwoSum | §4.4 uses external theorem provenance | Owner chooses self-contained proof or explicit external-lemma acceptance; keep target conformance separate |
| D2 / D3 | Source has distinct statuses | Preserve D2 proof premises; freeze D3 DAG and exclusions |
| Interval primitives | §4.3 high-level | Add transfer table and exact outward primitive contracts |
| Composition | §4.5 local/downstream distinction | Add ceil64, static DAG propagation and consumer guards |
| Terminal output | §4.5 separate policy | Preserve and test |
| SAT gap | §4.2.4 accepts equality | Keep ≥ and correct source text |
| FENV/ABI | No target proof | UNKNOWN / NOT VERIFIED |
| Production SAT/Android tests | Not executed | NOT EXECUTED |

Proposed tests, not executed: exact ceil64 dyadic differential oracle; AddI/MulI/SquareI/DivI/SqrtI transfer tests; zero-containing denominator rejection; square crossing zero; subnormal D2 cases; static B_v>M but runtime-valid acceptance; actual endpoint >M rejection before next call; terminal 2M output policy; cancellation path; exact SAT extrema; equality-boundary clearance acceptance; target FENV/FTZ/DAZ/compiler/ABI conformance.

## 5. Status

- Stage 4 GigaChat report: NOT ACCEPTED.
- Stage 5 GigaChat report: NOT CONDUCTED.
- Manual PART-013…PART-019 reconciliation: complete only as this document.
- Rev 2.8: unchanged by this note; NOT OWNER-APPROVED.
- Exact outward binary64 primitives and full-DAG range analyzer: NOT IMPLEMENTED / NOT VERIFIED.
- Runtime consumer guards: PROPOSED / NOT IMPLEMENTED.
- Compiler/FENV/FTZ/DAZ/ABI: UNKNOWN / NOT VERIFIED.
- Production SAT tests: NOT EXECUTED.
- Independent Auditor: NOT CONDUCTED.
- Owner approval: NOT RECORDED.
- Implementation Gate: NOT AUTHORIZED.

Next: rerun Stage 4 using the passing PR #120 Runner branch after the owner-controlled merge/dispatch decision, execute Stage 5, then complete the five-batch synthesis before advancing Rev 2.8. No source PART, production code, protected branch or release is changed here.
