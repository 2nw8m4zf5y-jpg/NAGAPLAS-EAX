# ADR-006 Stage 3 — Multiquadratic pairwise active-piece integration

**Date:** 2026-12-13  
**Status:** IMPLEMENTED / EXACT-COMMIT CI-VERIFIED  
**Candidate baseline:** Rev 2.7 §3.5.12  
**Scope:** one directed pair at a time; exact dyadic endpoint coordinates; rational half-thicknesses; exact multiquadratic field arithmetic.  
**Not claimed:** multi-pair coupled LP integration, algebraic LP certificates, branch-and-bound, production conformance, owner approval, or Stage 3 closure.

## 1. Implementation

The existing pairwise active-piece oracle was generalized without replacing its exact Fraction path. The candidate intersection, interval restriction, breakpoint ordering, upper-envelope selection, and adjacent-piece continuity checks now operate on one shared MultiQuadraticField basis.

New entry points:
- enumerate_active_pieces_multiquadratic(c, sigma, widths..., station_max): consumes c and sigma from one shared multiquadratic field; all widths and station limits remain exact rational inputs.
- enumerate_active_pieces_from_binary64_endpoints(...): interprets the supplied finite binary64 endpoint coordinates as exact dyadic rationals, forms vector differences before normalization, creates the pair-local quadratic field, promotes it into a one-pair multiquadratic field, and returns the field, exact cosine/sine coefficients, and active affine pieces.

Multi-pair callers MUST NOT create separate independent field instances and then combine their elements. They must construct one common field from all pair radicands in deterministic directed-pair order and pass its elements to the multiquadratic active-piece entry point.

## 2. Exactness boundary

- Endpoint coordinates: exact represented binary64 values, decoded as Fractions.
- Endpoint subtraction and squared lengths: exact rational operations before normalization.
- Direction normalization: exact pair-local square-root representation.
- Field composition: exact square-class dependency reduction and rational coefficient vectors.
- Determinant-zero checks, interval clipping, breakpoint ordering, envelope comparisons and continuity: exact field operations and recursive sign.
- Half-thicknesses and station_max: exact integers/Fractions; floating widths are rejected.
- Mixed field bases and non-unit direction coefficients are rejected.

No epsilon or binary64 approximation is used by this research path.

## 3. Regression evidence

Eight dedicated methods cover:
1. rational-field parity with the existing Fraction oracle;
2. irrational sqrt(2)/2 direction and exact closed interval coverage;
3. candidate maximum agreement at exact rational sample stations;
4. end-to-end binary64 endpoint to algebraic active-piece pipeline;
5. exact unit identity enforcement;
6. mixed field rejection;
7. floating-width rejection;
8. nonpositive-width rejection.

## 4. Exact-commit CI

- Exact commit: a80739d3bcee9520a571f51437a062f873a44bc7.
- Workflow run: 49120049880.
- Validation job: SUCCESS.
- Python syntax-validation step: SUCCESS.
- Full regression suite: **317 tests in 50.080 seconds, terminal result OK**.
- All eight methods in test_adr006_epc_active_piece_multiquadratic.py: ok.
- Analyze job: SKIPPED by pull_request policy.
- This is CI verification, not an Independent Auditor verdict.

## 5. Remaining integration obligations

- Multi-pair coupled LP currently requires Fraction coefficients. The station LP, vertex enumeration, primal/dual/Farkas generator and independent verifier must be generalized to the same multiquadratic field.
- Algebraic primal/dual and Farkas certificates must verify field identities, nonnegative multiplier signs, and exact objective equality.
- Safe branch-and-bound and search-tree certificates remain design-only.
- Secondary minimum-total-trim and stable-ID lexicographic objectives require their own exact proof or exhaustive verification.
- No R-10 cutoff selection, R-27 persistence mapping, endpoint-contact policy, TAPERED_CONTACT, SHARED_SEAM or OVERLAP semantics are decided here.
- No Native/Kotlin integration, performance budget, or production geometry conformance is claimed.

Stage 3 remains OPEN. ADR-006 remains OPEN. Implementation Gate remains NOT AUTHORIZED.


## 6. Final PR-head verification

The final documentation-integrated branch head 85ecf7ae6f8a67d475f80f6af493c8e0f7b754f5 was CI-VERIFIED by workflow run 49120388397. The validate job completed SUCCESS; the full suite ran **317 tests in 35.145 seconds, OK**. The eight pairwise algebraic active-piece tests, twelve multiquadratic tests, six LP certificate tests and seven A–Z ledger integrity tests all passed. Analyze was skipped by pull_request policy. The code integration itself remains tied to exact source commit a80739d3bcee9520a571f51437a062f873a44bc7 and its run 49120049880.


## 7. Shared multiquadratic pair-set builder

Added enumerate_active_pieces_for_pair_set with PairDirectionInput and PairwiseAlgebraicResult. It constructs one shared multiquadratic field for all supplied directed pairs in stable pair-ID order, requires both directions of each unordered pair, and checks reverse cosine/cross-sign and right/left half-thickness ownership. All pair outputs use the same basis.

Exact code commit ecbb60b1d5e468e4c41f42fe58a5703da5531c92; workflow run 49121392910; full suite 325 tests in 26.314 seconds; all eight pair-set tests PASS. The coupled LP remains rational-only.
