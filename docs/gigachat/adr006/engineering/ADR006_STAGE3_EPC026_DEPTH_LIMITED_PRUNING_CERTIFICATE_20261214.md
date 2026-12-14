# ADR-006 Stage 3 — EPC-026 depth-limited partial-relaxation pruning certificate

**Date:** 2026-12-14  
**Status:** EXACT-HEAD CI-VERIFIED / PARTIAL IMPLEMENTATION  
**Candidate:** Rev 3.0 (non-approved)  
**PR:** #123, Draft, stacked on PR #121  
**Exact code/test commit:** `52bbda2a356deefaa136bdd86f3451dcff80a848`  
**Workflow run:** `49254692940`  
**Validate:** SUCCESS; Python syntax validation SUCCESS; 372 tests in 99.529 seconds; terminal OK  
**Analyze:** SKIPPED by pull_request event policy

## 1. Prefix relaxation model

For canonical pair order (p_1,ldots,p_n), base constraints (B), and pair-piece constraint sets (C_{i,j}), a prefix (q=(q_1,ldots,q_d)) defines:
[
R(q)=Bcapigcap_{i=1}^{d}C_{i,q_i}.
]
Every completion (a) of (q) has:
[
F(a)=R(q)capigcap_{i=d+1}^{n}C_{i,a_i}subseteq R(q).
]
Thus partial infeasibility excludes every descendant. For feasible (R(q)), its exact maximum-slack value (U(q)) is an upper bound on every descendant's maximum slack.

## 2. Safe pruning rule

- Infeasible prefix: prune only with an independently verified normalized Farkas witness.
- Feasible prefix: carry a primal feasible point and a dual optimum certificate proving (U(q)).
- Bound prune: require exact (U(q)<Delta^*), where (Delta^*) is the independently verified global primary incumbent.
- Equal bound: (U(q)=Delta^*) is retained and expanded. This protects the minimum-total-trim and stable-ID secondary lexicographic objectives.
- Unresolved arithmetic, missing proof, cap exhaustion or verifier rejection: NOT CERTIFIED.

## 3. Implementation boundary

The solver emits search-tree schema `nagaplas.epc-coupled-algebraic-search-tree.v2`. The independent verifier reconstructs each evaluated prefix LP from raw pair/edge/fixed-station inputs, verifies primal/dual/Farkas identities, checks strict prune inequalities, and verifies complete assignment coverage by leaves plus pruned subtrees.

Default `max_relaxation_depth=2`: partial relaxations are solved at depths 0 and 1. Deeper nodes are expanded with all choices but without LP bounds or pruning.

Three separate fail-closed caps apply:
- `max_search_tree_nodes=250000`;
- `max_total_relaxation_combinations=250000`;
- `max_total_relaxation_certificate_combinations=250000`.

**Important:** the reference solver still exhaustively enumerates full assignments to establish the incumbent, then builds the pruned proof tree post hoc. This is a safe pruning certificate, not runtime search acceleration.

## 4. Regression and Red Team evidence

The exact-head CI run passed:
- strict primary-bound pruning;
- equal-primary-bound retention;
- infeasible partial-relaxation Farkas pruning;
- tampered bound upper-bound rejection;
- tampered Farkas normalization rejection;
- aggregate relaxation vertex-budget fail-closed;
- relaxation certificate-search budget fail-closed;
- invalid boolean certificate-limit rejection;
- all seven 306-item completion-ledger integrity tests.

Full suite: **372 tests PASS**, 99.529 seconds, terminal OK.

## 5. Disposition

- EPC-026: PARTIALLY IMPLEMENTED / EXACT-HEAD CI-VERIFIED for depth-limited post-hoc pruning proof certificates.
- EPC-027: IMPLEMENTED / CI-VERIFIED for the complete finite unpruned tree baseline.
- Runtime branch-and-bound search integration: NOT IMPLEMENTED.
- Relaxation depth beyond 2: NOT IMPLEMENTED.
- Production geometry, Native/Kotlin parity, target ABI: NOT EXECUTED.
- Independent Auditor: NOT CONDUCTED.
- Owner acceptance: NOT RECORDED.
- Stage 3 / ADR-006: OPEN.
- Implementation Gate: NOT AUTHORIZED.
