# PR #226 Historical Artifact Content Classification

**Evidence date:** 2026-12-23  
**Repository:** 2nw8m4zf5y-jpg/NAGAPLAS-EAX  
**Branch baseline:** 4e37e54ff840a651cbd7179ede6238fcff73a8cd  
**Source PR #226 head:** 6631e94d88d456b7568437b046994fae8203d777  
**Corrected artifact index before this addendum:** 99b443cc3b3386bf638e8069a24527f308e25900

## Byte-integrity verification

All 42 indexed preflight artifacts were downloaded into the verification runtime. Actual ZIP bytes were SHA-256 hashed and compared with the GitHub digest for the exact artifact ID. Results: 42/42 digest matches, 42/42 ZIP CRC checks passed, 8,779 ZIP entries, 8,704 JSON members parsed, zero JSON parse errors, and 23,035,640 total downloaded bytes.

## Content classification

| ZIP entry count | Artifact count | Content classification |
|---:|---:|---|
| 1 | 7 | Fixture-only archives; one JSON fixture each, no execution report |
| 3 | 21 | Supplemental execution report, fixture and digest sidecar |
| 538 | 10 | Functional report v0.1, supplemental report and supporting evidence |
| 831 | 1 | Expanded execution packet |
| 832 | 1 | Expanded execution packet |
| 833 | 2 | Expanded execution packets |

Across the 42 artifacts, 35 contain supplemental execution reports. Each reports 250 IDs, comprising 249 frozen cases and one successor candidate. All 35 report zero Engineering independent Oracles authored, zero executed and zero independent verdicts. They also report zero Engineering semantic verdicts.

Four artifacts contain Functional Execution Report v0.3. Each reports 233 SUT_EXECUTED and 17 CONTROL_OBSERVED, with dispositions 232 EXECUTED_PENDING_INDEPENDENT_ORACLE, 17 CONTROL_OBSERVED_PENDING_ORACLE and one BLOCKED. Fourteen artifacts contain Functional Execution Report v0.1; all 250 cases in those reports are BLOCKED / NOT_EXECUTED.

Seven fixture-only archives are not execution evidence. ZIP integrity and JSON parseability are not evidence of functional semantic PASS. No artifact content examined here provides independent Oracle verdicts or Owner acceptance.

## Index correction

The prior index contained a stale note claiming only five artifacts had been downloaded, while its aggregate counters and detailed verification object already recorded 42. The note has now been replaced with a reconciled statement and this content-classification object has been added. No product source, PR, NCGS, frozen register, main branch or normative contract was changed.

## Verdict

Historical PR #226 artifact byte integrity: VERIFIED. Artifact content classification: OBSERVED / VERIFIED from the downloaded archives. Independent semantic Oracle verdicts: 0/250. Phase 0 remains IN PROGRESS; Level 4 remains NOT ACCEPTED; Level 5 remains CLOSED.
