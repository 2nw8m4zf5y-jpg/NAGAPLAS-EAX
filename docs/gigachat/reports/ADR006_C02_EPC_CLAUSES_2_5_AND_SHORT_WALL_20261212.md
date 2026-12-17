# ADR-006 C-02 — EPC clauses 2–5, endpoint ownership, and short-wall closure
**Date:** 2026-12-12  
**Mode:** DESIGN ONLY / READ-ONLY  
**Disposition:** Proposed independent research note; non-normative; not owner-approved; no implementation authorization.

## 1. Executive result

This note extends the pairwise EPC analysis to clauses 2–5 of §20, exact port conformity, and the short-wall equality/overlap regimes.

Results:

- **PROVEN:** the strict station test \(\tau_i>f_{ij}(\tau_j)\), where \(f_{ij}\) is the last station at which the full cross-section can meet \(Q_j\), is a sufficient condition for closed-port disjointness.
- **PROVEN:** that strict test is **not necessary** for EPC when endpoint-only contact is permitted by clause 1 and resolved by a deterministic ownership rule. An exact rational counterexample is given below.
- **PROVEN CONDITIONALLY:** if the local arrangement contains only boundaries/ports belonging to the clipped footprints \(Q_j\), clause 2 follows geometrically from clause 1 for relative-interior intersections. The arrangement's primitive inventory is not fully defined, so the implication is conditional.
- **UNDERSPECIFIED:** clauses 3 and 4 are representation/ownership postconditions, not consequences of set disjointness. Canonical segment identity, deduplication, and seam ownership need explicit definitions.
- **PROVEN:** reversed endpoint orientation with \(h_L\leftrightarrow h_R\) gives exact equality of the two physical port cross-sections when the centerline stations and endpoint coordinates are exactly consistent.
- **UNDERSPECIFIED / OWNER DECISION:** when \(\tau_A+\tau_B=\ell\), the regular-body interval collapses to one station and the two physical ports coincide. The contract still needs one global seam identity/ownership rule. When the sum exceeds \(\ell\), isolated junction ownership is infeasible; strict rejection versus super-junction clustering remains an owner decision.
- **PROVEN:** the margin-scaled fast path in §21.1 is sufficient only. Its failure is not proof of joint infeasibility. The exact joint station problem must remain the fallback.
- **OPEN:** numerical clearance closure remains blocked by the operation-level error proof and by the choice between intended geometry and exact exported binary64 geometry as the clearance target.

No production implementation, tests, source PART files, or normative ADR text were changed.

## 2. Scope and source coverage

The following source bundle was read from `data/adr006-source`:

| File | Local lines reviewed | Main clauses |
|---|---:|---|
| `PART-009.md` | 44–89 | §19.2–§19.4: trim partition, clipped footprints, ports, adjacent-node ownership |
| `PART-010.md` | 38–95 | §20.1–§20.4: EPC clauses 1–5, exact conformity, short-wall regime |
| `PART-011.md` | 1–73 | §20.5–§21.3: candidate tests, short-wall alternatives, margin-scaled fast path |
| `PART-012.md` | 1–66 | §21.4–§22.4: error budget, clearance semantics |
| `PART-013.md` | 13–76 | §23.1–§23.7: exported-geometry interval SAT verifier |
| `PART-014.md` | 1–28 | continuation of §23.7: certification status and axis bounds |

Corresponding working-source sections are §19 (source lines 815–917), §20 (918–1005), §21 (1006–1067), §22 (1068–1123), and §23 (1124 onward). These section/line references identify the working source; the cited PART-local ranges are the audit's local evidence references.

## 3. Formal model

For ray \(i\), let \((u_i,n_i)\) be an orthonormal basis, and let its positive transverse half-thicknesses be \(h_i^R,h_i^L>0\). Its clipped footprint and port are:

\[
Q_i(\tau_i)=\{N+s u_i+q n_i:0\le s\le\tau_i,\;-h_i^R\le q\le h_i^L\},
\]
\[
Port_i(\tau_i)=\{N+\tau_i u_i+q n_i:-h_i^R\le q\le h_i^L\}.
\]

