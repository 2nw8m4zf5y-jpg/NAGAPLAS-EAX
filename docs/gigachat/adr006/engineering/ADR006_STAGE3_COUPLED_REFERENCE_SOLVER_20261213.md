# ADR-006 Stage 3 — Exact rational coupled EPC reference solver

**Date:** 2026-12-13  
**Status:** VERIFIED AS A SMALL-INSTANCE RESEARCH ORACLE  
**Candidate baseline:** Rev 2.5  
**Scope:** Finite multi-pair active-piece assignments with fixed exact-rational nonparticipant station inputs. No production implementation.

## 1. Purpose and input contract

The reference solver consumes:
- a finite set of directed eligible pairs, with both orientations present;
- a closed active-piece list for every directed pair;
- physical edge endpoint station IDs and exact positive edge lengths;
- exact fixed values for every nonparticipant station in I_N = I_E minus I_P.

Decision variables are only the pair-participant stations I_P and the common slack delta. Fixed I_N values are substituted into edge-ownership inequalities. Missing values, unexpected external values, float coefficients, invalid piece covers, missing reverse pairs, or exhausted search caps return NOT CERTIFIED. An empty pair set bypasses the optimizer.

## 2. Exact finite LP construction

For each complete Cartesian-product assignment of one closed affine piece to every directed pair p=(i,j), the solver builds a rational LP:
- nonnegative decision stations tau_i for i in I_P;
- delta >= 0;
- selected piece domain alpha_p <= tau_j <= beta_p;
- pair slack tau_i - a_p*tau_j - b_p >= delta;
- edge ownership constraints, with I_N values substituted as constants.

Each pairwise piece list is validated to cover the full station domain [0,L_j] with adjacent closed intervals, no gaps/overlaps, continuity at shared endpoints, nonnegative values and nonnegative slopes. Both directed orientations are required.

## 3. Why exact vertex enumeration is complete for this bounded reference domain

Every I_P station belongs to exactly one physical edge. Edge ownership and nonnegative endpoint stations bound each decision station above by the edge length (or by the edge length minus its fixed nonparticipant endpoint value). Every pairwise threshold is nonnegative, so each pair inequality implies delta <= tau_i. The solver includes these redundant upper-bound rows explicitly. Thus each assignment LP is a bounded rational polytope.

Every nonempty bounded polyhedron in n-dimensional space has at least one vertex, and every vertex has n linearly independent active constraints. The solver enumerates every n-element subset of the LP inequalities, solves each nonsingular system by exact Fraction Gaussian elimination, and retains every point satisfying all inequalities. Singular subsets are skipped; they cannot be a full-rank vertex basis.

The pairwise piece lists cover their entire domains and every Cartesian-product assignment is enumerated. Therefore the union of assignment polytopes covers the finite rational strict-sufficient system. The global maximum of delta is attained at a vertex of at least one assignment polytope. Exact comparison of all enumerated vertices yields the exact optimum for inputs within the configured search limits.

This is an algorithmic reference proof for the bounded rational model. The implementation does not emit a portable primal/dual certificate or a complete enumeration transcript; that remains a separate production/certification requirement.

## 4. Deterministic objective and result states

The solver applies the candidate lexicographic objective:
1. maximize delta;
2. minimize total pair-participant trim (fixed I_N values are constants);
3. lexicographically minimize the station vector in stable sorted station-ID order;
4. use sorted pair/piece assignment order as a final deterministic internal tie-break.

Result states:
- FEASIBLE: exact maximum delta is positive;
- STRICT_SUFFICIENT_SYSTEM_INFEASIBLE: exhaustive assignments have no feasible vertex or maximum delta is zero;
- INFEASIBLE: fixed nonparticipant inputs alone violate edge ownership;
- NOT CERTIFIED: missing/invalid inputs, invalid piece cover, non-rational values, or search limit exceeded;
- BYPASS_EMPTY_PAIR_SET: no eligible directed pairs exist.

A search cap never becomes an infeasibility result.

## 5. Executed fixtures and results

Seventeen exact-rational coupled-solver tests PASS:
1. empty pair-set bypass;
2. missing nonparticipant input => NOT CERTIFIED;
3. antiparallel pair with fixed external station u=3/4 => delta*=1/4;
4. zero maximum slack => STRICT_SUFFICIENT_SYSTEM_INFEASIBLE;
5. empty I_N requires no external map;
6. fixed nonparticipant stations exceeding edge length => INFEASIBLE;
7. external station exceeding a participant edge => INFEASIBLE;
8. float external input => NOT CERTIFIED;
9. incomplete pairwise piece cover => NOT CERTIFIED;
10. multi-piece Cartesian assignment enumeration;
11. shared three-ray node with six directed pair constraints => exact common delta*=1/2 and all pair-participant stations 3/4;
12. assignment cap => NOT CERTIFIED;
13. vertex-combination cap => NOT CERTIFIED.

The multi-piece fixture enumerates 6 assignments, finds 4 feasible assignment polytopes and 12 feasible vertices; its exact maximum is delta*=592267/745200. The shared three-ray fixture exercises coupled constraints across multiple pairs rather than isolated pair checks.

