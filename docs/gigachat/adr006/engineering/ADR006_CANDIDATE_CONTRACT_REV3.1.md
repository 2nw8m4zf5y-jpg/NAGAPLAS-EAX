# ADR-006 — Candidate Engineering Contract Rev 3.1

**Artifact kind:** consolidated engineering candidate  
**Date:** 2026-12-14  
**Revision note:** Rev 3.1 extends candidate Rev 3.0 with a formal online Branch-and-Bound execution protocol, causal incumbent evidence, sparse explored-leaf certificates and an exhaustive Cartesian differential oracle. Rev 3.0, Rev 2.9, Rev 2.8, Rev 2.7 and prior candidate baselines remain preserved as separate artifacts; source PART files and proposed geometric semantics are unchanged. This revision remains a non-approved engineering candidate.  
**Source baseline:** EAX `main` source mirror, manifest SHA-256 `4e441480c853f6fd9930b50bcc6d484d1a259b2b05432d7c473533ec597a9f78`
**Source status:** RECOVERY WORKING COPY / NON-NORMATIVE / NOT APPROVED  
**Candidate status:** ENGINEERING SYNTHESIS / REV 3.1 CANDIDATE / NOT OWNER-APPROVED / NOT IMPLEMENTATION-AUTHORIZING

> This candidate is a consolidated technical draft derived from all 19 transmitted PART files and the existing independent mathematical notes. It does not claim historical authenticity or owner approval. It does not modify or supersede the source baseline.

## 0. Normative status and interpretation

0.1. The source baseline is the sole selected working source for this workstream. Its provenance label remains unchanged. This candidate may resolve mathematical claims and specify a coherent proposed contract, but it does not convert the working copy into an approved normative standard.

0.2. The terms MUST, MUST NOT, SHOULD and MAY in this candidate describe proposed candidate semantics only. They become normative only after owner review and explicit adoption.

0.3. Status vocabulary:
- PROVEN: mathematical result under stated premises.
- VERIFIED: source or artifact fact directly inspected.
- CONTRADICTED: refuted by a valid counterexample or internal inconsistency.
- UNDERSPECIFIED: a necessary rule or premise is absent.
- UNKNOWN: required evidence is unavailable.
- NOT EXECUTED: no corresponding implementation test was run.

0.4. No source text, tolerance, threshold, enum, product behavior, performance target or historical requirement is invented to fill a gap. All non-derivable decisions are isolated in the Owner Decision Register.

## 1. Domain model and geometric semantics

### 1.1 Coordinate and input model

For the mathematical reference model, every finite binary64 input coordinate and thickness is interpreted as the exact dyadic rational represented by that binary64 value. This defines the value supplied to the algorithm; it does not claim that the value is an exact measurement of the physical world.

All lengths, coordinates, stations and thicknesses in a single geometric operation MUST use one declared world-length unit. The selected product unit and conversion policy remain owner decisions.

Non-finite coordinates, lengths, directions and thicknesses are outside the candidate valid domain. NaN and infinities MUST NOT be accepted as ordinary geometric coordinates. Signed zero MUST be canonicalized to +0 at canonical serialization boundaries if the owner adopts the candidate numeric profile. Numeric equality MUST NOT be defined solely by a total-order comparison that distinguishes -0 from +0.

### 1.2 Directed half-edge and footprint

A wall incident to a topology node N is represented for local geometry by one or more directed half-edges. A directed half-edge i has:
- canonical node N;
- finite opposite endpoint E_i;
- positive centerline length L_i;
- exact mathematical unit direction u_i from N toward E_i;
- left unit normal n_i = rotate90CCW(u_i);
- left and right physical half-thicknesses h_i^L and h_i^R.

The non-degenerate theorem domain requires L_i > 0 and h_i^L > 0 and h_i^R > 0. The domain does not include zero or one-sided thickness unless a separate degeneracy contract is adopted.

The candidate physical half-strip is:

P_i = { N + s u_i + q n_i | 0 ≤ s ≤ L_i, -h_i^R ≤ q ≤ h_i^L }.

A wall passing through N is represented by two oppositely directed half-edges sharing one logical Wall identity. This does not create two independent Wall objects.

The direction and normal are derived from the endpoints in the exact reference model. Independently supplied inconsistent direction, normal and length values are invalid.

### 1.3 Physical geometry and logical topology are separate

The physical union for an eligible set of incident half-edges is U = union(P_i). Physical boundary geometry is not the source of truth for logical Node, Wall, half-edge, host, branch, detach, pin, join priority or trim ownership.

A physical polygon union MUST NOT be used to infer or rewrite logical identities. Coincident physical edges may be represented once geometrically while preserving multiple logical identities and provenance metadata.

### 1.4 Eligibility filtering

R-12 eligibility filtering MUST occur before local footprint construction. Geometry from different levels or planes MUST NOT be combined as if it were one junction. Candidate v1 rejects cross-level, vertical-overlap and layer joins. Any broader semantics require a separate approved contract.

## 2. Requirement register R-07…R-29

The IDs below are working traceability anchors, not verified historical normative IDs. The dispositions are candidate engineering conclusions.

| ID | Candidate disposition | Candidate rule / unresolved boundary |
|---|---|---|
| R-07 JoinPriority | UNDERSPECIFIED | Define a total deterministic priority tuple, canonical fields, stable IDs, non-finite policy and tie-break. Do not use input order. |
| R-08 X/multi-ray topology | PARTIALLY FORMALIZED | Use local clipped physical footprints, exposed-boundary fragments and explicit interface ports. Mathematical results are conditional; EPC, numeric and owner gates remain open. |
| R-09 Collinear continuation | CONTRADICTED AS SIMPLE PARALLEL-OVERLAP TEST | Direction parallelism and projected overlap alone do not prove collinearity. Include transverse-distance semantics; threshold remains owner/source decision. |
| R-10 Bevel | CONTRADICTED AS RADIAL ENDPOINT SCALING | A bevel endpoint must remain on its required offset supporting line. Exact bevel cut-line and trim ownership remain open. |
| R-11 OSNAP radius/hysteresis | PARTIALLY FORMALIZED | Candidate v1 uses a screen-space radius transformed through the current view; separate entry/exit hysteresis values and stable candidate-ID tie-break are required. Numeric thresholds remain open. |
| R-12 Level/JoinPolicy | CANDIDATE V1 RESTRICTION | Only same-level, same-plane geometry is eligible. Cross-level, vertical-overlap and layer joins are rejected until separately specified. |
| R-13 Detach/Attach | UNDERSPECIFIED | Define detach lifetime, AutoJoin exclusion, explicit Attach, persistence and Undo/Redo. Detach must not be silently erased by recomputation. |
| R-14 Move operations | UNDERSPECIFIED | Define affected graph objects, interior attachments, constraint resolution, overconstraint failure and rollback for each operation. |
| R-15 Pinned nodes | UNDERSPECIFIED | Define pin scope, allowed edits, release, persistence and overconstraint semantics. |
| R-16 Model validation | PARTIALLY FORMALIZED | A minimum undirected angle test must account for reflex complement: min(theta, 2*pi-theta) >= theta_min. theta_min, straight-band partition and failure policy are owner decisions. |
| R-17 Semantic no-op | PROPERTY ACCEPTED CONDITIONALLY | A canonical semantic no-op must not create a revision or Undo entry. Canonical state equivalence and derived-state treatment remain to be defined. |
| R-18 Node degree/degradation | COUNTEREXAMPLE PROVEN | Degree is based on incident directed half-edges/rays, not merely unique Wall count, where an internal host attachment can contribute two incidences. |
| R-19 Atomic editing | PROPERTY ACCEPTED CONDITIONALLY | An edit is all-or-nothing across geometry, topology, trim, indexes, revision and Undo state. Exact revision/transaction boundaries remain open. |
| R-20 Undo/Redo/gesture | UNDERSPECIFIED | Define gesture boundaries, preview coalescing, Cancel restoration, commit grouping and external invalidation. |
| R-21 Spatial index lifecycle | UNDERSPECIFIED | Bind each index snapshot to a model revision. Define invalidation, rebuild, abort/rebase and concurrency policy. |
| R-22 Visual snap indicators | UNDERSPECIFIED | Define candidate/active/locked/detached/rejected states and guarantee preview/commit consistency or explicit preview invalidation. |
| R-23 Canonical persistence | UNDERSPECIFIED | Define explicit versus derived topology, Strict versus Recovery import, migration and save/reopen invariants. |
| R-24 Float64 parity | PARTIALLY FORMALIZED | Reject non-finite values; canonicalize signed zero if adopted; do not use Double.compare as numeric equality for all coordinate semantics. |
| R-25 Anchor group snapping | UNDERSPECIFIED | Preserve the selected anchor relation; define stable candidate identity and deterministic equal-candidate tie-break. |
| R-26 OSNAP/ORTHO/GRID | CANDIDATE V1 DEFAULT | OSNAP > ORTHO > GRID; stable candidate-ID tie-break; explicit user lock is the only override. Historical source conformance remains unverified. |
| R-27 T-junction logical intervals | UNDERSPECIFIED | Define mapping from logical half-edge intervals to physical trim intervals and endpoint ownership; reconcile with R-10 and R-08 ports. |
| R-28 Opening clearance | COUNTEREXAMPLE PROVEN | Validate the full physical trim interval/zone against opening clearance when that physical zone is the protected object; exact expansion and clearance remain owner decisions. |
| R-29 Performance/memory | UNKNOWN | Appendix E is missing. Do not invent numeric performance or memory acceptance limits. |

Primary source locations: PART-001.md:1-99; PART-002.md:13-91; PART-004.md:1-38. The full stable working R-ID mapping is in ADR006_STAGE1_STABLE_WORKING_RID_REGISTER_20261212.md.

## 3. R-08 candidate local junction contract

### 3.1 Rejected constructions

3.1.1. The universal claim that arbitrary positive asymmetric half-thicknesses in a convex sector always produce positive miter parameters is CONTRADICTED by the exact rational counterexample in PART-003.md:7-28.

3.1.2. The proposed V_out formula does not equal the described intersection of perpendicular lines under the stated construction. This is CONTRADICTED by direct exact-rational substitution in PART-003.md:30-47.

3.1.3. CONVEX, STRAIGHT and REFLEX predicates are not a disjoint partition when a positive straight epsilon is applied without precedence. This is CONTRADICTED in PART-003.md:49-63. The candidate MUST define a disjoint classification or a deterministic precedence rule before any branch uses these classes.

3.1.4. Radial scaling of a bevel endpoint by s != 1 does not preserve its offset supporting line when the half-thickness is positive. Do not use this as a bevel construction. See PART-002.md:27-41.

### 3.2 Physical boundary extraction

3.2.1. Under the candidate half-strip model, construct each eligible footprint P_i and the physical union U.

3.2.2. Build a planar arrangement of footprint edges and their exact intersections. Split edges into atomic segments at crossings, overlap endpoints, coincident intervals and vertex-on-edge events.

3.2.3. For each atomic segment, classify the two adjacent open sides against U using an independent robust/exact membership predicate:
- exactly one side inside U: exposed physical boundary segment;
- both sides inside U: internal segment, remove;
- both sides outside U: not a boundary segment.

