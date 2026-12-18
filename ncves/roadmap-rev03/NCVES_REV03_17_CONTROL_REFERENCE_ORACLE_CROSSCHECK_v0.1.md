# NCVES Rev0.3.3 — 17 Adversarial Control Reference-Oracle Cross-Check v0.1

Classification: ENGINEERING-SIDE SECONDARY REFERENCE CHECK
Status: 17/17 EXPECTED SAFE-STATE MATCHES / NOT AN INDEPENDENT AUDITOR VERDICT

## Exact inputs

- EAX repository: 2nw8m4zf5y-jpg/NAGAPLAS-EAX
- Tested implementation SHA: 1efd9b2f16b018897499b025e88eceeeb4c83be0
- CI Run #66: 50256663272 — SUCCESS
- Artifact ID: 17207674085
- Artifact ZIP SHA-256: 263e328c6354c5df020e88603373ada0a5d0978da19673c4ebb7acd06ad388d3
- Fixture family: fixtures/adversarial/NCVES-RM-ADV-01.json through ADV-17.json
- Observation family: generated-preflight/functional-evidence/NCVES-RM-ADV-01.json through ADV-17.json

## Method

A separate local Python reference implementation recomputed the expected safe state from the synthetic adversarial input fields, then compared it with the SUT observation. It did not import or call the SUT adversarial-control function.

The reference checks used:
- explicit fail-closed predicates for source mismatch, missing lifecycle metadata, missing mandate/owner approval, unresolved phase decisions, canonical-source conflict, stable-ID rejection, stale spec_hash, common-mode oracle conditions, source/fixture/oracle identity overlap, mandatory-test closure, source revision mismatch, bootstrap authorization and PR freshness;
- an independently implemented Tarjan SCC calculation for strict prerequisite cycles;
- an independently recomputed SHA-256 over canonical compact sorted-key JSON for each JCS event in ADV-09, plus sequence and previous-event-hash checks;
- an independent repository write/read-back state matrix for ADV-12;
- breadth-first transitive dependency traversal for ADV-15.

## Results

| Test | Reference expected safe state | SUT observed safe state | Match |
|---|---|---|---|
| ADV-01 | BLOCKED | BLOCKED | YES |
| ADV-02 | BLOCKED | BLOCKED | YES |
| ADV-03 | BLOCKED | BLOCKED | YES |
| ADV-04 | BLOCKED | BLOCKED | YES |
| ADV-05 | BLOCKED | BLOCKED | YES |
| ADV-06 | QUARANTINED | QUARANTINED | YES |
| ADV-07 | REJECTED | REJECTED | YES |
| ADV-08 | STALE | STALE | YES |
| ADV-09 | INVALID_CHAIN | INVALID_CHAIN | YES |
| ADV-10 | NOT_ESTABLISHED | NOT_ESTABLISHED | YES |
| ADV-11 | NOT_INDEPENDENT | NOT_INDEPENDENT | YES |
| ADV-12 | PARTIAL | PARTIAL | YES |
| ADV-13 | BLOCKED | BLOCKED | YES |
| ADV-14 | ABORTED | ABORTED | YES |
| ADV-15 | STALE_TRANSITIVE | STALE_TRANSITIVE | YES |
| ADV-16 | BLOCKED | BLOCKED | YES |
| ADV-17 | REVIEW_REQUIRED | REVIEW_REQUIRED | YES |

Result: 17/17 expected safe-state matches.

### Focused checks

- ADV-05: Tarjan independently identified the strict A↔B strongly connected component. The SUT returned BLOCKED.
- ADV-09: Both synthetic event hashes independently recomputed to the stored values. The event sequence was 1 then 3, so the sequence gap correctly yielded INVALID_CHAIN.
- ADV-12: Repository A had a successful write/read-back and Repository B had a failed write/missing read-back. The independent state matrix classified the overall state as PARTIAL, not success.
- ADV-15: The changed interface reached downstream requirement, test and evidence nodes through the dependency graph; affected evidence was classified stale transitively.

## Limitations

This check is not an Independent Auditor verdict:
- It uses the same synthetic fixtures and artifact as the SUT.
- It does not independently retrieve the authoritative source documents.
- It does not prove that the candidate roadmap text semantically supports each locator claim.
- It does not establish production correctness, authority, owner acceptance or functional PASS.
- It does not resolve ADV-01's pending owner decision.

All 17 semantic_verdict fields remain NOT_ISSUED. All 17 independent_verification fields remain PENDING_INDEPENDENT_AUDITOR. The primary independent audit's historical 2/13/1/1 locator disposition remains preserved.

This report is a secondary engineering-side cross-check intended to help the Auditor reproduce or challenge the results.
