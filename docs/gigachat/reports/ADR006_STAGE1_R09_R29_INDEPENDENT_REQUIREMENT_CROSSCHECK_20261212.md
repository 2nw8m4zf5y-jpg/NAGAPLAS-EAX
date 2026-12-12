# ADR-006 working baseline — independent R-09…R-29 cross-check

**Date:** 2026-12-12  
**Mode:** READ-ONLY / DESIGN REVIEW  
**Disposition:** Non-normative engineering note; not owner-approved; no implementation authorization.

## 1. Scope and source boundary

This note independently checks the requirement statements and candidate counterexamples in:
- `PART-001.md:80-92` (R-17…R-29 register);
- `PART-002.md:13-72` (R-09, R-10, R-16, R-18, R-24, R-28);
- `PART-002.md:78-91` (candidate corrections C-01…C-14);
- `PART-004.md:20-36` (owner-provided clarifications mapped to existing R-IDs).

The Library working copy v7 and its EAX repository mirror were previously verified to have identical text apart from the terminal newline. The current working file declares `RECOVERY WORKING COPY / NON-NORMATIVE / NOT APPROVED`. It remains the sole working baseline selected for this workstream. This note does not search for or substitute another document.

The checks below validate the stated mathematical examples and identify missing contract decisions. They do not prove that the corresponding algorithms exist in production code, and they do not convert candidate corrections into approved normative requirements.

## 2. Independently verified mathematical counterexamples

### 2.1 R-09 — collinearity requires transverse-distance validation

Source: `PART-002.md:13-25`; candidate correction: `PART-002.md:78`.

The source example is:
- (W_1=[(0,0),(5,0)]);
- (W_2=[(2,1),(7,1)]).

Both direction vectors are ((5,0)), so the segments are parallel. Their x-projection intervals are ([0,5]) and ([2,7]), with overlap ([2,5]). Their perpendicular separation is exactly (1).

Therefore, direction equality plus projection overlap does not imply collinearity. A classifier that omits transverse distance can merge two distinct parallel walls. The required tolerance and symmetric classification rule remain owner/specification decisions.

<badge color="success">PROVEN</badge> Direction equality and projection overlap alone are insufficient.

### 2.2 R-10 — radial bevel scaling leaves the offset supporting line

Source: `PART-002.md:27-41`; candidate correction: `PART-002.md:80`.