3.2.4. Deduplicate coincident physical boundary segments geometrically while retaining logical provenance and identity metadata. Canonical orientation is material interior on the left.

3.2.5. Canonicalize cycles and paths only under an explicitly accepted vertex-incidence policy. Do not force a general boundary graph into a simple polygon when the input domain permits a degeneracy.

3.2.6. For finite half-strips with common N, L_i > 0 and both half-thicknesses strictly positive, the source provides S1–S4 proofs: radial/star-shaped property, connected angular support, connected interior and one simple polygonal boundary for the exact union. These results are PROVEN only under those exact assumptions. They do not prove a production arrangement implementation or local junction ownership. See PART-007.md:1-67 and PART-008.md:1-30.

3.2.7. One-sided zero thickness can produce two lobes touching only at N and a non-Jordan boundary. This exact degeneracy is PROVEN in PART-007.md:74-84. Until a different output topology is explicitly adopted, the candidate valid domain for the simple-boundary theorem excludes one-sided and zero thickness.

### 3.3 Local ownership and clipping

3.3.1. A global whole-wall union boundary is not the output contract of a local junction solver. It can include remote caps and wall-body geometry owned elsewhere. See PART-009.md:34-55.

3.3.2. For each graph edge e=(A,B), define endpoint trim stations tau_A,e and tau_B,e measured from their respective endpoints. The required partition is:
- A-junction interval [0,tau_A,e];
- regular wall-body interval [tau_A,e, L_e-tau_B,e];
- B-junction interval [L_e-tau_B,e, L_e].

The exact station-generation rule is not fixed by this candidate. It depends on R-07, R-10 and R-27.

3.3.3. Accepted stations MUST satisfy tau_A,e >= 0, tau_B,e >= 0 and tau_A,e + tau_B,e <= L_e. Endpoint intervals and body interval must cover the edge without a gap or positive-length double ownership.

3.3.4. For node N and eligible incident edge e, define the clipped local footprint Q_N,e using 0 <= s <= tau_N,e and the same accepted half-thicknesses. Define the interface port as the full cross-section at s=tau_N,e.

3.3.5. The local solver emits:
- exposed physical boundary fragments owned by the node-local domain;
- canonical interface-port geometry and IDs;
- ownership labels distinguishing external boundary fragments from artificial port seams.

Port seams are excluded from external contour output. The regular wall body MUST begin at the same exact port cross-section. A port mismatch is a contract failure, not a gap to patch by snapping.

3.3.6. No positive-length centerline interval may be owned by both endpoint junctions. The regular body plus both endpoint intervals must cover the complete edge exactly once.

### 3.4 Exact Port Clearance (EPC)

For every eligible pair i != j, let Port_i(tau_i) be the complete closed port segment and Q_j(tau_j) the other clipped closed footprint.

Candidate EPC v1 clause 1 (conservative default selected by Engineering):
The complete closed port Port_i(tau_i) is disjoint from every other eligible closed clipped footprint Q_j(tau_j). Endpoint-only contact is rejected in v1. This is stricter than relative-interior EPC, avoids a separate endpoint-ownership ambiguity, and can be relaxed only by a later explicit contract revision.

Candidate EPC clause 2:
No foreign arrangement vertex, crossing or coincident boundary interval lies in the relative interior of the port. This follows from clause 1 only if the arrangement inventory is restricted to the boundaries/ports of the same clipped footprints. The complete primitive inventory must be stated.

Candidate EPC clause 3:
The complete port exists exactly once as one canonical segment; no partial exposure, hidden interval, subdivision or T-junction is allowed in its relative interior.

Candidate EPC clause 4:
The port is tagged as a seam, excluded from node-owned external boundary output, and matched by the regular wall body at identical exact endpoints.

Candidate EPC clause 5:
Reversing endpoint orientation preserves the same physical port when left/right half-thicknesses are swapped and the same exact station/interface object is used. Independently rounded coordinates or independently generated IDs do not automatically become identical.

The strict pairwise station condition tau_i > f_ij(tau_j), where f_ij is the last station at which the full cross-section can meet Q_j, is a sufficient condition for closed-port disjointness. It is not necessary for relative-interior EPC when endpoint-only contact is allowed and correctly owned. Keep it as a fast sufficient path, not as the complete EPC definition. See the exact pairwise oracle and EPC-01 rational counterexample.

### 3.5 Coupled station feasibility and short walls

3.5.1. The pairwise threshold f_ij is nondecreasing and piecewise linear under the exact orthonormal unit-ray model. The pairwise strict sufficient system is coupled because each tau_i depends on other stations.

3.5.2. Let P be the set of all ordered pairs (i,j) generated from eligible unordered incident-ray pairs, with both orientations included. A complete solver MUST NOT treat the whole system as one ordinary LP without handling branch-dependent max/min terms.

If P is empty, the pairwise EPC requirement is vacuous. The EPC station optimizer MUST be bypassed: it MUST NOT create or maximize an unconstrained delta, MUST NOT report infeasibility, and MUST NOT invent a trim station. The trim station and endpoint-cap behavior remain governed by the separate R-10/R-27 ownership contract. This bypass does not imply tau=0.

If P is nonempty, Candidate v1 selects finite active-piece/disjunctive-linear enumeration over the closed feasibility relaxation, with a common slack delta >= 0 and constraints tau_i >= f_ij(tau_j)+delta for every (i,j) in P, together with the finite edge-ownership bounds. The pairwise oracle gives f_ij(tau_j) >= 0 because the common node N belongs to both the port-supporting cross-section and every clipped footprint. Since both orientations are included, every participating ray has an outgoing pair constraint; a positive delta therefore implies strictly positive stations.

Because P is finite, any vector satisfying every strict pairwise inequality has a strictly positive minimum slack min_(i,j in P)(tau_i-f_ij(tau_j)); conversely, any feasible delta>0 satisfies every strict inequality. Thus the closed relaxation has a positive optimum exactly when the sufficient strict system is feasible. The solver maximizes delta first. If the exact certified optimum delta* is positive, it then minimizes the sum of trim stations on the delta=delta* face, then selects the lexicographically smallest station vector ordered by stable half-edge ID. If the exact optimum is zero, or the closed relaxation is proved infeasible, no strictly feasible vector exists for this sufficient isolated-port system and the result is INFEASIBLE. If complete active-piece coverage, exact comparisons, or the optimum cannot be certified, return NOT CERTIFIED, never a local optimum or an inferred infeasibility.

3.5.3. Failure of the fast sufficient test does not prove infeasibility. It MUST route to the complete coupled feasibility solver or return an explicitly uncertified status.

3.5.4. Same-direction duplicate rays make the two strict independent-port inequalities mutually inconsistent under positive thickness. Candidate v1 rejects duplicate/coincident same-direction rays before station solving. It does not merge logical identities or silently cluster them. A future merge/cluster behavior requires a separate identity-preserving contract.

3.5.5. If tau_A + tau_B = L_e, candidate v1 represents the regular body as an empty interval and creates exactly one shared seam identity derived from the stable Wall ID and exact shared station. Both endpoint records reference that same seam object; neither endpoint emits it as an external contour edge.

3.5.6. If tau_A + tau_B > L_e, separate endpoint-owned intervals are infeasible. Candidate v1 selects strict atomic rejection. Super-junction clustering is outside v1 and requires a separately specified identity-preserving transformation. Silent clamping is prohibited.

### 3.5.7 Constructive exact active-piece enumeration for each pairwise threshold

For each directed eligible pair (i,j), use the exact ray-j frame and define c=u_i·u_j, sigma=u_i×u_j, with c²+sigma²=1. For x=tau_j in [0,L_j], define

K_ij(x) = {(v,r): 0<=v<=x; -h_j^R<=r<=h_j^L; -h_i^R<=sigma*v+c*r<=h_i^L}

and f_ij(x)=max(cv-sigma*r) over K_ij(x).

The six inequalities are written as A*v+B*r<=C0+C1*x:
- B0: (-1,0,0,0), representing v>=0.
- B1: (1,0,0,1), representing v<=x.
- B2: (0,-1,h_j^R,0), representing r>=-h_j^R.
- B3: (0,1,h_j^L,0), representing r<=h_j^L.
- B4: (-sigma,-c,h_i^R,0), representing sigma*v+c*r>=-h_i^R.
- B5: (sigma,c,h_i^L,0), representing sigma*v+c*r<=h_i^L.

The active-piece generator MUST:
1. Enumerate every non-parallel pair among the six boundary lines (at most C(6,2)=15 pairs). Parallel pairs are skipped only by an exact zero-determinant test.
2. Solve each candidate intersection as v(x)=v0+v1*x and r(x)=r0+r1*x.
3. Intersect all six exact feasibility inequalities for that candidate with [0,L_j], yielding one closed interval, a singleton, or the empty set.
4. Define the candidate objective g_k(x)=b_k+a_k*x on its feasible interval.
5. Include every candidate-interval endpoint and every exact crossing of two candidate objective lines that lies in their overlapping feasible intervals.
6. Sort the finite breakpoint set; on each open cell, select the maximum valid affine candidate using an exact rational/algebraic midpoint comparison.
7. At every breakpoint, independently evaluate the maximum over all feasible candidate vertices and verify agreement with an adjacent closed piece. Adjacent pieces MUST agree exactly at shared endpoints. Any missing coverage or unresolved comparison returns NOT CERTIFIED.

For each x in [0,L_j], K_ij(x) is nonempty because (v,r)=(0,0) is feasible, and compact because it is contained in [0,x]×[-h_j^R,h_j^L]. A linear objective therefore attains its maximum at an extreme point. Every extreme point of a bounded polyhedron in R², including a segment or singleton, is represented by at least two non-parallel active boundary lines. Each candidate vertex is affine in x; its feasibility domain is an interval because each remaining constraint is affine in x. The upper envelope can change only at a feasibility-interval endpoint or a crossing of two candidate objective lines. These facts prove the construction complete under the exact pairwise LP premises.

There are at most 15 candidate vertex functions, at most 30 candidate-interval endpoints, and at most 105 pairwise objective crossings. Including 0 and L_j gives at most 137 breakpoints and 136 open cells before coalescing identical adjacent pieces. This is a finite combinatorial bound, not a performance guarantee.

The reference implementation uses exact Python Fraction coefficients and rejects floating-point inputs. It does not claim support for normalized binary64-derived algebraic directions. Such inputs require an exact algebraic comparator or a certified interval/root-isolation backend; unresolved signs return NOT CERTIFIED. See ADR006_STAGE3_ACTIVE_PIECE_ENUMERATION_20261213.md.

### 3.5.8 Coupled LP variable scope and finite piece assignments

Let P be the finite set of directed eligible pairs, with both orientations present for each eligible unordered pair. Define I_P as the station variables participating in at least one directed pair. Define I_E as all endpoint station variables needed by edge-ownership constraints, including an opposite-end station that is not itself in any pair.

If P is empty, the EPC optimizer is bypassed as specified in 3.5.2. For nonempty P, choose one closed active-piece interval for each pair p=(i,j):