The full Stage 3 reference suite (pairwise oracle + nonparticipant scope + coupled solver) contains 22 tests and passes locally. Python syntax compilation passes. Exact stdout/stderr, exit codes and SHA-256 values are preserved in:
- ADR006_STAGE3_COUPLED_REFERENCE_SOLVER_TEST_LOG_20261213.txt
- ADR006_STAGE3_EPC_FULL_REFERENCE_SUITE_TEST_LOG_20261213.txt

## 6. Limitations and non-claims

- Exact Python Fraction inputs only; no normalized binary64/algebraic direction support.
- Opaque station IDs are not reserved strings. The internal slack coordinate is represented by a separate indexed coefficient, not a string sentinel.
- The solver consumes pairwise pieces; it does not independently prove their active-envelope construction. That is the responsibility of the pairwise oracle and proof dossier.
- Search is combinatorial. Assignment and vertex-combination caps deliberately return NOT CERTIFIED.
- A research JSON-safe primary-objective certificate bundle and separate exact verifier are now implemented; see ADR006_STAGE3_COUPLED_LP_CERTIFICATES_20261213.md. Production-scale certificates, algebraic coefficients, and secondary lexicographic-objective dual witnesses remain outside this artifact.
- No safe branch-and-bound, performance budget, arrangement/port output, geometry mutation, persistence, Android/Native integration or Kotlin parity.
- R-10/R-27 still do not provide the general exact values/admissible-set semantics for I_N. The solver only accepts fixed rational inputs and refuses missing/float values.
- This research solver does not close Stage 3 or ADR-006.

## 7. Disposition

- Pairwise active-piece construction: PROVEN under stated exact premises.
- Rational pairwise oracle: VERIFIED in tested rational domain.
- Coupled rational reference solver: VERIFIED for finite small rational fixtures.
- Production coupled solver and exact algebraic backend: NOT IMPLEMENTED / NOT VERIFIED. Research primary-slack primal/dual/Farkas bundle: IMPLEMENTED; exact-commit CI PENDING.
- R-10/R-27 nonparticipant station generation: UNDERSPECIFIED / OWNER INPUT REQUIRED.
- GigaChat independent mathematical acceptance: NOT ACCEPTED.
- Independent Auditor acceptance: NOT CONDUCTED.
- Owner acceptance: NOT PERFORMED.
- Implementation Gate: NOT AUTHORIZED.


## 8. GitHub Actions verification

The corrected source and EPC-020 regression were checked on the exact branch commit `b513622d62e314e2fbdfc105b93637c8a5652ca5`.

- Workflow: NAGAPLAS EAX GigaChat Issue Runner, run `49076229169`.
- `validate`: SUCCESS.
- Python syntax validation: SUCCESS.
- Complete EAX regression suite: 234 tests, all PASS; the log explicitly contains `test_station_id_cannot_collide_with_internal_delta_slot`.
- `analyze`: SKIPPED because this was a pull_request event; this run is CI verification, not a GigaChat audit.
- The separate owner-triggered GigaChat contract audit is tracked by Issue #91 and run `49076249067`; its result is not yet available at this record.

CI success establishes only the configured checks on the exact commit above. It does not establish production solver correctness, independent mathematical acceptance, owner acceptance, or ADR-006 closure.


## 9. Exact-rational arithmetic correction

The pre-fix solver could perform Python integer true division during Gaussian elimination because the augmented matrix copied integer constraint coefficients unchanged. This was corrected in commit `8ba32e2b6324240a791984710aa834d37492ed1b` by normalizing every matrix coefficient and RHS value through `_fraction` before pivot division.

Exact regression: participants a,b; unit edges; fixed external stations u=0, v=3/4; f_ab(x)=x/2 and f_ba(x)=3x/4. The exact optimum is a=3/14, b=1/4, delta=5/56. The old code returned STRICT_SUFFICIENT_SYSTEM_INFEASIBLE with delta=0. The new EPC-021 regression passes.

An independent Cramer's-rule vertex enumerator (not using the solver's Gaussian elimination or vertex enumeration functions) was compared on 100 deterministic rational two-station fixtures. All 100 optima and lexicographic station vectors matched the corrected research solver.

Local mounted-copy verification: coupled solver 17 test methods PASS; full Stage 3 reference suite 25 tests PASS; Python syntax compilation PASS. The exact branch source/test SHA-256 values are in the Rev 2.6.2 snapshot. GitHub Actions on the exact code commit is recorded below.


## 10. GitHub Actions verification of exact-rational correction

- Code/test/snapshot commit: `8ba32e2b6324240a791984710aa834d37492ed1b`.
- GitHub Actions run `49077134099`: SUCCESS.
- `validate`: SUCCESS; Python syntax validation PASS; complete EAX regression suite: **236 tests PASS**.
- `analyze`: skipped for pull_request events by design.
- The CI run is bound to the exact code commit above. It is not a GigaChat independent audit and does not establish production solver conformance or ADR-006 closure.


