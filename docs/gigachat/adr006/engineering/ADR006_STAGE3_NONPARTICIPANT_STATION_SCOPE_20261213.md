# ADR-006 Stage 3 — Nonparticipant endpoint station scope

**Date:** 2026-12-13  
**Status:** UNDERSPECIFIED / NEEDS OWNER INPUT  
**Candidate baseline:** Rev 2.3 at 2e2e666f81b57b80e6fc49ced0b2cacb503bebd6  
**Proposed next candidate:** Rev 2.4  
**Scope:** Stage 3 coupled EPC station variables only. No production implementation.

## 1. Finding EPC-SOLVER-06

Candidate Rev 2.3 distinguishes:
- \(I_P\): station variables participating in at least one directed eligible pair;
- \(I_E\): all endpoint station variables required by edge-ownership constraints.

It correctly states that \(I_P\) may be a strict subset of \(I_E\) and that an unpaired endpoint has no EPC positivity obligation. However, the LP is then described as using variables \(\tau\) for all of \(I_E\), subject only to nonnegativity and edge ownership for the nonparticipants. It does not specify whether a station in \(I_E\setminus I_P\) is fixed by R-10/R-27, supplied as an input, or freely chosen by the EPC optimizer.

This is material because edge ownership couples a pair-participant station to the opposite-end station on the same physical edge. If the latter is left free, the optimizer may choose zero and increase the common EPC slack. The actual R-10/R-27 source definitions do not currently provide the missing fixed value or admissible interval:
- PART-001.md:90-90 records R-27 as UNDERSPECIFIED: the relation between logical half-edge and physical trim is not defined.
- PART-002.md:27-41 describes R-10 bevel endpoints; it states that radial scaling is invalid and that the alternative supporting-line/cutoff construction is a proposal, not an approved rule.

Therefore \(I_E\setminus I_P\) values cannot be inferred from those sources. The candidate must not silently set them to zero or optimize them as unconstrained EPC choices.

## 2. Exact rational counterexample

Take an antiparallel pair with exact direction coefficients \(c=-1\), \(\sigma=0\). With positive half-thicknesses, \((v,r)=(0,0)\) is feasible and the objective is \(-v\) over \(v\ge0\); hence both ordered pair thresholds are exactly:

\[
f_{12}(x)=f_{21}(x)=0 \quad \text{for every }x\in[0,1].
\]

Let \(a,b\) be the two pair-participant stations and \(u,v\) the opposite-end stations on two unit-length edges. The strict sufficient system and edge ownership give:
- \(a\ge\delta\);
- \(b\ge\delta\);
- \(a+u\le1\);
- \(b+v\le1\);
- all stations and \(\delta\) are nonnegative.

Set \(v=0\). If \(u\) is left free, the exact LP chooses \(u=0\), \(a=b=1\), and obtains \(\delta^*=1\). If R-10/R-27 supplies the fixed external value \(u=3/4\), then \(a\le1/4\), and the exact optimum is \(\delta^*=1/4\), attained at \(a=b=1/4\).

Thus the same pairwise EPC model and edge lengths produce different maximum slack solely because the nonparticipant endpoint station is either freely optimized or supplied as an external value. The value \(3/4\) is a constructed counterexample input, not a claim that R-10 or R-27 requires that value.

The exact vertex-enumeration fixture reports:
- free \(u\): \(\delta^*=1\), point \((a,b,u,\delta)=(1,1,0,1)\);
- fixed \(u=3/4\): \(\delta^*=1/4\), point \((a,b,\delta)=(1/4,1/4,1/4)\).

## 3. Required Rev 2.4 correction

Define \(I_N=I_E\setminus I_P\).

1. Every \(u\in I_N\) MUST be supplied to the EPC solve as an accepted fixed station value or as an explicitly approved admissible set derived from the independent R-10/R-27 rules.
2. If an exact value is supplied, substitute it into the edge-ownership inequalities; it is not a free EPC decision variable.
3. If an interval or set is supplied, its semantics MUST state whether the EPC solver may choose existentially within it or must certify all allowed values. An unspecified interval semantics yields NOT CERTIFIED.
4. If any required \(I_N\) value/set is missing, return NOT CERTIFIED with reason EPC_NONPARTICIPANT_STATION_INPUT_MISSING. Do not return INFEASIBLE and do not assume zero.
5. Retain the secondary objective (minimum total trim on the maximum-slack face) only after all \(I_N\) values are fixed. Fixed nonparticipant values contribute a constant; the remaining optimization is over \(I_P\). If any nonparticipant value remains selectable, the objective scope requires an explicit owner decision.
6. If \(I_N\) is empty, this additional input gate is vacuous.

This correction does not define the R-10 or R-27 station-generation rules. Those remain separate source/owner decisions.

## 4. Executable evidence

Added exact rational vertex enumeration for the small coupled LP counterexample and four tests:
- antiparallel pair threshold is identically zero;
- free versus fixed nonparticipant station changes \(\delta^*\) from \(1\) to \(1/4\);
- missing external input returns NOT CERTIFIED with reason EPC_NONPARTICIPANT_STATION_INPUT_MISSING;
- a supplied fixed external input produces the exact scoped FEASIBLE result.

Local result: 4 tests PASS; Python syntax compilation PASS. Exact stdout, stderr, exit codes and SHA-256 values are in ADR006_EPC_NONPARTICIPANT_STATION_COUNTEREXAMPLE_TEST_LOG_20261213.txt.

This fixture verifies the stated counterexample only. It is not a complete multi-pair solver, a production geometry test, or evidence that R-10/R-27 defines the example value.

## 5. Disposition

- Pairwise active-piece enumeration: PROVEN under the exact pairwise LP premises.
- Rational active-piece oracle: VERIFIED for rational unit-pair inputs in its tested domain.
- Nonparticipant station values from R-10/R-27: UNDERSPECIFIED.
- Coupled LP over \(I_E\) without fixed/approved \(I_N\) inputs: NOT CERTIFIED.
- Complete multi-pair solver and exact algebraic backend: NOT IMPLEMENTED / NOT VERIFIED.
- GigaChat independent mathematical acceptance: NOT ACCEPTED; contract-review attempts failed exact-citation/quality validation, while implementation-review attempts excluded the code files from the transmitted review context.
- Independent Auditor acceptance: NOT CONDUCTED.
- Owner acceptance: NOT PERFORMED.
- Implementation Gate: NOT AUTHORIZED.


## 8. Follow-on coupled reference solver

Candidate Rev 2.5 and ADR006_STAGE3_COUPLED_REFERENCE_SOLVER_20261213.md add a small exact rational coupled reference solver that consumes fixed I_N inputs and exhaustively checks finite piece assignments and bounded LP vertices. The missing-input gate is enforced by code and tests. This does not resolve R-10/R-27 source semantics or replace the owner decisions.
