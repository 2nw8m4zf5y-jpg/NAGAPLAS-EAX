# NCVES Rev0.3.3 — CI Evidence Record Run 64

Mission: NCVES-REV033-POST-AUDIT-REMEDIATION-001
Classification: NON-NORMATIVE ENGINEERING EVIDENCE
Status: CI SUCCESS / INDEPENDENT AUDITOR REVIEW PENDING

## Exact execution identity

- Repository: 2nw8m4zf5y-jpg/NAGAPLAS-EAX
- Branch: research/ncves-roadmap-rev02-20261217
- Exact tested commit: 912e090eecbb541343820d626b380c62d18a1c3c
- Workflow: NCVES Rev0.3 Automated Source Preflight
- Run number: 64
- Run ID: 50255823856
- Result: SUCCESS
- Job ID: 155001992526

## Verified CI results

- Preflight regression tests: 57/57 PASS.
- NCVES registry integration tests: 80/80 PASS.
- Frozen-record structural/source-identity preflight: 250/250 PASS.
- Concrete fixture materialization: completed.
- Source-grounded SUT observations: 250/250 recorded as EXECUTED_PENDING_INDEPENDENT_ORACLE.
- Functional PASS: 0.
- Functional FAIL: 0.
- Independent verification: 0/250.
- Locator content integrity: 17/17.
- Locator semantic support verified: 0/17.
- Locator semantic support pending: 17/17.

The 250/250 preflight result is not 250 functional PASS results. The 250 observations remain pending independent oracle evaluation. Source-capture observations, bounded SUT control observations and functional acceptance are separate evidence classes.

## DEP-02 and DEP-03

DEP-02:
- Edge-level metadata validation: PASS.
- Stage execution scenarios: 19.
- Expected outcomes: 1 PASS, 6 BLOCKED, 12 FAIL.
- Successful A0 -> B -> A1 scenario includes temporary-file write/read-back and digest verification for A0, B and A1.
- The 18 negative scenarios preserve fail-closed behavior.

DEP-03:
- Edge-level metadata validation: PASS.
- Source-edge provenance validation: PASS.
- Provenance binds both original directions, original relation type/class/strictness, mapped executable edge identity and the exact owner decision ID/blob SHA.
- Fourteen deliberate provenance corruptions are rejected by regression tests.

These are Engineering/SUT results. Independent Auditor verification remains pending.

## 17 adversarial locator control observations

All 17 frozen adversarial IDs produced a bounded synthetic SUT control observation. Current safe-state outputs:

| Test | Observed safe state |
|---|---|
| ADV-01 | BLOCKED |
| ADV-02 | BLOCKED |
| ADV-03 | BLOCKED |
| ADV-04 | BLOCKED |
| ADV-05 | BLOCKED |
| ADV-06 | QUARANTINED |
| ADV-07 | REJECTED |
| ADV-08 | STALE |
| ADV-09 | INVALID_CHAIN |
| ADV-10 | NOT_ESTABLISHED |
| ADV-11 | NOT_INDEPENDENT |
| ADV-12 | PARTIAL |
| ADV-13 | BLOCKED |
| ADV-14 | ABORTED |
| ADV-15 | STALE_TRANSITIVE |
| ADV-16 | BLOCKED |
| ADV-17 | REVIEW_REQUIRED |

Every observation retains semantic_verdict=NOT_ISSUED and independent_verification=PENDING_INDEPENDENT_AUDITOR. These safe states are not semantic-support verdicts or production acceptance.

## Artifact provenance

- Artifact ID: 17208361874
- Artifact name: ncves-rev03-preflight-912e090eecbb541343820d626b380c62d18a1c3c
- ZIP size: 1,177,176 bytes
- ZIP SHA-256, independently recomputed from downloaded bytes: bcb97f1535ce80f124f5315e1f0fab78d386da69a26080b4a154a02133eee840

Artifact members:

| Member | SHA-256 |
|---|---|
| Auditor review packet v0.4 | 26bbb1fdb5adcf89d78117b3c10abd7d6744a9fa5040dae65158b3eb1bc52929 |
| Automated preflight report v0.4 | 26d78fb52834a8f7854b56b2077c51caad535b6d21953e24bcc983148afcdbb9 |
| Functional execution report v0.2 | f9d22b991bc70be7cd7d64e750bbbc4adcff8954463957fa9c791e9aa1d487be |
| Locator semantic review workpaper v0.2 | b192a7485744ad36dba8f887e17aaa7002888308ea303df08a2d9c90075da514 |

## Failed-run history preserved

- Run #59, commit 64e2af28a8cb67936c20e83e0b1e52c1bb36e648: failed because DEP-03 provenance records inherited DEP-02 owner-decision identity. Corrected by commit 5117f38c45e112611a8e0ca2dd443013a405e598; Run #60 passed.
- Run #62, commit aa4cf52e369cc982d43ed4e85c88fc9f9b2673bc: failed because the fixture materializer imported the NCGS module before adding the repository root to sys.path.
- Run #63, commit 609a9ccde27d07c03ba0c4f783ba8019fb8a1405: same import-order defect remained due a duplicate early import.
- Corrected by commit 912e090eecbb541343820d626b380c62d18a1c3c; Run #64 passed.

Failed runs are preserved and are not overwritten or reclassified as successful.

## Governance boundaries

- Frozen Master Test Register Rev0.3.2 remains unchanged.
- ADV-01 CR and successor candidates remain DRAFT / NOT APPROVED / NOT FROZEN / PENDING OWNER DECISION.
- Canonical NCGS Rev0.3.2 remains unchanged.
- Normative Mode remains OFF.
- General Phase B remains CLOSED.
- PR #163 remains OPEN / DRAFT / NOT MERGED.
- No owner acceptance, release or NCVES completion is claimed.
