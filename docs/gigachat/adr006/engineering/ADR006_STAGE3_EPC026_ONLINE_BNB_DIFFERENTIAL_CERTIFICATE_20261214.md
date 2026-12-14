# ADR-006 Stage 3 — EPC-026 online branch-and-bound and rational differential verification

**Date:** 2026-12-14  
**Status:** EXACT-HEAD CI-VERIFIED / PARTIAL IMPLEMENTATION  
**Candidate:** Rev 3.1 (PROPOSED / NOT OWNER-APPROVED)  
**Repository:** 2nw8m4zf5y-jpg/NAGAPLAS-EAX  
**Branch:** research/adr006-epc026-online-bnb-20261214  
**PR:** #124, OPEN / DRAFT, stacked on PR #123  
**Exact test commit:** 71d05c5854282b8240362a94d795095e25c7511c  
**Workflow run:** 49273036343  
**Validate:** SUCCESS; Python syntax validation SUCCESS; 378 tests in 102.431 seconds; terminal OK  
**Analyze:** SKIPPED by pull_request event policy

## 1. Online search semantics

The candidate solver performs deterministic depth-first traversal over the finite Cartesian active-piece assignment domain. It does not enumerate every complete assignment first.

The incumbent is updated only after an exact complete-assignment primal/dual proof has been produced. Infeasible complete assignments carry normalized Farkas witnesses. At evaluated prefixes, the solver constructs the relaxation from base constraints plus only the assigned pair-piece constraints. A prefix is pruned only by:
- an independently verifiable normalized Farkas witness; or
- a primal/dual exact upper-bound proof with U(q) strictly below the incumbent.

The incumbent cited by a bound-prune node must come from a previously visited, fully certified leaf. Equal bounds are retained. The tree is generated during traversal with node types BRANCH, PRUNED_BOUND, PRUNED_INFEASIBLE, and LEAF.

## 2. Sparse records and coverage

Only explicit explored leaves have complete-assignment proof records. The verifier reconstructs each prefix LP from raw inputs, validates every primal/dual/Farkas identity, checks DFS order and causal incumbent provenance, and proves that explicit leaves plus all descendants represented by pruned prefixes cover the complete Cartesian assignment domain exactly once.

Missing/extra records, duplicate leaves, missing children, tampered proof objects, noncausal incumbent references, invalid caps, or verifier disagreement reject certification.

## 3. Independent rational differential oracle

The previous exhaustive helper shared the candidate solver's vertex enumerator and the verifier's row builder/normalizer. That common-mode risk invalidated the implied independence claim.

The corrected test oracle:
- reconstructs the rational base, edge, and pair-piece inequalities directly from raw fixtures;
- independently enumerates every complete assignment;
- enumerates rational basic feasible solutions using its own exact Gaussian elimination over Python Fraction;
- does not import the candidate solver's vertex enumerator or the verifier's normalizer/row builder;
- compares per-assignment feasibility, exact primary maxima and selected primal points;
- requires every omitted feasible assignment to be strictly below the global primary optimum;
- compares the complete primary-optimal tie set and secondary minimum-total-trim/stable-ID station vector.

The oracle is deliberately scoped to Q-valued fixtures. It is not an independent differential oracle for irrational multiquadratic inputs.

## 4. Exact-head tests

The final run log confirms:
- test_online_branch_and_bound_matches_cartesian_exhaustive_oracle;
- test_online_incumbent_improves_and_later_bound_prunes;
- test_online_result_is_invariant_to_input_mapping_order;
- test_exhaustive_search_tree_certificate_is_complete;
- test_all_infeasible_piece_assignments_have_farkas_proofs;
- all seven 306-item completion-ledger integrity methods.

Full suite: 378 tests PASS, 102.431 seconds, terminal OK. The exact run SHA equals the exact test commit SHA.

## 5. Preserved intermediate failure evidence

- Run 49271741559: a test incorrectly required one leaf record for every assignment, even when a root Farkas prune validly covered all descendants. The assertion was corrected to respect sparse records and tree coverage.
- Run 49272419427: the first incumbent-progression fixture did not produce the expected strict prune. The fixture was corrected.
- Run 49272899995: the expected primary value in the corrected fixture was wrong. The fixture was recalculated against the exact objective sign and corrected.
- Run 49273036343: final corrected implementation/tests PASS.

These failed runs remain in Actions history; they are not hidden or relabelled as successful.

## 6. Bounded disposition

- EPC-026: PARTIALLY IMPLEMENTED / EXACT-HEAD CI-VERIFIED for online DFS branch-and-bound with default max_relaxation_depth=2, causal strict/Farkas pruning, sparse leaf records, complete tree coverage, and the rational differential-oracle scope above.
- Deeper relaxation levels: NOT IMPLEMENTED / NOT VERIFIED.
- Irrational multiquadratic differential oracle: NOT ESTABLISHED.
- General-oblique coupled EPC: NOT IMPLEMENTED / NOT VERIFIED.
- Production geometry, Native/Kotlin parity, target ABI: NOT EXECUTED.
- Independent Auditor: NOT CONDUCTED.
- Owner acceptance: NOT RECORDED.
- Stage 3 / ADR-006: OPEN.
- Implementation Gate: NOT AUTHORIZED.

Next bounded step: add a rational fixture with more than two directed-pair levels where a later prefix is strictly pruned only after an earlier complete leaf improves the incumbent; run the independent Fraction oracle and exact proof verifier under explicit aggregate caps. Do not change the default relaxation depth until this test passes.
