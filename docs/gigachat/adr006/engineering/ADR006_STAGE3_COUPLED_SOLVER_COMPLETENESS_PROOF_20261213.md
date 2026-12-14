# ADR-006 Stage 3 — Coupled Solver Completeness and Boundedness Proof

**Date:** 2026-12-13  
**Mode:** Exact-rational mathematical proof and reference-solver verification  
**Status:** PROVEN under the premises below; independent five-variable CI test pending  
**Scope:** finite multi-pair active-piece/disjunctive LP used by the Stage 3 research solver  
**Source implementation:** .github/scripts/adr006_epc_coupled_reference_solver.py  
**Source commit before this proof:** ef31c04ec20f7e0e53793050a87bf2de56fb18f5

## 1. Claim and explicit premises

Let S be the finite set of participant station IDs and P the finite, nonempty set of directed eligible pairs. Each pair p=(i,j) has an exact piecewise-affine function f_p defined on the closed interval [0,L_j]. Its supplied representation is a finite collection of closed intervals [l_pk,u_pk] and affine formulas a_pk+b_pk*x satisfying:

1. the intervals cover [0,L_j] without gaps or overlaps in their ordered interiors;
2. adjacent formulas agree at every shared endpoint;
3. each interval is contained in [0,L_j];
4. every affine value is nonnegative on its interval;
5. the slopes are nonnegative;
6. every coefficient and endpoint is an exact rational number.

Every unordered eligible pair is represented in both directed orientations. Every participant station belongs to exactly one physical edge in the supplied edge-ownership domain. Each physical edge has a finite positive rational length. Every nonparticipant endpoint station has an exact fixed nonnegative rational value. The edge constraints are the endpoint ownership inequalities.

These are premises of the research model. This proof does not establish that R-10 or R-27 generates those station values, that the supplied pairwise pieces are correct for algebraic/binary64 directions, or that production geometry conforms.

## 2. Boundedness of every assignment LP

The decision variables are the participant stations tau_i for i in S and the common slack delta.

The base constraints include tau_i >= 0 and delta >= 0. For an edge with two participant endpoints i and k, ownership gives tau_i+tau_k <= L_e. Since tau_k >= 0, tau_i <= L_e; the same argument bounds tau_k.

For an edge with participant endpoint i and fixed nonparticipant endpoint u, ownership gives tau_i+u <= L_e. Since u >= 0, tau_i <= L_e-u <= L_e. Thus every participant station is bounded above by a finite edge length.

For every participant i, the solver also includes delta <= tau_i. Therefore delta is bounded above by every finite participant station bound. The feasible region of each piece assignment is consequently closed and bounded. It is a compact rational polytope, possibly lower-dimensional or empty.

If a fixed nonparticipant pair already exceeds its edge length, the base system is immediately infeasible. If a required nonparticipant value is absent, the input is NOT CERTIFIED rather than silently optimized or replaced with zero.

## 3. Finite piece assignments exactly cover the original feasible set

For each directed pair p, let K_p be its finite set of affine pieces. The solver enumerates the Cartesian product:

A = product over p in P of K_p.

For an assignment alpha in A, the corresponding LP adds, for each p=(i,j), the selected piece-domain bounds

l_p <= tau_j <= u_p

and the affine slack inequality

tau_i >= a_p + b_p*tau_j + delta.

The base station nonnegativity, delta nonnegativity and physical edge-ownership constraints are shared by every assignment.

**Coverage direction.** Take any point satisfying the original piecewise-affine system. For every p, its coordinate tau_j belongs to at least one closed interval in K_p because the intervals cover [0,L_j]. Select one such interval independently for every directed pair. The resulting Cartesian assignment contains the point and its LP inequalities are exactly the original pair inequalities evaluated on those selected pieces. At a breakpoint, either or both adjacent pieces may contain the point; duplicate coverage does not remove it.