For a pair \((i,j)\), write \(c=u_i\cdot u_j\), \(\sigma=u_i\times u_j\), so \(c^2+\sigma^2=1\), and:
\[
u_j=c u_i+\sigma n_i,\qquad n_j=-\sigma u_i+c n_i.
\]
A point \(N+v u_j+r n_j\) has i-coordinates:
\[
t=vc-r\sigma,\qquad q=v\sigma+rc.
\]

Define the compact feasible set:
\[
K_{ij}(\tau_j)=
\{(v,r):0\le v\le\tau_j,\;-h_j^R\le r\le h_j^L,\;-h_i^R\le v\sigma+rc\le h_i^L\}.
\]
If this set is nonempty, define:
\[
f_{ij}(\tau_j)=\max_{(v,r)\in K_{ij}(\tau_j)}(vc-r\sigma).
\]
Under positive half-thicknesses and \(\tau_j>0\), \(K_{ij}\) is nonempty and compact: choose \(r=0\) and a sufficiently small \(v\in(0,\tau_j)\), making \(|v\sigma|<\min(h_i^R,h_i^L)\) when \(\sigma\ne0\). Thus the maximum is attained.

For any station \(t>f_{ij}(\tau_j)\), the complete cross-section of ray \(i\) at \(t\) is disjoint from \(Q_j(\tau_j)\). Therefore \(\tau_i>f_{ij}(\tau_j)\) is a sufficient condition for the *closed* port to be disjoint from \(Q_j\). It is deliberately stronger than clause 1 when endpoint-only contact is allowed.

## 4. Finding EPC-01 — strict station threshold is sufficient, not necessary

**Severity:** MAJOR  
**Status:** PROVEN by exact rational counterexample  
**Source:** `PART-010.md:64-70` (EPC clause 1 and conservative station condition); source §20.2.

Choose exact rational direction coefficients:
\[
c=3/5,\qquad\sigma=4/5.
\]
Let \(\tau_j=1\), \(h_j^R=h_j^L=1/2\), and for ray \(i\), \(h_i^R=1/3\), \(h_i^L=1/2\). The clipped j-footprint is the rectangle:
\[
0\le v\le1,\qquad -1/2\le r\le1/2.
\]
The i-coordinate map is:
\[
t=(3v-4r)/5,\qquad q=(4v+3r)/5.
\]
For every point in that rectangle:
\[
t\le(3\cdot1-4\cdot(-1/2))/5=1.
\]
Equality requires simultaneously \(v=1\) and \(r=-1/2\), so the unique last-contact point is:
\[
(t,q)=(1,1/2)=(\tau_i,h_i^L).
\]
At \(\tau_i=1=f_{ij}(1)\), the closed port touches \(Q_j\) only at its positive transverse endpoint. Its relative interior \(q\in(-1/3,1/2)\) is disjoint from \(Q_j\). Therefore clause 1 can be satisfied at equality if, and only if, the separate endpoint-only ownership rule deterministically resolves this shared vertex. The strict condition \(\tau_i>f_{ij}\) rejects this feasible endpoint-owned case.

**Consequence:** keep \(\tau_i>f_{ij}\) as a simple sufficient fast path, not as the complete definition of EPC feasibility. If the owner chooses to forbid every endpoint touch, the stronger closed-port condition may instead be made normative.

**Candidate test:** exact rational fixture above. Expected result:
- strict closed-port mode: reject \(\tau_i=f_{ij}\);
- EPC endpoint-owned mode: accept only if the endpoint ownership oracle assigns the contact exactly once;
- no ownership rule: reject as unresolved, never silently accept.

## 5. Finding EPC-02 — clause 2 implication depends on arrangement inventory

**Severity:** MAJOR  
**Status:** PROVEN CONDITIONALLY / UNDERSPECIFIED  
**Source:** `PART-010.md:64-67`; local footprint and arrangement semantics in `PART-009.md:63-77`.

Assume every segment/edge of another primitive in the local arrangement is a subset of some other closed clipped footprint \(Q_j\), and every arrangement vertex is an endpoint or intersection of those same segments. If a foreign arrangement vertex or segment point \(x\) lies in \(\operatorname{relint}(Port_i)\), then \(x\in Q_j\) for some \(j\ne i\), contradicting clause 1. Under this restricted arrangement model, clause 2 is a geometric consequence of clause 1.

