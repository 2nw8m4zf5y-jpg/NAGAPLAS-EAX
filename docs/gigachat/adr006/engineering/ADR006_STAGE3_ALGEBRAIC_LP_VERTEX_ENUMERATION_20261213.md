# ADR-006 Stage 3 — Multiquadratic coupled-LP constraint assembly and vertex enumeration

**Date:** 2026-12-13  
**Status:** IMPLEMENTED / EXACT-HEAD CI-VERIFIED  
**Roadmap:** Stage 3, immediate action 9 (first bounded integration slice)  
**Scope:** shared-field active-piece inputs, coupled LP assembly, exact algebraic Gaussian elimination, and finite vertex enumeration.  
**Explicit non-claim:** no algebraic primal/dual/Farkas certificates, no independent algebraic verifier, no branch-and-bound, no production conformance, and no Stage 3 closure.

## 1. Objective and boundary

The pair-set builder already produces every directed pair's closed affine active pieces in one deterministic multiquadratic field. The coupled rational solver still converted all coefficients to Fraction, so it could not consume those outputs without losing exact algebraic information.

This slice adds a separate research path that:
- consumes the shared-field pair results directly;
- validates that every direction and every affine-piece endpoint/coefficient uses the same field basis;
- reconstructs the edge-ownership and pair-slack inequalities over that field;
- enumerates every finite active-piece assignment;
- solves every candidate active-constraint system with exact field Gaussian elimination;
- classifies each candidate vertex by exact field sign; and
- returns a JSON-safe diagnostic optimum candidate while keeping the public result NOT CERTIFIED.

The existing rational solver and its rational certificate format remain unchanged.

## 2. Ordered-field formulation

Let \(K=\mathbb Q(\sqrt{d_1},\ldots,\sqrt{d_r})\) be the shared multiquadratic compositum produced by the pair-set builder. Its basis construction, field operations, equality, and sign decisions are exact. The coupled LP variables are participant stations \(\tau_i\in K\) and common slack \(\delta\in K\).

For each selected closed affine piece \(f_{ij}(t)=b_{ij}+a_{ij}t\), the pair row is

\[
-\tau_i+a_{ij}\tau_j+\delta\le -b_{ij}.
\]

Piece-domain rows are \(\alpha_{ij}\le\tau_j\le\beta_{ij}\). Edge ownership remains rational input data, lifted into \(K\). Nonparticipant stations remain exact fixed rational inputs; no missing station is inferred.

The implementation does not coerce algebraic values to float or Fraction. All pivot-zero checks, row feasibility checks, piece ordering, and objective comparisons use exact multiquadratic equality/order.

## 3. Finite enumeration and proof boundary

For each finite Cartesian-product active-piece assignment, the module builds one bounded LP over \(K\). It enumerates every \(n\)-row candidate basis, skips singular bases, solves nonsingular systems over \(K\), and retains a point only when every inequality is satisfied exactly.

The existing boundedness argument applies over this ordered field: the same nonnegative-station and physical edge-ownership rows bound every participant station; \(\delta\ge0\) and the redundant \(\delta\le\tau_i\) rows bound the slack coordinate. A vertex basis is a full-rank active constraint system, and exact field Gaussian elimination recovers its coordinates in \(K\). The finite active-piece cover and deterministic lexicographic objective remain unchanged.

This is a proof of the intended finite enumeration model, not an independent proof object. In particular:
- an assignment with no enumerated vertex is NOT called infeasible without an algebraic Farkas witness;
- a candidate maximum is NOT returned as FEASIBLE without algebraic dual optimality witnesses;
- any field, input, assignment, or vertex cap fails closed; and
- the result remains NOT CERTIFIED even when all candidate vertices were enumerated.

## 4. Regression scope

