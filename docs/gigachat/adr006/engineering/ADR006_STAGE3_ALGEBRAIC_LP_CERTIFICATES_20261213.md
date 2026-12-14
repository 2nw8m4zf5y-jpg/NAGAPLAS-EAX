# ADR-006 Stage 3 — Multiquadratic coupled-LP algebraic proof objects

**Date:** 2026-12-13  
**Status:** IMPLEMENTED / EXACT-HEAD CI-VERIFIED  
**Roadmap:** Stage 3, immediate action 9; EPC-031  
**Implementation commit:** a40e3d2cdb15ea5e1c8ce956c2b7b4401febaea6  
**CI:** workflow run 49144652133, validate SUCCESS, 343 tests in 76.472 seconds, terminal result OK  
**Scope:** primary maximum common-slack objective over a finite Cartesian product of multiquadratic active-piece assignments.  
**Explicit non-claims:** secondary-objective optimality certificates, branch-and-bound, production geometry, Native/Kotlin parity, target ABI conformance, independent audit, owner acceptance and Stage 3 closure.

## 1. Objective

The previous algebraic coupled-LP reference path assembled exact constraints and enumerated vertices over a shared multiquadratic field, but it correctly returned NOT CERTIFIED: a candidate vertex is not an optimality proof, and an assignment with no enumerated vertex is not an infeasibility proof.

This implementation closes that proof gap for the **primary maximum common-slack objective**. Each finite active-piece assignment must now carry a machine-checkable proof object. A separate verifier reconstructs the assignment LP from the caller's raw inputs and checks the proof using its own exact arithmetic implementation.

## 2. Mathematical model

Let

\[
K=\mathbb Q(\sqrt{d_1},\ldots,\sqrt{d_r})
\]

be the declared ordered multiquadratic field with positive, independent rational square classes. For one active-piece assignment \(\omega\), the coupled LP is

\[
\max_{x\in K^n} c^T x
\quad\text{subject to}\quad
A_\omega x\le b_\omega,
\]

where the last coordinate of \(x\) is the common slack \(\delta\), and \(c=e_\delta\).

All coefficients are represented exactly as rational coefficient vectors over the square-root monomial basis. No binary floating-point conversion occurs in LP construction, certificate generation or verification.

The proof is conditional on the finite model premises already checked by the solver and verifier:
- one shared field basis for every direction and active-piece coefficient;
- positive independent rational square-class generators;
- exact closed piece covers of each destination station interval, including endpoint coverage and continuity;
- exact rational positive edge lengths and fixed nonparticipant stations;
- both orientations for every directed pair and consistent reverse directions;
- complete finite Cartesian enumeration of the pairwise active-piece choices;
- the declared edge-ownership and station-domain rows make each assignment LP bounded.

## 3. Proof-object schema

The certificate bundle schema is:

**nagaplas.epc-coupled-algebraic-lp-certificate.v1**.

It binds the ordered field generators, variable count, sorted station IDs, primary objective vector, assignment count, one record for every Cartesian assignment, a global primary optimum witness, and the explicit statement:

**PRIMARY_DELTA_CERTIFIED; SECONDARY_TIE_BREAK_NOT_CERTIFIED**.

Each assignment record is exactly one of the following.

### 3.1 Primal feasibility object

\[
x_\omega\in K^n,\qquad A_\omega x_\omega\le b_\omega.
\]

The object contains the exact algebraic point and its exact primary objective value \(c^T x_\omega\). The verifier checks every reconstructed inequality independently.

### 3.2 Dual optimality object

\[
y_\omega\ge0,\qquad
A_\omega^T y_\omega=c,\qquad
b_\omega^T y_\omega=c^T x_\omega.
\]

For any feasible \(x\),

\[
c^T x
=y_\omega^T A_\omega x
\le y_\omega^T b_\omega
=c^T x_\omega.
\]

Together with primal feasibility, this proves that \(x_\omega\) attains the maximum primary slack for that assignment. The generator searches exact supports among active primal constraints and fails closed if its finite certificate-search budget is exhausted or no witness is found.

### 3.3 Farkas infeasibility object

\[
z_\omega\ge0,\qquad
A_\omega^T z_\omega=0,\qquad
b_\omega^T z_\omega=-1.
\]

If a feasible \(x\) existed, then

\[
0=z_\omega^T A_\omega x
\le z_\omega^T b_\omega=-1,
\]

a contradiction. The normalization is exact in \(K\). The verifier checks every multiplier, every coordinate of \(A_\omega^Tz_\omega\), and the exact bound sum.

## 4. Global finite-assignment proof

