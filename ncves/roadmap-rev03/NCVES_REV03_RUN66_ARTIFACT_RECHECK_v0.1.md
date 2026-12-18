# NCVES Rev0.3.3 — Run #66 Artifact Integrity Recheck v0.1

Mission: NCVES-REV033-POST-AUDIT-REMEDIATION-001
Classification: ENGINEERING-SIDE ARTIFACT INTEGRITY EVIDENCE
Status: VERIFIED FOR INTERNAL ARTIFACT CONSISTENCY ONLY / SEMANTIC AND INDEPENDENT REVIEW PENDING

## Exact identity

- Repository: 2nw8m4zf5y-jpg/NAGAPLAS-EAX
- Branch: `research/ncves-roadmap-rev02-20261217`
- Tested implementation SHA: `1efd9b2f16b018897499b025e88eceeeb4c83be0`
- Workflow run: #66 / `50256663272`
- Artifact ID: `17207674085`
- Artifact size: 1,177,122 bytes
- GitHub artifact digest: `sha256:263e328c6354c5df020e88603373ada0a5d0978da19673c4ebb7acd06ad388d3`
- Recalculated ZIP digest: `263e328c6354c5df020e88603373ada0a5d0978da19673c4ebb7acd06ad388d3`
- ZIP members: 507

## Recalculation results

| Check | Result |
|---|---:|
| Functional execution report records | 250 |
| Executed SUT observations | 250/250 |
| Independent verification | 0/250 |
| Evidence files present | 250/250 |
| Evidence raw SHA-256 matches report | 250/250 |
| Concrete fixture files present | 250/250 |
| Fixture test IDs match report | 250/250 |
| Evidence fixture-file hashes match raw fixture bytes | 250/250 |
| Fixture payload canonical SHA-256 matches metadata | 250/250 |
| Evidence source revision matches fixture source revision | 250/250 |
| Evidence records with `oracle_result = null` | 250/250 |
| Missing members | 0 |
| Hash, identity or source-revision mismatches | 0 |

Fixture inventory reports 250 materialized payloads, 0 missing concrete payloads, 82/82 frozen template references resolved and 0 invalid payloads.

The functional report records all 250 cases as `EXECUTED_PENDING_INDEPENDENT_ORACLE`. No functional PASS or FAIL was issued. The auditor packet is explicitly a navigation aid, not an oracle or acceptance result.

## Scope and limitation

This recalculation verifies archive bytes, evidence/report linkage, fixture identity, payload hashes and source-revision linkage. It does not independently establish that the source-derived expectations are semantically correct, that the SUT behavior satisfies the frozen requirement, or that any of the 250 cases passes independent verification. Those judgments remain reserved for the Independent Auditor.

