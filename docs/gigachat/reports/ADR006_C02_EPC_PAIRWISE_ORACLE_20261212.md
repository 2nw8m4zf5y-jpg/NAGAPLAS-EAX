# ADR-006 C-02 — exact pairwise oracle for EPC port isolation

**Date:** 2026-12-12  
**Mode:** DESIGN ONLY / mathematical derivation  
**Status:** PROPOSED SEMANTIC ORACLE; not owner-approved normative text  
**Source:** ADR-006 working document §§13, 15, 19.2–19.3, 20.1–20.5

## 1. Problem and target property

ADR-006 §20.2 strengthens the earlier interior-clearance condition to Exact Port Clearance (EPC): for each eligible incident primitive \(j\ne i\), the relative interior of **Port_i(τ_i)** must be disjoint from the closed clipped footprint **Q_j(τ_j)**. Endpoint-only contact is permitted only under a separately defined deterministic vertex/port ownership rule.

This note derives an exact pairwise predicate for that property under the source's exact orthonormal unit-ray model. It also formalizes the source's “strictly beyond the last station” sufficient construction rule. It does **not** choose the owner's short-wall policy, solve the coupled trim-station system, define a numeric margin, or claim production implementation.

## 2. Definitions

Let \(J(x,y)=(-y,x)\). For each ray \(i\), assume exact orthonormal unit vectors \(u_i,n_i\), with \(n_i=Ju_i\). Let \(h_i^L,h_i^R>0\) be physical half-thicknesses. For this pairwise construction assume finite positive stations \(0<\tau_i,\tau_j<\infty\), a common node \(N\), and the exact footprint model stated below.

For a fixed pair \(i,j\), define:

\[
c=u_i\cdot u_j,\qquad \sigma=u_i\times u_j.
\]

Because both directions are unit vectors, \(c^2+\sigma^2=1\), and the exact rotation identities are:

\[
u_j=c\,u_i+\sigma\,n_i,
\qquad
n_j=-\sigma\,u_i+c\,n_i.
\]

The clipped footprint of \(j\) is:

\[
Q_j(\tau_j)=
\{N+v u_j+r n_j\mid 0\le v\le\tau_j,\;-h_j^R\le r\le h_j^L\}.
\]

The cross-section of ray \(i\) at station \(t\) is:

\[
C_i(t)=
\{N+t u_i+q n_i\mid -h_i^R\le q\le h_i^L\}.
\]

The interface port is \(C_i(\tau_i)\).

## 3. Lemma 1 — exact pairwise port/footprint intersection

For a point on \(C_i(t)\),

\[
X=N+t u_i+q n_i.
\]

Expressing the same point in the orthonormal basis \((u_j,n_j)\) gives:

\[
v=(X-N)\cdot u_j=t c+q\sigma,
\qquad
r=(X-N)\cdot n_j=-t\sigma+q c.
\]

Therefore:

\[
C_i(t)\cap Q_j(\tau_j)\ne\varnothing
\]

if and only if there exists \(q\in[-h_i^R,h_i^L]\) satisfying all four scalar inequalities:

\[
0\le t c+q\sigma\le\tau_j,
\]

\[
-h_j^R\le -t\sigma+q c\le h_j^L.
\]

**Proof.** The coordinate transformation is a rotation, so the two displayed expressions are exactly the longitudinal and transverse coordinates of \(X\) in the \(j\)-basis. Membership in \(Q_j\) is precisely the conjunction of its longitudinal and transverse interval constraints. The port parameter already constrains \(q\) to the \(i\)-th cross-section interval. No division by \(\sigma\) or \(c\) is used, so parallel, anti-parallel, perpendicular, and near-parallel directions require no special denominator branch.

### Relative-interior form

The relative interior of the port excludes its two endpoints. Consequently,

\[
\operatorname{relint}(C_i(t))\cap Q_j(\tau_j)=\varnothing
\]

if and only if the feasible set of \(q\) defined by the four inequalities has empty intersection with the open interval \((-h_i^R,h_i^L)\).

If the feasible set intersects the closed interval only at \(q=-h_i^R\) or \(q=h_i^L\), the contact is endpoint-only. It is not silently accepted: §20.2 requires a separate deterministic vertex/port ownership rule for that case.

For fixed \(t\), every constraint is linear in the single variable \(q\). Their intersection is therefore an interval or the empty set. The exact predicate can be implemented as a one-dimensional interval-feasibility calculation using certified comparisons.

## 4. Lemma 2 — the collision stations form one closed interval

For fixed \(\tau_j\), define the set of all cross-section/footprint intersections:

\[
F_{ij}(\tau_j)=
\{(t,q)\mid
-h_i^R\le q\le h_i^L,\;
0\le tc+q\sigma\le\tau_j,\;
-h_j^R\le-t\sigma+qc\le h_j^L
\}.
\]

