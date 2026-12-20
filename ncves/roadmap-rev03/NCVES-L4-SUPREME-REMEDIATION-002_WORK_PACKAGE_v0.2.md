# NCVES-L4-SUPREME-REMEDIATION-002 — Work Package v0.2

**Classification:** NON-NORMATIVE ENGINEERING WORK PACKAGE  
**Status:** ENGINEERING FIXES VERIFIED ON EXACT SHA; LEVEL 4 BLOCKED  
**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Updated UTC:** 2026-12-20T09:10:00Z

## 1. Objective and scope

Complete the authorized NCVES Level 4 remediation, not merely AUD-022-F-001. Scope includes DEP-01 oracle integrity, evidence/register consistency, regression prevention, exact-SHA CI, the Level-4 findings sweep and read-only Independent Auditor handoff. Levels 5–8 are excluded.

## 2. Current baseline

- EAX: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Feature branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`
- Exact candidate SHA: `98ef09772b41932e51d980dcfd33e14f6e32df13`
- Tree SHA: `537e9b5d008c29f4406aac5b416eadfc281c8d5b`
- PR #214: OPEN / DRAFT / NOT MERGED
- PR base: `engineering/ncves-audit015-f022-f023-level4-20261220` at `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`
- Active manifest: v2.75, Git blob `ba7e25f22ce9c1bc2493dd58f8ea2dea0d2ef0e4`, content SHA-256 `1be0dd3d442f302485829f0e5c86d0e8f8bdaea4146ace62ecb60e19ec2317e4`
- Frozen Master Test Register v0.3.2: blob `d741c5604ab8c32c03fa821eda8a22b6624bafe9`, unchanged.
- Main branch SHAs observed: EAX `65627f204275f984e2b133f7a7e912062b7a4a4c`; Documents `5d5fbbc14e29de1a42ccd64293c5a2ae32e22716`; Bimob `57d2d3b1ec1db9c9aa23779dad9973a52c6110d4`. No main branch was modified.

## 3. Work units and disposition

| ID | Work | Status | Evidence |
|---|---|---|---|
| WP-01 | Recover exact baseline and source authority | VERIFIED | Current PR #214, branch/tree, manifest v2.75 and frozen register readback |
| WP-02 | Reproduce AUD-022-F-001 before correction | VERIFIED | Pre-correction Run #334 / artifact #17357215770 |
| WP-03 | Expose complete original-edge semantics | VERIFIED | Adapter `adapters/dep01.py`; exact-SHA source and tests |
| WP-04 | Correct independent reference oracle | ENGINEERING VERIFIED | `dep01_independent_oracle.py`; exact original-edge comparison and ID/metadata checks |
| WP-05 | Add positive and adversarial regression tests | VERIFIED | Run #342: 261/261 Python regression; 89/89 registry |
| WP-06 | Reconcile manifests/registers/evidence | VERIFIED | Manifest 2.75; 78/78 source pins; disposition v0.10; fixture readiness v0.6; CI record run335 v0.2 |
| WP-07 | Exact-SHA CI and artifact provenance | VERIFIED | Run #342 / PR validation #48; artifact #17356923756 |
| WP-08 | Full Level-4 completion sweep | BLOCKED | F-023 partial; independent semantic verdicts 0/250; locator support 0/17; trust root absent |
| WP-09 | Documents/EAX synchronization | IN PROGRESS | EAX records being synchronized; Documents report 023 branch created, PR pending |
| WP-10 | Independent Auditor handoff | IN PROGRESS | Handoff v3.4 and DEP-01 addendum prepared; Auditor has not yet executed |

## 4. Defects and corrections

- `AUD-022-F-001`: oracle previously trusted a boolean and did not compare `observation.original_edges`. Corrected to compare exact edge identity, endpoints, relation type, dependency class and strictness, multiplicity, observed IDs, cyclic IDs and metadata. Negative cases cover deletion, loss, reversal, relabeling, ID substitution, unknown/duplicate edges, false metadata and mismatched ID sets.
- `F-038`: derived disposition/readiness/evidence records retained stale decision and payload metadata. Corrected successor records bind Owner Decision 002 / Record 003, fixture blob, payload SHA-256 `472119ee4aa9fd6f70cda25689ee4d9f0fab97027a4ca13d479b2b6cb289524f`, exact evidence path/hash and artifact identity. The cross-register regression passes in Run #342.

## 5. Final engineering verification

- Preflight Run #342: `50605483746`, job `156149730254`, exact SHA `98ef09772b41932e51d980dcfd33e14f6e32df13`, SUCCESS.
- Required PR validation Run #48: `50605487617`, job `156149742710`, SUCCESS; checked out PR merge ref with observed merge prefix `cfabf53`, not the head commit.
- Python regression: 261/261.
- Registry integration: 89/89.
- Frozen preflight: 250/250.
- Level-2 replay: 250/250.
- Level-3 boundary: 250/250.
- F-022 adversarial API tests: 31/31.
- Manifest pins: 78/78 (25 implementation, 17 regression, 36 execution configuration).
- Artifact #17356923756: 1,868,884 bytes; SHA-256 `93670baeb4762ffbad611b0dee63a1ea2b478f09d10996b0f2f95058120d6bbf`; downloaded bytes recomputed and matched.
- 5/5 report hashes, 250/250 case evidence hashes, 250/250 fixture hashes, 31/31 F-022 evidence hashes and F-022 summary self-hash verified.

## 6. Preserved failures and sequencing note

All failed preflight artifacts for Runs #334 and #336–#341 were downloaded, SHA-256 recomputed and retained in the CI failure attempt ledger. Their causes were classified and corrected in successor commits; failed PR validation logs remain on GitHub.

**Sequencing deviation:** the baseline reproduction test commit preceded Work Package v0.1. Work Package v0.1 was committed before the production oracle/adapter implementation commit `0db872...`. No production implementation was changed before the formal work package; this limited deviation is disclosed rather than rewritten as compliant.

## 7. Authority and remaining blockers

No main/protected branch, repository settings, rulesets, secrets, credentials or signing keys were changed. No merge, approval, release, deployment or Owner acceptance was performed.

F-023 remains partial: ruleset #30025420 is active but required status checks are absent; Code Owner review and last-push approval are disabled; the classic branch-protection endpoint returns 403. A verifiable production Auditor trust root/external evidence registry is not provisioned. Independent semantic acceptance remains 0/250 and locator semantic support 0/17. Independent Auditor review and Owner acceptance remain pending.

## 8. Completion rule

Scoped engineering corrections are verified; **Level 4 is not complete or accepted**. Do not start Levels 5–8. The Independent Auditor must independently inspect exact SHA `98ef09772b41932e51d980dcfd33e14f6e32df13` and the referenced evidence. Owner acceptance remains a separate decision.
