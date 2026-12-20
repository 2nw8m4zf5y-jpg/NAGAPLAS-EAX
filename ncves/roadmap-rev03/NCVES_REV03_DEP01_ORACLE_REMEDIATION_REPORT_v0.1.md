# DEP-01 Oracle Remediation Report v0.1

**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Status:** ENGINEERING VERIFIED ON EXACT SHA; INDEPENDENT AUDIT PENDING  
**Candidate:** `98ef09772b41932e51d980dcfd33e14f6e32df13`  
**PR:** #214 OPEN / DRAFT / NOT MERGED

## 1. Finding

`AUD-022-F-001` was confirmed on the pre-correction baseline. The oracle checked `original_edges_preserved == true` but did not compare the actual `observation.original_edges` content. The empty-edge negative reproduction with the boolean left true and a valid SCC returned graph PASS, demonstrating a fail-open sub-verdict.

## 2. Correction

The adapter now emits complete edge semantics. The engineering reference oracle derives the expected original-edge set from the pinned authoritative fixture and performs exact comparisons over edge ID, source and target, relation type, dependency class, strict prerequisite, cardinality, uniqueness, direction and semantic equality. It also checks observed and cyclic edge IDs.

Self-reported booleans and PASS metadata cannot replace the data comparison. Missing, added, duplicated, reversed, relabelled, substituted and malformed edges fail closed.

## 3. Oracle independence boundary

The reference computation uses pairwise reachability rather than importing the production SCC algorithm. This is algorithmic separation, not complete independence: it shares the frozen fixture and contract interpretation. The Owner decision record is content-pinned, but Owner authority is not authenticated by an external trust root. Therefore the correct result is graph PASS / overall BLOCKED; the engineering oracle does not issue independent acceptance.

## 4. Regression coverage

Positive and adversarial regression cases cover complete loss and single-edge deletion; direction reversal; relation type, dependency class and strictness mutation; edge ID substitution; unknown and duplicate edges; missing original-edge field; correct SCC with incorrect edge set; metadata PASS contradicted by actual edge content; observed/cyclic edge-ID mismatches; frozen fixture mutation; and malformed graph fail-closed behavior.

Run #342 executed 261 Python tests, 89 registry tests, 250 strict preflight cases, 250 Level-2 replay cases, 250 Level-3 boundary cases and 31 F-022 adversarial API tests; all passed.

## 5. Exact evidence

- Source SHA: `98ef09772b41932e51d980dcfd33e14f6e32df13`
- Manifest v2.75 blob: `ba7e25f22ce9c1bc2493dd58f8ea2dea0d2ef0e4`
- Run #342: `50605483746`
- Artifact: `17356923756`
- Artifact SHA-256: `93670baeb4762ffbad611b0dee63a1ea2b478f09d10996b0f2f95058120d6bbf`
- DEP-01 evidence: `generated-preflight/functional-evidence/ncves-a67f000ae96e4093a4ba4b5083d2f629/NCVES-RM-DEP-01.json`
- Evidence SHA-256: `98f920126292b57ae7076152e1810533ac1bdb57530e899039e9c8481b425ebd`
- Fixture payload SHA-256: `472119ee4aa9fd6f70cda25689ee4d9f0fab97027a4ca13d479b2b6cb289524f`
- Fixture Git blob SHA: `6b67e8ec432cc374c6d002c7f3cea7a34726b937`
- Owner Decision Record 003 blob: `73a920f2729572bf9a59a829b7b83ae72703a522`

## 6. Status

`AUD-022-F-001 = ENGINEERING VERIFIED / INDEPENDENT AUDITOR RETEST PENDING / NOT CLOSED`.

F-038, the derived-register payload/decision/evidence mismatch, is also engineering-verified through the cross-register regression. Level 4 remains blocked by F-023 governance, absent production trust root, 0/250 independent semantic verdicts and 0/17 locator semantic support. No Owner acceptance or independent acceptance is claimed.
