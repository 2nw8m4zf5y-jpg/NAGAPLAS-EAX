# NCVES Rev0.3 — CI Evidence Run 193

**Status:** VERIFIED CI SUCCESS / STRUCTURAL PREFLIGHT PASS / PARTIAL FUNCTIONAL EXECUTION / INDEPENDENT REVIEW PENDING  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `engineering/ncves-ph00-runner-fix-20261219`  
**PR:** #165, OPEN / DRAFT / NOT MERGED  
**Exact tested implementation SHA:** `9a79a8c71dd9a5cb368c633c1d00e13ab30b3dee`

## Execution

- Workflow run #193: [50399015943](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/50399015943), SUCCESS.
- Job: `155496312112`, runner `GitHub Actions 1000003625`, label `ubuntu-latest`.
- Roadmap regression suite: **80/80 PASS**.
- Registry integration suite: **83/83 PASS**.
- Frozen-register structural preflight: **250/250 PASS**.
- Fixture inventory: 250/250 case fixtures materialized; 0 missing; 82/82 frozen template references resolved; 0 invalid.
- Source pins: **49/49 exact Git blob matches**, 0 mismatches, 0 workflow path gaps.

## Functional execution classification

| Class | Count | Meaning |
|---|---:|---|
| SUT_EXECUTED | 85 | Adapter invoked the system under test; independent oracle still pending |
| CONTROL_OBSERVED | 17 | Control observations only; not SUT execution |
| SOURCE_CAPTURE_ONLY | 148 | Source/fixture captured; no SUT execution |

- Adapter observations: 250/250.
- Independent verification: **0/250**.
- Engineering reference oracle: 1 registered and evaluated (DEP-01); it is not independent.
- Functional PASS count: 0. DEP-01 returned the expected BLOCKED case decision, but its execution pass remains pending independent verification.
- 84 SUT observations await independent oracle review; 17 control observations await independent semantic review; 148 records remain source-capture-only.

## Auditor packet and locator review

- Auditor Review Packet v0.6: 250 records, 250 navigation excerpts, 0 missing.
- Locator Semantic Review v0.3: 17/17 source-content integrity checks; 0/17 independently verified; 17/17 pending independent semantic review.
- Engineering rationale is separately present for 1 locator; 16 are explicitly marked `NOT_PROVIDED_SEPARATELY`. No rationale was inferred.
- The packet is a non-normative navigation/evidence index, not an independent verdict.

## Artifact provenance

- Artifact ID: `17271551880`
- Name: `ncves-rev03-preflight-9a79a8c71dd9a5cb368c633c1d00e13ab30b3dee`
- Size: 1,408,708 bytes
- SHA-256: `5b11a2cff688cd92ff70e851ba588b664923caf15cdab193fcc65aacbdb69f05`
- Downloaded and inspected: 544 members, 5,663,676 uncompressed bytes.
- 250/250 case evidence file hashes and 250/250 case fixture hashes matched the functional report.
- Artifact: [open/download](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/50399015943/artifacts/17271551880).

### Generated report hashes

- Preflight report v0.5: `dfd824204929f1b1068b6e4b78aaa2f587d86f6092de25f7abbb027b7db4c35e`
- Functional execution report v0.3: `4859c5d9e43e767dcb069d7beea640aa0f991a801b9a27b4457361f18c6cf976`
- Auditor Review Packet v0.6: `98621b8fbbf7f8c7618f4d5345c26523956d2e550ada06b27c0cd66d78df0c44`
- Locator Semantic Review v0.3: `3a467fe4141a93e1063151b421aaa4a0caa9a93134da86a2e11d6bab254c7671`

## Protected baselines and governance

- Frozen Master Test Register v0.3.2 blob: `d741c5604ab8c32c03fa821eda8a22b6624bafe9` (unchanged).
- Source Snapshot Manifest v0.2 blob: `caeb6f83adff153a13f049e79f8da8d08ccb73f8` (unchanged).
- Execution manifest v2.12 blob: `2bc5c2ebbe81dd1ef1741752c85be60ca1f97e60`.
- `main` remains `65627f204275f984e2b133f7a7e912062b7a4a4c`; no changes to `main`.
- No Documents canonical contracts were modified.
- PR #165 remains draft and unmerged.
- AC-018 remains BLOCKED/AMBIGUOUS; ODR-NCVES-002 remains BLOCKED; Normative Mode remains OFF.
- No PH-00 acceptance, 250-case functional completion, independent audit acceptance, merge or release is claimed.

## Next mandatory gates

1. Independent auditor must independently verify all 85 SUT observations and challenge the DEP-01 engineering reference oracle.
2. Independently review all 17 locator claims; content integrity is established, semantic support is not.
3. Implement SUT execution for all 148 SOURCE_CAPTURE_ONLY records; do not convert source capture into PASS.
4. Produce a 250-row case verdict matrix and a 17-row locator verdict matrix with source-linked evidence.
5. Keep the frozen register, canonical contracts, owner-decision boundaries and Normative Mode unchanged until separately authorized.

**Verdict:** CI/preflight is verified on the exact SHA. Functional completion and independent verification remain OPEN / BLOCKED.