The solver enumerates the complete Cartesian product of active-piece indices. It does not omit assignments whose vertex search returns empty:
- every assignment with a feasible polyhedron must provide a primal/dual pair;
- every assignment with no feasible point must provide a Farkas witness;
- any missing proof, cap exhaustion or malformed input returns NOT CERTIFIED.

Once every assignment has been certified, the global primary optimum is the maximum of the independently certified assignment optima. The verifier checks that the top-level candidate and global witness refer to an assignment whose exact primary objective equals this global maximum.

Result policy:
- FEASIBLE: the independently verified global primary optimum is strictly positive;
- STRICT_SUFFICIENT_SYSTEM_INFEASIBLE: every assignment is Farkas-certified infeasible, or the certified maximum primary slack is zero;
- NOT CERTIFIED: incomplete search, cap exhaustion, invalid input, missing proof or verifier rejection.

## 5. Independent verifier architecture

New verifier: **.github/scripts/adr006_epc_algebraic_lp_certificate_verifier.py**.

The verifier imports neither:
- **adr006_epc_algebraic_vertex_solver.py**; nor
- **adr006_multiquadratic_field.py**.

It independently:
1. validates the positive rational generators and rejects dependent square classes;
2. implements rational coefficient-vector arithmetic, multiplication, inversion and exact recursive sign decisions;
3. reads the caller's pair-result objects only as raw direction/piece values;
4. validates reverse-pair consistency, unit directions, closed interval coverage, continuity and nonnegative piece functions;
5. reconstructs the edge-ownership, station-domain and pair-slack rows from the raw inputs;
6. verifies exact primal feasibility;
7. verifies all dual multiplier signs, \(A^Ty=c\), and \(b^Ty=c^Tx\);
8. verifies all Farkas multiplier signs, \(A^Tz=0\), and \(b^Tz=-1\);
9. verifies every Cartesian assignment exactly once, the global primary maximum, and the candidate's station/piece mapping;
10. rejects altered field generators, proof multipliers, omitted assignments and candidate metadata that do not match the proof.

The implementation is separate code with no shared solver or field imports. It necessarily implements the same declared field mathematics; this is algorithmic/code-path independence, not a claim that two independent mathematical theories or an external proof assistant were used.

## 6. Resource and failure policy

The current finite research limits include:
- at most eight independent field generators in the field implementation;
- max_total_combinations for aggregate assignment-times-basis enumeration;
- max_total_certificate_combinations for aggregate dual/Farkas support search.

Limits must be positive exact integers; booleans are rejected. A cap is checked before or during the bounded operation. Exhaustion never returns a partial proof as complete and never changes NOT CERTIFIED into FEASIBLE or INFEASIBLE.

The default certificate-search budget is a finite guard, not a performance benchmark or a proven optimal budget.

## 7. Exact regression evidence

Exact code/test commit: a40e3d2cdb15ea5e1c8ce956c2b7b4401febaea6.  
Workflow run: 49144652133.  
Validation: SUCCESS. Python syntax validation: SUCCESS.  
Full regression suite: **343 tests in 76.472 seconds, terminal result OK**. Analyze: SKIPPED by pull_request policy.

The dedicated algebraic certificate tests passed for:
- an exact \(\mathbb Q(\sqrt2)\) primary optimum;
- rational-field parity;
- two independent radicands in one shared field;
- two pair-local radicands in a four-station coupled LP;
- one feasible and three Farkas-certified infeasible assignments;
- an all-infeasible finite assignment set with Farkas proof for every assignment;
- altered dual multipliers;
- altered Farkas multipliers and missing assignment records;
- altered/dependent field generators;
- altered candidate station mapping;
- invalid certificate-budget input.

All eight algebraic vertex-path tests and all seven A–Z ledger-integrity tests also passed in the same exact-head run. This CI evidence is for the EAX research/reference suite, not NAGAPLAS production geometry.

## 8. Proof boundary and remaining work

The current bundle proves the **primary maximum common slack \(\delta\)** over the completely enumerated finite assignment set.

It does **not** separately prove:
- minimum total trim among primary-optimal points;
- stable-ID lexicographic station tie-breaking;
- branch-and-bound tree coverage or pruning;
- R-10 bevel cutoff or R-27 logical edge/short-wall ownership semantics;
- physical port/arrangement correctness in production;
- Native/Kotlin parity, exported geometry, floating-point target ABI or Android behavior.

The next Stage 3 work is to certify the secondary objective sequence, then implement bounded branch-and-bound using only independently verifiable dual/Farkas bounds. Stage 3 remains OPEN pending those obligations, owner decisions, independent audit and the remaining acceptance gates.