f_ij(x)=a_(p,k)*x+b_(p,k), for x in [alpha_(p,k), beta_(p,k)].

For one complete piece assignment, solve the LP with decision variables tau_i for i in I_P and common slack delta. Values for I_N=I_E\\I_P are fixed accepted external inputs substituted into edge-ownership constraints:
- alpha_(p,k)<=tau_j<=beta_(p,k), for every selected pair piece;
- tau_i-a_(p,k)*tau_j-b_(p,k)>=delta, for every selected pair piece;
- all decision station variables tau_i for i in I_P are nonnegative; all fixed I_N inputs are nonnegative; and tau_A,e+tau_B,e<=L_e for every affected graph edge;
- delta>=0; maximize delta.

The point (v,r)=(0,0) proves f_ij>=0. Because both orientations are included, every variable in I_P has an outgoing pair constraint; delta>0 therefore implies positive station values for all pair participants. No separate tau_i>=delta constraint is needed for I_P. Such a row MUST NOT be applied indiscriminately to every variable in I_E: an isolated or otherwise unpaired endpoint has no EPC positivity obligation. Non-participating endpoint stations remain nonnegative and are governed by edge ownership and R-10/R-27. The empty-pair bypass remains mandatory.

The complete search is the Cartesian product of the pairwise active-piece lists. Each piece interval is closed; adjacent formulas agree at breakpoints, so boundary assignments may be duplicated without changing the feasible value. Every strict feasible station vector belongs to at least one assignment, and every assignment solution with delta>0 satisfies its selected strict pair constraints. Exhaustive exact/certified enumeration is therefore complete for the strict sufficient isolated-port system, not for endpoint-owned EPC cases that can pass at equality.

The objective originally introduced in Candidate Rev 2.2 is retained in Rev 2.7: maximize common slack, then minimize total trim on the maximum-slack face, then lexicographically select by stable half-edge ID using the exact UTF-8 byte ordering defined in §3.5.8.5. This is a candidate policy, not a mathematical necessity, and remains subject to owner ratification. The number of complete assignments is the product of piece counts over P and can be exponential. Finiteness is not a runtime guarantee; pruning is allowed only with a proof that no omitted assignment can improve the certified optimum.

### 3.5.8.1 External input boundary for nonparticipant stations

Define \(I_N=I_E\setminus I_P\). A station \(u\in I_N\) is not an EPC-selected free variable. Its value MUST be supplied as an accepted fixed input, or as an explicitly approved admissible set, by the independent R-10/R-27 endpoint/ownership process before the coupled EPC LP is solved.

- If R-10/R-27 supplies an exact value \(\tau_u\), substitute that value into every applicable edge-ownership constraint.
- If R-10/R-27 supplies an interval or set, the contract MUST define whether the EPC solver may choose existentially within it or must certify all allowed values. Unspecified set semantics yield NOT CERTIFIED.
- If any required \(I_N\) value/set is absent, return NOT CERTIFIED with reason code EPC_NONPARTICIPANT_STATION_INPUT_MISSING. Do not assume zero, optimize the station freely, or report INFEASIBLE.
- If \(I_N=\varnothing\), this input gate is vacuous.

This is necessary because edge ownership couples a pair-participant station to the opposite-end station on the same physical edge. PART-001.md:90-90 records R-27 as UNDERSPECIFIED with respect to the relation between logical half-edge and physical trim. PART-002.md:27-41 records the R-10 bevel endpoint alternative as a proposal that is not approved. Neither source currently supplies a general exact value or admissible interval for every \(u\in I_N\). Those missing R-10/R-27 semantics remain owner/source decisions and MUST NOT be invented by the EPC solver.

### 3.5.8.2 Secondary objective with fixed nonparticipant inputs

The existing candidate objective is retained: maximize common slack, then minimize total trim on the maximum-slack face, then lexicographically select by stable half-edge ID. This objective is evaluated only after all \(I_N\) values are fixed or their admissible-set semantics are approved. With fixed \(I_N\) values, their contribution to total trim is constant, so minimizing total trim over \(I_E\) is equivalent to minimizing over \(I_P\). If any \(I_N\) value remains solver-selectable, the secondary-objective domain is not defined and the result is NOT CERTIFIED pending explicit owner policy.

### 3.5.8.3 Exact sensitivity counterexample

For an antiparallel pair \(c=-1,\sigma=0\), the exact pairwise thresholds are \(f_{12}(x)=f_{21}(x)=0\) on \([0,1]\). Let pair-participant stations be \(a,b\), and let opposite-end stations \(u,v\) be unpaired. Fix \(v=0\) in both cases. With unit edge lengths, the constraints include \(a\ge\delta\), \(b\ge\delta\), \(a+u\le1\), \(b+v\le1\), and nonnegativity. If \(u\) is left free, the exact optimum is \(\delta^*=1\) at \((a,b,u,v)=(1,1,0,0)\). If the external R-10/R-27 input fixes \(u=3/4\), the exact optimum is \(\delta^*=1/4\) at \(a=b=1/4\). The value \(3/4\) is a constructed counterexample input, not a normative R-10/R-27 value. See ADR006_STAGE3_NONPARTICIPANT_STATION_SCOPE_20261213.md and its exact rational test fixture.

### 3.5.8.4 Exact rational coupled reference solver (research only)

The research implementation at .github/scripts/adr006_epc_coupled_reference_solver.py exhaustively enumerates every Cartesian-product assignment of one validated closed affine piece to each directed pair. For each assignment it constructs a bounded rational LP whose decision variables are I_P station values plus delta; fixed I_N values are substituted into edge-ownership inequalities.

The reference solver:
- requires both directed orientations for every eligible unordered pair;
- validates that each pair's exact affine pieces cover the complete station domain with adjacent closed intervals, no gaps/overlaps, continuity, nonnegative values and nonnegative slopes;
- enumerates all n-element subsets of the LP inequalities in n variables, solves each nonsingular system using exact Fraction Gaussian elimination, and retains every point satisfying all inequalities;
- compares all feasible vertices across all assignments using the candidate objective: maximum delta, minimum total I_P trim (fixed I_N contributes only a constant), then lexicographic stable station-ID order;
- returns FEASIBLE only for exact delta>0; STRICT_SUFFICIENT_SYSTEM_INFEASIBLE for exhaustive zero/no-positive-slack results; INFEASIBLE for fixed external values that violate edge ownership; NOT CERTIFIED for missing/invalid inputs, incomplete piece coverage, non-rational values or search caps; and BYPASS_EMPTY_PAIR_SET for P empty;
- returns NOT CERTIFIED when the configured assignment or vertex-combination limits are exceeded. A search cap MUST NOT be converted to infeasibility.

Boundedness follows because each I_P station is attached to one finite edge and is bounded by the edge length after substituting its fixed opposite-end input (or by the sum constraint when both endpoints are in I_P). Since every f_ij is nonnegative, every pair slack inequality implies delta<=tau_i. The exact vertex enumeration is therefore complete for each validated bounded rational assignment polytope. The finite Cartesian-product search covers the full rational strict-sufficient system represented by the supplied piece lists.

This is a small-instance research reference solver, not a production solver or portable primal/dual certificate generator. It consumes pairwise pieces and does not independently prove their active-envelope construction. It supports exact rational inputs only; normalized binary64/algebraic directions, interval-valued I_N semantics, safe branch-and-bound, performance guarantees, geometry/port output and Native/Kotlin conformance remain open.

### 3.5.8.5 Opaque station identifier handling

Every station identifier is an opaque stable identifier supplied by the graph/model domain. Implementations MUST NOT reserve a string value (including "__delta__") as an internal variable sentinel or otherwise allow an external station ID to alias the slack variable. The slack coordinate MUST be represented by a separate typed/indexed slot. The Rev 2.6 rational reference implementation uses an explicit delta coordinate, and EPC-020 tests the valid station ID "__delta__" without collision.

The pair-participant station identifier MUST be the canonical stable half-edge identifier used by the upstream ray/half-edge record (the canonicalRayId concept in PART-003 §9.6, PART-003.md:80-85), or an explicitly supplied one-to-one mapping to it. That identifier MUST be unique and invariant under input-array permutation; positional indices and order-derived IDs are forbidden. This follows the canonicalRayId uniqueness/stability requirement and the permutation-invariance obligations in PART-005.md:5-5, PART-008.md:65-68 and PART-009.md:85-85. The coupled solver treats IDs as opaque and cannot independently prove the upstream mapping, so the upstream input contract must validate it. This is distinct from PART-003's geometric ray order by (angle, canonicalRayId): the solver's pair-assignment order does not replace the geometric ray order.

For deterministic lexicographic station selection, this candidate defines the comparison order as unsigned lexicographic order of the exact UTF-8 byte sequences of valid Unicode scalar-value strings. No Unicode normalization, case folding, locale collation or platform-native string comparison is applied. Implementations MUST reject identifiers that cannot be encoded as strict UTF-8 (including unpaired surrogate code points). This makes the ordering reproducible across UTF-8 and UTF-16 runtimes; owner ratification of this exact stable-ID ordering remains pending.

For canonical finite assignment indexing:
- directed pair keys are ordered lexicographically by (UTF-8(first station ID), UTF-8(second station ID));
- each pair's validated pieces are ordered by the exact tuple (lower endpoint, upper endpoint, slope, intercept) in the declared ordered field;
- the assignment index is the zero-based lexicographic rank of the piece-index tuple over the Cartesian product in those canonical pair/piece orders.
The final lowest-index tie-break is therefore invariant to input dictionary/list order, provided upstream IDs and exact piece semantics are unchanged.

### 3.5.9 Stage 3 proof boundary

Pairwise active-piece generation is PROVEN under the exact LP premises. The rational pairwise oracle and small-instance exact rational coupled reference solver are VERIFIED as research artifacts. The multiquadratic coupled-LP research path, including primary per-assignment primal/dual/Farkas certificates and sequential secondary-objective certificates with an independent verifier, is IMPLEMENTED / CI-VERIFIED for the scalar-station/perpendicular-cut subdomain in §§3.5.12–3.5.13. The production coupled solver, portable persisted-certificate format, safe branch-and-bound, arrangement/port output, Native/Kotlin parity and production conformance remain NOT IMPLEMENTED or NOT VERIFIED. Strict sufficient-system infeasibility MUST NOT be promoted to full EPC_INFEASIBLE where endpoint-only contact remains permitted. The result taxonomy in Section 6 remains mandatory.


### 3.5.10 Exact segment/footprint predicate for oblique physical ports (research reference)

For a fixed rational local half-edge record, the endpoint-owned footprint MAY be represented in the research oracle as the closed convex trapezoid

\[
Q=[N-h_Rn,\;N+s_Ru-h_Rn,\;N+s_Lu+h_Ln,\;N+h_Ln],
\]

with physical port

\[
P=[N+s_Lu+h_Ln,\;N+s_Ru-h_Rn].
\]

This retains both side stations; it MUST NOT replace the oblique port with a perpendicular cross-section at the derived centreline station.

For a counter-clockwise strictly convex footprint with vertices v_k, parameterize the port as p(t)=p_0+t(p_1-p_0), 0≤t≤1. Its exact closed intersection is obtained by clipping [0,1] against every edge half-plane:

