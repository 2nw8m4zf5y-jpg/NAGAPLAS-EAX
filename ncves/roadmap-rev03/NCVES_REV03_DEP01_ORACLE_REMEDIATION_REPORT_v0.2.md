# NCVES Level 4 — DEP-01 Engineering Remediation Report v0.2

## Mission and verdict

**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Exact tested source SHA:** `fb3a558af03ed4d80b0bc3c6aad95df48b82ea10`  
**Current code branch:** `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`  
**Manifest:** v2.77 / `62051d335bedc0269bc328a73fe54548b0ce8b5e`

**Engineering result:** graph-output verification passes. Complete original-edge record preservation remains **NOT VERIFIED**. The case and mission remain **BLOCKED / NOT COMPLETE** pending independent Auditor review and the remaining governance/trust gates.

## Root cause and correction

The old adapter copied fixture `raw_edges` into `observation.original_edges` and generated observed IDs from the same fixture. That did not prove the SUT preserved original records.

The corrected adapter reports only actual SCC and cyclic-edge projections from the production graph implementation. It explicitly emits `original_edge_preservation_status=NOT_VERIFIED` and no longer claims the complete original records were observed.

The production graph path inspected does not expose complete source-edge records or a persisted original-record result. The existence of another uninspected product persistence path remains UNKNOWN.

## Tests and CI

| Check | Exact result |
|---|---:|
| Python regression | 263/263 |
| Registry integration | 89/89 |
| F-022 adversarial API | 31/31 |
| Preflight | 250/250 |
| Level-2 replay | 250/250 |
| Level-3 boundary | 250/250 |
| Source pins | 82/82 |

Run #351: `50731086392`, job `156544900094`, SUCCESS.  
PR validation #64: `50731091303`, job `156544915724`, SUCCESS.  
PR merge-ref SHA: `5058337897313dd28f4d1b2c4562a89760ac7784`.

Artifact #17408311743, 1,868,661 bytes, 829 entries. GitHub digest and recomputed ZIP SHA-256 both equal `3de26b558c7f66c4ff408cd9f2aeeddd5cb703fd88e378e2b0dc1609f714a838`.

Inner integrity: 5/5 report hashes, 250/250 case-evidence hashes, 250/250 fixture hashes, 31/31 F-022 evidence hashes and F-022 summary self-hash verified.

## DEP-01 outcome

- SUT execution: EXECUTED.
- SCC output: `[["A","B"]]`.
- Cyclic-edge IDs: both expected fixture edge IDs.
- Independent engineering graph oracle: PASS.
- Overall case decision: BLOCKED.
- Original edge records verified: false.
- Observed complete edge IDs verified: false.
- Original-edge preservation status: NOT VERIFIED.
- Independent semantic acceptance: 0/250.
- Locator semantic support: 0/17.

## F-023

Live ruleset #30025420 is active. Required check `NCVES required PR validation` (integration 15368), one approval, stale approval dismissal, last-push approval, thread resolution, deletion protection and non-fast-forward protection are enabled. No bypass actors. Code Owner Review is disabled. PR #214 targets an engineering branch, so effective enforcement on `main` has not been negatively tested.

**F-023 = PARTIAL / NOT CLOSED.**

## Remaining blockers

1. Complete original-edge record preservation is NOT VERIFIED.
2. Independent Auditor retest and verdict are pending.
3. Production Auditor trust root and externally controlled WORM evidence registry are not provisioned.
4. Owner acceptance is not granted.
5. F-023 Code Owner Review remains disabled; effective main enforcement test not executed.
6. Canonical 306-item A–Z state baseline is unavailable; no item states or transitions were invented.

No merge, main modification, ICM-001 modification, settings change, secret change, release or deployment was performed. Levels 5–8 remain deferred.
