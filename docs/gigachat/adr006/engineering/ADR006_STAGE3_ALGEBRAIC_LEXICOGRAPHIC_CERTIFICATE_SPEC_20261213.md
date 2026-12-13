# ADR-006 Stage 3 — Certified lexicographic selection over finite active-piece assignments

**Date:** 2026-12-13  
**Status:** FORMAL RESEARCH SPECIFICATION / IMPLEMENTED AND CI-VERIFIED ON EXACT HEAD / INDEPENDENT AUDIT NOT CONDUCTED  
**Roadmap:** Stage 3 of 5 — local ownership, interface ports and coupled feasibility  
**Depends on:** EC-ADR006-20261213-27; `ADR006_STAGE3_ALGEBRAIC_LP_CERTIFICATES_20261213.md`  
**Scope:** complete machine-checkable certification of the existing scalar-station finite-assignment research model  
**Explicit boundary:** this specification does not generalize the scalar-station model to Rev 2.7 oblique physical ports, select R-10 cutoff generation, decide R-27 ownership policy, authorize production implementation, or close Stage 3.

## 1. Gap being closed

The current algebraic certificate bundle proves the primary maximum common slack `delta` over every finite active-piece assignment. The reference solver also selects a deterministic secondary tuple:

1. maximize `delta`;
2. minimize total participant trim `S = sum(tau_i)`;
3. lexicographically minimize the participant station vector in sorted stable-ID order;
4. use the lowest deterministic assignment index only when all geometric objective values are identical.

The primary certificate bundle proves item 1. The separate secondary bundle now proves the minimum total trim and each stable-ID station coordinate through sequential primal/dual certificates; the final assignment-index tie-break is checked after the complete station vector is fixed. The remaining limitations are the scalar-station scope, missing portable input-digest binding, incomplete adversarial test matrix, and lack of independent audit.

This document specifies the finite exact certificate extension. The extension is now implemented and CI-verified on an earlier exact head for the declared scalar-station research subdomain; current-head verification and independent audit remain separate gates.

## 2. Mathematical model and notation

## 2. Mathematical model and notation

Let \(K\) be the declared ordered multiquadratic field. For each complete active-piece assignment \(\omega\), let
\[
P_\omega=\{x\in K^n:A_\omega x\le b_\omega\}
\]
be its closed bounded assignment polytope. The variable vector is
\[
x=(\tau_1,\ldots,\tau_m,\delta),
\]
where participant station IDs are the unique canonical stable half-edge IDs supplied by the upstream ray/half-edge records (canonicalRayId in PART-003 §9.6), or an explicitly supplied one-to-one mapping, and are ordered by exact UTF-8 bytes as defined in §7. The finite assignment family is \(\Omega\), and the primary certificate proves each \(P_\omega\) empty or provides its exact primary optimum
\[
\delta_\omega^*=\max_{x\in P_\omega}\delta.
\]
The global primary optimum is
\[
\Delta=\max_{\substack{\omega\in\Omega,\;P_\omega\ne\varnothing}}\delta_\omega^*.
\]
Define the primary-optimal assignment set
\[
\Omega_0=\{\omega\in\Omega:P_\omega\ne\varnothing,\ \delta_\omega^*=\Delta\}.
\]
Assignments outside \(\Omega_0\) cannot win any later lexicographic objective and need no secondary certificates.

## 3. Sequential lexicographic certificate construction

For each \(\omega\in\Omega_0\), optimize the remaining objectives in sequence, while fixing every earlier optimum exactly.

### 3.1 Stage 0 — primary slack

The existing proof object remains
\[
x_\omega^{(0)}\in P_\omega,\quad
y_\omega^{(0)}\ge0,\quad
A_\omega^T y_\omega^{(0)}=e_\delta,\quad
b_\omega^T y_\omega^{(0)}=\Delta.
\]
The verifier checks primal feasibility and the exact dual identities. Weak duality proves no feasible point in that assignment has slack greater than \(\Delta\).

### 3.2 Stage 1 — minimum total trim

Add the exact equality \(\delta=\Delta\), represented in \(A_\omega^{(1)}x\le b_\omega^{(1)}\) by the two rows
\[
e_\delta^T x\le\Delta,\qquad -e_\delta^T x\le-\Delta.
\]
Let
\[
c_S=(1,\ldots,1,0)^T.
\]
The assignment-level secondary problem is
\[
S_\omega=\min c_S^T x
\quad\text{subject to }x\in P_\omega,\ \delta=\Delta.
\]
A certificate consists of a primal witness \(x_\omega^{(1)}\) satisfying the augmented rows and a nonnegative dual vector \(y_\omega^{(1)}\) satisfying
\[
y_\omega^{(1)}\ge0,\qquad
(A_\omega^{(1)})^T y_\omega^{(1)}=-c_S,\qquad
(b_\omega^{(1)})^T y_\omega^{(1)}=-S_\omega.
\]
For every feasible \(x\) in the augmented polytope,
\[
-c_S^T x
=(y_\omega^{(1)})^T A_\omega^{(1)}x
\le (y_\omega^{(1)})^T b_\omega^{(1)}
=-S_\omega.
\]
Therefore \(c_S^T x\ge S_\omega\). The primal witness attains equality, proving the minimum.