This is the intersection of finitely many closed half-planes in \((t,q)\), hence a closed convex set. It is bounded: the map \((t,q)\mapsto(v,r)=(tc+q\sigma,-t\sigma+qc)\) is an invertible rotation, and \((v,r)\) is restricted to the bounded rectangle \([0,\tau_j]\times[-h_j^R,h_j^L]\).

Under the stated positive-domain assumptions, the feasible set is nonempty and has nonempty interior. In (v,r) coordinates choose r=0 and a sufficiently small v=δ>0 such that δ<τ_j and δ|σ|<min(h_i^L,h_i^R) when σ≠0. Since h_j^L,h_j^R>0, this point lies strictly inside the rectangle and both strip constraints. The coordinate map is an invertible rotation, so F_ij has nonempty interior in (t,q) as well. Thus the collision set is not empty. The projection of a compact convex set onto the \(t\)-axis is a compact convex subset of \(\mathbb R\). Therefore it is one nondegenerate closed interval:

\[
T_{ij}(\tau_j)=[t_{ij}^{\min},t_{ij}^{\max}].
\]

Thus the set of stations along ray \(i\) whose cross-section intersects \(Q_j(\tau_j)\) cannot consist of disconnected station intervals under this exact footprint model.

## 5. Lemma 3 — exact “last station” sufficient condition

Under the stated positive-domain assumptions, F_ij is nonempty by Lemma 2, so t_ij^max is defined for every eligible pair.

Otherwise, if

\[
\tau_i>t_{ij}^{\max},
\]

then the complete port \(C_i(\tau_i)\) is disjoint from the **closed** footprint \(Q_j(\tau_j)\). In fact, every cross-section \(C_i(t)\) for \(t\ge\tau_i\) is also disjoint from \(Q_j\).

This is stronger than EPC's relative-interior condition: it rules out endpoint-only contact as well. It is a sufficient condition, not a necessary one. EPC may permit a port whose only contact with \(Q_j\) is at a port endpoint, subject to the explicit ownership rule.

For all eligible incident primitives, the sufficient construction condition is:

\[
\tau_i>\max_{j\ne i}t_{ij}^{\max}(\tau_j),
\]

Because every eligible pairwise collision set is nonempty under the stated assumptions, no empty-set omission is needed. If there are no other eligible incident primitives, the pairwise isolation condition is vacuous and no maximum is evaluated.

**Important:** \(t_{ij}^{\max}\) depends on \(\tau_j\). The conditions for all rays are therefore coupled. This lemma does not, by itself, define a complete station-selection algorithm.

## 6. Finite exact computation of \(t_{ij}^{\max}\)

The same collision set can be parameterized in the \(j\)-footprint coordinates \((v,r)\):

\[
0\le v\le\tau_j,\qquad -h_j^R\le r\le h_j^L,
\]

\[
-h_i^R\le v\sigma+rc\le h_i^L.
\]

The station coordinate in the \(i\)-basis is:

\[
t=vc-r\sigma.
\]

Hence \(t_{ij}^{\max}\) is the maximum of the linear objective \(vc-r\sigma\) over the rectangle \([0,\tau_j]\times[-h_j^R,h_j^L]\) clipped by the two parallel strip boundaries:

\[
-h_i^R\le v\sigma+rc\le h_i^L.
\]

The feasible region is the intersection of the four rectangle half-planes and the two strip half-planes, hence it is a bounded intersection of at most six closed half-planes. Under the positive-domain assumptions proved in Lemma 2 it has nonempty interior; its boundary therefore has at most six sides and at most six vertices. If degenerate cases are admitted outside those assumptions, the intersection may instead be a segment, point, or empty set, each with at most two extreme points. If nonempty, the linear objective attains its maximum at an extreme point. A finite exact algorithm can therefore:

1. construct the rectangle;
2. clip it by the two strip half-planes;
3. enumerate the resulting polygon vertices;
4. evaluate \(vc-r\sigma\) at each vertex;
5. select the maximum using exact/certified comparisons.

The pairwise feasibility predicate above uses no division by \(\sigma\) or \(c\). However, a polygon-clipping implementation may require line/edge intersection arithmetic. It must classify parallel/zero-denominator cases exactly or with certified predicates, preserve lower-dimensional feasible sets, and compare candidate objective values exactly or with certified enclosures. An unguarded floating-point clip is not justified by this derivation. If the exact model uses algebraic unit directions derived from endpoint normalization, the production verifier must use certified interval/algebraic comparisons; an ordinary unverified binary64 comparison is not sufficient.

## 7. Sanity fixtures

### 7.1 Perpendicular rays

