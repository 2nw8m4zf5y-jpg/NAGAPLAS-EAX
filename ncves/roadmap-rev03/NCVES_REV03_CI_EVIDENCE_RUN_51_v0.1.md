# NCVES Rev0.3.3 — CI Evidence Run #51

- Workflow: NCVES Rev0.3 Automated Source Preflight
- Run ID: 50252393968
- Run number: 51
- Result: SUCCESS
- Exact tested implementation SHA: `116970806a89b029f398b2fc3bba032c068bbc42`
- Branch: `research/ncves-roadmap-rev02-20261217`
- PR: #163, OPEN / DRAFT / NOT MERGED
- Workflow URL: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/50252393968

## Executed checks

| Check | Result |
|---|---:|
| Regression tests | 52/52 PASS |
| Registry integration tests | 80/80 PASS |
| Frozen-register structural preflight | 250/250 PASS |
| Source-grounded SUT observations | 250/250 EXECUTED |
| Functional PASS | 0 |
| Functional FAIL | 0 |
| Pending independent oracle | 250/250 |
| Independent verification | 0/250 |
| Concrete fixtures materialized | 250 |
| Missing / invalid fixtures | 0 / 0 |
| Frozen template references resolved | 82/82 |
| Locator content integrity | 17/17 |
| Locator semantic support independently verified | 0/17 |

The functional report explicitly classifies all 250 observations as `EXECUTED_PENDING_INDEPENDENT_ORACLE`. This is not a functional PASS and not independent verification.

## DEP remediation evidence

- AUD-DEP-01: every DEP-02/DEP-03 executable edge now carries explicit test ID, owner-decision reference and blob, source/target source identity and blob revision, owner, version, rationale, source locator, exit condition, relation type, dependency class and strictness. Negative tests reject missing fields and endpoint revision mismatch.
- AUD-DEP-02: DEP-03 provenance now maps both original directed edges to exact executable edge IDs and validates direction, relation, class and strictness. Ten intentionally corrupted provenance variants are rejected.
- AUD-DEP-03: DEP-02 now executes a staged transition guard for A0 → B → A1. Nine cases are recorded: one valid PASS, five BLOCKED transitions/preconditions, and three FAIL cases for wrong source/output binding or canonical-source mutation. These are engineering observations, not Auditor verdicts.

## Artifact provenance

- Artifact ID: 17206956743
- Artifact name: `ncves-rev03-preflight-116970806a89b029f398b2fc3bba032c068bbc42`
- Size: 1,156,626 bytes
- GitHub artifact digest: `sha256:327b1857c06480efec06a4ed4143139c86d2a253e6d5e2fa8f73e796d3085700`
- Downloaded ZIP SHA-256 independently recomputed: exact match.

Artifact member SHA-256:
- Auditor review packet v0.4: `398e3b07c6abc875f16c92d6fc2bfbe7e24b9b5d8c7b5ce42cae33dc75cf45dc`
- Automated preflight report v0.4: `472ef23078697a0e81b6c1ee8886c8e5cdc95bde27637b3537a49742d28d9ef0`
- Functional execution report v0.2: `d65ee46a567f711ce8e7075ef1927bb16bf56b6fe143f5f9e55c31fcea8113ce`
- Locator semantic review workpaper v0.2: `b192a7485744ad36dba8f887e17aaa7002888308ea303df08a2d9c90075da514`
- DEP-02 functional evidence: `67c9e93c48224a91e101f547b95ed94e5efbfa858ea51c36ec5aae1b36bdca10`
- DEP-03 functional evidence: `0d42383f1186945703aa66e706cd0e6a5102d1d7145c842f45293312c92ff833`

## Interpretation and limits

- CI proves the listed engineering regression, registry, structural preflight and source-grounded observation steps ran successfully on the exact SHA.
- CI does not issue semantic acceptance for any of the 250 records.
- Locator content integrity 17/17 does not establish semantic support; the generated locator workpaper remains 0/17 independently supported and 17/17 pending Auditor assessment.
- No Phase/Gate PASS, Normative Mode activation, production dependency assertion, NCVES completion, merge or release is claimed.
- Canonical Documents, NCGS, frozen register and `main` were not modified.
