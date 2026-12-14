# ADR-006 Stage 3 — EPC-026 online Branch-and-Bound proof certificate

**Date:** 2026-12-14  
**Status:** EXACT-HEAD CI-VERIFIED / PARTIAL IMPLEMENTATION  
**Candidate:** Rev 3.1 (non-approved)  
**EAX code PR:** #124, OPEN / DRAFT, stacked on PR #123  
**EAX evidence branch:** docs/adr006-epc026-online-bnb-evidence-20261214  
**Exact code/test commit:** bb194913f552ba700d2ae29f8cb105e915a69021  
**Workflow run:** 49267364326  
**Validate:** SUCCESS; Python syntax validation SUCCESS; 376 tests in 75.042 seconds; terminal OK  
**Analyze:** SKIPPED by pull_request event policy  
**Documents sync:** PR #6, OPEN / DRAFT; active contract blob 9c8b842ff9e9335c4973ceee867eb83ca0f3bfb5

## 1. Objective and prior boundary

The prior EPC-026 implementation generated a depth-limited partial-relaxation proof tree after exhaustive complete-assignment enumeration. It was a valid post-hoc pruning certificate, but it was not runtime Branch-and-Bound. This evidence slice replaces that execution path with deterministic online DFS traversal while preserving the previous PR #123 implementation as the parent baseline.

## 2. Online algorithm

The solver visits pair choices in canonical order and piece indices in ascending order. It updates the primary incumbent only after a complete assignment has an exact primal/dual proof.

At a partial prefix it reconstructs the LP from base constraints and assigned pair-piece constraints only. An infeasible relaxation is pruned only with a normalized Farkas witness. A feasible relaxation carries an exact primal/dual upper bound. The solver prunes only when the bound is strictly below the incumbent that exists at that visit. Equal bounds remain expanded for secondary total-trim and stable-ID tie-break completeness.

The default relaxation depth is 2, so partial LP bounds are evaluated at prefix depths 0 and 1. Deeper nodes are expanded with complete child coverage but no LP bound.

## 3. Causal proof-tree protocol

Tree schema: nagaplas.epc-coupled-algebraic-search-tree.v3  
Mode: ONLINE_DEPTH_FIRST_BRANCH_AND_BOUND

Every node records a contiguous DFS visit_order. Every PRUNED_BOUND node cites the assignment index and exact value of a previously visited OPTIMAL leaf. The independent verifier replays DFS order and incumbent evolution, checks that the cited leaf precedes the prune, verifies the cited value against the leaf primal objective, and checks strict inequality against the partial dual upper bound.

The verifier also rejects a branch node whose upper bound was already strictly below the incumbent available at its visit. A branch whose bound is below the final maximum may still be valid when the incumbent was smaller at that earlier visit.

## 4. Sparse assignment records and complete coverage

The assignment_count remains the full Cartesian product. The assignments array contains records only for complete assignments reached as leaves. Every branch covers every piece choice. Every leaf maps one-to-one to an explored assignment record. Every Farkas- or strict-bound-pruned node covers all completions of its prefix. The verifier proves that explored leaves and certified pruned subtrees cover the full assignment domain exactly once.

No placeholder assignment proof is fabricated for descendants excluded by a valid subtree proof.

## 5. Differential oracle boundary

The test-only exhaustive Cartesian oracle visits every complete assignment without consulting the search tree or any pruning bound. It reconstructs normalized inputs and assignment LP rows through the separate Fraction-based verifier, then uses the exact vertex-enumeration primitive to compute each assignment's primary value. Tests compare all explored leaf values and require every omitted feasible assignment to be strictly below the exhaustive global maximum.

The oracle has independent Cartesian traversal and verifier-side row reconstruction, but shares the exact vertex-enumeration primitive with the candidate solver. It is therefore a differential search/pruning oracle, not a fully independent second implementation of algebraic vertex enumeration. The standalone verifier independently checks primal/dual/Farkas identities using its own arithmetic kernel.

## 6. Resource accounting

Separate fail-closed limits cover:
- complete assignment count;
- per-assignment and aggregate vertex-basis work for actually explored leaves;
- search-tree nodes;
- aggregate partial-relaxation vertex-basis work;
- partial-relaxation certificate-search attempts;
- assignment and secondary proof-certificate search.

The certificate records actual explored assignment and relaxation vertex-basis counts. Exceeding any cap or any verifier disagreement returns NOT CERTIFIED.

## 7. Exact regression evidence

Exact code/test commit bb194913f552ba700d2ae29f8cb105e915a69021, workflow run 49267364326:

- Python syntax validation: SUCCESS.
- Complete regression suite: 376 tests, 75.042 seconds, terminal OK.
- Seven completion-ledger integrity tests passed.
- analyze job: SKIPPED by pull_request event policy.

The exact suite covers strict-bound-only pruning, equal-bound retention, Farkas pruning, tampered bound/Farkas witness rejection, missing explored-leaf rejection, noncausal incumbent tampering, exhaustive Cartesian differential comparison, actual explored-leaf budget accounting and existing regression coverage.

Corrective failures were preserved:
- Run 49263786370: three failures caused by legacy full-assignment record expectations and a verifier resource-cap mismatch.
- Run 49264377726: verifier indentation defect.
- Run 49265956149: missing imports in the new differential oracle.
- Run 49266505625: same differential-oracle import failure before correction.
- Run 49267080191: 376 tests passed on the immediately preceding assertion revision.
- Run 49267364326: final exact code/test SHA passed 376 tests.

## 8. Limitations and disposition

- EPC-026: PARTIALLY IMPLEMENTED / EXACT-HEAD CI-VERIFIED for depth-limited online DFS Branch-and-Bound with causal sparse-tree proofs.
- EPC-027: IMPLEMENTED / CI-VERIFIED for the finite bounded unpruned Cartesian tree baseline.
- Deeper partial-relaxation levels: NOT IMPLEMENTED.
- General-oblique EPC and remaining R-10/R-27 owner decisions: OPEN.
- Production geometry, Native/Kotlin parity and target ABI: NOT EXECUTED.
- Differential oracle shares the exact vertex-enumeration primitive; full independent arithmetic/vertex oracle remains open.
- Independent Auditor: NOT CONDUCTED.
- Owner acceptance: NOT RECORDED.
- Stage 3 / ADR-006: OPEN.
- Implementation Gate: NOT AUTHORIZED.


## 9. Documentation/evidence integration validation

The Rev 3.1 contract, EC34 roadmap entry, EPC-026/EPC-031 register updates, operational ledger activity record and this proof dossier were committed together on the EAX documentation/evidence branch.

- EAX PR #125 exact head: 205c66107f5cc037f43bf6b8debc582f84c2b833.
- Workflow run: 49268926052.
- Validate: SUCCESS.
- Complete regression suite: 376 tests in 74.644 seconds, terminal OK.
- Seven completion-ledger integrity tests: PASS.
- Analyze: SKIPPED by pull_request event policy.

The exact Rev 3.1 contract Git blob remains 9c8b842ff9e9335c4973ceee867eb83ca0f3bfb5 in both EAX and Documents PR #6. Documents Rev 3.0 remains preserved at blob 01f940339c417bbd5a224dd99a79a22cbac65bcc.