**Soundness direction.** Any point in an assignment LP satisfies the selected interval condition for every p. On that interval the selected affine formula equals f_p by the piece-cover contract. Hence every assignment-LP slack inequality is an original pairwise slack inequality.

Therefore the original closed feasible set is exactly the finite union of the assignment LP feasible sets. No feasible point is omitted by the Cartesian enumeration, and no assignment introduces a point outside the original piecewise-affine system.

## 4. Vertex enumeration captures the global maximum

For a fixed assignment alpha, the objective delta is linear over its compact polytope. If that polytope is nonempty, a maximum exists and at least one maximizing vertex exists.

In n-dimensional space, the active constraint normals at any vertex of a polytope span the full n-dimensional space. Thus some n active constraints form a nonsingular square system whose intersection is that vertex. Enumerating every n-constraint subset, solving every nonsingular exact-rational system, and retaining the points satisfying all inequalities enumerates every vertex. Singular bases are correctly skipped; redundant and duplicate bases may generate repeated vertices but cannot remove a vertex.

The global feasible set is a finite union of assignment polytopes. Its maximum delta is the maximum of the finitely many per-assignment maxima. Since every nonempty assignment polytope has a maximizing vertex, the maximum over all enumerated vertices equals the global maximum over the original piecewise-affine feasible set.

The implementation's search caps do not weaken this theorem: if the assignment or basis count exceeds the configured cap, the implementation returns NOT CERTIFIED. It does not report infeasibility from an incomplete enumeration.

## 5. Lexicographic objective is also captured by vertices

After maximizing delta, the candidate objective minimizes the sum of participant stations, then lexicographically minimizes the participant station vector in sorted stable-ID order.

For any fixed assignment polytope, first maximize delta. The maximizers form a nonempty compact face. Within that face, minimize the total station sum; its minimizers form another nonempty compact face. Continue by minimizing each station coordinate in the specified order. Each step optimizes a linear function over a nonempty compact polytope, so the resulting nested optimal face remains nonempty and compact.

Every nonempty compact polytope has a vertex. A vertex of a face is also a vertex of the containing polytope. Therefore at least one vertex of the original assignment polytope attains the complete lexicographic optimum. Enumerating all vertices and comparing the tuple

(delta, -sum(tau), -tau_1, ..., -tau_n)

in lexicographically descending order therefore captures the required lexicographic optimum. The final assignment-index tie-break is only a deterministic selection among otherwise equal objective tuples; it does not change delta or station values.

Taking the best vertex over all assignments yields the global lexicographic optimum over the finite union.

## 6. Strict feasibility and result classification

For finite nonempty P, the strict sufficient system requires

tau_i > f_p(tau_j) for every p=(i,j).

If all these finitely many inequalities hold at a point, their finite set of positive slacks has a positive minimum. Choosing delta equal to that minimum satisfies the closed common-slack relaxation with delta>0. Conversely, any point satisfying the closed relaxation with delta>0 satisfies every strict inequality.

Thus strict feasibility is equivalent to the existence of a feasible common slack delta>0. Because the feasible set is compact and the maximum is attained:

- a certified maximum delta>0 means FEASIBLE for this sufficient EPC construction;
- a certified maximum delta=0 means STRICT SUFFICIENT SYSTEM INFEASIBLE;
- a certified empty closed relaxation means STRICT SUFFICIENT SYSTEM INFEASIBLE;
- missing inputs, invalid piece coverage, non-exact values, unresolved assumptions or search-cap exhaustion mean NOT CERTIFIED.

This is not a proof that every possible alternative junction construction is geometrically impossible. It classifies only the selected sufficient isolated-port system. The empty-pair case is excluded and must use the separately defined bypass.

## 7. Independent higher-dimensional regression

The companion test test_adr006_epc_four_station_oracle.py constructs a four-participant chain with six directed affine pair constraints. Its LP has five variables: four participant stations and delta.

