# ADR-006 Stage 3 — EPC-026 configurable deeper-prefix proof and budget boundary

**Date:** 2026-12-14  
**Status:** EXACT-HEAD CI-VERIFIED / PARTIAL IMPLEMENTATION  
**Candidate:** Rev 3.2 (PROPOSED / NOT OWNER-APPROVED)  
**Repository:** 2nw8m4zf5y-jpg/NAGAPLAS-EAX  
**Branch:** research/adr006-epc026-online-bnb-20261214  
**PR:** #124, OPEN / DRAFT  
**Exact test commit:** 1494f0d3a74955037da59a5ed50b7922d631b3e2  
**Workflow run:** 49276309148  
**Validate:** SUCCESS; Python syntax validation SUCCESS; 380 tests in 145.508 seconds; terminal OK  
**Analyze:** SKIPPED by pull_request event policy

## 1. Depth convention

max_relaxation_depth is an exclusive prefix-depth limit. A node with prefix length d receives a partial-LP relaxation when d < max_relaxation_depth.

- Default 2 evaluates prefix lengths 0 and 1.
- Explicit 4 evaluates prefix lengths 0, 1, 2, and 3.
- Deeper nodes are fully branched but not LP-bounded.

## 2. Four-directed-pair proof fixture

The fixture uses two disjoint edge-owned station pairs and four canonical directed-pair levels. The third directed pair has three contiguous active pieces; the others have one piece each.

With max_relaxation_depth=4:
1. Complete assignment 0 is solved and certified.
2. Complete assignment 1 is solved and certified; the incumbent improves to exact primary value 2/5.
3. Prefix [0,0,2] is evaluated after that incumbent exists.
4. Its exact primal/dual relaxation proof establishes an upper bound strictly below 2/5, so the complete descendant set is safely pruned.

The independent Fraction oracle enumerates all three full assignments and agrees on exact per-assignment primal points, the global primary optimum, and secondary lexicographic results. The verifier confirms causal incumbent provenance and complete Cartesian coverage.

## 3. Aggregate budget failure

Running the same valid fixture with max_total_relaxation_combinations=1 returns NOT CERTIFIED with ALGEBRAIC_SEARCH_TREE_TOTAL_RELAXATION_LIMIT. No primary certificate bundle, secondary certificate bundle, or search-tree certificate is emitted.

## 4. Exact-head CI

The exact run confirms:
- test_online_depth_three_prefix_prunes_after_incumbent_update;
- test_online_depth_three_relaxation_budget_fails_closed;
- online rational differential oracle;
- incumbent improvement and strict pruning;
- input-order invariance;
- all seven 306-item completion-ledger integrity methods.

Full suite: **380 tests PASS**, 145.508 seconds, terminal OK. The exact run SHA equals the exact test commit SHA.

## 5. Bounded disposition

- EPC-026: PARTIALLY IMPLEMENTED / EXACT-HEAD CI-VERIFIED for online DFS B&B with default depth 2 and explicitly configured depth limit 4 (prefix lengths 0–3) on the bounded rational fixture.
- Automatic full-depth policy and performance-based depth selection: NOT ESTABLISHED.
- Prefix lengths beyond 3: NOT TESTED.
- Independent irrational multiquadratic differential oracle: NOT ESTABLISHED.
- General-oblique coupled EPC: NOT IMPLEMENTED / NOT VERIFIED.
- Production geometry, Native/Kotlin parity, target ABI: NOT EXECUTED.
- Independent Auditor: NOT CONDUCTED.
- Owner acceptance: NOT RECORDED.
- Stage 3 / ADR-006: OPEN.
- Implementation Gate: NOT AUTHORIZED.

**Next bounded step:** measure deterministic node/vertex/certificate-search work at depth limits 2 and 4 under the existing caps; use those measurements to justify any default-depth policy change. Separately specify an independent oracle for irrational multiquadratic inputs.
