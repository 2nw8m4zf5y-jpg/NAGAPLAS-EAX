# ADR-006 Stage 3 — Multiquadratic compositum arithmetic and exact sign

**Date:** 2026-12-13  
**Status:** IMPLEMENTED / EXACT-COMMIT CI-VERIFIED AS AN ISOLATED RESEARCH PRIMITIVE  
**Roadmap:** Stage 3, immediate action 8  
**Candidate baseline:** Rev 2.7  
**Not claimed:** active-piece/LP integration, branch-and-bound, algebraic certificates, production conformance, owner approval, or Stage 3 closure.

## 1. Why a multiquadratic field is sufficient for the declared input model

Each finite binary64 endpoint coordinate is interpreted as its exact dyadic rational. For one directed pair, exact direction normalization introduces a square root of a positive rational product \(D=Q_iQ_j\). The normalized coefficients lie in \(\mathbb Q(\sqrt D)\).

The active-piece construction and coupled LP subsequently use only field addition, subtraction, multiplication, division by proved nonzero elements, determinant operations, and comparisons. No additional square-root operation is introduced by those steps. Consequently, for a finite set of pair radicands \(D_1,\ldots,D_m\), all generated coefficients lie in the multiquadratic compositum

\[
K=\mathbb Q(\sqrt{D_1},\ldots,\sqrt{D_m}).
\]

A generic algebraic-number package based on arbitrary resultants and minimal polynomials is broader than necessary for this specific coefficient-generation model. A multiquadratic field representation is sufficient, provided every operation remains inside this field and its basis is exact.

## 2. Independent square-class basis without integer factorization

Process positive rational pair radicands in deterministic directed-pair order. Suppose independent generators \(g_1,\ldots,g_r\) have already been selected.

For a new radicand D, enumerate all subsets S of the existing generators and compute

\[
q_S=\frac{D}{\prod_{i\in S}g_i}.
\]

If \(q_S\) is a rational square, with exact positive rational root q, then

\[
\sqrt D=q\prod_{i\in S}\sqrt{g_i},
\]

so D is dependent and does not add a basis generator. Otherwise add D as a new independent generator.

A rational square test is exact: for a reduced positive Fraction, both numerator and denominator must be perfect integer squares. No integer factorization or floating approximation is needed.

After selecting r independent generators, the field has degree \(2^r\). Each element is represented by \(2^r\) rational coefficients indexed by bit masks. The basis monomial for mask m is the product of the square roots whose bits are set.

## 3. Exact field operations

Addition and subtraction are coefficient-wise.

For multiplication, basis monomials indexed by masks p and q satisfy

\[
\sqrt{g_p}\sqrt{g_q}
=
\left(\prod_{i\in p\cap q}g_i\right)\sqrt{g_{p\triangle q}},
\]

where the intersection product is rational and the symmetric difference determines the output basis mask.

A nonzero element has an invertible rational multiplication map. The prototype constructs that map in the monomial basis and solves the exact rational linear system for the inverse. A singular map for a nonzero element is treated as an internal error, not rounded around.

## 4. Recursive exact sign proof

At the last extension, write

\[
\alpha=a+b\sqrt{g_r},\qquad a,b\in K_{r-1}.
\]

The sign is immediate if either coefficient is zero or if a and b have the same sign. If a>0 and b<0, then

\[
\operatorname{sign}(\alpha)=
\operatorname{sign}(a^2-b^2g_r).
\]

If a<0 and b>0, the sign is the opposite. The comparison expression belongs to the lower field \(K_{r-1}\), so recurse. At depth zero, the value is rational and its sign is exact.

Because each newly introduced generator is independent of the previous square classes, the monomial basis is linearly independent over Q. Thus coefficient-vector equality is exact equality in K. No epsilon, floating interval, or approximate root comparison is used.

## 5. Implementation and acceptance tests

Artifacts:
- .github/scripts/adr006_multiquadratic_field.py
- .github/scripts/test_adr006_multiquadratic_field.py
- .github/scripts/adr006_quadratic_surd.py — pair-local Q(sqrt(D)) predecessor.

The 11 dedicated tests cover:
1. dependent square-class reduction, including sqrt(6), sqrt(8), sqrt(9), and sqrt(3/2);
2. three independent generators and expected field degree;
3. recursive exact sign for three independent radicals;
4. exact zero and radical identities;
5. exact inversion and rational division;
6. addition/multiplication closure;
7. conversion from the pair-local quadratic-surd type;
8. rejection of operations across different field bases;
9. generator-degree cap;
10. invalid, zero, and negative radicands;
11. zero inversion rejection.

## 6. Exact-commit CI evidence

- Exact commit: 9edf235be34d601537f68605d826c9625de7dd56.
- Workflow run: 49119236543.
- Validation job: SUCCESS.
- Python syntax-validation step: SUCCESS.
- Complete regression suite: **308 tests in 26.418 seconds, terminal result OK**.
- All 11 methods in test_adr006_multiquadratic_field.py: ok.
- Analyze job: SKIPPED by pull_request policy.
- This is CI verification of the isolated research primitive, not an Independent Auditor verdict.

## 7. Limits and next integration gate

- The field constructor must receive all pair radicands in stable directed-pair order. Different basis orderings are not silently mixed.
- The prototype has a configurable generator cap; default eight independent generators means degree at most 256. Cap exhaustion must return NOT CERTIFIED at the caller boundary.
- The current exact active-piece generator still accepts Fraction only.
- The coupled LP, primal/dual/Farkas certificate generator, and independent verifier still accept rational coefficients only.
- The field is now integrated into pairwise active-piece candidate generation, determinant tests, breakpoint sorting and affine-envelope construction. The end-to-end single-pair endpoint-to-piece wrapper is CI-VERIFIED on commit a80739d3bcee9520a571f51437a062f873a44bc7, run 49120049880 (317 tests PASS). It is integrated into the pair-set active-piece builder: all directed pair outputs share one deterministic multiquadratic basis, with reverse-direction and width-consistency checks. Exact CI: commit ecbb60b1d5e468e4c41f42fe58a5703da5531c92, run 49121392910, 325 tests PASS. It is not integrated into multi-pair coupled LP vertex enumeration or algebraic certificate verification.
- Safe branch-and-bound and a complete search-tree certificate remain design-only.
- No performance budget or production geometry conformance is claimed.

The next integration gate is exact multiquadratic integration into the multi-pair coupled LP and its primal/dual/Farkas certificate verifier, followed by safe branch-and-bound. Each stage must preserve NOT CERTIFIED on degree/resource cap or unresolved input. Stage 3 remains OPEN; ADR-006 remains OPEN; Implementation Gate remains NOT AUTHORIZED.


## 8. Shared field across directed pair sets

The pair-set builder derives every pair radicand before constructing one field in stable directed-pair ID order. It requires both directions and checks exact reverse cosine/cross-sign plus matching half-thickness ownership. All returned pairwise affine pieces share the same basis. Eight dedicated tests cover independent/dependent radicands, reverse consistency, missing/duplicate pairs, width mismatch, float rejection and generator-cap exhaustion.

Exact commit ecbb60b1d5e468e4c41f42fe58a5703da5531c92; workflow run 49121392910; 325 tests in 26.314 seconds; validate SUCCESS; analyze SKIPPED. Coupled LP and algebraic proof-object integration remain open.