That implication does **not** follow if the arrangement also contains independent topology overlays, construction guides, non-incident edges, global clipping segments, or subdivision vertices not owned by a \(Q_j\). §19.2 explicitly excludes silent absorption of non-incident crossings, but the complete inventory of arrangement primitives and vertex-generating operations is not frozen here.

**Candidate contract clarification:** enumerate the exact local-arrangement input set:
1. boundaries of eligible clipped footprints \(\partial Q_j\);
2. canonical interface ports;
3. any additional topology/constraint segments, each with a named owner and eligibility rule.
Then specify whether clause 2 covers only foreign physical primitives or every segment/vertex in the arrangement. If additional overlays are present, clause 2 remains an independent postcondition.

## 6. Finding EPC-03 — clauses 3 and 4 are representation and ownership invariants

**Severity:** MAJOR  
**Status:** UNDERSPECIFIED  
**Source:** `PART-010.md:65-78`; `PART-009.md:63-77`.

Set disjointness is a property of geometric point sets. It does not by itself guarantee that the arrangement data structure stores the port as exactly one canonical segment, that duplicate coincident segment records are deduplicated, or that a seam carries a `PORT_EDGE` ownership tag and is omitted from the external contour stream.

The contract needs at least:
- a canonical segment identity derived from the exact endpoint pair plus the owning half-edge/port identity;
- a rule for degree-2 collinear subdivision vertices (retain or normalize away);
- a duplicate/coincident segment rule preserving logical IDs while emitting one physical segment;
- a total ownership classification distinguishing node-owned external fragments, port seams, and internal edges;
- a deterministic rule for endpoint-only contacts and shared vertices.

**Candidate postcondition:** each accepted port has exactly one canonical local-arrangement record with a stable port ID; it is tagged `PORT_EDGE`, is not emitted as an external contour fragment, and is linked to exactly one regular-body interface or to one explicitly declared shared seam. A partial/duplicate representation is a controlled contract failure.

## 7. Finding EPC-04 — orientation reversal proves port equality under exact station/coordinate premises

**Severity:** OBSERVATION  
**Status:** PROVEN under stated premises  
**Source:** `PART-009.md:78-89`; `PART-010.md:67-78`.

Let an edge run from A to B with exact length \(\ell\), direction \(u\), and normal \(n\). At A:
\[
P_A=\{A+\tau_Au+qn:-h_A^R\le q\le h_A^L\}.
\]
At B the outgoing orientation is reversed, \(u_B=-u\), \(n_B=-n\). If:
\[
B=A+\ell u,\quad \tau_A+\tau_B=\ell,\quad
h_B^L=h_A^R,\quad h_B^R=h_A^L,
\]
then:
\[
B-\tau_Bu=A+\tau_Au.
\]
Also \(q_B\in[-h_B^R,h_B^L]=[-h_A^L,h_A^R]\), and the B-oriented transverse coordinate maps to \(q=-q_B\), giving exactly \(q\in[-h_A^R,h_A^L]\). Hence \(P_A=P_B\) as point sets.

This proves the orientation-swap rule mathematically. It does not prove that independently rounded coordinates or independently generated IDs will be bit-identical. The implementation contract must use shared exact station/endpoint data or a canonical interface object before output rounding; a later snap-to-match repair is explicitly disallowed by §20.3.

## 8. Finding EPC-05 — equality short-wall regime has a zero-length body and a shared-port identity question

**Severity:** MAJOR  
**Status:** PROVEN geometry / UNDERSPECIFIED ownership  
**Source:** `PART-009.md:44-61,78-89`; `PART-010.md:84-95`; `PART-011.md:5-16`.

For \(\tau_A+\tau_B=\ell\), the regular-body interval is:
\[
[\tau_A,\ell-\tau_B]=[\tau_A,\tau_A],
\]
so its length is zero. The centerline ownership intervals meet at one parameter value and have no positive-length overlap or gap. Under the exact orientation/thickness premises in EPC-04, the two physical port cross-sections are the same geometric segment.

What remains undefined is the global representation of that coincident segment:
- one shared seam object with two endpoint-node references;
- one canonical owner plus a non-owning alias;
- or two local port records mapped to one deduplicated global segment.

