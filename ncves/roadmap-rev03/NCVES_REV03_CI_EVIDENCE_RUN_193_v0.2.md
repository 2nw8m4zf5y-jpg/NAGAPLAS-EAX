# NCVES Rev0.3 — CI Evidence Run 193 v0.2

**Status:** VERIFIED CI SUCCESS / STRUCTURAL PREFLIGHT PASS / PARTIAL FUNCTIONAL EXECUTION / INDEPENDENT REVIEW PENDING  
**Exact tested implementation SHA:** `9a79a8c71dd9a5cb368c633c1d00e13ab30b3dee`  
**Workflow:** [Run #193](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/50399015943), SUCCESS  
**Artifact:** [ID 17271551880](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/50399015943/artifacts/17271551880)

## CI results

- 80/80 roadmap regression tests.
- 83/83 registry integration tests.
- 250/250 frozen-register structural preflight cases.
- 49/49 source pins match exact Git blobs.
- 250/250 case fixtures materialized; 0 missing; 82/82 frozen template references resolved.
- 250/250 case evidence hashes and 250/250 case fixture hashes verified.

## Functional execution classification

| Class | Count | Independent review required |
|---|---:|---|
| SUT_EXECUTED | 85 | Independent oracle |
| CONTROL_OBSERVED | 17 | Independent control-semantic review |
| SOURCE_CAPTURE_ONLY | 148 | Independent source/semantic review |

**Classification clarification:** all 148 SOURCE_CAPTURE_ONLY fixtures explicitly require an independent auditor and have `semantic_verdict: NOT_ISSUED`. Of these, 138 require source-plus-engineering-candidate capture review; 10 require exact-source-capture review. They are not automatically missing SUT adapters. Do not create artificial SUT calls or reclassify them without a justified successor proposal and owner approval.

Independent verification remains 0/250. Functional PASS count remains 0. One Engineering-authored reference oracle was evaluated for DEP-01; it is not independent.

## Auditor artifacts

- Auditor Review Packet v0.6: 250 records, 250 navigation excerpts, 0 missing.
- Locator Semantic Review v0.3: 17/17 source-content integrity checks; 0/17 independent semantic verdicts; 17 pending.
- 16 locator rows explicitly lack a separate engineering rationale and are marked `NOT_PROVIDED_SEPARATELY`; no rationale is inferred.

## Artifact provenance

- Artifact ID `17271551880`.
- SHA-256 `5b11a2cff688cd92ff70e851ba588b664923caf15cdab193fcc65aacbdb69f05`.
- 544 members; 5,663,676 uncompressed bytes.
- 278 functional-evidence JSON files; 252 fixture JSON files.
- 250/250 case evidence and fixture hashes match the report.

## Next mandatory gates

1. Independent verdict for all 85 SUT observations.
2. Independent semantic/control review for all 17 CONTROL_OBSERVED records and all 17 locator claims.
3. Independent source/atomization review for all 148 SOURCE_CAPTURE_ONLY records, according to their frozen fixture declarations. Do not force SUT execution for these by default.
4. A 250-row case verdict matrix and a 17-row locator verdict matrix.
5. PH-00 remains OPEN/BLOCKED until all verdicts and governance gates are accepted.

AC-018 remains BLOCKED/AMBIGUOUS; ODR-NCVES-002 remains BLOCKED; Normative Mode remains OFF. No NCVES completion or merge is claimed.