The global secondary optimum is
\[
S^*=\min_{\omega\in\Omega_0}S_\omega,\qquad
\Omega_1=\{\omega\in\Omega_0:S_\omega=S^*\}.
\]

### 3.3 Stages 2 through \(m+1\) — stable-ID station vector

For each assignment still in the active tie set, minimize stations in canonical stable-ID byte order. At coordinate \(k\), add exact equalities fixing
\[
\delta=\Delta,\quad S=S^*,\quad
\tau_1=\tau_1^*,\ldots,\tau_{k-1}=\tau_{k-1}^*.
\]
Each equality \(g^Tx=v\) is represented by the two inequalities \(g^Tx\le v\) and \(-g^Tx\le-v\). Then solve
\[
T_{\omega,k}=\min\tau_k
\]
over the resulting nonempty compact polytope.

The proof object contains a primal witness and a dual vector \(y_{\omega,k}\ge0\) satisfying
\[
A_{\omega,k}^T y_{\omega,k}=-e_k,\qquad
b_{\omega,k}^T y_{\omega,k}=-T_{\omega,k}.
\]
The same weak-duality argument proves that no feasible point preserving the already-fixed prefix can have a smaller \(k\)-th station.

At each coordinate, take the minimum over assignments that remain tied on every preceding global objective. Retain only assignments attaining that minimum. After all \(m\) coordinates, every remaining assignment has the same complete station vector. The lowest canonical assignment index may be selected as a deterministic representation tie-break; this final index choice does not change geometry or station values.

## 4. Global correctness theorem

**Theorem.** Assume:

1. \(\Omega\) is finite and completely enumerated;
2. every \(P_\omega\) is a correctly reconstructed closed bounded polytope over the declared ordered field \(K\), or has a valid Farkas infeasibility proof;
3. every nonempty assignment has a valid primary primal/dual certificate;
4. every assignment retained at a secondary stage has a valid primal/dual certificate for that stage's exact augmented constraints;
5. all equality rows use exact values from previously certified global optima;
6. assignment ordering and station-ID ordering are canonical and deterministic.

Then the sequential procedure in §3 returns the global lexicographic optimum of
\[
\max\left(\delta,\ -\sum_{i=1}^{m}\tau_i,\ -\tau_1,\ldots,-\tau_m\right)
\]
over the finite union \(\bigcup_{\omega\in\Omega}P_\omega\). If multiple assignments attain the same complete geometric tuple, choosing the lowest canonical assignment index is deterministic and does not alter the selected geometry.

**Proof.**

The primary certificate proves \(\Delta=\max_\omega\delta_\omega^*\). Any assignment with \(\delta_\omega^*<\Delta\) is strictly worse in the first lexicographic coordinate and cannot be globally optimal, so restricting to \(\Omega_0\) is exact.

For every \(\omega\in\Omega_0\), the equality-constrained secondary polytope is nonempty because a primary-optimal primal witness exists. It is bounded because it is a closed subset of the bounded \(P_\omega\). Its primal/dual certificate proves \(S_\omega\) is the exact minimum total trim in that assignment. Taking the finite minimum \(S^*\) and retaining only \(\Omega_1\) therefore gives exactly the assignments that can attain the first two global objective coordinates.