Let the required offset supporting line be:
[
L_i={Pinmathbb R^2:(P-N)cdot n_i=h_i}.
]
For (B_iin L_i), we have:
[
(B_i-N)cdot n_i=h_i.
]
If the endpoint is radially scaled about (N),
[
B_i'=N+s(B_i-N),
]
then:
[
(B_i'-N)cdot n_i=s h_i.
]
For (s
e1) and (h_i>0), this is not (h_i), so (B_i'
otin L_i).

Thus radial scaling does not preserve the required offset-line constraint. An alternative construction must solve the endpoint on the required offset line and the bevel cutoff constraint together. The candidate correction in PART-002 is not yet approved normative text.

<badge color="success">PROVEN</badge> The stated radial scaling does not preserve the offset supporting line when (s
e1).

### 2.3 R-16 — minimum angle must consider the reflex complement

Source: `PART-002.md:43-51`; candidate correction: `PART-002.md:84-85`.

For an oriented angle (	heta=357^circ) and example threshold (	heta_{min}=5^circ), the one-sided check (	hetage5^circ) passes. But the smaller angular separation is:
[
min(357^circ,360^circ-357^circ)=3^circ<5^circ.
]
The corresponding condition is:
[
min(	heta,2pi-	heta)ge	heta_{min}.
]

The example proves the defect in a one-sided oriented-angle check. The value (5^circ) is an audit example, not an approved normative threshold. The contract still needs an owner-approved (	heta_{min}) and a disjoint angle-classification policy.

<badge color="success">PROVEN</badge> A one-sided oriented-angle check can admit a pair whose smaller separation violates the minimum.

### 2.4 R-18 — graph degree is not necessarily the number of unique Wall objects

Source: `PART-002.md:53-57`; register: `PART-001.md:81`; owner clarification: `PART-004.md:21,31`; candidate correction: `PART-002.md:86`.

Under the stated internal-host-attachment model, one host Wall can contribute two opposite incident half-edges at the same topology node, while a branch Wall contributes one. The node then has three incident rays/half-edges but only two unique Wall objects.

A classifier that uses unique Wall count as graph degree can therefore classify a T-junction as an L-junction. This counterexample is conditional on internal host attachment being an allowed topology state. If that state is forbidden, the contract must say so explicitly; otherwise degree must be defined over incidences/half-edges.

<badge color="success">PROVEN UNDER THE STATED INTERNAL-ATTACHMENT MODEL</badge>

### 2.5 R-24 — Double.compare is not numeric equality for signed zero

Source: `PART-002.md:59-66`; register: `PART-001.md:87`; candidate correction: `PART-002.md:88`.

IEEE-754 numeric equality treats (-0.0) and (+0.0) as equal, while JVM `Double.compare(-0.0, +0.0)` returns a nonzero ordering result. Therefore `Double.compare(a,b)==0` is not a complete numeric-equality rule for finite coordinates if signed zero is admitted.

The source also notes `Double.compare(NaN, NaN)==0`; however, if the coordinate domain requires finite values, NaN should be rejected before coordinate equality or ordering. The contract must define finite-domain validation, signed-zero canonicalization, and the canonical comparison policy. This is a numeric-policy gap unless the implementation/contract explicitly relies on Double.compare as equality.

<badge color="success">PROVEN</badge> Signed-zero ordering and numeric equality differ.

### 2.6 R-28 — attachment-point clearance does not imply full trim-zone clearance

Source: `PART-002.md:68-72`; register: `PART-001.md:91`; candidate correction: `PART-002.md:90`.

A simple one-dimensional counterexample is sufficient. Let an opening occupy the axis interval ([0,1]). Let the attachment point be (t=1.1), outside the opening. Let the physical trim interval be ([0.9,1.3]). The attachment point passes a point-only test, but the physical trim interval intersects the opening over ([0.9,1]).

Therefore, if the safety/clearance object is the full physical trim zone, checking only the attachment parameter is insufficient. The exact interval expansion and clearance distance remain unspecified.

<badge color="success">PROVEN</badge> A point-only test does not establish full-interval clearance.

## 3. Remaining requirement status

| Requirement | Source | Independent classification | What remains to be specified or proven |
|---|---|---|---|
| R-07 JoinPriority tuple | PART-001:70; PART-004:20 | UNDERSPECIFIED | Tuple fields, canonical values, unique stable IDs, NaN/non-finite policy, duplicate/coincident-ray handling and a total tie-break order. |
| R-11 OSNAP radius/hysteresis | PART-001:74; PART-004:24 | UNDERSPECIFIED | Screen/world units, dp/px-to-world transform under zoom/rotation/non-uniform scale, entry/exit thresholds and candidate tie-break. |
| R-12 level/JoinPolicy filtering | PART-001:75; PART-004:25 | UNDERSPECIFIED | Vertical overlap/touch semantics, zero-overlap behavior, elevation intervals, layer/type filters. |
| R-13 detach/explicit Attach | PART-001:76; PART-004:26 | UNDERSPECIFIED | Stable exclusion against immediate AutoJoin, lifetime/clear conditions, save/reopen and Undo/Redo behavior. |
| R-14 move endpoint/node/wall | PART-001:77; PART-004:27 | UNDERSPECIFIED | Distinct operation semantics, affected-object set, internal-attachment resolution, overconstraint handling and atomic rollback. |
| R-15 pin scope | PART-001:78; PART-004:28 | UNDERSPECIFIED | What is pinned (node, connection, endpoint, trim or constraint), what changes are blocked, persistence and release semantics. |
| R-17 semantic no-op | PART-001:80; PART-004:30 | PROPERTY PROVEN AS STATED / CONTRACT UNKNOWN | Canonical state equivalence, revision behavior, derived-state behavior, persistence-byte expectations and Undo-history behavior. |
| R-19 atomic editing/transactions | PART-001:82; PART-004:29,32 | PROPERTY PROVEN AS STATED / CONTRACT UNKNOWN | Exact transaction boundary, all-or-nothing commit, revision update, Undo entry and visibility of intermediate states. |
| R-20 Undo/Redo and gesture rollback | PART-001:83; PART-004:32-33 | UNDERSPECIFIED | Gesture boundaries, preview coalescing, Cancel restoration, multi-pointer behavior and external invalidation. |
| R-21 spatial-index lifecycle | PART-001:84; PART-004:34 | POTENTIAL CONCURRENCY CONFLICT / UNDERSPECIFIED | Snapshot revision during gesture; behavior on external revision/index invalidation (abort, rebase, lock or retry); stale-index commit prevention. |
| R-22 visual snap indicators | PART-001:85; PART-004:35 | UNDERSPECIFIED | Candidate/active/locked/detached/rejected states and guaranteed parity between preview and Native commit. |
| R-23 canonical persistence | PART-001:86; PART-004:36 | UNDERSPECIFIED | Explicit versus derived topology source of truth, Strict versus Recovery import, migration/versioning and save-close-reopen invariants. |
| R-25 anchor-based group snapping | PART-001:88; PART-002:89 | UNDERSPECIFIED | Deterministic tie-break for equal candidates and canonical anchor identity. |
| R-26 OSNAP/ORTHO/GRID priority | PART-001:89 | PROPERTY STATED / NORMATIVE TEXT UNKNOWN | The report states OSNAP > ORTHO > GRID, but the current working source does not establish the accepted historical normative wording or all tie-break details. |
| R-27 T-junction logical edge intervals | PART-001:90; PART-004:21 | UNDERSPECIFIED | Mapping from logical half-edge/ray intervals to physical trim intervals and ownership of trim endpoints. |
| R-29 spatial-index performance/memory | PART-001:92; PART-004:34; Appendix E status in PART-002:93-100 | UNKNOWN / OWNER DECISION | Whether figures are normative limits or benchmarks; Appendix E is marked missing, so no numerical threshold may be invented. |

## 4. Important distinctions

1. A mathematical counterexample proves that a stated universal claim is false under its stated premises. It does not choose the replacement algorithm.
2. A missing threshold is an owner decision, not a proven mathematical contradiction.
3. A missing independent oracle is a verification gap, not evidence that every implementation is wrong.
4. An unproven global contour guarantee must remain `NOT PROVEN`; it must not be relabelled `DISPROVEN` without a counterexample.
5. The register's R-IDs are more stable anchors than GigaChat-generated C02-Bxx labels. GigaChat changed the claim associated with several C02-Bxx IDs between runs; do not treat those IDs as a stable registry.
6. No candidate correction in PART-002 or owner clarification in PART-004 becomes normative merely because it appears in the working source.

## 5. Next verification sequence

1. Preserve R-IDs as the stable finding anchors; record any C02 label only as a run-local alias.
2. Resolve R-07, R-11, R-12, R-13, R-14 and R-15 definitions before claiming topology behavior is complete.
3. Specify transaction, gesture and index-revision semantics for R-17, R-19, R-20 and R-21.
4. Define the logical-to-physical trim mapping for R-27 and preview/commit parity for R-22.
5. Keep R-29 numerical limits `UNKNOWN` until the required source/owner decision is present.
6. Do not start Stage 2 synthesis or implementation from these partial checks.

## 6. Status

- R-09, R-10, R-16, R-24, R-28 mathematical counterexamples: **PROVEN**.
- R-18 graph-degree counterexample: **PROVEN UNDER THE STATED INTERNAL-ATTACHMENT MODEL**.
- R-07, R-11…R-15, R-17, R-19…R-23, R-25…R-27: **OPEN / UNDERSPECIFIED / UNKNOWN as classified above**.
- R-29 thresholds: **UNKNOWN / OWNER DECISION REQUIRED**.
- ADR-006 working baseline: **INCOMPLETE / NOT ACCEPTED**.
- Stage 1: **NOT ACCEPTED**.
- C-02/R-08: **OPEN / BLOCKED**.
- Implementation Gate: **NOT AUTHORIZED**.

No working-source file, PART file, product code, test register or CI workflow was modified.
