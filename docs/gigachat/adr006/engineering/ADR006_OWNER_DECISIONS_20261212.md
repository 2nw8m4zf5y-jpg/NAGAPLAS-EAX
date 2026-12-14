# ADR-006 — Owner Decision Register

**Date:** 2026-12-12  
**Status:** OPEN — decisions cannot be derived from mathematics alone.  
**Rule:** no option is silently selected by Engineering.

## Engineering-selected candidate defaults (v1)

The current user has authorized Engineering to choose a conservative candidate direction rather than merely list alternatives. The following defaults are therefore selected in the candidate draft. They are still subject to owner ratification before they become normative or implementation-authorizing.

1. Physical model: common-node finite half-strips with strictly positive left/right half-thicknesses.
2. Degeneracies: reject zero length, zero/one-sided thickness, non-finite inputs and unresolved collapsed output.
3. R-08 solver: bounded local arrangement over clipped footprints; any analytic implementation must be differentially equivalent to that semantic oracle.
4. EPC: require closed-port disjointness in v1; reject endpoint-only contact.
5. Coincident same-direction rays: reject before station solving; no implicit merge.
6. Short walls: accept exact trim equality only as one shared seam identity and empty regular body; reject trim overrun atomically; no v1 super-junction clustering.
7. Coupled station solver: finite active-piece/disjunctive-linear enumeration; maximize common positive slack, then minimize total trim, then lexicographically select by stable half-edge ID. If complete piece coverage is not certified, return NOT CERTIFIED.
8. Clearance: certify the exact exported binary64 geometry against a physical minimum d_phys; use the five-axis interval SAT certificate and accept the non-strict equality bound.
9. Interval composition: static range analysis plus runtime consumer guards; no partial certificate.
10. TwoSum: accept Knuth Algorithm 2.4 / equation (2.11) as an external mathematical lemma; target conformance remains a separate gate.
11. Floating point: require RNE, gradual underflow, no FTZ/DAZ, no unsafe reassociation and no unproved FMA contraction for the selected operation graph.
12. Transactions: all-or-nothing; one completed gesture is one history transaction; stale revision aborts and requires fresh preview.
13. Persistence: detach/pin are canonical state; Strict import rejects invalid topology; Recovery import remains explicitly non-valid until repaired.
14. Eligibility: same-level/same-plane only in v1; cross-level/layer joins are rejected until separately specified.
15. Ownership: do not infer host/branch priority from geometry or input order. If existing explicit state and stable IDs do not determine one owner, return OWNERSHIP_CONFLICT.

These choices reduce ambiguity but do not close R-07/R-11/R-12/R-23/R-29 numeric and schema parameters, nor do they establish production implementation correctness.

