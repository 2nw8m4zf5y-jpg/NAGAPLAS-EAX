# HRA-018 — Master Test Register execution-state reconciliation

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Related: NCGS-MTR-001, EAX-REG-003, E-029..E-075, NCGS-AC-016..AC-022
Normative source: Documents PR #4, Rev0.3.2, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d
Research branch baseline: e0777f24b24fac85a00b57844c7fc436f7e5d167
Status: REGISTER RECONCILIATION VERIFIED BY E-076 / NCGS ACCEPTANCE OPEN

## 1. Finding

A live comparison of the current Master Test Register with the reports, evidence register and exact-head CI logs found stale execution labels. Candidate test suites had been executed and passed, while corresponding MTR rows still said `NOT EXECUTED` or `CI PENDING`.

This was a test-governance/documentation defect, not evidence that the underlying tests had failed. The previous labels were preserved in Git history. The current register now records test-level results and explicit scope limits.

## 2. Exact baseline CI evidence

Before this reconciliation, the current EAX research HEAD was `e0777f24b24fac85a00b57844c7fc436f7e5d167`.

- Push run 49258521293 / job 151546249413: SUCCESS; 473 tests in 3.760s. Log confirms CHECKED_OUT_SHA equals the exact branch HEAD.
- NCGS PR run 49258532918 / job 151546289136: SUCCESS; 501 tests in 3.788s. Checkout `e247602708ef1a360a34f0bddb3bcfcce125fa02`; parents are main `65627f204275f984e2b133f7a7e912062b7a4a4c` and branch HEAD `e0777f24b24fac85a00b57844c7fc436f7e5d167`.
- GigaChat Runner PR run 49258532940 / validate job 151546288620: SUCCESS; 501 tests in 3.768s; analyze job skipped.

These results verify the configured suites on their respective exact trees. They do not prove all NCGS acceptance criteria.

## 3. MTR changes

211 existing test rows were reconciled without adding or deleting test IDs.

| Test scope | Reconciliation | Evidence | Boundary |
|---|---|---|---|
| T-023 | PARTIAL | E-034, E-054, E-056 | Candidate graph/relation unit oracles passed; complete graph evaluation over the full registered contract inventory was not executed. |
| T-024 | PARTIAL | E-059, E-060, E-061, E-066, E-068 | Chain, store and witness components passed; end-to-end AC-016 remains NOT EXECUTED. |
| T-025 | PASS | E-059 | Python/Node JCS parity and RFC vectors passed in the same Ubuntu CI environment; cross-OS/runtime conformance remains NOT EXECUTED. |
| T-026 | PARTIAL | E-040, E-059 | Human-attestation candidate checks exist; evidence revocation and delegation expiry/revocation are NOT EXECUTED. AC-019/020/021 remain open. |
| T-027 | PARTIAL | E-030, E-040 | Bootstrap model and binding candidates passed; no actual two-pilot run or final baseline manifest instance exists. AC-018/022 remain NOT EXECUTED. |
| T-031..T-035 | PASS | E-030 | Finite-state candidate model only; B+C is not owner-approved. |
| T-036..T-050 | PASS | E-034 | Relation schema/oracle candidate tests only; not normative. |
| T-051..T-073 | PASS | E-040 | Approval/owner-decision/bootstrap candidate tests only; no cryptographic signature or trusted authority-registry verification. |
| T-074..T-080 | PASS | E-043 | Complete captured Documents tree inventory only; adoption gate remains unsatisfied. |
| T-090, T-092 | PASS | E-046 | Schema extension candidate tests only; extension policy remains owner-controlled. |
| T-093..T-106 | PASS | E-050 | Owner-decision candidate tests only; trusted authority/signature services remain unimplemented. |
| T-107..T-126 | PASS | E-054 | Graph-governance candidate tests only; reciprocity and non-hard dependency policies remain underspecified. |
| T-127..T-135 | PASS | E-056 | Integrated relation/schema candidate tests only; not normative. |
| T-136..T-166 | PASS | E-059 | Event-chain/JCS candidate tests only; same-OS parity, not cross-platform or end-to-end AC-016/017. |
| T-167..T-184 | PASS | E-060 | Abstract append-only protocol model only. |
| T-185..T-198 | PASS | E-061 | SQLite event-store prototype only; independent witness custody not established. |
| T-199..T-219 | PASS | E-066 | Witness protocol model only; physical witness not verified. |
| T-220..T-240 | PASS | E-068 | SQLite witness prototype on shared host/filesystem/admin boundary; no production custody or power-loss claim. |
| T-241..T-260 | PASS | E-070 | Quorum arithmetic/vote model under explicit assumptions; no deployed consensus/signature system. |
| T-261..T-267 | PASS | E-073 | Exact Rev0.3.2 source-mirror canonicalization; no metadata sidecar or approval inferred. |

T-013..T-015 and T-030 remain NOT EXECUTED / OWNER DECISION REQUIRED. The missing ID ranges 081–091 and 107–126 remain unexplained and were not reconstructed.

## 4. Acceptance status is unchanged

- AC-016: NOT EXECUTED end-to-end. Candidate chain and persistence components do not establish trusted actor authority, independently protected witness custody, production integration or full acceptance.
- AC-017: NOT EXECUTED end-to-end. Same-environment Python/Node parity is not cross-platform conformance.
- AC-018 / AC-022: NOT EXECUTED. No owner-selected bootstrap policy, two-pilot execution or final manifest instance.
- AC-019 / AC-020 / AC-021: NOT EXECUTED. Revocation and delegation lifecycle coverage is incomplete.
- NCGS remains PROPOSED / NOT OWNER-APPROVED. Documents PR #4 remains DRAFT / OPEN / UNMERGED.
- MTR remains DRAFT / NOT FROZEN.

## 5. Provenance and change boundary

Only EAX audit artifacts were changed. No normative Documents file, Documents/main, EAX/main, merge state or release was changed. Prior MTR contents and failed runs remain in Git history. The current EAX-REG-003 update is a correction to stale test-status metadata, not a change to any normative requirement.

## 6. Required post-change verification

The updated MTR, report, evidence, handoff, research and ledger records must be read back from the new branch HEAD. The EAX audit workflow must run on that exact HEAD and the PR merge tree. Its results must be recorded as a later evidence entry; E-075 is the pre-reconciliation baseline only.


## 7. Post-reconciliation exact-head CI — E-076

On EAX HEAD `e6d9085fb4875959ab539daef89c6be03945f952`:
- Push run 49263244698 / job 151562306489: SUCCESS; 473 tests in 4.028s; CHECKED_OUT_SHA equals exact HEAD.
- NCGS PR run 49263258832 / job 151562358237: SUCCESS; 501 tests in 4.031s; merge checkout `4261bda225ee83e9737a875d6bd3ba63d76e8027`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD `e6d9085fb4875959ab539daef89c6be03945f952`.
- GigaChat Runner PR run 49263258712 / validate job 151562358629: SUCCESS; 501 tests in 3.947s; analyze skipped.
- All three runs emitted the same spec_hash and raw SHA-256: `75bee5d0a8d94878eea32b777e0dfadab545b67a2372878bf3bd92f8f756926a`.

The MTR execution-state reconciliation is VERIFIED on this exact research SHA and its PR merge tree. This verifies the configured test suite and register changes only; NCGS end-to-end acceptance remains open.