These are not equivalent persistence/ownership contracts. A test saying “one shared station, no gap or double ownership” proves only the centerline partition unless it also asserts one physical seam identity and a deterministic global owner.

**Candidate acceptance invariant:** the zero-length regular body is represented explicitly as an empty interval (not as a zero-length physical wall polygon); the coincident cross-section has one canonical physical seam identity; both local endpoint records reference that identity; no external contour emits it twice. The owner must select the alias/ownership representation.

## 9. Finding EPC-06 — overlapping endpoint trims cannot be silently clamped

**Severity:** BLOCKER for isolated-junction acceptance; owner policy OPEN  
**Status:** PROVEN infeasibility of separate interval ownership when \(\tau_A+\tau_B>\ell\); policy UNDERSPECIFIED  
**Source:** `PART-009.md:44-61,78-89`; `PART-010.md:84-95`; `PART-011.md:1-27`.

If both endpoint junctions require their accepted minimum trim stations and the sum exceeds \(\ell\), no nonnegative regular-body interval can satisfy both. Reducing either trim violates its accepted local requirement; allowing both intervals to overlap creates double ownership. The only coherent outcomes are:
- strict atomic rejection (preserve model, topology, indexes, revision and Undo state); or
- a separately specified joint super-junction/cluster solver that replaces the two independent local domains and emits no internal port between clustered nodes.

The choice is a product/ownership decision, not a geometric theorem. Automatic per-run switching based on input order is prohibited by the source candidate.

## 10. Finding EPC-07 — fast-path and SAT claims must not be promoted into complete feasibility

**Severity:** MAJOR  
**Status:** PROVEN conditional algebra / numerical closure OPEN  
**Source:** `PART-011.md:32-73`; `PART-012.md:22-66`; `PART-013.md:13-64`; `PART-014.md:1-28`.

The §21.1 margin-scaled thresholds are sufficient separating-axis bounds under their exact unit-vector and sign-branch premises. The source itself states that failure of the fast-path inequality is not proof of infeasibility and that the fallback is a joint/disjunctive station problem. The \(\max(0,\tau_jc)\) branch cannot be treated as one unconditional linear inequality.

For numerical closure, two targets must remain distinct:

**Target A — exact exported geometry.** Once output binary64 vertices are fixed, each is an exact represented datum. A deterministic verifier may certify the geometry actually exported by outward-rounded projection intervals and rigorous axis-norm bounds. Solver error relative to an unrounded ideal model is not needed to certify that exported set.

**Target B — intended pre-round geometry.** If the contract claims a physical clearance relative to exact input/ideal construction geometry, the error budget must include every relevant construction and output-rounding operation, including trim-station multiplication, local vertices and port endpoints. The current §22 review says \(E_{sat,total}\) is not closed for these terms.

The finite SAT axis set in §23 is a conservative certificate, not a complete exact-distance algorithm for arbitrary separated convex features. Therefore:
- a proven interval gap may yield `CERTIFIED`;
- failure of every candidate axis yields `NOT CERTIFIED`, not “geometrically infeasible”;
- a candidate may be valid but conservatively rejected.

The source must select the normative clearance target and prove the corresponding interval/rounding contract. Do not combine a margin intended for Target B with a verifier already certifying Target A unless the error allowance is derived exactly once.

## 11. Candidate clause wording (not owner-approved)

Two valid policy families remain:

**Option A — closed-port isolation.** Require \(Port_i\cap Q_j=\varnothing\) for every eligible \(j\ne i\). Enforce \(\tau_i>f_{ij}(\tau_j)\) as a sufficient station rule. This is simple and conservative, but rejects endpoint-only contact cases.

**Option B — relative-interior EPC with explicit endpoint ownership.** Require:
1. \(\operatorname{relint}(Port_i)\cap Q_j=\varnothing\) for every eligible \(j\ne i\);
2. every endpoint-only contact is assigned by a deterministic, permutation-invariant owner function over stable primitive/port IDs;
3. clauses 2–5 are independently verified against a fully enumerated arrangement inventory;
4. the exact port is linked to the regular-body interface or to one explicitly shared zero-body seam.