| ID | Decision required | Option A | Option B / alternatives | Why owner decision is required | Dependencies |
|---|---|---|---|---|---|
| OD-01 | Physical wall footprint and thickness semantics | Adopt the candidate half-strip with independent left/right positive half-thicknesses | Define another physical wall-solid model | This is product geometry semantics, not derivable from the audit examples | R-08, R-10, R-28 |
| OD-02 | Degenerate thickness and length | Strictly reject zero/one-sided thickness and zero length | Support a boundary graph/degenerate geometry with explicit rules | S4 theorem requires L>0 and both half-thicknesses >0; D-01 disproves the simple-boundary claim outside that domain | R-08, R-16 |
| OD-03 | Local junction algorithm family | Bounded local arrangement/union | Analytic solver proven equivalent to the local semantic oracle | Architecture/performance choice; either must produce identical exposed fragments and ports | R-08, R-29 |
| OD-04 | Endpoint-only port contact | Closed-port disjointness; reject any contact | Relative-interior EPC plus deterministic endpoint owner | The latter accepts more valid cases but requires stable owner identity/tie-break | R-07, R-08, R-27 |
| OD-05 | Coincident/same-direction rays | Reject duplicates | Merge only under an explicit logical identity policy or route to a joint domain | Independent strict port isolation is mathematically infeasible for same-direction duplicates | R-07, R-08 |
| OD-06 | Short wall with tau_A+tau_B=L | Represent one shared seam and empty regular body | Reject this boundary case | Geometry is exact, but global seam identity/serialization is product semantics | R-08, R-19, R-23, R-27 |
| OD-07 | Short wall with tau_A+tau_B>L | Atomic fail-fast rejection | Super-junction/cluster transform with explicit identity preservation | Separate endpoint ownership is infeasible; cluster semantics cannot be inferred | R-08, R-14, R-19, R-27 |
| OD-08 | Trim station generation and clearance margin | Strict sufficient EPC station threshold | Endpoint-owned EPC plus complete coupled solver | The sufficient fast path is not complete; station objective, margin and tie-break are not mathematical necessities | R-07, R-08, R-10, R-27 |
| OD-09 | Clearance target | Certify exact exported binary64 geometry | Certify intended pre-round geometry with complete construction error budget | These are different physical claims and require different error models | R-08, R-28 |
| OD-10 | Physical clearance and SAT equality | Define d_phys as minimum exact physical clearance and use conservative outward comparison | Define a computational separation margin with explicit guaranteed lower bound | Current source mixes the two meanings; equality semantics and units must be explicit | R-08, R-28 |
| OD-11 | Numeric domain and scale limits | Adopt justified finite coordinate/length/thickness bounds | Permit broad values with scaled algorithms and deterministic NOT CERTIFIED fallback | Candidate caps such as 2^500 and 2^-500 are not approved norms | R-08, R-24 |
| OD-12 | Output rounding budget | Approve E_out_max in world units | Require exact/algebraic output or another declared output model | E_out_max cannot be invented by Engineering | R-08, R-24 |
| OD-13 | TwoSum proof policy | Accept the published Knuth theorem as an external normative lemma | Include a self-contained proof appendix in the candidate | The source mapping is verified; adoption is a governance choice | R-08 numerical contract |
| OD-14 | Floating-point execution profile | Require RNE, gradual underflow, no FTZ/DAZ, no reassociation/FMA changes, explicit conformance per target | Specify another proven arithmetic profile | Compiler, ABI, runtime and hardware conformance require target-specific evidence | R-08, R-24 |
| OD-15 | Error taxonomy and failure payloads | Adopt candidate semantic classes INVALID_INPUT / INFEASIBLE / NOT_CERTIFIED / STALE_REVISION / OWNERSHIP_CONFLICT / NUMERICAL_PRECISION_EXCEEDED | Map them to existing product error model | Public error identifiers and payloads are product/API semantics | R-16, R-19, R-20 |
| OD-16 | R-07 JoinPriority tuple | Define stable fields and a strict total ordering | Use a different deterministic priority model | The audit source does not define the complete tuple | R-07, R-08, R-25 |
| OD-17 | R-11 OSNAP radius and hysteresis | Screen-space radius with declared transform and entry/exit values | World-space or hybrid policy | Units, zoom and transform semantics are product interaction choices | R-11, R-25, R-26 |
| OD-18 | R-12 vertical/layer joins | Same-level/same-plane only | Explicit vertical overlap and layer-join rules | Geometry alone does not choose architectural semantics | R-12 |
| OD-19 | R-13/R-15 persisted state | Persist detach and pin as canonical logical state | Treat some as command/session state | Persistence and user interaction semantics | R-13, R-15, R-23 |
| OD-20 | R-14/R-20 transaction and gesture boundaries | One atomic command per gesture | Explicit coalescing/compound command model | Undo history and interaction behavior are product semantics | R-14, R-19, R-20 |
| OD-21 | R-21 spatial-index invalidation | Abort stale gestures | Rebuild/rebase on revision change | Concurrency and user-visible interaction policy | R-21, R-22 |
| OD-22 | R-23 persistence modes | Strict import rejects any invalid topology | Recovery import preserves salvageable data with explicit warnings | Recovery policy and migration behavior | R-13, R-15, R-23 |
| OD-23 | R-25/R-26 snap tie-break and priority | OSNAP > ORTHO > GRID with stable candidate tie-break | Another priority/override policy | The current priority is reported, not historically verified | R-25, R-26 |
| OD-24 | R-28 opening clearance | Check full physical trim interval with declared clearance | Define another protected geometric object | The object of protection and clearance value are product semantics | R-28 |
| OD-25 | R-29 performance and memory | Supply numeric budgets and benchmark environment | Explicitly defer numeric targets to a later approved performance profile | Appendix E is missing; no threshold is supported | R-29 |

## Minimum decision set to unblock R-08

Candidate v1 defaults are selected for the R-08 geometry/ownership path, but owner ratification is still required before normative adoption. The remaining non-derivable items are primarily R-07 ownership semantics, R-11 snap thresholds, R-12 cross-level policy beyond the v1 same-plane restriction, R-23 schema/migration, R-29 performance budgets, and numeric values such as d_phys. Other R-IDs remain independently open.