\[
\operatorname{cross}(v_{k+1}-v_k,\;p(t)-v_k)\ge0.
\]

With rational coordinates, each constraint is an exact affine inequality in t, and the final intersection is one closed interval or empty. The research result classes are DISJOINT, ENDPOINT_ONLY, and RELATIVE_INTERIOR_CONTACT. Endpoint-only contact requires an explicit endpoint/seam ownership policy and MUST NOT be promoted to clearance.

Both directed obligations MUST be checked for a pair: P_i against Q_j, and P_j against Q_i. A result of DISJOINT for both is only a local pairwise contact result for the supplied fixed footprints. It is NOT a global EPC feasibility result and does not solve for stations.

The reference implementation is restricted to exact rational coordinates, positive half-thicknesses and side stations, and exact rational right-handed orthonormal frames. Unsupported, degenerate, non-convex, or unresolved algebraic/binary64 inputs MUST NOT be converted into a positive clearance claim.

This is a research primitive, not an approved R-10 cutoff-generation policy, an R-27 persistence contract, or production geometry conformance. See ADR006_STAGE3_OBLIQUE_PORT_PAIRWISE_ORACLE_20261213.md and the exact-rational reference/test modules. The research module and all 15 regression methods are CI-VERIFIED on commit 09b48ae5ac73458a03776e48f7c1bb99e69713e9 (run 49112821169); the analyze job was skipped and no independent audit is claimed.


### 3.5.11 Exact primal/dual certificates for finite rational multi-pair assignments (research reference)

For a fixed finite active-piece assignment, write the closed rational LP as

\[
\max c^Tx\quad\text{subject to }Ax\le b,
\]

where \(x\) contains the pair-participant stations and the common slack \(\delta\), and \(c\) selects \(\delta\).

A feasible assignment MAY be accompanied by:
- a primal witness \(x^*\) with \(Ax^*\le b\);
- nonnegative dual multipliers \(y\ge0\) satisfying \(A^Ty=c\);
- exact equality \(b^Ty=c^Tx^*\).

These conditions prove that \(x^*\) attains the maximum \(\delta\) for that assignment by weak duality. An infeasible assignment MAY instead be accompanied by a Farkas witness \(z\ge0\) satisfying

\[
A^Tz=0,\qquad b^Tz=-1.
\]

The latter identity is an exact contradiction to \(Ax\le b\) and proves that the assignment polytope is empty.

A complete finite certificate bundle MUST account for every Cartesian-product active-piece assignment. Each assignment record contains the exact constraint matrix/bounds, its piece-index tuple, and either a primal/dual optimality witness or a Farkas infeasibility witness. The global primary-slack optimum is certified when:
1. every assignment has exactly one verified record;
2. every feasible assignment has a valid primal/dual pair;
3. every infeasible assignment has a valid Farkas witness;
4. the maximum of all assignment dual bounds equals the objective value of the selected global primal witness.

The research certificate representation uses JSON-safe reduced rational pairs encoded as decimal numerator/positive-denominator strings. The independent verifier reconstructs each assignment LP from the supplied pairwise pieces, edge-ownership domain, and fixed nonparticipant stations; it does not import the solver or its linear-algebra routines.

For a feasible bounded LP in \(n\) variables, a dual certificate can be chosen with at most \(n\) nonzero multipliers by the conic Carathéodory theorem applied to the active constraint normals. For an infeasible LP, Farkas' lemma and an extreme-point argument on the normalized multiplier polyhedron yield a certificate with at most \(n+1\) nonzero multipliers. The reference generator searches these finite supports exactly and returns NOT CERTIFIED if its configured certificate-search cap is exhausted or no witness is found.

**Proof boundary:** this rational certificate schema certifies the primary maximum common slack \(\delta\) over its finite rational assignment union. It does not itself emit separate dual witnesses for secondary objectives. The algebraic research path now has a distinct secondary proof bundle described in §3.5.13; that separate bundle does not retroactively change the rational schema. Neither path is a production certificate format, R-10/R-27 generation rule, or product conformance claim. Owner policy, independent audit and Implementation Gate remain separate. The rational generator/verifier historical CI evidence remains commit d1794fc33e3d30a34ea45002b0ff4cad972a12be (workflow run 49117496753): 286 tests passed; the current algebraic extension is recorded separately in §3.5.13.


### 3.5.12 Exact algebraic directions and coupled-LP proof objects (research reference)

For finite binary64 endpoint coordinates, the proposed semantic input is the exact dyadic rational represented by each endpoint. Endpoint differences and squared lengths are formed exactly before normalization. For one directed pair, the normalized dot/cross coefficients lie in a pair-local quadratic field \(\mathbb Q(\sqrt D)\), where \(D=Q_iQ_j\).

The pair-local reference primitive in ADR006_STAGE3_ALGEBRAIC_BACKEND_AND_SAFE_BRANCH_BOUND_20261213.md and adr006_quadratic_surd.py implements exact arithmetic and sign decisions in one such field. The multiquadratic compositum is implemented in adr006_multiquadratic_field.py. The pairwise active-piece oracle accepts multiquadratic coefficients, and enumerate_active_pieces_for_pair_set constructs one shared field for all directed pairs in stable pair-ID order. The end-to-end single-pair and shared pair-set pipelines are CI-VERIFIED on exact code commit ecbb60b1d5e468e4c41f42fe58a5703da5531c92 (run 49121392910; 325 tests PASS, including eight pair-set methods). The multiquadratic multi-pair coupled LP, primary per-assignment primal/dual/Farkas proof objects, and a separately implemented exact Fraction verifier are now IMPLEMENTED / CI-VERIFIED in the Stage 3 research path; see §3.5.13 and EC-ADR006-20261213-27…29 in the engineering roadmap.

The multiquadratic field basis is generated from all pair radicands in stable directed-pair order. Exact square-class dependency checks reduce dependent radicands without integer factorization; every element has a unique rational coefficient vector over the independent square-root monomials. Exact recursive sign comparison is CI-VERIFIED on commit 9edf235be34d601537f68605d826c9625de7dd56, and its pairwise active-piece integration is CI-VERIFIED on commit a80739d3bcee9520a571f51437a062f873a44bc7. Degree caps fail closed with NOT CERTIFIED. The multiquadratic coupled-LP path is now integrated with primary and secondary proof bundles for its declared scalar-station subdomain; safe branch-and-bound remains NOT IMPLEMENTED.

For safe branch-and-bound, a partial active-piece assignment may omit all unassigned pair constraints to form a relaxation. A verified dual bound is an upper bound for every completion; a verified Farkas witness proves all completions infeasible. Pruning on a strict primary-slack upper bound is safe. Equality with the incumbent is insufficient when the secondary trim/lexicographic tie-break remains unresolved. Search-tree coverage and every prune must be independently certifiable; cap exhaustion returns NOT CERTIFIED.

This section describes research-reference evidence only; it is NOT OWNER-APPROVED as a production implementation contract. It does not amend R-10/R-27 semantics or authorize production implementation. See ADR006_STAGE3_ALGEBRAIC_BACKEND_AND_SAFE_BRANCH_BOUND_20261213.md.

### 3.5.13 Sequential algebraic certificates for secondary objectives (research reference)

The algebraic coupled-LP research path MUST certify the full candidate objective tuple, not merely return a deterministic secondary selection. This section applies only to the scalar-station/perpendicular-cut subdomain of the multiquadratic coupled solver. It does not certify general Rev 2.7 oblique ports with distinct side stations.

Let \(\Omega\) be the complete finite set of active-piece assignments, and let \(\Delta\) be the globally certified maximum common slack. Define \(\Omega_0=\{\omega\in\Omega: \delta_\omega^*=\Delta\}\). The secondary objective is resolved in this exact order:

1. Minimize \(S=\sum_{i\in I_P}\tau_i\) over each assignment in \(\Omega_0\), with \(\delta=\Delta\) fixed by two exact inequality rows.
2. Take the global minimum \(S^*\) across those assignments and retain only assignments attaining it.
3. In ascending canonical UTF-8 stable-station-ID byte order as defined in §3.5.8.5, minimize each \(\tau_i\) over the surviving assignment set, fixing \(\delta=\Delta\), \(S=S^*\), and every previously certified station coordinate by exact equality pairs.
4. After the complete station vector is fixed, select the lowest canonical finite assignment index only as a representation tie-break. It MUST NOT change any geometric or objective value.

For every assignment/objective stage, the proof bundle MUST contain an exact primal point and a nonnegative dual multiplier vector for the maximization objective \(-g^Tx\), where \(g\) is the minimization objective. The exact dual identities are
\[
A^Ty=-g,\qquad b^Ty=-g^Tx^*=-g^*,
\]
and the verifier MUST independently check primal feasibility and these identities. Weak duality then proves that no feasible point in that assignment's equality-constrained face has a smaller value of \(g^Tx\).

The global proof MUST account for every assignment in each successive tie set. An assignment may be omitted from later station stages only after its exact local optimum at the current stage is certified to be strictly greater than the global minimum. The final global station vector and assignment-index tie-break MUST be reconstructed from the certified stage records.

The solver may filter the complete vertex set of the original bounded assignment polytope rather than enumerate vertices again after each equality prefix. This is sound because each sequential minimizer set is an exposed face (or intersection of exposed faces) of the original polytope, and every vertex of a face of a polytope is a vertex of the original polytope. The independent verifier MUST NOT trust the solver's filtering: it MUST reconstruct each augmented constraint system and verify every stage's primal/dual identities and global tie-set reduction. The verifier MUST determine global minima and maxima with the exact ordered-field comparator. A sign-only predicate may classify positive/zero/negative values, but MUST NOT be used to order unequal positive algebraic objective values.

The implemented secondary bundle schema is `nagaplas.epc-coupled-algebraic-lexicographic-certificate.v1`, carried separately from the primary `nagaplas.epc-coupled-algebraic-lp-certificate.v1`. It records the field generators, ordered station IDs, primary delta, assignment indices, sequential stage records, exact objective values, primal points, dual certificates, global optimum tuple and final assignment tie-break. The verifier imports neither the algebraic solver nor the multiquadratic field module; it uses a separately implemented exact Fraction-based arithmetic and LP reconstruction path. The current schema binds to the raw inputs supplied to the verifier and does not yet include a portable canonical input digest or persisted-certificate identity.

**Exact implementation evidence:** PR #97; code/test commit `97f549e44fe42c5607e270f5604ecca7fda362e8`, workflow run `49151649697` (validate SUCCESS, 343 tests in 87.387 seconds, OK); exact candidate/documentation head `6340bee2409d9e7d54e06f93a0a6f522c260c760`, workflow run `49151957004` (validate SUCCESS, Python syntax validation SUCCESS, 343 tests in 90.659 seconds, OK). Coverage includes all four primary-tied closed-breakpoint assignments, complete sequential stage emission, deterministic lowest assignment-index selection, missing secondary-bundle rejection, tampered secondary-dual rejection, cross-assignment total-trim tie reduction, strict UTF-8 stable-ID ordering and surrogate rejection, pair/edge input-permutation invariance, and unequal positive primary assignment optima.