## 11. Current PR-head CI confirmation

The documentation/roadmap commit `657f8208a004a0548d14a598feac5bf8c1fd878b` was also checked by GitHub Actions run `49077230585`: SUCCESS, 236 EAX regression tests PASS, including EPC-020 and EPC-021. The analysis job was skipped for the pull_request event. The current PR head is therefore CI-VERIFIED; this does not change the independent audit or implementation-gate status.


## 12. Independent three-station coupled-LP oracle

A second independent Cramer's-rule oracle was added for a four-variable LP with three pair-participant stations and all six directed pair constraints. Five deterministic rational fixtures are checked against the coupled reference solver. The oracle independently enumerates 4-constraint bases, solves them by a 4x4 determinant/Cramer's rule, checks every inequality, and compares the lexicographic objective. It does not call the production solver's Gaussian elimination or vertex enumeration.

Local result: 5 three-station fixtures PASS; coupled solver 17 test methods PASS; full Stage 3 reference suite 26 tests PASS. GitHub Actions for the test-snapshot update is pending.


## 13. Current PR-head CI verification of EPC-022

- Current PR head commit: `30d5013f53ca2238e1697aedc744d9460a23cdfa`.
- GitHub Actions run: `49077884157`; validation job `150965989183`.
- Result: SUCCESS; Python syntax validation PASS; complete EAX regression suite **237 tests PASS**.
- The CI log explicitly includes both `test_random_two_station_lp_matches_independent_cramers_oracle` and `test_random_three_station_lp_matches_independent_cramers_oracle`.
- `analyze` was skipped by design for pull_request events.
- This verifies the current code/test/docs PR head under configured CI; it does not constitute an independent GigaChat mathematical audit, production readiness, or ADR-006 closure.


### EPC-SOLVER-15 — finite multi-pair completeness proof and four-station oracle

A formal proof now establishes boundedness, exact finite-union coverage by the Cartesian product of closed pairwise affine pieces, vertex-enumeration completeness, and capture of the full lexicographic optimum. The proof is limited to exact-rational inputs, complete continuous piece covers, finite directed pair sets, fixed nonparticipant station values, and the declared edge-ownership constraints.

A new independent test uses four participant stations, six directed pair inequalities and a five-variable LP. Its oracle enumerates 5x5 bases using determinants/Cramer's rule, checks the rational inequalities independently, compares the exact lexicographic optimum, and repeats the solver with permuted input order. It does not call the solver's Gaussian elimination or vertex enumeration.

Proof artifact: ADR006_STAGE3_COUPLED_SOLVER_COMPLETENESS_PROOF_20261213.md. Test artifact: .github/scripts/test_adr006_epc_four_station_oracle.py.

The mathematical proof is PROVEN under its stated premises. The four-station oracle is CI-VERIFIED by run 49079645446. The separate primary-slack primal/dual/Farkas certificate bundle is CI-VERIFIED by run 49117496753 on commit d1794fc33e3d30a34ea45002b0ff4cad972a12be (286 tests PASS; six certificate tests PASS). Production-scale certificates, secondary-objective dual witnesses, R-10/R-27 station-generation semantics, algebraic/binary64 coefficients, production solver and production acceptance remain OPEN. Stage 3 remains OPEN; Implementation Gate NOT AUTHORIZED.


### EPC-SOLVER-16 — four-station oracle CI verification

GitHub Actions run 49079645446 on exact commit 21b1831712347445a44b13c1166e1907a3f94c4f completed SUCCESS. Validation job 150971509195 passed. The Python syntax-validation step passed. The complete regression suite ran 238 tests in 25.006 seconds and ended OK. The log explicitly records:

test_four_station_chain_matches_independent_five_variable_oracle_and_permutation ... ok

The analysis job was skipped by pull_request policy. This is CI verification, not a GigaChat independent audit. The four-station exact oracle is CI-VERIFIED; Stage 3 remains OPEN and Implementation Gate remains NOT AUTHORIZED.


### EPC-SOLVER-17 — exact primal/dual and Farkas certificate verification

The coupled reference solver now emits one proof record for every Cartesian-product active-piece assignment. Feasible assignment records contain a primal point and dual multipliers; infeasible assignment records contain normalized Farkas multipliers. The independent verifier reconstructs each LP from raw pairwise pieces, edge ownership and fixed nonparticipant inputs and verifies the full assignment set.

The first CI run (49117293556, commit 43e72db8834f6a6b5b88eadbead4571d4d6ad911) exposed a verifier decoding defect; four new verification tests failed. The verifier was corrected without weakening assertions. Run 49117496753 on exact commit d1794fc33e3d30a34ea45002b0ff4cad972a12be completed SUCCESS: all 286 tests passed in 34.554 seconds, including all six certificate-specific methods. The analyze job was skipped by pull_request policy.

This certificate version proves the primary maximum common slack over the finite rational assignment union. It does not emit separate dual certificates for secondary minimum-total-trim or stable-ID lexicographic selection. Stage 3 remains OPEN; Implementation Gate NOT AUTHORIZED.
