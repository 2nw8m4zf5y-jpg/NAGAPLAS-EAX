# ADR-006 — Finite Candidate Acceptance Test Register

**Date:** 2026-12-12  
**Status:** candidate specification; NOT FROZEN; all tests NOT EXECUTED against NAGAPLAS production code.  
**Purpose:** finite deterministic oracles linked to candidate requirements and findings. This file is not a claim that tests ran.

| Test ID | Requirement / finding | Input / setup | Expected oracle result | Layer / status |
|---|---|---|---|---|
| SRC-001 | Source provenance | Read manifest and all 19 PART files from one pinned commit | Each file matches manifest path/size/line range; concatenation digest equals source SHA-256 | Source integrity / NOT EXECUTED |
| SRC-002 | Part coverage | Enumerate PART-001…PART-019 | Exactly 19 unique parts, no gaps/duplicates; source lines 1–1649 covered | Source integrity / manifest VERIFIED, recomputation NOT EXECUTED |
| MATH-001 | F-001 / R-08 | Exact rational convex-sector fixture, unequal positive half-thicknesses | Miter parameter lambda=-5/8; universal positive-parameter claim rejected | Exact math oracle / proof in existing source report; no product test |
| MATH-002 | F-002 / R-08 | Substitute the two described perpendicular lines and candidate V_out | Described intersection is N; proposed V_out is not on both lines | Exact algebra / PROVEN by substitution |
| MATH-003 | F-003 / R-08,R-16 | theta=pi-eps/2 and theta=pi+eps/2 for eps>0 | Overlap of STRAIGHT with CONVEX/REFLEX detected | Predicate oracle / PROVEN |
| GEO-001 | S1 / R-08 | Finite half-strip, L>0, hL>0, hR>0 | Every point's radial segment from N remains in the same footprint | Exact geometry property / PROVEN under premises |
| GEO-002 | S2/S3 / R-08 | Two arbitrary directed half-strips with common N and positive two-sided thickness | Angular supports intersect; union interior connected | Exact geometry property / PROVEN under premises |
| GEO-003 | S4 / R-08 | Finite set of common-N half-strips, all L>0 and hL,hR>0 | Exact union has one simple polygonal boundary | Exact geometry theorem / PROVEN under premises |
| GEO-004 | D-01 / R-08 | Opposing rays with one-sided thickness: P0=[0,1]x[0,1], P180=[-1,0]x[-1,0] | Intersection is {N}; two interior components; one simple Jordan boundary is false | Exact counterexample / PROVEN |
| GEO-005 | F-004 | Permute all incident half-edge inputs, IDs fixed | Canonical geometry unchanged; metadata tie-break unchanged | Property test / NOT EXECUTED |
| GEO-006 | R-08 | k=0, k=1, k=2, opposing rays, same-ray duplicate, X/T/L/multi-ray | Each case follows explicit domain/degeneracy policy; no implicit k>=3 assumption | Geometry/topology / NOT EXECUTED |
| GEO-007 | R-08 | B01 internal-chord fixture | Internal chord is absent from exposed union boundary | Exact set oracle / PROVEN by convexity; product test NOT EXECUTED |
| OWN-001 | R-08,R-27 | One wall with two endpoint nodes and finite trims | Neither local junction emits remote wall cap; regular body starts at exact port | Local ownership / NOT EXECUTED |
| OWN-002 | R-08,R-27 | tau_A+tau_B<L | Endpoint intervals and regular body cover edge without gap or positive-length overlap | Exact interval oracle / NOT EXECUTED |
| OWN-003 | R-08,R-27 | tau_A+tau_B=L | Empty regular-body interval; exactly one shared seam identity or selected rejection | Ownership/persistence / OWNER DECISION OPEN |
| OWN-004 | R-08,R-27 | tau_A+tau_B>L | Strict rejection or approved cluster; never clamp silently | Transaction / OWNER DECISION OPEN |
| EPC-001 | R-08 | Exact pairwise footprint/port fixture | Complete closed port is disjoint from every other closed clipped footprint | Exact pairwise oracle / mathematical oracle exists |
| EPC-002 | R-08 | Endpoint-only contact fixture | Reject every endpoint-only contact in candidate v1 | Ownership / OWNER DECISION OPEN |
| EPC-003 | R-08 | Foreign arrangement vertex on port relative interior | Clause 2 rejects unless primitive inventory proves clause-1 implication | Arrangement / NOT EXECUTED |
| EPC-004 | R-08 | Coincident boundary interval on port | Reject or route to approved cluster; never silently expose as full port | Arrangement / NOT EXECUTED |
| EPC-005 | R-08 | Same-direction duplicate rays | Reject same-direction duplicate rays before station solving; no implicit merge | Exact feasibility / PROVEN under assumptions |
| EPC-006 | R-08,R-27 | Reversed endpoint orientation and asymmetric thickness | Exact port equality after hL/hR swap using shared station/interface object | Exact geometry / PROVEN under premises |
| EPC-007 | R-08,R-27 | Fast sufficient station test fails but a valid endpoint-owned solution exists | Invoke complete active-piece solver; fast-path failure alone must never report infeasible | Solver integration / NOT EXECUTED |
| EPC-008 | R-08,R-27 | Exact rational sweep of f_ij(tau_j) | Monotonicity and piecewise-linear breakpoints agree with exact oracle | Solver math / NOT EXECUTED |
| EPC-009 | R-08,R-27 | Short-wall boundary tau_A+tau_B=L and overrun >L | Exactly one shared seam identity and empty regular body for equality; atomic rejection for overrun | Owner semantics / OPEN |
| EPC-010 | R-08,R-27 | Exact active-piece enumeration with multiple feasible station vectors | Maximize common positive slack, then minimize total trim, then lexicographically select by stable half-edge ID; if complete piece coverage is not certified, return NOT CERTIFIED | Solver determinism / NOT EXECUTED |
| SAT-001 | R-08,R-28 | Convex quadrilateral vs segment, adversarial orientation | All four edge normals plus segment normal evaluated | SAT oracle / PROVEN axis-set theorem; implementation NOT EXECUTED |
| SAT-002 | R-08,R-28 | Exact exported vertices and requested d_phys | CERTIFIED only if one outward lower gap >= upward d_phys*norm_hi; equality accepted; else NOT CERTIFIED | Interval oracle / NOT EXECUTED |
| SAT-003 | R-08,R-28 | Invalid/non-convex/collapsed exported quadrilateral | INVALID_INPUT or NOT CERTIFIED; never reconstruct ideal primitive silently | Validation / NOT EXECUTED |
| NUM-001 | R-24 | -0.0 and +0.0 | Numeric equality treats them as equal; canonical serialization uses one zero representation | Numeric policy / candidate |
| NUM-002 | R-24 | NaN, +Inf, -Inf in any geometric field | Reject before geometry/ordering/serialization | Input validation / NOT EXECUTED |
| NUM-003 | R-08 | Extreme finite dx,dy where naive squares overflow/underflow | Scaled norm or deterministic rejection; no false finite norm | Numerical / NOT EXECUTED |
| NUM-004 | R-08 | Outward interval product/add/square/div/sqrt with exact dyadic oracle | Every returned interval contains exact result; zero-containing divisor returns NOT CERTIFIED | Interval arithmetic / NOT EXECUTED |
| NUM-005 | R-08 | TwoSum over stated |a|,|b|<=2^1020 domain and exact rational oracle | Exact x+y=s+e; all intermediates finite under stated RNE/gradual-underflow/no-reassociation assumptions | Math oracle / conditional theorem; product test NOT EXECUTED |
| NUM-006 | R-08 | IntervalAdd at exact sum, positive residual, negative residual, zero and subnormal boundaries | Lower uses nextDown only for e<0; upper uses nextUp only for e>0; containment holds | Exact interval oracle / conditional on TwoSum |
| NUM-007 | R-08 | [M,M]+[M,M] then feed result to another M-bounded call | First result [2M,2M] is finite; second consumer rejected by runtime guard before TwoSum | Composition / PROVEN counterexample |
| NUM-008 | R-08 | Cancellation [M,M]+[-M,-M] then next call | Static coarse bound may exceed M; runtime guard accepts actual [0,0] if within domain | Composition / candidate |
| NUM-009 | R-08 | Terminal result >M not consumed by another TwoSum | Apply terminal certificate policy, not downstream input guard | Range policy / OWNER DECISION OPEN |
| NUM-010 | R-08 | Compiler/runtime on each supported ABI | Verify RNE, gradual underflow, no FTZ/DAZ, no unsafe reassociation/FMA, exact operation graph and test output | Platform conformance / NOT EXECUTED |
| TX-001 | R-19 | Inject failure at each transaction phase | Geometry/topology/trim/index/revision/Undo unchanged | Transaction / NOT EXECUTED |
| TX-002 | R-17 | Reapply operation yielding same canonical state | No revision increment and no Undo entry | Semantic no-op / OWNER DEFINITION OPEN |
| TX-003 | R-20 | Edit, Cancel, Undo, Redo | Canonical state returns exactly to expected snapshots | Transaction / NOT EXECUTED |
| TX-004 | R-21,R-22 | Change model revision during preview | Abort stale preview/commit, rebuild index on current revision, require fresh preview | Integration / OWNER POLICY OPEN |
| PERSIST-001 | R-13,R-15,R-23 | Save/reopen preserves detach and pin as canonical state, IDs and topology | Declared canonical state preserved | Persistence / OWNER POLICY OPEN |
| PERSIST-002 | R-23 | Strict import and Recovery import with malformed topology | Strict import rejects invalid topology; Recovery import preserves salvageable data only in explicit non-valid recovery state | Persistence / OWNER POLICY OPEN |
| SNAP-001 | R-11,R-25,R-26 | Equal snap candidates, rotated view, zoom and non-uniform transform | OSNAP > ORTHO > GRID; stable candidate-ID tie-break; screen-space radius/hysteresis thresholds remain owner parameters | UI/OSNAP / OWNER POLICY OPEN |
| OPEN-001 | R-28 | Attachment point outside opening but full trim zone intersects opening | Full protected physical interval test rejects conflict | Geometry / mathematical counterexample; implementation NOT EXECUTED |
| PERF-001 | R-29 | Benchmark fixed approved dataset/environment | Compare to owner-approved latency/memory budgets | Performance / BLOCKED: Appendix E missing and targets unapproved |

