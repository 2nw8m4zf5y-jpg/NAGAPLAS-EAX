# NCVES Rev0.3.3 — ADV-01 Post-Freeze Change Request

**Change Request ID:** `NCVES-CR-REV033-ADV01-SOURCE-SCENARIO-001`  
**Finding:** `AUD-01 / AUD-ADV01-SOURCE-MISMATCH / LOCATOR-MISMATCH-ADV-01`  
**Severity:** HIGH  
**Classification:** NON-NORMATIVE CHANGE-CONTROL PROPOSAL  
**Status:** DRAFT / PENDING OWNER DECISION / NOT APPROVED / NOT APPLIED  
**Mission:** `NCVES-REV033-POST-AUDIT-REMEDIATION-001`

## 1. Exact source provenance

| Item | Exact identity |
|---|---|
| Pinned source repository | `2nw8m4zf5y-jpg/NAGAPLAS-EAX` |
| Pinned source path | `ncves/отчет аудитора/NCVES_RM_AUDIT_001_Independent_Audit_Report_v1.0.md` |
| Pinned source commit | `8e83647e618dbdcdc81d3e50f1647b872025004a` |
| Pinned source blob | `dbd076dd15215aa0b0efd5c434ae1be32c0c7970` |
| Source locator | §15, line 553 |
| Exact source trigger | `NCGS changes during active NCVES research` |
| Current source snapshot mirror | `ncves/roadmap-rev03/sources/SRC-NCVES-REV02-AUDIT-LOCATOR.md` |
| Mirror blob at EAX baseline HEAD | `dbd076dd15215aa0b0efd5c434ae1be32c0c7970` |
| Frozen register path | `ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json` |
| Frozen register blob | `d741c5604ab8c32c03fa821eda8a22b6624bafe9` |
| Affected record | `NCVES-RM-ADV-01` |

The source line was fetched independently from the pinned commit and reproduced from the current source snapshot mirror. Both resolve to the same Git blob SHA.

## 2. Reproduced mismatch

| Field | Frozen Rev0.3.2 value |
|---|---|
| `scenario` | `NCVES changes during active NCVES research` |
| Source trigger | `NCGS changes during active NCVES research` |
| Procedure | `Inject: NCGS source changes during active research` |
| Expected output | `Explicit safe response to adversarial case: NCGS source changes during active research.` |

This is a semantic source mismatch, not a harmless wording variation. The scenario identifies NCVES as the object being changed; the pinned source, procedure and expected output identify NCGS as the changed source while NCVES research is active. The scenario can therefore direct execution toward a different source object while retaining a structurally valid locator.

**Root cause:** UNKNOWN. The audit's detailed ADV-01 finding states that the exact authoring cause is unknown; a copy/transcription error is plausible but not independently established. The shorter summary's transcription-error label is not treated as proven.

## 3. Proposed successor-only correction

Proposed target:

`ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.3_CANDIDATE.json`

Proposed field change, and the only change to the ADV-01 test definition:

- Before: `scenario = "NCVES changes during active NCVES research"`
- After: `scenario = "NCGS changes during active NCVES research"`

The successor candidate preserves all 250 test IDs and every other field in the ADV-01 record. Test ID, requirement, source locator, procedure, expected output, pass/fail oracles, blocked condition, fixture reference, evidence path, execution state and all unrelated records remain unchanged.

The candidate identifies Rev0.3.2 as its predecessor and pins the predecessor blob SHA. It is explicitly **NOT FROZEN** and **NOT APPROVED**. It is not an execution baseline. The original frozen Rev0.3.2 file is not modified.

## 4. Dependency and impact analysis

Direct test traceability:

- Requirement: `AUDIT-COUNTEREXAMPLE-01`.
- Test: `NCVES-RM-ADV-01`.
- Phase: `PH-07`.
- Gate: `ROADMAP-GATE-08`.
- Source locator: `SRC-NCVES-REV02-AUDIT-LOCATOR`, §15, line 553.
- Evidence directory: `evidence/ADV-01/`.

