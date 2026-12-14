# ADR-006 Stage 3 — Exhaustive algebraic search-tree certificate

**Date:** 2026-12-14  
**Status:** EXACT-HEAD CI-VERIFIED / UNPRUNED EXHAUSTIVE TREE ONLY  
**Candidate:** Rev 2.9 (non-approved)  
**PR:** #121, Draft, stacked on PR #118  
**Solver commit:** `e1c25613a8e79f4a8f9c2098534866b8efec5a77`  
**Independent verifier commit:** `91c026a1d81988c95a7b9b1a0f486ecba78a2f65`  
**Test commit / exact PR head:** `171155f6bb5b43aedecc01288594277ab8cd7a2d`  
**Workflow run:** `49250360857`  
**Validate:** SUCCESS; Python syntax validation SUCCESS; 366 tests in 92.656 seconds; terminal result OK  
**Analyze:** SKIPPED by pull_request event policy

## 1. Implementation

The algebraic coupled-LP solver now emits `nagaplas.epc-coupled-algebraic-search-tree.v1`. The tree is an explicit breadth-first representation of every prefix in the canonical Cartesian active-piece assignment product. Branch nodes identify the next directed pair and include one child for every piece index. Leaves contain the complete piece-index prefix and its mixed-radix assignment index.

The solver preflights the exact node count
`sum_{d=0}^n product_{i=1}^d k_i`
and fails closed with `NOT CERTIFIED / ALGEBRAIC_SEARCH_TREE_NODE_LIMIT` if it exceeds `max_search_tree_nodes` (default 250,000).

## 2. Independent verification

The separate Fraction-based verifier reconstructs pair order and piece counts from raw inputs and verifies the tree graph independently of the generator. It checks unique node IDs, root, depth and prefix consistency, exact child-choice coverage, connectedness, no repeated node visits, mixed-radix leaf rank, unique leaf assignment indices, and exact mapping from every leaf to its primal/dual or Farkas assignment record.

The existing certificate verifier still reconstructs every assignment LP and verifies primary primal/dual/Farkas identities and secondary sequential objective certificates. The search-tree check supplements rather than replaces those checks.

## 3. Mathematical coverage result

For finite nonempty piece-index sets (I_i={0,ldots,k_i-1}), each complete assignment has exactly one path from the empty root prefix because every branch contains exactly one child for each next piece index. Every leaf path consists only of valid piece indices and therefore denotes an assignment. The mixed-radix rank is bijective over the full Cartesian product. The verifier checks these structural conditions and matches every leaf to exactly one assignment proof record.

## 4. Regression coverage

- `test_exhaustive_search_tree_certificate_is_complete`
- `test_exhaustive_search_tree_missing_piece_branch_is_rejected`
- `test_exhaustive_search_tree_duplicate_leaf_is_rejected`
- `test_exhaustive_search_tree_node_budget_fails_closed`

All four methods passed in the exact-head CI run. The same run passed all seven completion-ledger integrity tests.

## 5. Proof boundary

This implementation is deliberately **unpruned**. It provides explicit, independently verified complete Cartesian search-tree coverage and completes the EPC-027 finite-tree certificate requirement for the declared model, but it does not construct partial-node LP relaxations or prune any branch. Therefore:

- EPC-027: IMPLEMENTED / EXACT-HEAD CI-VERIFIED for the declared finite bounded multi-pair algebraic model, including complete unpruned tree coverage plus the existing primary and secondary proof objects/verifier. Integration review, independent audit and owner acceptance remain open.
- EPC-026 safe branch-and-bound: NOT IMPLEMENTED.
- Partial-node dual upper-bound and Farkas pruning proofs: NOT IMPLEMENTED.
- Equal-bound retention and secondary-bound pruning: NOT IMPLEMENTED.
- General-oblique coupled EPC, production geometry, Native/Kotlin parity and target ABI: NOT VERIFIED.

The tree certificate does not close Stage 3 or ADR-006. Independent Auditor acceptance and owner acceptance remain NOT CONDUCTED / NOT RECORDED. Implementation Gate remains NOT AUTHORIZED.