Under Option B, \(\tau_i>f_{ij}\) remains a fast sufficient path. Equality \(\tau_i=f_{ij}\) may be accepted only after proving that every maximizer is endpoint-only and the endpoint owner resolves it. The exact rational fixture in EPC-01 is a required adversarial test.

Neither option is selected here.

## 12. Owner decisions required

1. Permit endpoint-only port contact (Option B) or require full closed-port disjointness (Option A)?
2. If endpoint contact is allowed, what total deterministic owner function resolves the shared vertex?
3. Which exact segment/overlay types belong to the local arrangement inventory covered by EPC clause 2?
4. What is the canonical segment/port identity and collinear-subdivision normalization rule?
5. How is the equality short-wall seam represented globally: shared object, owner plus alias, or two local records with one deduplicated physical edge?
6. For \(\tau_A+\tau_B>\ell\), choose strict fail-fast or specify the super-junction cluster transformation and identity preservation.
7. Is physical clearance defined over exact exported binary64 geometry or over intended pre-round geometry?
8. What exact margin/error terms apply, and how is double-counting prevented?
9. What deterministic objective/tie-break selects among multiple jointly feasible trim-station vectors?

## 13. Finite test proposals

| ID | Fixture | Expected oracle |
|---|---|---|
| EPC-X01 | Exact rational endpoint-only contact from §4 | Accept only under explicit endpoint-owner policy; otherwise reject |
| EPC-X02 | Perturb the same fixture so contact enters \(\operatorname{relint}(Port_i)\) | Reject isolated port |
| EPC-X03 | Boundary-coincident interval on the port | Reject or route to approved cluster; never silently expose as full port |
| EPC-X04 | Foreign arrangement vertex on port generated by a declared overlay | Clause 2 must detect it |
| EPC-X05 | Arrangement with only \(\partial Q_j\) and ports | Verify conditional clause-1-to-clause-2 implication |
| EPC-X06 | Canonical port plus redundant collinear degree-2 vertex | Output must follow one frozen canonicalization rule |
| EPC-X07 | Asymmetric thickness with reversed endpoint orientation | Exact port endpoint equality after \(h_L\leftrightarrow h_R\) |
| EPC-X08 | \(\tau_A+\tau_B=\ell\) | Empty regular-body interval; exactly one global seam identity |
| EPC-X09 | \(\tau_A+\tau_B>\ell\) | Selected strict rejection or approved cluster; no clamping |
| EPC-X10 | Fast-path inequality fails but exact joint station solution exists | Route to fallback; do not report infeasible |
| EPC-X11 | Exact rational sweep of \(f_{ij}(\tau_j)\) | Monotonicity and piecewise-linear breakpoints agree with exact LP oracle |
| EPC-X12 | Output rounding changes port endpoints/topology | Controlled rejection and all-or-nothing rollback |
| EPC-X13 | SAT verifier finds no certified axis | Return `NOT CERTIFIED`, never geometric infeasibility |
| EPC-X14 | Preview/commit use same station vector and port identity | Byte/geometry/ownership consistency under approved canonicalization |

All tests above are proposals; none was executed against NAGAPLAS production code.

## 14. Status

- Pairwise strict threshold is sufficient for closed-port disjointness: **PROVEN**.
- Strict threshold is necessary for endpoint-owned EPC: **CONTRADICTED** by exact rational fixture.
- Clause-1-to-clause-2 implication: **PROVEN CONDITIONALLY** on arrangement inventory.
- Clauses 3–4 canonical representation/ownership: **UNDERSPECIFIED**.
- Orientation-reversed exact port equality: **PROVEN** under exact premises.
- Equality short-wall geometry: **PROVEN**; global seam ownership **UNDERSPECIFIED**.
- Overlapping trim intervals: isolated ownership infeasible; fail-fast vs cluster **OWNER DECISION REQUIRED**.
- Fast-path completeness: **REJECTED**; it is sufficient only.
- SAT/rounding numerical closure: **OPEN / NOT PROVEN**.
- Production implementation conformance: **UNKNOWN / NOT TESTED**.
- ADR-006: **INCOMPLETE / NOT ACCEPTED**.
- C-02/R-08: **OPEN / BLOCKED**.
- Implementation Gate: **NOT AUTHORIZED**.

No normative source, PART file, product code, test register, or CI workflow was modified.