| EPC-011 | R-08,R-27 | Empty eligible-pair set: k=0 and singleton eligible component k=1 | Bypass EPC slack optimization; no unbounded delta, no false infeasibility, and no trim station invented by EPC; defer station/cap behavior to R-10/R-27 | Solver boundary / NOT EXECUTED |
| EPC-012 | R-08,R-27 | Exact coupled system with (a) certified optimum delta*=0, (b) proved empty closed relaxation, and (c) unresolved active-piece/comparison coverage | (a) and (b) return INFEASIBLE for the sufficient isolated-port system; (c) returns NOT CERTIFIED; never conflate proof of infeasibility with inability to certify | Solver result taxonomy / NOT EXECUTED |

| EPC-013 | R-08,R-27 | Exact active-piece generation for one rational pair over [0,L_j] | Enumerate at most 15 candidate vertices; candidate intervals plus objective crossings cover the domain; exact breakpoint agreement; otherwise NOT CERTIFIED | Pairwise solver oracle / REFERENCE PASS; algebraic backend OPEN |
| EPC-014 | R-08,R-27 | Deterministic rational differential sweep against independent polygon clipping | 500 fixtures and at least 3,000 exact station comparisons agree; monotonicity preserved | Exact reference oracle / 500 fixtures, 4,436 comparisons PASS; production NOT EXECUTED |
| EPC-015 | R-08,R-27 | Same-direction, opposite-direction, perpendicular, near-parallel and near-antiparallel exact direction cases | Exact zero-determinant handling; no small-sine division; exact expected thresholds | Pairwise solver oracle / REFERENCE PASS |
| EPC-016 | R-08,R-27 | Separate pair participants I_P from edge-coupled endpoint stations I_E, including isolated/unpaired endpoints | No EPC slack row imposed on nonparticipants; P empty bypass; paired stations positive via f_ij>=0 | Pair/edge index scope / Rev 2.3 clarification; input boundary refined by EPC-018 |
| EPC-017 | R-08,R-27,R-29 | Exhaustive multi-pair piece assignments with exact/certified LP primal/dual evidence and unresolved algebraic comparisons | Certified delta*>0 => FEASIBLE; exhaustive certified delta*=0/empty => STRICT_SUFFICIENT_SYSTEM_INFEASIBLE; unresolved or interrupted => NOT CERTIFIED | Small exact rational reference solver VERIFIED / 17 tests PASS; production/certified solver NOT IMPLEMENTED |
| EPC-018 | R-10,R-27 | Nonparticipant station u in I_E\\I_P is missing, fixed exactly, or supplied as an approved admissible set; antiparallel pair f_ij=0 with unit edge ownership | Missing input => NOT CERTIFIED / EPC_NONPARTICIPANT_STATION_INPUT_MISSING; fixed u=3/4 gives delta*=1/4; free-u comparison gives delta*=1 and is not an admissible default | Exact rational scope counterexample / 4 tests PASS; production NOT EXECUTED |
| EPC-019 | R-08,R-10,R-27,R-29 | Exact rational coupled reference solver with I_P decision variables, fixed I_N inputs, reverse-pair completeness, full Cartesian piece assignments, vertex enumeration, lexicographic objective and explicit search caps | Positive exact delta => FEASIBLE; exhaustive zero/no-positive slack => STRICT_SUFFICIENT_SYSTEM_INFEASIBLE; base edge violation => INFEASIBLE; missing/invalid/cap => NOT CERTIFIED; P empty => bypass | Research reference solver / 17 tests PASS; production NOT EXECUTED |