Inductively, suppose the active assignment set contains exactly those assignments attaining the already established global objective prefix. For each such assignment, the next equality-constrained polytope is nonempty (the preceding stage's primal witness satisfies the fixed prefix) and bounded. Its primal/dual certificate proves the exact minimum of the next station coordinate within that assignment and prefix. Taking the finite minimum across the active assignments and retaining only assignments attaining it gives exactly those that attain the extended global prefix. Induction over all \(m\) coordinates proves that the final set consists precisely of assignments attaining the global lexicographic tuple. The canonical assignment-index tie-break selects one representation from this set without changing the tuple. QED.

## 5. Why the proof objects are sufficient

The secondary problems are minimization LPs. Their dual sign convention is intentionally the maximization certificate for \(-g^Tx\):
\[
y\ge0,\quad A^Ty=-g,\quad b^Ty=-v.
\]
For any feasible \(x\), these identities imply \(g^Tx\ge v\). A primal witness with \(g^Tx=v\) proves attainability. The verifier need not trust a solver's objective comparison, vertex ordering, or search trace. It MUST compare algebraic objective values with the exact ordered-field comparator; `_sign` is valid for sign classification only and MUST NOT be used as a substitute for ordering unequal positive values.

The equality constraints are ordinary pairs of linear inequalities over \(K\), so no new arithmetic domain is introduced. Existing exact field addition, multiplication, inversion, equality and sign operations are sufficient.

The secondary feasible set is nonempty by construction from the preceding certified primal witness. If a secondary solver reports infeasibility, omits a witness, exhausts a cap, or cannot find a dual proof, the correct result is NOT CERTIFIED. It must not be reclassified as geometric infeasibility.

For a fixed objective in \(n\) variables, a nonnegative dual witness can be reduced to support size at most \(n\) by conic Carathéodory applied to the active constraint normals. The support search remains finite. The configured aggregate certificate budget must include every secondary stage and every retained assignment; exhaustion fails closed.
## 6. Independent verifier obligations

A separate verifier must reconstruct, rather than accept from the generator:

- the canonical station and assignment order;
- every original assignment LP;
- the exact primary optimum (Delta);
- the primary tie set (Omega_0);
- each stage's equality rows from previously verified values;
- each stage's primal feasibility;
- each stage's dual multiplier signs and exact identities;
- each global minimum and tie-set reduction;
- the final complete station vector and deterministic assignment-index selection.

It must reject:
- omitted or duplicated assignments;
- omitted objective stages for an assignment that remains tied;
- an assignment incorrectly removed from a tie set;
- altered objective values or equality right-hand sides;
- negative, zero, duplicate, or out-of-range multipliers;
- a dual vector that proves only the primary objective;
- a final candidate inconsistent with the certified station vector;
- any floating-point coercion, approximate equality, or cap-exhausted partial result.

The verifier must not import the generator, the algebraic vertex solver, or the multiquadratic field implementation. Shared source values are permitted only as raw inputs; proof checking arithmetic and LP reconstruction must remain a separately implemented path.

## 7. Implemented certificate bundle

The primary v1 bundle remains unchanged as the proof of maximum common slack. The secondary proof is carried separately in the result field `secondary_certificate_bundle`, using:

- `nagaplas.epc-coupled-algebraic-lexicographic-certificate.v1`.

The implemented bundle currently contains:

- `schema`, `field_generators`, and canonical UTF-8-byte-ordered `station_ids` (strict UTF-8; no Unicode normalization or locale collation);
- `primary_delta` and the count of assignments whose primary optimum equals that global value;
- `assignments[]`, keyed by the exact primary assignment index;
- for each retained assignment, an ordered `stages[]` list:
  - `MIN_TOTAL_TRIM` first;
  - one `MIN_STATION` record for each stable-ID-ordered station reached by the global tie-set reduction;
  - each stage contains its exact `value`, `primal_point`, and sparse `dual_certificate`;
- `global_optimum` containing the final assignment index, delta, total trim and complete participant station vector;
- `assignment_tie_break`, which selects the lowest finite assignment index only after the complete station vector is identical.

The exact station ordering is unsigned lexicographic order over strict UTF-8 byte sequences. Identifiers are not normalized, case-folded or locale-collated; unpaired surrogate code points are rejected. This candidate ordering is intended to give the same result across UTF-8 and UTF-16 runtimes, subject to owner ratification. The upstream ID mapping must be unique and stable under input-array permutation; the coupled solver treats IDs as opaque and cannot prove that mapping itself. Directed pair keys are ordered by their two UTF-8 IDs; each pair's pieces are ordered by exact (lower, upper, slope, intercept) tuples in the ordered field; the assignment index is the zero-based lexicographic rank of the Cartesian-product piece-index tuple. This is separate from the geometric ray order by (angle, canonicalRayId) required upstream.

The verifier reconstructs every assignment LP from the raw pair/edge/external-station inputs, appends the exact equality pairs implied by the already verified global objective prefix, checks each stage's primal feasibility and dual identity over its independently implemented rational coefficient kernel, recomputes every global minimum and tie-set reduction, and checks the final candidate. It imports neither the algebraic solver nor the multiquadratic field implementation.

The current v1 bundle deliberately does not carry a source-input digest, a serialized equality-prefix digest, or aggregate counters. Those are provenance/portable-persistence extensions, not substitutes for the present verifier's reconstruction from raw inputs. Before persisted cross-process certificates or production interchange are claimed, bind the bundle to a canonical input identity and define the digest encoding.

## 8. Scope limitation introduced by Rev 2.7

This specification certifies the current scalar-station research model only. Rev 2.7 correctly identifies that an oblique cutoff line generally intersects the two offset supporting lines at different stations, \(s_L\ne s_R\). The physical port is then a trapezoid's far segment, not a perpendicular cross-section at one scalar station \(\tau\).

The exact-rational oblique pairwise oracle currently classifies a fixed supplied port segment against a fixed convex footprint. It does not choose the cutoff line, optimize its side stations, or solve the coupled general-oblique EPC problem. Consequently:

- the scalar active-piece LP and this lexicographic certificate extension are valid only in the perpendicular-cut subdomain \(m\cdot n=0\), or another explicitly proved reduction to one scalar station;
- they must not be presented as complete for general Rev 2.7 oblique ports;
- R-10 cutoff-line selection/generation and R-27 physical ownership inputs remain prerequisites for a general oblique coupled solver;
- endpoint-contact, TAPERED_CONTACT, SHARED_SEAM and OVERLAP policies remain owner decisions.

This is a material scope boundary, not a reason to discard the already valid perpendicular-subdomain proofs.

## 9. Finite acceptance tests

The implementation and independent verifier must add at least:

1. unique primary, secondary and full lexicographic optimum;
2. multiple assignments tied on primary slack but separated by total trim;
3. multiple assignments tied on primary and total trim but separated at the first station coordinate;
4. ties that persist through several station coordinates;
5. identical full geometric tuples across different assignment indices;
6. breakpoint points covered by adjacent closed pieces with deterministic assignment tie-break;
7. exact multiquadratic values in primary and secondary equality rows;
8. dependent-radical and rational-field parity;
9. primal witness tampering at every secondary stage;
10. dual multiplier tampering, sign changes and omitted multipliers;
11. wrong equality prefix, wrong tie set and omitted objective stage;
12. missing/duplicated assignment records;
13. cap exhaustion during each objective stage;
14. an infeasible primary assignment with Farkas proof alongside assignments that attain the global primary optimum;
15. randomized bounded rational fixtures compared against a separate exhaustive-vertex/Cramer's-rule oracle.

Every test must preserve the exact source input and seed. The verifier must reject all tampered bundles. A passing test suite is evidence for the implementation, not a replacement for the theorem.

## 10. Current disposition and next step

- Primary multiquadratic primal/dual/Farkas proof objects: IMPLEMENTED / CI-VERIFIED on commit `a40e3d2cdb15ea5e1c8ce956c2b7b4401febaea6`, run `49144652133`.
- Primary proof verifier: IMPLEMENTED / CI-VERIFIED; separate exact Fraction-based code path, not an external proof assistant.
- Secondary minimum-total-trim certificate: IMPLEMENTED / CI-VERIFIED in the separate lexicographic bundle.
- Stable-ID lexicographic station certificates: IMPLEMENTED / CI-VERIFIED, including global tie-set reduction and deterministic final assignment-index selection.
- Exact code/test commit: `97f549e44fe42c5607e270f5604ecca7fda362e8`; PR `#97` (stacked on PR `#81`). The exact candidate/documentation head `6340bee2409d9e7d54e06f93a0a6f522c260c760` includes strict UTF-8 station-ID validation/order, canonical assignment indexing, exact primary objective comparison and consistent empty-result semantics.
- Workflow run `49149314703` is queued for code/test commit `706fbe538d85832ef025f7ef40a57e68000ae86c`; the current documentation correction will require a subsequent exact-head validation run.
- Verified test additions: all primary-optimal piece assignments tied at a closed breakpoint receive sequential proof stages; deterministic assignment-index selection; rejection of a missing secondary bundle; rejection of a tampered secondary dual multiplier; cross-assignment total-trim tie reduction; strict UTF-8 ordering and unpaired-surrogate rejection; input-permutation invariance with fixed external stations; and exact maximum selection when assignment optima are unequal but positive.
- Safe branch-and-bound/search-tree proof: NOT IMPLEMENTED.
- General oblique EPC coupled solver: NOT IMPLEMENTED; fixed rational oblique pairwise oracle is CI-VERIFIED only for its declared fixed-input scope.
- R-10 cutoff generation and R-27 physical ownership policy: UNDERSPECIFIED / OWNER DECISION REQUIRED.
- Source-input digest and canonical persisted-certificate identity: NOT IMPLEMENTED; raw-input reconstruction is used by the current verifier.
- Production geometry, Native/Kotlin parity, target ABI conformance: NOT EXECUTED.
- Independent audit: NOT CONDUCTED. GigaChat historical contract-review attempts remain NOT ACCEPTED where their quality gates failed; this CI run did not execute GigaChat.
- Owner approval: NOT RECORDED.
- Stage 3 and ADR-006: OPEN.
- Implementation Gate: NOT AUTHORIZED.

**Next bounded engineering action:** add adversarial secondary-stage tests for unequal cross-assignment trim minima, station-coordinate tie separation, tie-set/equality-prefix tampering and certificate-budget exhaustion. Then continue the separately scoped branch-and-bound proof and general-oblique EPC work without broadening the scalar solver's claims.