**Unclosed obligations:** the current tests cover one cross-assignment total-trim elimination and a primary-tie set that survives all station coordinates; they do not yet cover a case where assignments tie on primary and total trim but are eliminated at a later station coordinate, every equality-prefix/tie-set tamper, or certificate-budget exhaustion at every secondary stage. The input digest and persisted-certificate identity are not part of v1. Safe branch-and-bound/search-tree certificates remain NOT IMPLEMENTED. The proof applies only to the declared scalar-station/perpendicular-cut subdomain. General-oblique coupled EPC, R-10 cutoff generation, R-27 physical ownership policy, production geometry, Native/Kotlin parity, target ABI conformance, independent audit and owner acceptance remain OPEN / NOT VERIFIED. Implementation Gate remains NOT AUTHORIZED.

## 4. Numerical and clearance candidate contract

### 4.1 Exact semantic model versus implementation

4.1.1. The exact geometric model is a semantic oracle. It does not claim that the production implementation uses exact algebraic geometry.

4.1.2. For clearance certification, the preferred bounded target is the exact geometry of the final exported binary64 vertices. Once those vertices are fixed, each is an exact represented dyadic datum. The verifier then certifies the exported set, not an unrounded ideal construction.

4.1.3. If the owner instead requires clearance relative to intended pre-round geometry, the error budget MUST include every relevant construction and export operation: direction normalization, station computation, station-times-direction, thickness-times-normal, local vertex construction, node origin, projection, and final coordinate rounding. The current E_sat_total formula is not proven for this broader claim.

### 4.2 Exported primitive validation and SAT

4.2.1. Validate the exact serialized/exported port segment and rectangle vertices before clearance certification. All vertices must be finite, ordered, non-self-intersecting and strictly convex under robust/exact predicates. A collapsed or degenerate primitive is rejected or returned NOT CERTIFIED; do not silently repair it.

4.2.2. For a convex quadrilateral and a segment, the candidate separating-axis set is the normals of all four quadrilateral edges plus the segment normal, up to five axes. Do not reduce this to two axes merely because the ideal pre-rounded object was a parallelogram.

4.2.3. Project every vertex onto each candidate axis using sound outward intervals. Compute conservative projection minima and maxima. Compute both oriented gaps with downward rounding.

4.2.4. For an axis a, let g_lo be the proven lower bound on the positive projection gap and norm_hi the proven upper bound on the exact norm of a. Candidate v1 defines d_phys as the minimum clearance of the exact exported geometry. Certification requires at least one valid axis with g_lo >= upward_round(d_phys * norm_hi). Equality is accepted because the requirement is a non-strict minimum clearance. If no axis proves the bound, return NOT CERTIFIED. NOT CERTIFIED does not mean infeasible or overlapping.

4.2.5. Candidate v1 uses physical minimum clearance of the exact exported set, not a computational separation target. The numeric range and value of d_phys remain owner parameters; do not invent them.

### 4.3 Interval arithmetic primitives

The candidate numerical layer uses finite closed intervals. Every primitive returns a finite outward enclosure or NOT CERTIFIED.

For A=[a_lo,a_hi] and B=[b_lo,b_hi]:
- AddI uses outward lower/upper sums.
- MulI uses the hull of all four endpoint products with directed/outward rounding.
- SquareI is a dedicated correlated operation: if 0 is in A, lower bound is exact +0 and upper is max(a_lo^2,a_hi^2); otherwise use the endpoint squares in monotone order.
- DivI is allowed only if 0 is not in B; otherwise NOT CERTIFIED.
- SqrtI is allowed only if a_lo >= 0; otherwise reject rather than clip.
- DotI and SAT projection use the same sound product/sum primitives and preserve interval dependency where needed.

A plain round-to-nearest result is not an interval enclosure unless a separate proof establishes the required bound. If a finite enclosure cannot be established, the operation returns NOT CERTIFIED; it must not saturate to DBL_MAX or silently clip.

### 4.4 TwoSum and IntervalAdd

Candidate v1 accepts the published Knuth TwoSum theorem as an external mathematical lemma, citing the supplied paper Fast High Precision Summation, Algorithm 2.4 and equation (2.11). The candidate operation graph must match every intermediate and rounding point exactly. This acceptance is a specification choice, not proof that the target compiler/runtime preserves the graph.

For the stated input domain |a|,|b| <= 2^1020, finite binary64 operands, round-to-nearest, gradual underflow and no reassociation, the source derives finite intermediate bounds through db. Final residual safety relies on the exact-transform theorem, not on the loose sum of residual operand magnitudes.

Given exact x+y=s+e:
- AddDown(x,y) returns nextDown(s) if e<0, otherwise s.
- AddUp(x,y) returns nextUp(s) if e>0, otherwise s.
An infinite neighbor or unsupported floating-point environment yields NOT CERTIFIED.

This rule is sound only when the exact TwoSum identity and runtime arithmetic premises hold. It is not by itself proof of compiler or hardware conformance.

### 4.5 Composition and range guards

For interval I=[lo,hi], define beta(I)=max(abs(lo),abs(hi)). If beta(A), beta(B) <= M, the exact endpoint sum has magnitude at most 2M. This proves a local one-call bound, not closure of the same M-bounded domain under arbitrary composition.

Before a result is consumed by another TwoSum call whose precondition is |endpoint|<=M, check the actual finite binary64 endpoints. A static bound above M means NOT PROVEN IN DOMAIN for that consumer; it does not prove the actual runtime endpoint exceeds M. A runtime guard may accept the actual value if it satisfies the next consumer's precondition.

All intermediate values and certificates remain staged until every DAG node and consumer guard passes. A partial certificate is not externally observable. Terminal-output range is defined by the terminal certificate's own contract; do not automatically apply a downstream TwoSum input limit to a terminal value that is never consumed by TwoSum.

The transfer rules for MulI, SquareI, DivI, SqrtI, DotI and SAT are selected as the candidate semantic API. Their concrete outward binary64 primitives, exact bound arithmetic and target conformance remain implementation blockers. Any primitive that cannot prove a finite enclosure returns NOT CERTIFIED.

## 5. Transactions, model integrity and determinism

5.1. Atomic failure: any invalid input, failed geometry predicate, infeasible ownership partition, failed clearance certificate or postcondition failure leaves geometry, topology, trims, spatial indexes, revision and Undo state unchanged.

5.2. Semantic no-op: an operation that leaves the canonical model state unchanged does not create a revision or Undo entry. The canonical state definition must include all persisted logical state and exclude only explicitly declared derived state.

5.3. Undo/Redo: Undo restores the prior canonical committed state; Redo restores the corresponding committed state. Candidate v1 treats one completed user gesture as one atomic history entry; Cancel restores the state at gesture start and creates no history entry. A compound operation must be one explicit transaction.

5.4. Preview/commit: preview and commit use the same model revision, candidate stations, ports, topology and numeric profile. If any relevant input changes, preview is invalidated before commit.

5.5. Spatial indexes: every index snapshot is revision-bound. Candidate v1 aborts a stale preview/commit, rebuilds the index from the current revision, and requires a fresh preview. Automatic rebase is not permitted.

5.6. Persistence: save/load preserves stable IDs, logical topology, constraints, detach/pin state, accepted parameters and the declared canonical representation. Detached relations are excluded from AutoJoin until an explicit Attach command commits them. Strict import rejects invalid or inconsistent topology. Recovery import may preserve salvageable data only with explicit diagnostics and a non-valid/recovery state; it must not silently convert recovered data into a valid committed model. Format schema and migration rules remain open.

5.7. Determinism: for identical canonical input state and numeric profile, candidate output must be invariant under input permutation. Candidate v1 rejects unresolved coincident geometry and uses stable unique IDs for remaining equal-event tie-breaks. Canonical physical boundaries are oriented CCW with material interior on the left; exact vertices are ordered deterministically. R-07 host/branch priority remains unresolved; if ownership cannot be uniquely determined from explicit model state, the edit fails with OWNERSHIP_CONFLICT.

5.8. Pinning: a pinned node is excluded from automatic movement, AutoJoin relocation and automatic trim-driven displacement. A command that would move a pinned node fails atomically unless the user explicitly unpins it in a separate committed operation.

## 6. Failure result taxonomy

The candidate distinguishes at least these semantic classes; exact public error IDs and payload schemas remain owner decisions:
- INVALID_INPUT: outside the declared geometric/numeric domain.
- INFEASIBLE: a proved constraint system has no solution under the selected policy.
- NOT_CERTIFIED: available predicates or interval bounds cannot prove the required property.
- STALE_REVISION: preview/index/input revision no longer matches commit revision.
- OWNERSHIP_CONFLICT: endpoint trim or port ownership cannot be represented under the selected policy.
- NUMERICAL_PRECISION_EXCEEDED: required interval/error budget cannot be met.
- INTERNAL_INVARIANT_FAILURE: arrangement or postcondition contradicts a proven precondition.

NOT_CERTIFIED MUST NOT be reported as INFEASIBLE. A failed fast sufficient condition MUST NOT be reported as proof of infeasibility.

## 7. Candidate closure gates

| Gate | Candidate status |
|---|---|
| Source coverage PART-001…PART-019 | VERIFIED against current EAX mirror and manifest identity; concatenation check not re-executed in this turn |
| Working R-ID register R-07…R-29 | VERIFIED as non-normative traceability anchors |
| B01/B02/B03 mathematical contradictions | PROVEN / CONTRADICTED as written |
| S1–S4 positive half-strip theorems | PROVEN under exact finite positive-thickness common-node premises |
| Local ownership and port semantics | PARTIALLY FORMALIZED; owner and numeric gates remain |
| EPC pairwise oracle | PROVEN under exact orthonormal footprint assumptions; clauses 2–5 partly conditional/open |
| Coupled station solver | Pairwise active-piece construction PROVEN; rational pairwise oracle and small-instance exact rational coupled reference solver VERIFIED; production solver, portable certificates and algebraic backend NOT IMPLEMENTED; owner ratification OPEN |
| SAT/interval numerical verifier | SEMANTICALLY SPECIFIED IN PART; exact outward primitives and target conformance open |
| TwoSum external theorem | Source mapping verified; adoption/self-contained proof decision open |
| Production implementation conformance | UNKNOWN / NOT TESTED |
| Product tests and supported ABI conformance | NOT EXECUTED |
| Owner decisions | OPEN |
| Implementation Gate | NOT AUTHORIZED |

This candidate is suitable for owner review and independent red-team review. Conservative v1 defaults have been selected where a safe deterministic policy is derivable; remaining product parameters and semantics are listed in the Owner Decision Register. It is not an approved implementation contract.


---

# Rev 2.7 candidate amendment — R-10 oblique bevels and R-27 physical trim ownership

**Amendment date:** 2026-12-13  
**Status:** PROPOSED ENGINEERING SEMANTICS / NOT OWNER-RATIFIED  
**Supersedes where conflicting:** §§3.3.2–3.3.6, §3.5.5, and the scalar-only interpretation of §3.5.8.1.  
**Source boundary:** PART-001.md:90 and PART-002.md:27–41 remain unchanged and do not supply a normative bevel-cutoff policy.