The independent oracle enumerates five-constraint bases and solves them by a 5x5 determinant/Cramer's rule implementation. It does not call the research solver's Gaussian elimination or vertex enumerator. It independently checks all 19 nonredundant rational inequalities, compares the maximum delta and both lexicographic station objectives, and repeats the solver call after permuting pair, edge and external-map input order.

For this fixture, the research solver considers at most C(31,5)=169,911 candidate bases for its assignment LP. The independent oracle checks C(19,5)=11,628 candidate bases. The piece-domain bounds omitted from the independent system are redundant because the station nonnegativity and fixed-external edge bounds already imply 0 <= tau_i <= 1.

The test is included in unittest discovery and passed in GitHub Actions run 49079645446 on exact commit 21b1831712347445a44b13c1166e1907a3f94c4f. The validate job completed SUCCESS; the new test method is present in the log with result ok; the complete suite ran 238 tests and ended OK.

## 8. Proof boundary and remaining obligations

This proof establishes completeness of the finite exact-rational reference enumeration under the listed premises. It does not establish:

- correctness of the physical footprint or pairwise collision model against owner-approved product semantics;
- completeness of R-10/R-27 station generation or admissible-set semantics;
- correctness of the pairwise active-piece construction outside its exact rational unit-pair domain;
- an exact algebraic-number or certified binary64 direction backend;
- production-scale/target-independent primal/dual certificates. A bounded exact-rational research certificate bundle and independent verifier are now specified in §3.5.11 and ADR006_STAGE3_COUPLED_LP_CERTIFICATES_20261213.md; they certify the primary maximum slack, not the secondary lexicographic objectives;
- a production-scale branch-and-bound strategy or acceptable performance budget;
- local arrangement, emitted ports, exported geometry, Native/Kotlin parity, target ABI behavior or production acceptance.

**Disposition:** the finite rational coupled-reference algorithm is PROVEN complete under the explicit premises above. Its new four-station independent test is pending CI. Stage 3 remains OPEN; ADR-006 remains OPEN; Implementation Gate remains NOT AUTHORIZED.


## 9. CI execution record

- Workflow run: 49079645446.
- Exact head SHA: 21b1831712347445a44b13c1166e1907a3f94c4f.
- Validation job: 150971509195, conclusion SUCCESS.
- Python syntax-validation step: SUCCESS.
- Complete unittest step: SUCCESS; 238 tests ran in 25.006 seconds; terminal summary OK.
- New method: test_four_station_chain_matches_independent_five_variable_oracle_and_permutation ... ok.
- The successful test step establishes process exit code 0. The connector exposes a combined job log, not a separately captured stderr stream.
- Analyze job: SKIPPED by pull_request workflow policy; no GigaChat audit was run by this CI event.

The four-station regression is CI-VERIFIED on the exact commit above. This does not close Stage 3, resolve R-10/R-27 station semantics, or establish production conformance.


## 10. Primary-objective primal/dual and Farkas proof objects

The research solver now emits a JSON-safe certificate record for every finite active-piece assignment. Feasible assignment records are verified against primal feasibility, nonnegative dual multipliers, A^T y=c, and equality of primal and dual objective values. Infeasible assignment records are verified against nonnegative Farkas multipliers, A^T z=0, and b^T z=-1.

The separate verifier reconstructs each assignment LP from the raw exact-rational input model. It does not import the coupled solver, certificate generator, or their linear algebra. The proof-object schema and exact identities are documented in ADR006_STAGE3_COUPLED_LP_CERTIFICATES_20261213.md.

Exact CI: run 49117496753, head d1794fc33e3d30a34ea45002b0ff4cad972a12be, validate SUCCESS, 286 tests in 34.554 seconds, all six certificate tests PASS. The analyze job was skipped by pull_request policy.

This extends the primary maximum-slack evidence only. Secondary lexicographic objective dual certificates, algebraic/binary64 coefficients and production-scale proof objects remain open.
