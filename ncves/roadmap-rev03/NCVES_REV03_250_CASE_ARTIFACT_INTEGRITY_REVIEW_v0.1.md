# NCVES Rev0.3.3 — 250-Case Artifact Integrity Recalculation v0.1

Classification: NON-NORMATIVE ENGINEERING-SIDE ARTIFACT INTEGRITY REVIEW
Scope: CI Run #66 artifact bytes, fixture/evidence member identity and payload hashes
Status: 250/250 INTERNAL ARTIFACT INTEGRITY CHECKS PASS / SEMANTIC AND FUNCTIONAL VERIFICATION NOT ESTABLISHED

## Exact artifact

- Repository: 2nw8m4zf5y-jpg/NAGAPLAS-EAX
- Branch: research/ncves-roadmap-rev02-20261217
- Tested implementation SHA: 1efd9b2f16b018897499b025e88eceeeb4c83be0
- CI Run: #66 / 50256663272
- Artifact ID: 17207674085
- Artifact ZIP SHA-256 from CI log: 263e328c6354c5df020e88603373ada0a5d0978da19673c4ebb7acd06ad388d3
- Artifact ZIP SHA-256 recomputed from downloaded bytes: 263e328c6354c5df020e88603373ada0a5d0978da19673c4ebb7acd06ad388d3
- ZIP byte identity: MATCH

## Recalculation procedure

A separate local Python pass opened the downloaded ZIP, read the functional execution report, then iterated all 250 test rows. For each row it:

1. Located the exact functional evidence member.
2. Recomputed SHA-256 over the evidence member bytes and compared it with the report's evidence_sha256.
3. Located the exact concrete fixture member.
4. Verified that the fixture's test_id equals the report row's test_id.
5. Canonicalized the fixture payload as UTF-8 JSON with sorted keys and compact separators, then recomputed SHA-256 and compared it with the fixture's payload_sha256.

## Results

| Check | Result |
|---|---:|
| Evidence members present and SHA-256 matched report | 250/250 |
| Concrete fixture members present and test IDs matched | 250/250 |
| Canonical payload SHA-256 matched fixture metadata | 250/250 |
| Missing members | 0 |
| Evidence hash mismatches | 0 |
| Fixture identity mismatches | 0 |
| Payload hash mismatches | 0 |

## Scope limitation

This recalculation establishes internal artifact consistency and byte integrity only. It does NOT prove:
- that every source binding resolves to the correct authoritative source content;
- that every source excerpt semantically supports its claim;
- that every SUT observation is functionally correct;
- that every test's expected behavior is complete;
- that an independent oracle has evaluated the case;
- that any case is a functional PASS.

CI #66 still reports:
- structural/source-identity preflight: 250/250 PASS;
- source-grounded SUT observations: 250/250 EXECUTED_PENDING_INDEPENDENT_ORACLE;
- functional PASS: 0;
- functional FAIL: 0;
- independent verification: 0/250;
- locator semantic support: 0/17.

This report is an engineering-side artifact integrity recalculation, not an Independent Auditor semantic verdict. The Auditor must independently retrieve the source pins and reproduce the per-case semantics.