## A.1. Finding and correction boundary

Rev 2.6 represents a local interface port as a full cross-section at one scalar station \(s=\tau\). That is exact for a perpendicular cutoff line. It is not a complete representation of a general oblique cutoff line intersecting the two offset supporting lines at different longitudinal stations.

R-10 still does not select the cutoff line or define how its parameters are generated. Rev 2.7 specifies the geometry and ownership data required **once a cutoff line is supplied**; it does not invent the missing R-10 policy.

The exact corrected rational fixture is in ADR006_STAGE3_R10_R27_BEVEL_INTERVAL_COUNTEREXAMPLE_CORRECTION_20261213.md. It supersedes the B-end coordinate construction in the earlier reconciliation report.

## A.2. Canonical local frame and bevel construction

For one directed half-edge, let:

- \(E\) be its endpoint/node origin;
- \(u\) be the unit tangent directed from that endpoint into the finite wall edge;
- \(n\) be the corresponding unit normal;
- \(h_L>0\), \(h_R>0\) be the left and right half-thicknesses;
- \(L>0\) be the finite edge length.

The offset supporting lines are:

\[
\mathcal L_L=\{E+s u+h_L n:s\in\mathbb R\},\qquad
\mathcal L_R=\{E+s u-h_R n:s\in\mathbb R\}.
\]

A supplied bevel cutoff line is represented as:

\[
\mathcal C=\{x:m\cdot(x-E)=\kappa\},\qquad m\ne0.
\]

A unique intersection with both offset supporting lines requires \(m\cdot u\ne0\). Normalize the sign of \((m,\kappa)\) so that \(a=m\cdot u>0\), and write \(b=m\cdot n\). The exact side stations are:

\[
s_L=\frac{\kappa-h_Lb}{a},\qquad
s_R=\frac{\kappa+h_Rb}{a}.
\]

The physical port endpoints are:

\[
P_L=E+s_Lu+h_Ln,\qquad
P_R=E+s_Ru-h_Rn.
\]

The physical port is the complete segment \([P_L,P_R]\). Its centreline intersection is the derived scalar metadata:

\[
\tau=\frac{\kappa}{a}
=\frac{h_Rs_L+h_Ls_R}{h_L+h_R}.
\]

The difference between side stations is:

\[
s_L-s_R=-\frac{(h_L+h_R)b}{a}.
\]

Therefore \(s_L=s_R=\tau\) if and only if \(b=0\), i.e. the cutoff line is perpendicular to the half-edge centreline. For an oblique cutoff, the physical port is not a perpendicular cross-section at \(\tau\).

The candidate requires \(s_L,s_R\in[0,L]\). A zero-length/collapsed endpoint cap or any unresolved degenerate output returns NOT CERTIFIED until its topology is separately defined. A parallel cutoff (\(m\cdot u=0\)), non-finite coefficient, or missing cutoff line also returns NOT CERTIFIED; it must not be repaired by substituting a scalar station.

## A.3. Physical endpoint ownership and finite-edge compatibility

For a wall edge directed globally from endpoint A to endpoint B, define the A frame by \((u,n,h_L,h_R)\). The B frame is directed inward, so \(u_B=-u\), \(n_B=-n\), and the side thicknesses swap: \(h_{B,L}=h_R\), \(h_{B,R}=h_L\).

Let the four exact side stations be \(s_{A,L},s_{A,R},s_{B,L},s_{B,R}\), measured inward from their respective endpoints. The physical no-overlap conditions on the two offset sides are:

\[
s_{A,L}+s_{B,R}\le L,\qquad
s_{A,R}+s_{B,L}\le L.
\]

The cross-side pairing is intentional: A-left and B-right lie on the same global offset supporting line; A-right and B-left lie on the other.

For any transverse coordinate \(q\in[-h_R,h_L]\), the longitudinal coordinate of each oblique cutoff boundary is affine in \(q\). The difference between the B-side and A-side boundary coordinates is therefore affine in \(q\). Its non-negativity at both closed interval endpoints is necessary and sufficient for non-negative separation across the complete wall thickness. Thus the two side inequalities above are the exact finite-edge compatibility test for the two affine cutoff boundaries under these premises.

The centreline stations are derived by linear interpolation:

\[
\tau_A=\frac{h_Rs_{A,L}+h_Ls_{A,R}}{h_L+h_R},\qquad
\tau_B=\frac{h_Ls_{B,L}+h_Rs_{B,R}}{h_L+h_R}.
\]

Consequently:

\[
\tau_A+\tau_B=
\frac{h_R(s_{A,L}+s_{B,R})+
h_L(s_{A,R}+s_{B,L})}{h_L+h_R}.
\]

It follows that \(\tau_A+\tau_B\le L\) is necessary but not sufficient for physical non-overlap. If both side inequalities hold and \(\tau_A+\tau_B=L\), positivity of both half-thicknesses forces both side sums to equal \(L\); the two canonical physical port segments then coincide after orientation normalization. Without the side inequalities, scalar equality alone does not establish a shared seam.

The regular wall body is the closed region between the two physical cutoff segments and the two offset supporting lines, with ownership determined by the side-wise inequalities. It is not defined solely by the centreline interval \([\tau_A,L-\tau_B]\). If either side inequality is violated, the two endpoint-owned physical trim regions overlap and the edge is rejected atomically; it is not clamped.

A shared seam identity may be created only after the two physical port segments are proven identical after orientation normalization, including exact endpoint coordinates and stable logical ownership identity. Equality of centreline stations alone is insufficient.

## A.4. Replacement for scalar-only local clipping and port clauses

For a supplied oblique trim boundary, the local endpoint-owned physical footprint is the intersection of the finite half-strip with the endpoint-containing closed half-plane bounded by the cutoff line. Its interface port is the exact segment \([P_L,P_R]\), not the full cross-section at \(s=\tau\).

The logical edge record MUST retain, at minimum:

1. Stable Wall ID and stable logical edge/half-edge ID.
2. Endpoint ID and directed orientation.
3. Left/right side correspondence under orientation reversal.
4. Exact physical port endpoints \(P_L,P_R\) or an equivalent exact canonical representation.
5. The cutoff-line/supporting-line construction data needed to reproduce those endpoints.
6. Derived centreline station \(\tau\), explicitly marked as metadata rather than a complete physical trim.
7. Physical endpoint-ownership and regular-body compatibility result.
8. A shared seam ID only after physical segment coincidence has been certified.

R-27 maps the logical half-edge identity and orientation to this physical trim-boundary record. It MUST NOT reduce an oblique physical trim to a scalar interval without retaining the exact physical boundary and side mapping.

## A.5. EPC solver scope restriction

The Rev 2.6 pairwise active-piece oracle and coupled rational reference solver consume scalar stations and perpendicular cross-section ports. Their proofs and CI evidence remain valid only for that declared scalar-port subdomain.

They MUST NOT be presented as complete for arbitrary oblique ports. Until an exact pairwise oracle and complete coupled solver consume the physical port segment/trim-boundary records defined above, any EPC request involving a general oblique port returns NOT CERTIFIED with an explicit unsupported-general-oblique-port reason. The solver MUST NOT replace the port by its centreline cross-section or optimize missing R-10/R-27 trim data.

The nonparticipant-input boundary in §3.5.8.1 is extended accordingly: where an endpoint is not an EPC-selected variable, the external R-10/R-27 process must supply the complete accepted physical trim-boundary record, not only \(\tau\). Scalar-only input remains admissible solely in the perpendicular-port subdomain.

## A.6. Required exact verification fixtures

The finite acceptance register for the R-10/R-27 amendment MUST include:

- Perpendicular cutoff: \(m\cdot n=0\) gives \(s_L=s_R=\tau\).
- Oblique cutoff: exact endpoints lie on their corresponding offset supporting lines and side stations differ.
- Asymmetric thickness: the formulas and centreline interpolation remain correct for \(h_L\ne h_R\).
- Orientation reversal: the same global physical port is reconstructed after reversing \(u,n\) and swapping left/right thicknesses.
- Two-ended compatibility: both side inequalities pass, fail, and reach equality independently.
- Scalar equality trap: \(\tau_A+\tau_B=L\) with unequal ports and one side-overlap is rejected.
- Shared seam: both side sums equal \(L\) and exact physical port endpoints coincide after orientation normalization.
- Degeneracies: \(m\cdot u=0\), missing cutoff data, non-finite coefficients, and out-of-edge side stations return NOT CERTIFIED or the explicitly selected invalid-input result; none are silently coerced.

These are required fixture specifications. Unless a named test run is cited, they are NOT EXECUTED.

## A.7. Status and proof boundary

- R-10 radial scaling contradiction: PROVEN under PART-002 premises.
- General offset-line/cutoff-line intersection formula: PROVEN under the premises in §A.2.
- Side-wise finite-edge compatibility for two affine cutoff boundaries: PROVEN under the premises in §A.3.
- Scalar equality as a sufficient condition without side-wise compatibility: CONTRADICTED.
- R-10 cutoff-line selection/generation policy: UNDERSPECIFIED.
- R-27 logical-to-physical trim ownership mapping: candidate interface specified, source requirement remains UNDERSPECIFIED pending owner ratification.
- General oblique EPC oracle/coupled solver: NOT IMPLEMENTED / NOT VERIFIED.
- Stage 3 and ADR-006: OPEN.
- Implementation Gate: NOT AUTHORIZED.


## A.8. Exact asymmetric-width regression evidence

The six exact-rational tests specified in A.6 for asymmetric physical-port identity were added in commit a8dcf60e6709ba731db788a3ae8ac911a2f39b78. GitHub Actions run 49088427615 completed SUCCESS on that exact head SHA. The validate job passed Python syntax validation and the complete regression suite: 252 tests in 38.877 seconds, terminal result OK. The six new test methods are present in the job log and each ended `ok`.

The analyze job was SKIPPED by the pull_request event policy. This is CI verification, not a GigaChat review or an Independent Auditor verdict. The run verifies the exact rational research tests only; it does not establish production geometry conformance, owner approval, general oblique EPC solver completeness, or Stage 3 closure.


## A.9. Oblique short-wall regime classification

For the Rev 2.7 physical side sums \(U=s_{A,L}+s_{B,R}\) and \(D=s_{A,R}+s_{B,L}\), the scalar condition \(\tau_A+\tau_B\le L\) is not a sufficient physical compatibility test. The exact geometric regimes are:

- \(U<L\) and \(D<L\): POSITIVE_BODY, with a strictly positive longitudinal gap through the full wall thickness.
- Exactly one of \(U,D\) equals \(L\), and the other is smaller: TAPERED_CONTACT. The two physical ports share one endpoint but are not the same complete segment. Acceptance versus controlled rejection remains an owner decision.
- \(U=D=L\): SHARED_SEAM. Both physical port endpoints coincide after orientation normalization; a single seam identity or explicit rejection must be selected by the owner.
- \(U>L\) or \(D>L\): OVERLAP. Separate endpoint-owned trims overlap. Strict atomic rejection versus a separately specified super-junction cluster remains an owner decision.