Let \(u_i=(1,0)\), \(u_j=(0,1)\), so \(c=0,\sigma=1\). A port point at station \(t>0\) has \(j\)-coordinates \(v=q\), \(r=-t\). If the thickness intervals overlap in the \(q\)-range, intersection with \(Q_j\) is possible exactly while \(t\le h_j^R\). Thus \(t_{ij}^{\max}=h_j^R\) for the ordinary positive-width case, and \(\tau_i>h_j^R\) isolates the port from \(Q_j\).

### 7.2 Same-direction duplicate rays

Let \(u_j=u_i\), so \(c=1,\sigma=0\). Then \(v=t\), \(r=q\). With positive thicknesses, the transverse intervals overlap around zero, and the collision station interval is \([0,\tau_j]\). Therefore \(t_{ij}^{\max}=\tau_j\).

If two duplicate same-direction primitives both require strict isolation, they require \(\tau_i>\tau_j\) and \(\tau_j>\tau_i\), which is impossible. This exposes why duplicate/coincident rays must be rejected, merged, or handled by an explicit owner-approved policy before independent-port decomposition.

### 7.3 Opposite-direction rays

Let \(u_j=-u_i\), so \(c=-1,\sigma=0\). Then \(v=-t\). For any \(t>0\), \(v<0\), so the port does not intersect \(Q_j\). The collision interval reaches at most \(t=0\); any positive \(\tau_i\) isolates the port from the opposite ray's clipped footprint.

### 7.4 Endpoint-only contact

Construct a fixture where the feasible \(q\)-set at \(t=\tau_i\) is exactly \(\{-h_i^R\}\) or \(\{h_i^L\}\). The relative-interior EPC predicate passes, but the closed-port predicate fails. The result must be governed by the explicit endpoint ownership rule, not by a tolerance or silent vertex merge.

### 7.5 Near-parallel and asymmetric widths

Use angles on both sides of zero and \(\pi\), with unequal \(h_i^L,h_i^R,h_j^L,h_j^R\). The predicate must remain stable without dividing by the small sine. The exact/interval oracle must distinguish a certified collision, a certified disjoint port, and a not-certified comparison.

### 7.6 Exact rational-arithmetic cross-check (exploratory, not a product test)

A separate exact-rational polygon-clipping calculation was run for two unit directions represented by the Pythagorean rational pair c=9999/10001, σ=200/10001, with the same asymmetric dimensions in both cases:

- τ_j = 7/5
- h_i^R = 2/7, h_i^L = 3/8
- h_j^R = 1/5, h_j^L = 2/9

| Direction case | c | σ | Clipped-region vertices | Exact t_ij^max |
|---|---:|---:|---:|---:|
| Near-parallel | 9999/10001 | 200/10001 | 4 | 70193/50005 |
| Near-antiparallel | -9999/10001 | 200/10001 | 4 | 40/10001 |

The calculation used exact rational arithmetic for clipping and objective evaluation. It is a reproducible sanity check for these two fixtures only; it is not a proof of the clipping algorithm for all inputs, not a test of the production implementation, and not an acceptance result.

## 8. What this closes and what it does not

**Proven under the exact orthonormal unit-ray footprint model:**
- the pairwise port/footprint intersection predicate;
- the relative-interior variant required by EPC;
- the fact that pairwise collision stations form one closed interval;
- the strict-beyond-\(t_{\max}\) sufficient condition;
- finite vertex evaluation of \(t_{\max}\) as a two-dimensional linear optimization problem.

**Still open:**
- a complete coupled solver selecting all \(\tau_i\) while satisfying \(\tau_i+\tau_{\mathrm{opp}(i)}\le L_e\);
- deterministic tie-breaking/minimality policy for feasible station vectors;
- the exact endpoint-only contact ownership rule;
- behavior when no feasible isolated-port vector exists (strict fail-fast versus super-junction remains an owner decision);
- exact/certified computation of \(c,\sigma,t_{\max}\) under the accepted numerical model;
- conformity of the regular wall body to the port and local arrangement output;
- global arrangement correctness and non-incident crossing policy;
- frozen tests and production/Android target verification.