The new tests cover:
1. a hand-constructed \( \mathbb Q(\sqrt2) \) LP with exact optimum \(\delta=1-\sqrt2/4\) and station vector \((1,1)\);
2. rational-field parity for the same finite LP shape;
3. two independent pair radicands sharing one field through coupled-LP constraint assembly, with an explicit vertex cap returning NOT CERTIFIED before a full multi-radical vertex search;
4. vertex-enumeration cap exhaustion;
5. missing nonparticipant station rejection;
6. binary64 external station rejection; and
7. mixed-field basis rejection.

These tests exercise the algebraic LP layer. They do not prove physical port correctness, endpoint ownership semantics, production geometry, or the independent algebraic certificate verifier.

## 5. Acceptance status and next dependency

- Pair-set construction: previously CI-VERIFIED under EPC-029.
- Algebraic LP constraint assembly and vertex enumeration: implemented in this slice; exact-head CI pending.
- Algebraic primal/dual/Farkas certificate generation: NOT IMPLEMENTED.
- Independent certificate reconstruction and verification: NOT IMPLEMENTED.
- Safe branch-and-bound: NOT IMPLEMENTED; explicitly deferred until the algebraic certificate verifier exists.
- R-10/R-27 station-generation semantics: UNDERSPECIFIED / owner decision remains required.
- Stage 3: OPEN.
- ADR-006: OPEN.
- Implementation Gate: NOT AUTHORIZED.

The next bounded work item is algebraic primal/dual/Farkas proof-object generation plus a separately implemented verifier. Do not promote the candidate to FEASIBLE/INFEASIBLE before those proof gates pass.


## 6. Exact-head CI evidence

- Exact code/test commit: 7bae4a8660cf59f7fd16127f7a22264663acf867.
- Workflow run: 49139865261.
- Validation job: SUCCESS.
- Python syntax validation: SUCCESS.
- Complete regression suite: **332 tests in 34.484 seconds, terminal result OK**.
- All seven methods in test_adr006_epc_algebraic_vertex_solver.py: ok.
- Analyze job: SKIPPED by pull_request policy.
- The earlier uncapped stress-fixture run 49139303948 was cancelled after the bounded-cap test replacement and is not counted as a pass or failure.



## 7. Aggregate search-budget correction

The first integration slice exposed a resource-accounting gap: a cap on bases per assignment did not bound the product of the number of active-piece assignments and the number of bases per assignment. The solver now computes that product before enumeration and applies a separate max_total_combinations budget (default 250,000). Exceeding it returns NOT CERTIFIED without partial results.

Exact code/test commit 5960f0ce22aa8b8277cb2bc26d6958e69a6186b5; workflow run 49140922668; validate SUCCESS; 333 tests in 30.510 seconds, terminal result OK; all eight dedicated algebraic coupled-vertex methods passed. The two-independent-radical fixture reaches shared-field LP assembly and the aggregate cap; it does not claim a full multi-radical vertex search. The default budget is a finite guard, not a measured performance optimum.


## 8. Algebraic primal/dual/Farkas proof objects and independent verification

The follow-on implementation is documented in ADR006_STAGE3_ALGEBRAIC_LP_CERTIFICATES_20261213.md.

- The algebraic reference solver now emits an explicit primal-feasibility object and dual-optimality object for every feasible active-piece assignment, or a normalized Farkas object for every infeasible assignment.
- The verifier reconstructs the assignment constraints from the raw inputs and uses its own Fraction-based multiquadratic arithmetic implementation. It imports neither the solver nor the research field module.
- All assignments are represented exactly once; a positive primary optimum is reported as FEASIBLE only after the independent verifier accepts every proof. Zero maximum or all-Farkas assignments yield STRICT_SUFFICIENT_SYSTEM_INFEASIBLE. Any cap or verification failure remains NOT CERTIFIED.
- Exact CI on commit a40e3d2cdb15ea5e1c8ce956c2b7b4401febaea6, run 49144652133: validate SUCCESS; 343 tests in 76.472 seconds, OK; all 10 certificate methods and all 8 algebraic vertex methods PASS.
- Certificate scope is the primary common-slack delta. Secondary total-trim and stable-ID lexicographic objectives remain uncertified; branch-and-bound and production conformance remain open.