## Execution summary

- Mathematical proofs/counterexamples: limited to the exact claims explicitly marked PROVEN in the candidate and source notes.
- Proposed finite test register: NOT FROZEN.
- NAGAPLAS production tests: NOT EXECUTED.
- Native/Kotlin parity: NOT EXECUTED.
- Compiler/ABI conformance: NOT EXECUTED.
- No test result in this table is represented as a product PASS.

| EPC-020 | R-08,R-27 | Valid pair-participant station ID is exactly `__delta__`; old implementation treated that identifier as the internal slack sentinel | Station identifier remains an ordinary opaque key; exact result is FEASIBLE with delta*=1/4 and the named station value is 1/4; no alias with internal slack coordinate | Exact rational coupled solver regression / 1 test PASS; production NOT EXECUTED |

| EPC-021 | ADR006-CANDIDATE-3.5.8.4 / EPC-SOLVER-07 | Two-station exact rational LP with integer interval-row coefficients; deterministic 100-fixture sweep | All Gaussian elimination outputs remain Fraction; exact optimum and lexicographic station vector match independent Cramer's-rule vertex enumeration; no binary float leakage | Exact rational coupled solver / 2 regression methods PASS (one 100-fixture oracle); production NOT EXECUTED |

| EPC-022 | ADR006-CANDIDATE-3.5.8.4 / EPC-SOLVER-07 | Three pair-participant stations, six directed pair inequalities, exact rational four-variable LP; five deterministic fixtures | Coupled solver optimum and lexicographic station vector match independent 4x4 Cramer's-rule vertex enumeration; all Fraction types remain exact | Exact rational coupled solver / 1 test method PASS (5 fixtures); production NOT EXECUTED |


