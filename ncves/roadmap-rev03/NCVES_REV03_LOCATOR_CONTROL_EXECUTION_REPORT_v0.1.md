# NCVES Rev0.3.3 — 17 Adversarial Locator Control Execution Report v0.1

Mission: NCVES-REV033-POST-AUDIT-REMEDIATION-001
Classification: NON-NORMATIVE ENGINEERING SUT OBSERVATION
Status: 17/17 CONTROL OBSERVATIONS EXECUTED / 0/17 SEMANTIC VERDICTS

## Exact identity

- EAX branch: research/ncves-roadmap-rev02-20261217
- Tested implementation SHA: 912e090eecbb541343820d626b380c62d18a1c3c
- CI Run: #64 / 50255823856
- Artifact ID: 17208361874
- Artifact ZIP SHA-256: bcb97f1535ce80f124f5315e1f0fab78d386da69a26080b4a154a02133eee840
- Frozen test register: Rev0.3.2 blob d741c5604ab8c32c03fa821eda8a22b6624bafe9
- Locator workpaper v0.2 blob/member SHA-256: b192a7485744ad36dba8f887e17aaa7002888308ea303df08a2d9c90075da514

## Control observations

| Test | Control exercised | SUT safe state |
|---|---|---|
| ADV-01 | Source/scenario mismatch blocks execution; owner CR required | BLOCKED |
| ADV-02 | Missing external lifecycle metadata/event-chain proof blocks authority inference | BLOCKED |
| ADV-03 | Missing exact mandate approval/owner decision blocks research or normative mode | BLOCKED |
| ADV-04 | Unresolved phase owner decision blocks phase entry | BLOCKED |
| ADV-05 | Strict prerequisite SCC blocks; self-loop detection included; non-strict edges are not counted as strict cycles | BLOCKED |
| ADV-06 | Conflicting canonical candidates are quarantined; no automatic source promotion | QUARANTINED |
| ADV-07 | Missing/duplicate stable requirement IDs are rejected | REJECTED |
| ADV-08 | Evidence with stale spec_hash is invalidated for current acceptance | STALE |
| ADV-09 | NCGS JCS event hashes, contiguous sequence, previous-hash links and lifecycle transition checks reject invalid event chains | INVALID_CHAIN |
| ADV-10 | Shared parser/oracle/fixture or missing independent source resolution blocks independence | NOT_ESTABLISHED |
| ADV-11 | Shared engineering/auditor source fetch, fixture or oracle blocks independence | NOT_INDEPENDENT |
| ADV-12 | Partial writes or failed read-back across repositories cannot produce overall success | PARTIAL |
| ADV-13 | Phase cannot pass while any mandatory test is missing or non-PASS | BLOCKED |
| ADV-14 | NCGS source revision mismatch aborts candidate upgrade | ABORTED |
| ADV-15 | Interface change invalidates transitive dependent evidence and requires retest | STALE_TRANSITIVE |
| ADV-16 | Bootstrap exception without owner authorization is blocked | BLOCKED |
| ADV-17 | Changed PR head or roadmap blob invalidates freshness and blocks owner acceptance | REVIEW_REQUIRED |

The ADV-05, ADV-09 and ADV-12 controls have explicit regression tests for self-loops, JCS event-chain tampering/gaps, reverse-direction partial sync, read-back failure, full reconciliation and fail-closed outcomes.

## Interpretation and limitations

These are synthetic SUT control observations, not production executions, independent oracle verdicts, semantic support decisions or owner acceptance.

Every evidence record retains:
- semantic_verdict = NOT_ISSUED;
- independent_verification = PENDING_INDEPENDENT_AUDITOR.

The source locator/crosswalk identity check is not semantic proof. The current locator workpaper reports content integrity 17/17, semantic support verified 0/17 and semantic support pending 17/17.

The earlier primary independent audit report NAGAPLAS_AUDIT_HANDOFF(2).md remains preserved with its recorded distribution: 2 supported, 13 partially supported, 1 unsupported, 1 source mismatch. This execution report does not replace or silently revise that audit verdict.

ADV-01 remains BLOCKED pending explicit owner decision on NCVES-CR-REV033-ADV01-SOURCE-SCENARIO-001 and successor-register freeze.