Dependent evidence and derived references, preserved at their existing identities:

| Artifact | Existing blob SHA | Relationship |
|---|---|---|
| `NCVES_REV03_LOCATOR_ENGINEERING_CROSSWALK_v0.1.json` | `43c5670bc2d4b051dd22879cb85f5e1919e17c1c` | Contains `LOCATOR-MISMATCH-ADV-01`, old scenario and source trigger |
| `NCVES_REV03_FINDINGS_CORRECTION_REGISTER_v0.1.json` | `3fd1f9e7d2e037b327539fccc1e95f2e1b421b9a` | F-002/F-003 source/locator controls include ADV-01 among ADV-01…ADV-17 |
| `NCVES_REV03_FUNCTIONAL_EXECUTION_READINESS_MATRIX_v0.7.json` | `c091f40fd228fedb6c1c654831c48fe670654706` | ADV-01 remains bound to frozen Rev0.3.2; PH-07 / Gate-08 |
| `NCVES_REV03_TEST_DISPOSITION_REGISTER_v0.7.json` | `c328f3cd7364401a3206de2c4a924739450ce767` | Same frozen-register binding and non-executed state |
| `NCVES_REV03_ENGINEERING_COMPLETION_LEDGER_v0.6.json` | `8969b4b5ebc897685258c5f5f1357202ef04b880` | WP-05 records preliminary 16/17 scenario alignment and ADV-01 mismatch |
| `NCVES_REV03_EVIDENCE_INDEX.md` | `7ccbb82f1640972643c3ae4d4811e6ce2d9bf6f9` | CI #24/#25 entries retain ADV-01 mismatch as open |

These artifacts are not silently rewritten by this CR. Until owner acceptance and a new freeze identity exist, all existing derived matrices continue to describe Rev0.3.2. Any later derived-artifact update must explicitly bind to the accepted successor and preserve the historical Rev0.3.2 record.

## 5. Prior evidence and invalidation

At the frozen Rev0.3.2 baseline, ADV-01 is `NOT EXECUTED`, `NOT OBSERVED`, and `NOT VERIFIED`. No ADV-01 functional result exists to invalidate or promote. DEP-01's single SUT observation and its independent Auditor verification are unrelated and remain unchanged.

No earlier evidence is retroactively promoted. No functional PASS, independent verification PASS, Phase/Gate PASS or NCVES completion is claimed.

## 6. Regression condition

The added regression checks:

1. the exact pinned source trigger at line 553;
2. the successor scenario's changed source object (NCGS);
3. the procedure's NCGS source-change action;
4. the expected output's NCGS source-change outcome;
5. rejection of the original frozen scenario as inconsistent;
6. preservation of all 250 test IDs and all non-scenario fields in ADV-01;
7. the candidate's NOT FROZEN / PENDING OWNER DECISION state.

The regression does not execute the ADV-01 functional procedure and does not create a fixture or oracle.

## 7. Acceptance conditions

This CR may be accepted only when the owner explicitly approves it and the following are verified:

- exact source and predecessor blob identities match;
- the proposed scenario identifies NCGS;
- only the ADV-01 `scenario` field changes within the test definition;
- original frozen Rev0.3.2 remains byte-for-byte unchanged;
- all 250 IDs remain unchanged;
- regression detects the original mismatch and accepts the corrected candidate;
- prior evidence remains unpromoted and unrelated evidence remains unchanged;
- accepted successor receives a new freeze identity;
- dependent matrices/traceability are updated only through controlled successor artifacts;
- Independent Auditor reviews the exact candidate commit and regression evidence.

## 8. Authority and non-claims

- Owner decision: PENDING.
- Owner acceptance: NOT GRANTED.
- Candidate: DRAFT / NOT APPROVED / NOT FROZEN.
- Canonical NCGS: unchanged.
- Frozen Rev0.3.2: unchanged.
- PR #163: must remain OPEN / DRAFT / NOT MERGED.
- Normative Mode: OFF.
- No new NCVES mission is opened by this proposal.
