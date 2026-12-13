# ADR-006 Stage 3 — Exact primal/dual certificates for coupled EPC assignments

**Date:** 2026-12-13  
**Status:** IMPLEMENTED / EXACT-COMMIT CI-VERIFIED (primary maximum-slack objective)  
**Roadmap:** Stage 3 of 5 — local ownership, interface ports and coupled feasibility  
**Candidate baseline:** Rev 2.7  
**Scope:** finite exact-rational multi-pair active-piece LPs with fixed nonparticipant station inputs  
**No production solver, owner-semantic approval, or full Stage 3 closure is claimed.**

## 1. Gap

The coupled reference solver exhaustively enumerated every finite active-piece assignment and every vertex of each bounded rational LP. The completeness proof established that the maximum common slack is attained at an enumerated vertex. However, the solver did not emit an independently checkable proof object for each assignment.

A list of tested vertices is not a compact primal/dual optimality certificate, and a missing feasible vertex is not by itself a Farkas proof that an assignment is empty.

## 2. LP form and certificate identities

For one fixed active-piece assignment, write the closed rational LP as

\[
\max c^Tx \quad \text{subject to } Ax\le b.
\]

The decision vector contains sorted pair-participant stations followed by the common slack \(\delta\). The objective vector selects \(\delta\).

### 2.1 Feasible assignment: primal/dual certificate

The certificate contains a primal point \(x^*\) and nonnegative multipliers \(y\) satisfying

\[
Ax^*\le b,\qquad y\ge0,\qquad A^Ty=c,\qquad b^Ty=c^Tx^*.
\]

For every feasible \(x\), weak duality gives

\[
c^Tx = y^TAx \le y^Tb = c^Tx^*.
\]

Since \(x^*\) is primal feasible and the upper bound is attained, it is an exact maximizer of the primary slack objective for that assignment.

### 2.2 Infeasible assignment: normalized Farkas certificate

The certificate contains \(z\ge0\) with

\[
A^Tz=0,\qquad b^Tz=-1.
\]

If an \(x\) satisfied \(Ax\le b\), multiplication by \(z^T\) would give

\[
0=z^TAx\le z^Tb=-1,
\]

a contradiction. The assignment LP is therefore empty.

### 2.3 Global finite-union certificate

The verifier requires one record for every Cartesian-product active-piece assignment, in deterministic product order.

- An OPTIMAL record carries its exact primal point and dual multipliers.
- An INFEASIBLE record carries a normalized Farkas witness.
- Every record carries the exact constraint rows and bounds in reduced rational-string form.
- The verifier independently reconstructs those rows from the supplied pairwise pieces, physical edge ownership, and fixed nonparticipant station values.
- The selected global primal point must attain the maximum objective value among all per-assignment dual bounds.

Because the active-piece intervals cover the full station domains, their Cartesian product covers the complete finite rational piecewise-affine feasible set. A primal/dual or Farkas proof for every assignment therefore certifies the global primary maximum over that union.

## 3. Finite support bounds and exact search

For a feasible bounded LP in \(n\) variables, the optimal objective vector belongs to the conic hull of active constraint normals at an optimal vertex. Conic Carathéodory permits a representation using at most \(n\) active normals. The generator enumerates support subsets and exact coordinate minors, retaining only nonnegative multipliers satisfying the full A^T y=c identity.

For an infeasible LP, Farkas' lemma permits normalization to b^Tz=-1. An extreme point of the resulting nonnegative multiplier polyhedron has at most n+1 nonzero coordinates, because the equality system has at most n+1 independent rows. The generator enumerates supports up to that size and solves the overdetermined exact-rational system, accepting only a unique consistent nonnegative witness.

Certificate search has a finite explicit cap. Exhaustion or failure to find a witness returns NOT CERTIFIED; it never becomes a positive or infeasibility result.

## 4. Artifact inventory

- .github/scripts/adr006_epc_lp_certificates.py — exact dual/Farkas witness generation and rational serialization.
- .github/scripts/adr006_epc_lp_certificate_verifier.py — independent reconstruction and verification; no import of the solver or certificate generator.
- .github/scripts/adr006_epc_coupled_reference_solver.py — emits the complete per-assignment certificate bundle.
- .github/scripts/test_adr006_epc_lp_certificates.py — dedicated adversarial tests.
- ADR006_CANDIDATE_CONTRACT_REV2.7.md §3.5.11 — candidate contract boundary.
- ADR006_FINITE_ACCEPTANCE_TEST_REGISTER_20261212.md EPC-023 — finite acceptance fixture.

## 5. Test scope

Six dedicated test methods cover:
1. feasible two-station primal/dual verification;
2. a multi-piece assignment family containing both feasible LPs and infeasible LPs with Farkas witnesses;
3. rejection of tampered dual multipliers;
4. rejection of tampered Farkas multipliers and missing assignment records;
5. zero-slack classification;
6. a four-station multi-pair certificate.

The tests deliberately distinguish a feasible closed LP with delta*=0 from a positive-slack feasible result. The former is STRICT_SUFFICIENT_SYSTEM_INFEASIBLE, not FEASIBLE.

## 6. Proof boundary

**PROVEN under exact premises:** the stated primal/dual and Farkas identities are sound; if every assignment is covered and independently verified, the certificate bundle proves the primary maximum common slack over the finite rational assignment union.

**IMPLEMENTED:** exact certificate generation and independent LP reconstruction/verifier are added to the research reference path.

**NOT ESTABLISHED by this artifact:**
- dual certificates for secondary minimum-total-trim and stable-ID lexicographic tie-breaks; those remain selected by exhaustive vertex enumeration and the existing lexicographic proof;
- an exact algebraic-number or certified binary64 coefficient backend;
- a production-scale solver, pruning strategy, or performance budget;
- R-10 cutoff selection or R-27 physical station/persistence semantics;
- owner policy for endpoint contact, TAPERED_CONTACT, SHARED_SEAM, or OVERLAP;
- post-arrangement local boundary fragments and exact port conformity;
- product geometry, Native/Kotlin parity, target ABI conformance, or independent audit.

Stage 3 remains OPEN. ADR-006 remains OPEN. Implementation Gate remains NOT AUTHORIZED.


## 7. Exact-commit CI and correction history

The initial run 49117293556 on commit 43e72db8834f6a6b5b88eadbead4571d4d6ad911 completed FAILURE: 286 tests ran, with four failures in independent-verifier acceptance. The cause was a type-boundary defect: the verifier attempted to parse the in-memory Fraction result delta as a serialized rational pair. The verifier was corrected to parse that value as an exact rational and to check b^T y equals the primal objective exactly. No test assertion or acceptance condition was weakened.

The corrected exact commit is d1794fc33e3d30a34ea45002b0ff4cad972a12be. GitHub Actions workflow run 49117496753 completed SUCCESS:
- validate job 151091026835: SUCCESS;
- Python syntax-validation step: SUCCESS;
- complete regression suite: **286 tests in 34.554 seconds, terminal result OK**;
- all six methods in test_adr006_epc_lp_certificates.py: ok;
- analyze job: SKIPPED by pull_request policy.

The GitHub connector exposed a combined job log; separate stderr was not available. This is exact-commit CI verification, not an Independent Auditor verdict.