The exact affine-gap proof and counterexamples are recorded in ADR006_STAGE3_R10_R27_SHORT_WALL_REGIMES_20261213.md. Six exact-rational tests were added in .github/scripts/test_adr006_r10_r27_short_wall_regimes.py and CI-VERIFIED on commit 2b97b25800121d9e808e8d9e3f61f4266b482545 by run 49088738031 (258 tests passed; analyze skipped). This amendment does not select owner policy for TAPERED_CONTACT, SHARED_SEAM or OVERLAP and does not authorize implementation.


## A.10. A–Z engineering completion control and traceability

The NAGAPLAS Engineering Assistant A–Z Completion Control program contains 306 cross-project capability and delivery items. It governs the engineering-assistant programme; it is not part of ADR-006's geometric semantics and MUST NOT be copied wholesale into this contract or treated as a source of geometric requirements.

ADR-006 work that materially exercises A–Z items MUST be mapped to the exact canonical item IDs in the shared operational ledger. The mapping records activity and evidence; it does not itself change an item's state. An A–Z state may transition only when that item's own acceptance condition has passed and its evidence record is complete.

The operational ledger is maintained outside this contract at:

- `2nw8m4zf5y-jpg/NAGAPLAS-EAX/docs/engineering/assistant-completion-status.md`
- Canonical registry mirror: `docs/engineering/a-z-program.md`
- Historical release snapshot: `docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md`

The initial operational-ledger bootstrap was committed on the ADR-006 engineering branch at commit `a29c15a4381f2b41a53620448be95eefa230a031`. Its source baseline was recovered from the private Engineering Assistant v0.3.22 package; the embedded snapshot itself identifies its historical checkpoint as v0.3.8. The imported baseline counts are DONE 24, IMPLEMENTED_NOT_VERIFIED 2, BLOCKED 1, NOT_STARTED 279. These counts are historical starting states, not fresh v0.3.22 acceptance results.

The ledger's A–Z status is a separate governance axis. It MUST NOT be used as evidence that an ADR-006 stage is closed, that an owner decision has been made, that an independent audit has passed, or that the Implementation Gate is authorized. ADR-006 stage closure continues to be governed only by this contract's own requirements, proof obligations, independent review, and explicit owner acceptance.


# Rev 2.8 candidate amendment — Stage 3 secondary-certificate verifier adversarial evidence

## A.11. Secondary lexicographic proof-verifier adversarial checks (2026-12-14)

This section records verification evidence for the existing scalar-station/perpendicular-cut research certificate path. It adds no new geometric requirement, does not select an R-10 cutoff policy, does not resolve R-27 owner semantics, and does not authorize product implementation.

### A.11.1. Candidate synchronization correction

The selected source working copy and its manifest were checked across the EAX and Documents repositories:

- Source working-copy Git blob SHA in both repositories: `466b71306cae2386509850c798c60c57974ef5cb`.
- Source-manifest Git blob SHA in both repositories: `65b1d6c36b5adff05482b3af55edc9eda2cd1d94`.
- Manifest SHA-256 for the reconstructed 19-part source: `4e441480c853f6fd9930b50bcc6d484d1a259b2b05432d7c473533ec597a9f78`.
- Source extent: 19 parts, 1,649 lines, 148,267 Unicode characters.

The earlier Documents Rev 2.7 main candidate copy was not byte-identical to the EAX Rev 2.7 candidate and omitted §§3.5.10–3.5.13. Rev 2.8 restores the complete EAX candidate text before adding this evidence section. The previous Documents copy is retained as a pre-synchronization historical artifact.

### A.11.2. Exact adversarial test evidence

The following regression methods were added to `.github/scripts/test_adr006_epc_algebraic_lp_certificates.py`:

1. `test_secondary_equality_prefix_tampering_is_rejected` — a modified certified total-trim equality-prefix value is rejected by the independent verifier.
2. `test_secondary_later_station_stage_tampering_is_rejected` — a modified later stable-ID station-stage value is rejected.
3. `test_secondary_station_stage_omission_is_rejected` — omission of a required station stage is rejected.
4. `test_secondary_certificate_budget_exhaustion_fails_closed` — exhausted aggregate certificate-search budget returns `NOT CERTIFIED` and emits neither a primary nor a secondary partial certificate bundle.

Exact test commit: `6ad50a393119f62ddbbe6d1158da34e8ca10aa85`.  
GitHub Actions run: `49249087772`, workflow `NAGAPLAS EAX GigaChat Issue Runner`.  
Validate job: `SUCCESS`; Python syntax validation: `SUCCESS`; full regression suite: **362 tests in 117.598 seconds, terminal result OK**. All four new methods and all seven completion-ledger integrity methods are present in the inspected job log and passed. Analyze job: `SKIPPED` by pull-request event policy.

The tests are committed on Draft PR #118, stacked on the ADR-006 candidate branch. They do not modify the solver or verifier implementation; they harden evidence for existing verifier rejection and fail-closed behavior.

### A.11.3. Current proof boundary

- Primary multiquadratic primal/dual/Farkas certificates and the independent verifier: IMPLEMENTED / CI-VERIFIED for the declared finite assignment model.
- Sequential secondary total-trim and stable-ID station certificates: IMPLEMENTED / CI-VERIFIED for the scalar-station/perpendicular-cut research subdomain.
- Equality-prefix tampering, later station-stage tampering, missing station-stage and certificate-budget exhaustion: CI-VERIFIED by the exact run above.
- EPC-026 safe branch-and-bound and EPC-027 complete search-tree certificate: NOT IMPLEMENTED.
- General-oblique coupled EPC: NOT IMPLEMENTED / NOT VERIFIED.
- R-10 cutoff generation and R-27 physical ownership policy: UNDERSPECIFIED / owner decision pending.
- Production geometry, Native/Kotlin parity, target ABI conformance and product conformance: NOT VERIFIED.
- Independent Auditor acceptance: NOT CONDUCTED.
- Owner acceptance: NOT RECORDED.
- Implementation Gate: NOT AUTHORIZED.

This evidence does not close Stage 3 or ADR-006 and does not promote any candidate clause to an approved normative requirement.


# Rev 2.9 candidate amendment — exhaustive algebraic search-tree certificate

## A.12. Complete unpruned Cartesian search-tree certificate (2026-12-14)

This section specifies the research proof artifact emitted by the multiquadratic coupled-LP reference solver. It certifies complete finite active-piece assignment coverage. It does not claim branch pruning or a performance improvement.

### A.12.1. Finite assignment domain

Let the canonical ordered directed-pair list be (P=(p_1,ldots,p_n)). For each pair (p_i), let its normalized active-piece index set be (I_i={0,ldots,k_i-1}), where every (k_ige1). The complete assignment domain is the finite Cartesian product

[
mathcal A=I_1	imescdots	imes I_n,qquad
|mathcal A|=prod_{i=1}^{n}k_i.
]

A prefix of depth (d) is a tuple ((a_1,ldots,a_d)) with (a_iin I_i). The empty tuple is the root prefix.

### A.12.2. Tree construction and completeness theorem

The solver emits schema `nagaplas.epc-coupled-algebraic-search-tree.v1` with:

- the canonical ordered-pair list and piece count for each pair;
- a root node with the empty prefix;
- one branch node for every prefix of depth (d<n);
- exactly one child for each next piece index (jin I_{d+1}), in ascending index order;
- one leaf for every full assignment at depth (n);
- a zero-based mixed-radix assignment index on each leaf;
- the explicit policy `NO_PRUNING_FULL_CARTESIAN_TREE`.

**Theorem (complete one-to-one leaf coverage).** Under the finite nonempty piece-domain assumptions above, the emitted tree has exactly one leaf for every assignment in (mathcal A), and no other leaves.

**Proof.** For any assignment (a=(a_1,ldots,a_n)inmathcal A), the root is unique and, at each depth (d<n), the branch contains exactly one child labelled by (a_{d+1}). Induction on depth therefore yields a path to a leaf with prefix (a). Hence every assignment has a leaf. Conversely, every leaf is reached only by a sequence of child labels, each validated as an element of the corresponding (I_i); its full prefix is therefore an element of (mathcal A). If two leaves represented the same assignment, their root-to-leaf paths would have the same child label at every depth. Because each branch has exactly one child for each label and the verifier rejects shared/revisited nodes, those paths would be identical, so the leaves would be the same node. Thus the mapping is injective as well as surjective. (square)

The leaf assignment index is the mixed-radix rank

[
r(a_1,ldots,a_n)=
sum_{i=1}^{n}a_iprod_{j=i+1}^{n}k_j.
]

This is a bijection from (mathcal A) to ({0,ldots,prod_i k_i-1}). The verifier recomputes this rank and requires each leaf to reference the assignment record with the same canonical piece-index tuple.

The exact node count is

[
N_{mathrm{nodes}}=sum_{d=0}^{n}prod_{i=1}^{d}k_i,
]

where the empty product for (d=0) is one.

### A.12.3. Independent verifier obligations

The Fraction-based independent verifier reconstructs the canonical pair order and piece counts from raw inputs, then checks:

1. exact schema, pair order, piece counts, assignment count and node count;
2. one unique root and contiguous unique node identifiers;
3. every branch's depth, pair identity and complete child-label set (0,ldots,k_{d+1}-1);
4. every child prefix equals its parent prefix extended by its edge label;
5. no cycles, shared children, duplicate visits or disconnected nodes;
6. every leaf has the correct mixed-radix assignment index;
7. every leaf maps to exactly one existing primal/dual or Farkas assignment record;
8. the leaf set equals the complete assignment-index set.

The verifier imports neither the research solver nor the multiquadratic field implementation. The existing certificate verifier separately reconstructs each assignment LP and verifies the primary primal/dual/Farkas identities and secondary lexicographic proof stages.

### A.12.4. Resource boundary and fail-closed behavior

The solver accepts `max_search_tree_nodes` (default 250,000). If the exact preflight node count exceeds this limit, the result is `NOT CERTIFIED` with reason `ALGEBRAIC_SEARCH_TREE_NODE_LIMIT`; no primary or secondary proof bundle is emitted. Invalid boolean, non-integer or nonpositive limits are rejected.

### A.12.5. Exact implementation and CI evidence

- Solver commit: `e1c25613a8e79f4a8f9c2098534866b8efec5a77`.
- Independent verifier commit: `91c026a1d81988c95a7b9b1a0f486ecba78a2f65`.
- Test commit: `171155f6bb5b43aedecc01288594277ab8cd7a2d`.
- Workflow run: `49250360857`; validate SUCCESS; Python syntax validation SUCCESS; full suite **366 tests in 92.656 seconds, terminal OK**; all four new search-tree tests and all seven completion-ledger integrity tests passed; analyze SKIPPED by pull_request event policy.
- Draft PR #121 is stacked on PR #118; neither PR is merged.

### A.12.6. Explicit limits

This is a complete **unpruned** search tree. It performs no partial-node LP relaxation and no branch pruning. It therefore does not implement EPC-026 safe branch-and-bound. No branch is discarded, so no partial-node dual upper-bound or Farkas prune witness is claimed.

