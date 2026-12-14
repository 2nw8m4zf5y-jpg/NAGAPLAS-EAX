# ADR-006 Stage 3 — Shared multiquadratic field for directed pair sets

**Date:** 2026-12-13  
**Status:** IMPLEMENTED / EXACT-COMMIT CI-VERIFIED  
**Scope:** pairwise active-piece generation across multiple directed pairs using one shared multiquadratic field.  
**Not claimed:** coupled multi-pair LP integration, algebraic primal/dual/Farkas certificates, branch-and-bound, production conformance, owner approval, or Stage 3 closure.

## 1. Input and deterministic construction

Each PairDirectionInput contains:
- stable directed IDs i_id and j_id;
- exact represented endpoint coordinates for each directed edge;
- exact rational right/left half-thicknesses for both edges;
- exact rational station_max for the destination edge.

The builder sorts records by (i_id,j_id), rejects duplicate directed pairs, and requires the reverse record for every unordered pair. It computes each pair's exact local cosine/cross coefficient from endpoint dyadic rationals, collects all pair radicands, then constructs one MultiQuadraticField using that deterministic order.

Every pair's coefficients are promoted into the shared field and passed to enumerate_active_pieces_multiquadratic. Returned PairwiseAlgebraicResult records all share the same field basis.

## 2. Reverse-pair consistency

For directed pair i→j and its reverse j→i:
- cosine coefficients must be exactly equal;
- signed cross coefficients must be exact opposites;
- i's right/left half-thicknesses must match the reverse record's j values;
- j's right/left half-thicknesses must match the reverse record's i values.

Missing reverse pairs, inconsistent direction frames, mismatched per-edge thicknesses, duplicate directed pairs, non-rational widths, and generator-cap exhaustion fail closed.

The builder uses a default maximum of eight independent generators (field degree at most 256). Exceeding the cap raises AlgebraicResourceLimitError; callers must report NOT CERTIFIED rather than fall back to floating point.

## 3. Regression evidence

Eight dedicated methods cover:
1. two unordered pairs with independent radicands sharing one field;
2. reverse cosine equality and opposite signed cross coefficient;
3. missing reverse rejection;
4. duplicate directed-pair rejection;
5. reverse half-thickness mismatch rejection;
6. degree-cap exhaustion;
7. empty pair-set rejection;
8. floating-width rejection.

The initial run 49121010049 failed two tests because the test fixture helper swapped reverse endpoint vectors twice. The fixture was corrected; run 49121093047 passed 324 tests. A further exact width-consistency check was added and verified below.

## 4. Exact-commit CI

- Exact code commit: ecbb60b1d5e468e4c41f42fe58a5703da5531c92.
- Workflow run: 49121392910.
- Validation job: SUCCESS.
- Python syntax validation: SUCCESS.
- Complete regression suite: **325 tests in 26.314 seconds, terminal result OK**.
- All eight methods in test_adr006_epc_multiquadratic_pair_set.py: ok.
- Analyze job: SKIPPED by pull_request policy.

## 5. Limits

This builder prepares a shared exact field and pairwise active-piece records. It does not yet feed the multi-pair coupled LP. The LP vertex enumerator, primal/dual/Farkas certificate generator, and independent verifier still accept rational coefficients only. Safe branch-and-bound remains design-only. No production conformance or owner acceptance is claimed.

Stage 3 remains OPEN. ADR-006 remains OPEN. Implementation Gate remains NOT AUTHORIZED.