These results address only EPC clause 1 (pairwise disjointness of the port's relative interior from each other closed clipped footprint) and the stated sufficient station bound. They do not establish EPC clauses 2–5, exact port conformity, local arrangement correctness, or global boundary correctness.

**Disposition:** this is a candidate semantic oracle for §20.2, not a normative amendment and not proof that the current implementation satisfies EPC. C-02/R-08 remains OPEN / BLOCKED; Implementation Gate remains NOT AUTHORIZED.


### 7.7 Nontrivial exact-rational clipping fixtures (2026-12-12)

The two initial rational fixtures in §7.6 are valid checks of the objective evaluation, but their strip constraints are redundant: all four original rectangle corners satisfy the strip inequalities. They therefore do not exercise clipping. The following additional fixtures exercise actual clipping and supersede §7.6 for assessing the clipping step.

Use the same rational unit directions, with:

- τ_j = 7/5
- h_i^R = 1/20, h_i^L = 1/25
- h_j^R = 1/5, h_j^L = 2/9

The exact strip is -1/20 ≤ vσ + rc ≤ 1/25. Exact rational Sutherland–Hodgman clipping of the rectangle produces four vertices in each case; none of the original rectangle corners survives:

| Case | Exact clipped vertices (v,r) | Exact t values at listed vertices | Exact t_max |
|---|---|---|---|
| Near-parallel, c=9999/10001, σ=200/10001 | (7/5, -15601/199980); (7/5, 3001/249975); (0, 10001/249975); (0, -10001/199980) | 70057/49995; 69967/49995; -8/9999; 10/9999 | 70057/49995 |
| Near-antiparallel, c=-9999/10001, σ=200/10001 | (7/5, 15601/199980); (0, 10001/199980); (0, -10001/249975); (7/5, -3001/249975) | -70057/49995; -10/9999; 8/9999; -69967/49995 | 8/9999 |

Here t=vc-rσ. All clipping intersections, coordinates, and objective evaluations were performed using exact rational arithmetic. These fixtures demonstrate that the stated strip clipping and vertex objective calculation produce the tabulated exact results for these two inputs. They remain finite examples, not a proof of the clipping algorithm for every input, not a production test, and not acceptance evidence.

The following standard-library Python reference reproduces the §7.7 and §7.8 fixtures using exact `Fraction` arithmetic. It is an audit oracle for these finite examples, not production code:

```python
from fractions import Fraction as F

def clip(poly, a, b, c):
    out = []
    value = lambda p: a * p[0] + b * p[1] - c
    for start, end in zip(poly, poly[1:] + poly[:1]):
        fs, fe = value(start), value(end)
        inside_s, inside_e = fs <= 0, fe <= 0
        if inside_s and inside_e:
            out.append(end)
        elif inside_s and not inside_e:
            k = fs / (fs - fe)
            out.append((start[0] + k * (end[0] - start[0]),
                        start[1] + k * (end[1] - start[1])))
        elif not inside_s and inside_e:
            k = fs / (fs - fe)
            out.append((start[0] + k * (end[0] - start[0]),
                        start[1] + k * (end[1] - start[1])))
            out.append(end)
    clean = []
    for point in out:
        if not clean or clean[-1] != point:
            clean.append(point)
    if len(clean) > 1 and clean[0] == clean[-1]:
        clean.pop()
    return clean


def fixture(c, sigma, tau, h_i_r, h_i_l, h_j_r, h_j_l):
    polygon = [(F(0), -h_j_r), (tau, -h_j_r),
               (tau, h_j_l), (F(0), h_j_l)]
    polygon = clip(polygon, sigma, c, h_i_l)
    polygon = clip(polygon, -sigma, -c, h_i_r)
    values = [v * c - r * sigma for v, r in polygon]
    return polygon, values, max(values)

cases = [
    (F(9999, 10001), F(200, 10001), F(7, 5), F(1, 20), F(1, 25), F(1, 5), F(2, 9), 4, F(70057, 49995)),
    (F(-9999, 10001), F(200, 10001), F(7, 5), F(1, 20), F(1, 25), F(1, 5), F(2, 9), 4, F(8, 9999)),
    (F(-35, 37), F(12, 37), F(5, 4), F(1, 13), F(2, 5), F(9, 23), F(2, 5), 6, F(108, 851)),
]
for c, sigma, tau, h_i_r, h_i_l, h_j_r, h_j_l, expected_count, expected_maximum in cases:
    vertices, values, maximum = fixture(c, sigma, tau, h_i_r, h_i_l, h_j_r, h_j_l)
    assert len(vertices) == expected_count
    assert maximum == expected_maximum
    print(vertices, values, maximum)
```



### 7.8 Six-vertex extremal clipping fixture

A further exact-rational fixture exercises the maximum vertex count claimed in §6. Use:

- c = -35/37, σ = 12/37 (so c²+σ²=1 exactly)
- τ_j = 5/4
- h_i^R = 1/13, h_i^L = 2/5
- h_j^R = 9/23, h_j^L = 2/5

Exact clipping produces six vertices:

| Vertex (v,r) | Exact t = vc-rσ |
|---|---:|
| (5/4, 1/175) | -829/700 |
| (5/4, 2/5) | -971/740 |
| (145/156, 2/5) | -787/780 |
| (0, 37/455) | -12/455 |
| (0, -9/23) | 108/851 |
| (127/1380, -9/23) | 11/276 |

Thus the exact maximum is `108/851`. The embedded `Fraction` reference oracle in §7.7 now includes this case and asserts both the six-vertex count and exact maximum. This demonstrates that six vertices are attainable for the stated rectangle/strip geometry; it is still a finite fixture, not a proof that no input can produce more than six vertices.