EPC-027 is IMPLEMENTED / EXACT-HEAD CI-VERIFIED for the declared finite bounded multi-pair algebraic model: primary primal/dual/Farkas objects, sequential secondary certificates, and complete unpruned search-tree coverage are all checked by the independent verifier. Integration review, independent audit and owner acceptance remain open. EPC-026 safe partial-node relaxation and pruning obligations remain NOT IMPLEMENTED.

General-oblique coupled EPC, R-10 cutoff generation, R-27 physical ownership policy, production geometry, Native/Kotlin parity, target ABI conformance, Independent Auditor acceptance and owner acceptance remain open. Stage 3 and ADR-006 remain OPEN; Implementation Gate remains NOT AUTHORIZED.


# Rev 3.1 candidate amendment — online proof-carrying branch-and-bound

## A.13. Prefix relaxations and the safe-pruning theorem

### A.13.1. Definitions

Let the canonical directed-pair order be P=(p₁,…,pₙ). Let B denote the base LP constraints: station non-negativity, the non-negative common slack variable, the common-slack-to-station bounds, physical edge ownership constraints, and any fixed nonparticipant-station constraints.

For each pair pᵢ and active piece choice j, let Cᵢ,ⱼ denote the three exact linear inequalities contributed by that selected piece. A prefix of depth d is q=(q₁,…,q_d), with 0≤d≤n. Its partial relaxation is:

    R(q) = B ∩ ⋂ᵢ₌₁ᵈ Cᵢ,ᵩᵢ

A full assignment a=(a₁,…,aₙ) extending q has feasible set:

    F(a) = R(q) ∩ ⋂ᵢ₌d₊₁ⁿ Cᵢ,ₐᵢ

Therefore F(a) ⊆ R(q) for every completion a of q.

Let c select the common slack coordinate Δ. When the partial LP is feasible and bounded, define:

    U(q) = max { cᵀx : x ∈ R(q) }

Let Δ_inc be the primary value of an already certified feasible complete assignment. It is an incumbent lower bound on the global primary optimum.

### A.13.2. Theorem: descendant infeasibility and upper-bound safety

**Theorem A.13.1.** Under the finite active-piece model and bounded base LP:

1. If R(q) is infeasible, every full assignment extending q is infeasible.
2. If R(q) is feasible with exact optimum U(q), every full assignment extending q has primary optimum at most U(q).
3. If U(q) < Δ_inc, no descendant can improve or tie the current primary incumbent.
4. If U(q) = Δ_inc, the prefix MUST NOT be pruned by the primary bound alone, because descendants may still participate in the secondary total-trim and stable-ID lexicographic optimum.

**Proof.**

For item 1, every descendant feasible set is a subset of R(q). A subset of an empty set is empty.

For item 2, every descendant feasible point is also feasible for R(q). Maximizing the same linear objective over the superset cannot yield a smaller upper bound than maximizing it over a descendant subset.

For item 3, every descendant primary value is at most U(q), which is strictly below a certified feasible incumbent. It therefore cannot improve or tie that incumbent.

For item 4, equality does not exclude a descendant with the same primary value. Such a descendant can still improve a secondary objective. Strict inequality is therefore necessary for primary-only pruning. QED.

The boundedness premise is supplied by the finite physical edge domain, nonnegative station coordinates, and the base constraints that bound the common slack by every participating station. Any input outside the declared finite model or any unresolved arithmetic causes NOT CERTIFIED; it is not silently assigned a fallback result.

### A.13.3. Required exact witnesses

A partial infeasibility witness is a normalized Farkas certificate over the reconstructed prefix rows:

- z ≥ 0;
- A_qᵀ z = 0;
- b_qᵀ z = −1.

A feasible partial upper-bound witness contains a primal point and a dual multiplier vector:

- A_q x ≤ b_q;
- y ≥ 0;
- A_qᵀ y = c;
- cᵀ x = b_qᵀ y = U(q).

All equalities, inequalities, signs, field embeddings and objective values are checked exactly in the declared ordered multiquadratic field. A missing, malformed, noncanonical, over-budget or unverifiable witness is NOT CERTIFIED.

## A.14. Online deterministic DFS Branch-and-Bound

### A.14.1. Execution semantics

The research reference solver uses deterministic depth-first traversal over the canonical pair order. For each branch node, active-piece choices are generated in ascending piece-index order. The incumbent is initially absent and is updated only after a complete assignment has been solved and its exact primary primal/dual proof has been constructed.

At a non-leaf prefix whose depth is below max_relaxation_depth:

1. Reconstruct the partial LP from the base constraints and only the assigned pair-piece constraints.
2. If the LP is infeasible, emit PRUNED_INFEASIBLE with its normalized Farkas witness.
3. If the LP is feasible, emit its exact primal/dual upper-bound witness.
4. If an incumbent exists and U(q) < Δ_inc, emit PRUNED_BOUND.
5. Otherwise emit BRANCH and cover every piece choice for the next pair.

A leaf emits LEAF and exactly one complete-assignment proof record, either OPTIMAL with primal/dual witnesses or INFEASIBLE with a Farkas witness. A bound equal to the current incumbent is always expanded.

The search tree uses schema nagaplas.epc-coupled-algebraic-search-tree.v3 and mode ONLINE_DEPTH_FIRST_BRANCH_AND_BOUND.

### A.14.2. Causal incumbent evidence

Every visited node has a unique contiguous visit_order matching the deterministic DFS traversal. Every PRUNED_BOUND node additionally records:

- incumbent_assignment_index;
- incumbent_value;
- its exact partial-LP upper bound.

The cited incumbent must be an OPTIMAL leaf visited earlier in the same traversal. Its primal objective value must equal the incumbent value used by the prune, and the partial upper bound must be strictly lower. The verifier reconstructs DFS order and incumbent evolution; it rejects a noncausal incumbent reference, a future leaf, a changed value, or a branch node whose upper bound was already strictly below the incumbent available at that visit.

A branch node may have an upper bound below the final global maximum if a different branch later discovers a stronger incumbent. This is valid only when the node's bound was not below the incumbent that existed at its own visit. The visit-order replay distinguishes this valid extra exploration from an invalid prune or missed strict prune.

### A.14.3. Sparse leaf records and complete domain coverage

The certificate retains the full Cartesian assignment_count, but the assignments array contains records only for complete assignments actually reached as LEAF nodes. Each record is keyed by its mixed-radix assignment index and is ordered by that index.

The verifier proves that:

- every BRANCH node has exactly one child for every piece choice, with no duplicate or missing choice;
- every LEAF maps to exactly one explored assignment record;
- every explored assignment record maps to exactly one leaf;
- every pruned subtree covers all completions of its prefix;
- no assignment record is hidden under a pruned subtree;
- leaves plus certified pruned-subtree completions cover the full Cartesian assignment domain exactly once;
- node IDs and visit orders are unique and complete;
- covered_assignment_count = assignment_count.

No per-assignment proof record is fabricated for an assignment excluded by a valid partial-subtree proof.

### A.14.4. Independent verification and exhaustive differential oracle

The standalone verifier imports neither the research solver nor its multiquadratic field implementation. It reconstructs normalized inputs and prefix LP rows from raw pair, edge and fixed-station inputs, then independently checks exact primal, dual and Farkas identities, sparse leaf mapping, tree coverage, visit order, incumbent causality and resource accounting.

A test-only exhaustive Cartesian oracle visits every complete active-piece assignment without using the search tree or any pruning bound. It reconstructs LP rows through the verifier's separate Fraction-based input and row builder, then invokes the exact vertex-enumeration primitive to obtain each assignment's primary value. The differential tests compare every explored leaf against this oracle and require every omitted feasible assignment to be strictly below the exhaustive global maximum.

**Independence boundary:** the exhaustive oracle has an independent Cartesian traversal and independent verifier-side LP row reconstruction, but shares the exact vertex-enumeration primitive with the candidate solver. It is therefore a differential oracle for search, pruning and assignment coverage, not a fully independent second implementation of algebraic vertex enumeration. The standalone certificate verifier remains a separate arithmetic kernel for proof checking.

### A.14.5. Secondary-objective completeness

The primary bound is the only bound used for PRUNED_BOUND. Equal primary bounds remain searchable. The sequential secondary certificate bundle is constructed over the complete set of explored assignments whose exact primary value equals the final maximum. The strict-pruning theorem ensures that no primary-optimal assignment can be hidden in a bound-pruned subtree.

This amendment does not introduce an unverified secondary-objective pruning rule.

### A.14.6. Depth and resource boundaries

The default max_relaxation_depth=2 evaluates partial LP relaxations at prefix depths 0 and 1. Deeper non-leaf nodes are expanded with complete child coverage but without a partial LP bound. This is a deliberate finite research boundary, not a claim that arbitrary-depth relaxation is implemented.

Separate fail-closed budgets cover:

- complete assignment count (max_assignments);
- vertex-basis combinations for actually explored complete assignments (max_combinations, max_total_combinations);
- generated search-tree nodes (max_search_tree_nodes);
- aggregate partial-relaxation vertex-basis combinations (max_total_relaxation_combinations);
- partial-relaxation certificate-search attempts (max_total_relaxation_certificate_combinations);
- assignment and secondary proof-certificate search (max_total_certificate_combinations).

The tree records the actual explored assignment and relaxation vertex-basis counts. Exceeding any cap, unresolved arithmetic, a missing proof, verifier disagreement or incomplete tree coverage returns NOT CERTIFIED. A cap is not interpreted as evidence of infeasibility.

### A.14.7. Exact implementation evidence and limits

The online reference implementation and its sparse independent verifier are maintained in EAX PR #124, branch research/adr006-epc026-online-bnb-20261214. Exact code/test commit:

    bb194913f552ba700d2ae29f8cb105e915a69021

Exact workflow run:

    49267364326 — validate SUCCESS; Python syntax validation SUCCESS; complete regression suite 376 tests in 75.042 seconds, terminal OK; analyze SKIPPED by pull-request event policy.

The regression suite includes strict-bound-only pruning, equal-bound retention, Farkas pruning, tampered bound/Farkas witness rejection, missing explored-leaf rejection, causal incumbent tampering, exhaustive Cartesian differential comparison, actual explored-leaf budget accounting and the seven completion-ledger integrity tests.

The implementation is a bounded research/reference solver. It does not establish production geometry conformance, general-oblique EPC, deeper-than-configured relaxation levels, Native/Kotlin parity, target ABI behavior, independent Auditor acceptance or owner approval.

### A.14.8. Candidate disposition

- EPC-026: PARTIALLY IMPLEMENTED / EXACT-HEAD CI-VERIFIED for deterministic online DFS Branch-and-Bound with depth-limited partial relaxations and causal sparse-tree proofs.
- EPC-027: IMPLEMENTED / CI-VERIFIED for the finite bounded unpruned Cartesian tree baseline.
- Full production integration and arbitrary-depth partial relaxation: NOT IMPLEMENTED.
- General-oblique coupled EPC and remaining R-10/R-27 owner decisions: OPEN.
- Independent Auditor: NOT CONDUCTED.
- Owner acceptance: NOT RECORDED.
- Stage 3 and ADR-006: OPEN.
- Implementation Gate: NOT AUTHORIZED.