| EPC-023 | R-08,R-27 / ADR006-CANDIDATE-3.5.8.4 and §3.5.11 | Bounded exact-rational multi-pair LP with a finite Cartesian product of active-piece assignments | Every assignment is covered by exactly one certificate record; feasible assignments have primal/dual witnesses (Ax<=b, y>=0, A^T y=c, b^T y=c^T x); infeasible assignments have Farkas witnesses (z>=0, A^T z=0, b^T z=-1); independent verifier reconstructs each LP; cap exhaustion returns NOT CERTIFIED | Research certificate bundle / CI-VERIFIED on commit d1794fc33e3d30a34ea45002b0ff4cad972a12be, run 49117496753 (286 tests PASS; six certificate methods PASS); secondary lexicographic objective certificates and production NOT EXECUTED |


| EPC-024 | R-08,R-24 / ADR006-CANDIDATE-3.5.7 and §3.5.12 | Two finite binary64 endpoint vectors interpreted as exact dyadic inputs; exact pair-local normalized direction coefficients | Endpoint subtraction precedes normalization; c²+sigma²=1 exactly; Q(sqrt(D)) arithmetic and sign are exact; rational-square D collapses; non-finite, boolean and zero-length inputs reject; mixed fields are not silently combined | Pair-local algebraic reference primitive and end-to-end single-pair active-piece path / CI-VERIFIED on commit a80739d3bcee9520a571f51437a062f873a44bc7, run 49120049880 (317 tests PASS; eight active-piece integration methods PASS); multi-pair coupled LP NOT EXECUTED |
| EPC-025 | ADR006-CANDIDATE-3.5.12 | At least two independent quadratic radicands in one coupled LP expression | Exact compositum representation, equality and sign decisions; no false equality from overlapping isolating intervals; resource cap returns NOT CERTIFIED | Multiquadratic compositum arithmetic/sign prototype / CI-VERIFIED on commit 9edf235be34d601537f68605d826c9625de7dd56, run 49119236543 (308 tests PASS; 11 dedicated methods PASS); integration into coupled LP NOT EXECUTED |
| EPC-026 | ADR006-CANDIDATE-3.5.12 / EPC-017 | Partial active-piece assignment tree with omitted unassigned pair constraints | Every relaxation is a proven superset; every prune has a dual/Farkas witness; equal primary bound retains branch unless secondary bounds prove safe; tree verifier proves complete choice coverage; cap returns NOT CERTIFIED | Safe branch-and-bound / PROPOSED; NOT IMPLEMENTED |
| EPC-027 | ADR006-CANDIDATE-3.5.12 / EPC-017 | Bounded multi-pair algebraic LP and complete branch certificate | Exact algebraic primal/dual/Farkas proof objects; independent verifier checks field embeddings, constraints, objective, search-tree coverage and deterministic secondary objectives | Coupled algebraic certificate / PROPOSED; NOT IMPLEMENTED |

| EPC-028 | R-08,R-24 / ADR006-CANDIDATE-3.5.12 | Two exact binary64 endpoint directions, rational half-thicknesses, and a finite station domain | Exact endpoint subtraction and normalization; common multiquadratic field; active affine pieces cover the full closed station interval; adjacent pieces are continuous; rational-field parity; sample-point maxima agree; mixed-field/non-unit/float-width inputs reject | Pairwise algebraic active-piece integration / CI-VERIFIED on commit a80739d3bcee9520a571f51437a062f873a44bc7, run 49120049880 (317 tests PASS; eight dedicated methods PASS); coupled multi-pair integration NOT EXECUTED |

| EPC-029 | R-08,R-24 / ADR006-CANDIDATE-3.5.12 | At least two unordered directed pairs with independent and dependent square-class radicands | One deterministic shared field covers all directed pairs; both directions are present; reverse cosine/cross-sign and per-edge half-thickness ownership are consistent; duplicate/missing pair, width mismatch, float input and degree cap fail closed | Shared multiquadratic pair-set builder / CI-VERIFIED on commit ecbb60b1d5e468e4c41f42fe58a5703da5531c92, run 49121392910 (325 tests PASS; eight dedicated methods PASS); coupled LP NOT EXECUTED |
