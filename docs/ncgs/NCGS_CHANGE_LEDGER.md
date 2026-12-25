# NCGS Change Ledger

Mission: NAGAPLAS-NCGS-AUDIT-001
Rule: append-only. A later correction never deletes an earlier finding or failed attempt.

| Change ID | Finding / question | Current state | EAX evidence | Documents source change | Sync status | Owner decision |
|---|---|---|---|---|---|---|
| NCGS-CHG-001 | Separate mutable lifecycle/approval state from normative spec_hash bytes | SYNC_VERIFIED | F-001; source snapshot; hash identity counterexample | Rev0.3.1 §27/§28 applied in PR #4; source blob 3d11af10bd26cc26ca5cd3a1fe55aee54f1a9c7c | SYNC_VERIFIED — PR branch read-back | OWNER REVIEW REQUIRED; NOT APPROVED |
| NCGS-CHG-002 | Enforce complete lifecycle transition matrix | SYNC_VERIFIED | F-002; candidate schema; EAX oracle; 15 local tests | Schema/test applied in PR #4; schema blob e512cb71acb13de45d93275512c12441358e8c4d; test blob b589e8473ec5f8ab8d36e18f4ff1934b7d3920c8 | SYNC_VERIFIED — PR branch read-back and 12/12 CI | OWNER REVIEW REQUIRED; NOT APPROVED |
| NCGS-CHG-003 | Define INITIALIZE and TRANSITION_REJECTED semantics | SYNC_VERIFIED | F-003; candidate policy; EAX local tests | Rev0.3.1 §28.1 and transition schema in PR #4 | SYNC_VERIFIED — PR branch read-back and 12/12 CI | OWNER REVIEW REQUIRED; NOT APPROVED |
| NCGS-CHG-004 | Clarify AC-018/AC-022 bootstrap and Rev0.3 adoption path | INVESTIGATING | F-004; source §§19, 24.10, 26.7, 27 | NO PATCH YET | NOT READY | OWNER REVIEW IF POLICY CHOICE REQUIRED |
| NCGS-CHG-005 | Define nested-schema extension/strictness policy | INVESTIGATING | F-005; schema structural scan | NO PATCH YET | NOT READY | OWNER REVIEW IF COMPATIBILITY POLICY REQUIRED |

Allowed states: DISCOVERED, INVESTIGATING, PROPOSED, TESTING, VERIFIED, READY_FOR_DOCUMENTS, APPLIED_TO_DOCUMENTS, SYNC_VERIFIED, OWNER_REVIEW, APPROVED, REJECTED, SUPERSEDED, BLOCKED.


| NCGS-CHG-006 | Reconcile §9 document control with §§24.4/28.2 immutable identity | SYNC_VERIFIED | NCGS-F-006; Rev0.3.2 §29.1; exact source snapshot | Existing NCGS source updated in Documents PR #4 to Rev0.3.2; blob ada08305479286482475d92a43a09bcbe681f9d6 | SYNC_VERIFIED — PR branch read-back and 13/13 CI | OWNER REVIEW REQUIRED; NOT APPROVED |
| NCGS-CHG-007 | Assert all declared date/date-time formats in schema CI | SYNC_VERIFIED | NCGS-F-008; FormatChecker; 12 field-level negative cases | Documents test/workflow blobs 84a803b8a01d55e533a81dae4b6779c02708ac90 / 46bec25708807fe559987f53ec519b1860c615c4 | SYNC_VERIFIED — exact head d4dbb3c…; PR/push CI PASS | OWNER REVIEW REQUIRED; NOT APPROVED |
| NCGS-CHG-008 | Detect duplicate acceptance-criterion IDs without counting prose references | SYNC_VERIFIED | NCGS-F-009; failed and corrected CI runs retained | Documents test blob 84a803b8a01d55e533a81dae4b6779c02708ac90 | SYNC_VERIFIED — exact head d4dbb3c…; PR/push CI PASS | OWNER REVIEW REQUIRED; NOT APPROVED |
| NCGS-CHG-009 | Define nested schema extension/strictness policy | INVESTIGATING | NCGS-F-007; 11 reproduced permissive nested-object counterexamples | NO PATCH — compatibility policy unresolved | NOT READY | Owner policy may be required |
| NCGS-CHG-010 | Align relation schema with §24.2 requirement-level edge metadata | DISCOVERED | NCGS-F-010; relation schema missing three required fields | NO PATCH YET | NOT READY | Research proposal required |
| NCGS-CHG-011 | Define machine-readable approval-decision record | DISCOVERED | NCGS-F-011; no dedicated approval schema | NO PATCH YET | NOT READY | Owner/authority model review may be required |
| NCGS-CHG-012 | Establish metadata sidecar and lifecycle-event storage | DISCOVERED | NCGS-F-012; live Documents PR tree lacks §27 paths | NO PATCH YET | NOT READY | Trusted actor/owner records and bootstrap evidence required |


| NCGS-CHG-013 | Resolve AC-018/AC-022 bootstrap and revision-binding semantics | INVESTIGATING | NCGS-F-013; HRA-002; conditional finite-state counterexample | NO DOCUMENTS PATCH — owner approval semantics unresolved | NOT READY | Owner decision required for A/B/C |
| NCGS-CHG-014 | Align §27 heading with Rev0.3.2 identity table | APPLIED_TO_DOCUMENTS | NCGS-F-006 correction follow-up; D-012 | Documents source blob 2eab2b84e087d60aba96e736aa000d7ae119d95d; test blob 3dd3941637a438c673be787050634e6823e8b638 | Push CI PASS; PR CI pending at register update | OWNER REVIEW REQUIRED; NOT APPROVED |


## Append-only status events

| Event ID | Change ID | From status | To status | Evidence | Recorded |
|---|---|---|---|---|---|
| NCGS-CHG-EVT-014-002 | NCGS-CHG-014 | APPLIED_TO_DOCUMENTS | SYNC_VERIFIED | Documents exact source/test read-back; push run 49148371499 and PR run 49148376907 PASS | 2026-12-13 |

| EAX-CI-CHG-001 | Make NCGS audit workflow path filters complete and source identity explicit | CORRECTED IN EAX RESEARCH BRANCH; CI PENDING | EAX-CI-F-001; exact run logs 49170158848 / 49170165747; merge commit 9cb5a94d7e69f247d8079d7f03c4ea8771154a0e | Workflow `.github/workflows/ncgs-audit.yml` only; no Documents normative change | PUSH/PR CI PENDING | No owner policy decision required; no merge/release authorized |

| EAX-CI-CHG-001 | Make NCGS audit workflow path filters complete and source identity explicit | VERIFIED ON EAX HEAD 1b4c4b5a658940b89a8e088a45283bd907a8efbb | EAX-CI-F-001; push 49170885239/job 151261169290; PR 49170891070/job 151261188192 | Workflow `.github/workflows/ncgs-audit.yml` only; no Documents normative change | PUSH/PR SUCCESS; 241 / 245 tests; checked-out SHAs recorded | No owner policy decision required; no merge/release authorized |

| NCGS-CHG-016 | Complete NCGS relation-edge schema and graph integrity research | CANDIDATE ADDED / CI PENDING | NCGS-F-010; HRA-004; candidate schema, independent SCC graph oracle and negative tests | NO DOCUMENTS PATCH — owner semantics unresolved | EAX candidate only; Documents schema unchanged | No owner approval implied |

## NCGS-CHG-016 failure and corrective event

First execution at commit `4b86f26066077846246f85848604f75643b3b5c5` failed three whitespace-only schema probes in push, PR and GigaChat regression jobs (E-033). Root cause: `minLength: 1` does not reject whitespace-only strings. Corrective candidate uses `pattern: \\\\S` for relation_id, rationale, owner, both requirement IDs and exit_condition. The SCC oracle is also converted to iterative Kosaraju to avoid recursion depth limits; a 1,200-node regression case is added. Failed runs remain immutable evidence; no tests are removed.

| EAX-CI-CHG-002 | Distinguish PR event base from actual synthetic merge parents in audit logs | CORRECTION COMMITTED; CI PENDING | EAX-CI-F-002; PR run 49171742621; merge commit 310eb6561de401fa98cbeff10f3e00778c73c344; parents 1301c95df04aa909749b06ac770e5e203fe66951 + ff3445eda8f47fcf6180abca3ae9c3b8b99b8313 | Workflow `.github/workflows/ncgs-audit.yml`; no Documents source changes | CI PENDING | No owner policy decision required; no merge/release authorized |

## EAX-CI-CHG-002 shallow-checkout correction

First source-identity run `ad1890b7c08ae2753cc8d3356eabec538ea2bba3` passed regression tests but failed to expose parents because checkout depth 1 hides parent objects. Corrected `.github/workflows/ncgs-audit.yml` to `fetch-depth: 2`. Exact parent list verification pending.

## EAX-CI-CHG-002 verification event

Status: VERIFIED. Workflow checkout uses `fetch-depth: 2`; direct parents are present. Push/PR logs record exact checkout SHA, direct parent list, PR head and PR_EVENT_BASE_SHA. PR merge parent list matches the Git Data API commit object exactly. Runs 49172189230 and 49172194243 both SUCCESS. The event base field is explicitly an event snapshot and is not conflated with actual merge parent.

| NCGS-CHG-017 | Research immutable approval-decision artifact and event/initial-baseline binding | CANDIDATE ADDED / CI PENDING | NCGS-F-011; §§24.3, 24.10, 28.3; HRA-005 | EAX candidate schemas/oracle/tests only; no Documents patch | CI PENDING | Signature/hash policy not normative; owner decision required before adoption |

| NCGS-CHG-018 | Record reject transition missing owner_decision_ref as a separate lifecycle provenance finding | DISCOVERED / OPEN | NCGS-F-014; §24.3; current event schema counterexample | No normative patch | CI PENDING | Rejection artifact semantics remain owner decision |

## NCGS-CHG-017 / CHG-018 verification event

- CHG-017 candidate: 23 approval-decision/event/bootstrap binding tests PASS on EAX head `2390537f8efd556a067781d4f98206b7b9b138ef`; push run 49173447680, PR run 49173454756.
- CHG-018 finding: F-014 counterexample passes as expected against the current source schema; reject event can omit owner_decision_ref. This is a confirmed gap, not a normative fix.
- Cryptographic signature, trusted authority, persistent immutability and event-chain validation remain separate NOT EXECUTED obligations.

| NCGS-CHG-019 | Capture complete Documents tree inventory and verify F-012 adoption gap | VERIFIED SNAPSHOT / NO DOCUMENTS PATCH | NCGS-F-012; source tree commit 3250d017b83ae67d3f2e97bdfa0fb4641f070054; inventory evidence NCGS-E-041 | EAX inventory JSON + classifier/tests only | CI PENDING | No normative change or implementation authorization implied |

## NCGS-CHG-019 classifier correction

First CI on EAX head `8e0527f1f5389f6b12c84aa298b0c13bc090070b` failed one test in both push and PR because substring "pilot" matched "copilot". Classifier now matches pilot as a path token rather than substring. Failed attempt preserved in E-042; rerun required.

## NCGS-CHG-019 verification event

Status: VERIFIED. EAX head `f03419e69a4a258ede9b59d451382da63663a5a7` push run 49174217607 and PR run 49174221974 both SUCCESS; all seven adoption inventory tests passed. Token-boundary matching correctly distinguishes pilot paths from `AI-COPILOT-CPP20`. E-042 failed attempt remains preserved.

## NCGS-CHG-020 AI provenance harmonization correction

Initial CI revealed a source-shape difference between contract-record and evidence-bundle AI provenance: four non-empty constraints were missing in contract-record. Both candidate policies now add minLength:1 to provider, model_version, tool_calls.call_id and tool_calls.tool_name, aligning the duplicated structures. The source-drift test now asserts the actual difference; a separate candidate-parity test is added. Failed run E-045 preserved.

## NCGS-CHG-020 exact-head candidate CI verification

Status: VERIFIED IN EAX RESEARCH BRANCH. EAX head `c368056bd4211dea5d75c6dcf3c903f6ff17269e`: push run 49175280110 SUCCESS (298 tests); PR run 49175284981 SUCCESS (308 tests). All 12 schema-policy tests passed. Both candidate policies are validated as research artifacts only; no owner policy selected and no Documents schema changed. Initial source-drift assertion failure E-045 is retained.

| NCGS-CHG-021 | Add generic owner-decision artifact and event reference/digest candidate for reject/reopen/withdraw/reinstate | CANDIDATE ADDED / CI PENDING | NCGS-F-014; §24.3 transition table; HRA-008 | EAX candidate schemas/oracle/tests only | CI PENDING | Event-writer vs decision-maker semantics require owner review |

## NCGS-CHG-021 exact-head candidate CI verification

Status: VERIFIED IN EAX RESEARCH BRANCH. EAX head `fe8be2d629bbe3fd6d112ddfb18db179dd5e5a8e`: push run 49176267898 SUCCESS (312 tests); PR run 49176273031 SUCCESS (322 tests). All 14 owner-decision tests passed. Candidate event schema requires owner-decision ref+digest for reject/reopen/withdraw/reinstate; no Documents source changed.

## NCGS-CHG-021 verification event

Verified on EAX head `a143eeb9448550b0e71b6cfa2250e3d03465b0cf`: push run 49176452134 SUCCESS, PR run 49176460287 SUCCESS; all 14 owner-decision tests passed. Candidate research is complete for this tranche; cryptographic signature and authority registry remain NOT EXECUTED.

## NCGS-CHG-022 exact-head CI verification

Status: VERIFIED IN EAX RESEARCH BRANCH. EAX head `f7f45bacafd7fbe7733afa06343fb7c938eceea2`: push run 49177256815 SUCCESS (332 tests); PR run 49177263838 SUCCESS (342 tests). All 20 graph-governance tests passed. Candidate remains non-production; no Documents source changed.

| NCGS-CHG-023 | Integrate relation-edge completeness candidate with strict/namespaced schema extension policies | CANDIDATE ADDED / CI PENDING | NCGS-F-010/F-007; HRA-010 | EAX integrated schemas/tests only | CI PENDING | dependency_type mandatory/optional semantics remain owner decision |

## NCGS-CHG-022 corrected-fixture verification

EAX head `08ee40cc12e8eb64de1e7af4c814e339c3bb6b23`: push run 49177495876 SUCCESS (332 tests); PR run 49177499960 SUCCESS (342 tests). All 20 graph-governance tests passed after correcting graph fixture endpoints. Candidate remains non-production.

## NCGS-CHG-023 exact-head CI verification

Status: VERIFIED IN EAX RESEARCH BRANCH. EAX head `351b65676d360899ce35f766c178e15aa5c996b8`: push run 49177737891 SUCCESS (341 tests); PR run 49177743557 SUCCESS (351 tests). All nine integrated relation-policy tests and 15 existing relation-oracle tests passed. No Documents source changed.

| NCGS-CHG-024 | Add raw-byte lifecycle event-chain verifier and RFC 8785 cross-implementation test suite | CANDIDATE ADDED / CI PENDING | NCGS-F-016; §24.3/§24.4; HRA-011 | EAX oracle/tests/workflow only | CI PENDING | Persistent append-only storage, authority integration and cross-platform CI remain open |

## NCGS-CHG-024 exact-head verification

Status: VERIFIED IN EAX RESEARCH BRANCH / CANDIDATE ONLY. EAX head `30a6045e9e34669aecaa829d0ff5662fde622bb5`:
- NCGS push run `49218891898`, job `151415660885`: SUCCESS; 372 tests in 1.662s.
- NCGS PR run `49218897475`, job `151415679770`: SUCCESS; 382 tests in 2.090s.
- GigaChat Runner PR regression run `49218898155`, job `151415681887`: SUCCESS; 382 tests in 0.955s.
- Six new event-chain/schema tests passed; the full event-chain file contains 31 test methods.
- PR merge checkout `0267ef527d66232bd987b4d9086fed79dfa3a2b7` has parents main `46ffe107036aee3b8078387722dc10f7a75d6b98` and branch head `30a6045...`.
- The ten-test count delta is explained by exactly ten additional GigaChat runner test methods introduced by merged PR #105 in the main parent. Push ran branch head; PR ran current merge ref. Both passed.
- Initial dependency and fixture failures remain preserved in E-058. Dependency install, genesis fixture and diagnostic corrections are included in branch history.
- No Documents source or main branch change was made by this work. PR #96 remains OPEN / DRAFT / UNMERGED.
- AC-016/AC-017 remain NOT EXECUTED in product; candidate verification does not prove append-only persistence or cross-platform conformance.

## NCGS-CHG-024 final research-register synchronization

After HRA-011 registers, Master Research and Handoff were restored/updated, exact branch HEAD `73cf8eaac72e92bf2405c39413f1d39a14a2ac76` passed:
- Push run `49219401570`, job `151417301806`: SUCCESS; 372 tests in 1.554s.
- PR run `49219406617`, job `151417316965`: SUCCESS; 382 tests in 1.587s.
- GigaChat Runner PR run `49219406695`, job `151417317156`: SUCCESS; 382 tests in 1.872s.
- PR merge checkout `46b291d3e303cd6e714581544642b30320d946bc`, parents main `46ffe107036aee3b8078387722dc10f7a75d6b98` + branch head `73cf8e...`.
- Research artifact recovery did not alter source code or normative Documents files. PR #96 remains OPEN / DRAFT / UNMERGED.

| NCGS-CHG-025 | Model append-only event-store invariants and tail-truncation detection | CANDIDATE VERIFIED / NOT PRODUCTION-VERIFIED | NCGS-F-017; HRA-012; T-167..T-184 | EAX model/tests only | CI PASS — E-060 | Trusted checkpoint protection, persistent atomic CAS and crash/concurrency guarantees remain unimplemented; no Documents patch |

## NCGS-CHG-025 exact-head CI verification

EAX head `ee9ee28d9fbd34b86cb05e3651943a5e254be697`:
- Push run `49220428620`, job `151420559616`: SUCCESS; 390 tests in 2.700s.
- PR run `49220436943`, job `151420585199`: SUCCESS; 400 tests in 3.311s.
- GigaChat Runner PR run `49220436997`, job `151420585356`: SUCCESS; 400 tests in 3.759s.
- All 18 append-only event-store model tests passed.
- PR merge checkout `ad90b0eef15e850871f1e1525ef16e82bacf5c8b`, parents main `46ffe107036aee3b8078387722dc10f7a75d6b98` + EAX head `ee9ee28...`.
- The failed first attempt `49220331794` is preserved: assertion compared [] with (); corrected type assertion, no test removed.
- No Documents source or main branch change.

| NCGS-CHG-026 | Prototype persistent SQLite append-only lifecycle event store | CANDIDATE VERIFIED / NOT PRODUCTION-VERIFIED | NCGS-F-017/F-018; HRA-013; T-185..T-198 | EAX SQLite prototype/tests only | CI PASS — E-061 | External checkpoint custody, crash recovery, cross-process concurrency and product integration remain open; no Documents patch |

## NCGS-CHG-026 exact-head CI verification

EAX head `35029c83c3fdb2c039833683817d01e27e96ac34`:
- Push run `49221226599`, job `151423079333`: SUCCESS; 404 tests in 6.942s.
- PR run `49221234355`, job `151423103991`: SUCCESS; 414 tests in 4.494s.
- GigaChat Runner PR run `49221234412`, job `151423104492`: SUCCESS; 414 tests in 5.604s.
- All 14 SQLite event-store tests passed.
- PR merge checkout `05433b91dfa40e06a59a4ea8abc39e14d874493d`, parents main `46ffe107036aee3b8078387722dc10f7a75d6b98` + branch head `35029c83c3fdb2c039833683817d01e27e96ac34`.
- No Documents or main changes.



| NCGS-CHG-027 | Formalize external witness commit point and crash-recovery state model | CANDIDATE VERIFIED IN RESEARCH CI / NOT PRODUCTION-VERIFIED | NCGS-F-017/F-018; AC-016; §§24.3–24.4; HRA-014; T-199..T-218 | EAX model, tests and report only | CI PASS — E-066 | Physical durable witness, independent custody, anti-rollback root and cross-process implementation remain unverified; no Documents patch |


| NCGS-CHG-028 | Correct EAX tree-base selection during HRA-014 commit construction | CORRECTED / SELF-AUDIT EVIDENCE RETAINED | EAX-OPS-001; HRA-014; branch tree integrity | Initial commit ea2b740e57a54142ad806a00bbd5b5503704b042 used the archive bootstrap tree as its base instead of the EAX research parent tree. This temporarily omitted the NCGS audit workflow and most research paths from the branch snapshot. The intermediate commit remains in history. A corrective descendant restores the exact parent research tree and reapplies only the HRA-014 files and registers. | CORRECTED / VERIFIED by descendant 5e5a4415a541202b239b38f96e26e0bcf3c20902; tree read-back 157 entries, workflow restored, 80 docs/ncgs paths | No force-push; correction uses fast-forward update and preserves the mistaken commit as historical evidence. |


## NCGS-CHG-027 exact-head CI verification — E-064

Corrected research snapshot 5e5a4415a541202b239b38f96e26e0bcf3c20902: push run 49252451017/job 151525662889 SUCCESS, 424 tests in 4.336s; NCGS PR run 49252465363/job 151525711078 SUCCESS, 452 tests in 7.169s; GigaChat Runner PR run 49252465280/job 151525711658 SUCCESS, 452 tests in 4.268s. All 20 original HRA-014 methods passed. PR merge checkout 3e5bb254dd02fb4a2ba15da911037ae4a6aaef27; parents main 65627f204275f984e2b133f7a7e912062b7a4a4c + branch head 5e5a4415a541202b239b38f96e26e0bcf3c20902. This does not verify physical persistence or witness independence.

| NCGS-CHG-029 | Correct HRA-014 crash-pending assertion and add stored witness duplicate-ID integrity check | CANDIDATE VERIFIED IN CI / NOT PRODUCTION-VERIFIED | HRA-014; T-201, T-219; E-064/E-066 | EAX model/tests/report/register only | CI PASS — E-066 | Original E-064 result retained; corrected 21-method suite independently re-executed. No Documents change. |


## NCGS-CHG-029 corrected exact-head verification — E-066

EAX HEAD dd2e35537a0907682e6113c63c7140283470295b: push run 49253033642/job 151527648879 SUCCESS, 425 tests in 6.966s; NCGS PR run 49253048055/job 151527695657 SUCCESS, 453 tests in 7.011s; GigaChat Runner PR run 49253048042/job 151527695748 SUCCESS, 453 tests in 5.987s. Push checked out exact HEAD dd2e355...; PR merge checkout 06f9dc9be98896949572d98e69624bd1aa46ad0c has parents main 65627f204275f984e2b133f7a7e912062b7a4a4c + branch head dd2e355...; logs confirm.
All 21 HRA-014 tests passed. T-201 now rehydrates the prepared event after restart and confirms it remains uncommitted while the witness head is unchanged. T-219 verifies that corrupted stored history containing a duplicate event ID fails closed. This closes the test-coverage correction only; F-017/F-018 remain OPEN for a physical witness implementation and independently protected custody.


| NCGS-CHG-030 | Implement file-backed SQLite external witness prototype and process-fault tests | CANDIDATE VERIFIED IN RESEARCH CI / NOT PRODUCTION-VERIFIED | NCGS-F-017/F-018; AC-016; HRA-015; T-220..T-240 | EAX witness backend and tests only | CI PASS — E-068 | 21/21 witness tests passed in push, NCGS PR and GigaChat PR. E-067 failure preserved. No Documents patch. |

| NCGS-CHG-031 | Correct SQLite witness backup-restore fixture to remove stale WAL/SHM sidecars | CORRECTION VERIFIED IN CI | HRA-015; T-233; E-067/E-068 | EAX test fixture only | CI PASS — E-068 | Preserve initial T-233 failure; corrected restore test passed without weakening rollback assertion. |


## NCGS-CHG-030/031 exact-head verification — E-068

Corrected EAX HEAD d11ed70505f21f3530fb177ccf92de8d4036180a: push run 49254136224/job 151531371051 SUCCESS, 446 tests in 4.256s; NCGS PR run 49254148416/job 151531412659 SUCCESS, 474 tests in 4.465s; GigaChat Runner PR run 49254148341/job 151531412476 SUCCESS, 474 tests in 5.556s. Push checked out exact HEAD d11ed705...; PR merge checkout 382a6eb738d96639bbf830e0962b63baefd04db6 has parents main 65627f204275f984e2b133f7a7e912062b7a4a4c + branch head d11ed705...; logs confirm.
All 21 witness backend tests passed. T-233's restore fixture now clears stale WAL/SHM sidecars after closing connections, then restores the earlier database image; the unchanged external-anchor mismatch assertion passes. E-067 remains as the original failed attempt. No Documents normative patch.


| NCGS-CHG-032 | Prove Byzantine witness quorum intersection constraints | CANDIDATE FORMAL RESULT / CI VERIFIED | NCGS-F-018; HRA-016; T-241..T-260 | EAX quorum model, tests and report | CI PASS — E-070 | Quorum arithmetic proven under explicit fault assumptions; no quorum topology selected; no Documents patch. |

| NCGS-CHG-033 | Record NCGS source-copy provenance drift without overwriting historical snapshot | OBSERVED / REGISTERED | EAX-SRC-001; Documents source blob 2eab2b84e087d60aba96e736aa000d7ae119d95d; EAX candidate-02 exact copy; stale Rev0.3.2 copy differs one line | EAX provenance report and registers | VERIFIED BY EXACT CONTENT COMPARISON | Retain historical copy; candidate-02 is the exact current source copy. No normative text changed. |




| NCGS-CHG-034 | Reconcile Master Test Register ID gaps 081–091 and 107–126 | OPEN / PROVENANCE UNKNOWN | EAX-REG-001; commits e32928e7124d407271c53be97a5a7e6c2c313a76, 49e2b2df25da97514e880cde0824997c9458cdac, 08ee40cc12e8eb64de1e7af4c814e339c3bb6b23, 351b65676d360899ce35f766c178e15aa5c996b8 | Current register and commit-history comparison | OBSERVED / NOT RESOLVED | No test rows invented; keep register DRAFT / NOT FROZEN until reason for skipped ranges is recovered. |


| NCGS-CHG-035 | Implement §24.4 source-hash canonicalizer and compute current source spec_hash | VERIFIED BY EXACT-HEAD CI / METADATA STILL ABSENT | §24.4/§27; T-261..T-267; HRA-017; E-073 | EAX canonicalizer, tests and report | CI PASS — E-073 | spec_hash=75bee5d0a8d94878eea32b777e0dfadab545b67a2372878bf3bd92f8f756926a. No Documents sidecar or normative source change. |


| NCGS-CHG-036 | Normalize duplicate audit-register rows and repeated synchronization sections | CORRECTED / READ-BACK VERIFIED | EAX-REG-002; E-074; commit 037fae2b8150013213b195bbe0aa613c343b9c30 | EAX MTR, Master Research, Findings, Change Ledger, Evidence and Handoff | VERIFIED | Current registries have unique IDs/rows; Git history preserves pre-correction state. No underlying tests/evidence deleted. Exact duplicate rows/sections removed from current registries; initial E-068 pending attempt renamed E-068-INITIAL; original commit preserved. No underlying tests/evidence deleted. |


| NCGS-CHG-037 | Reconcile stale Master Test Register execution labels against exact historical evidence | CORRECTED / VERIFIED BY E-076 | EAX-REG-003; HRA-018; E-029..E-075 | EAX MTR, evidence, findings, master research, handoff and HRA-017 status | POST-CHANGE CI PASS — E-076 | Candidate test execution is separated from end-to-end NCGS acceptance. No test definitions/IDs or normative requirements changed. T-023/T-024/T-026/T-027 remain partial; AC-016..AC-022 remain open as applicable. |


| NCGS-CHG-038 | Add bounded evidence-authorship counterexamples and an EAX-only candidate enforcing AI/MIXED provenance and human attestation | CANDIDATE IMPLEMENTED / REGISTER SYNC VERIFIED BY E-078 / NOT NORMATIVE | NCGS-F-019; HRA-019; T-268..T-271; E-077; §24.8 / AC-021 | EAX candidate evidence schema, semantic oracle, tests, MTR, findings, requirements, research and handoff | PASS — E-077 / E-078; owner review required before Documents adoption | Source schema false-acceptance counterexamples reproduced. No normative source or Documents schema changed. AC-021 remains NOT EXECUTED end-to-end. |


| NCGS-CHG-039 | Add revocation impact-scope counterexample and EAX-only candidate requiring all §24.7 impact categories | CANDIDATE IMPLEMENTED / REGISTER SYNC VERIFIED BY E-081 / NOT NORMATIVE | NCGS-F-020; HRA-020; T-272..T-276; E-079/E-080; §24.7 / AC-019 | EAX candidate revocation schema, semantic oracle, tests, MTR, findings, requirements, research and handoff | PASS — E-080 / E-081 / E-082; initial failure E-079 preserved; owner review required before Documents adoption | Source schema accepts incomplete impact scope. Candidate requires four typed arrays and rejects blank identifiers. No normative source or Documents schema changed. AC-019 remains NOT EXECUTED end-to-end. |


| NCGS-CHG-040 | Add delegation validity interval counterexample and independent semantic oracle | CANDIDATE IMPLEMENTED / REGISTER SYNC VERIFIED BY E-084 / NOT NORMATIVE | NCGS-F-021; HRA-021; T-277..T-280; E-083; §24.8 / AC-020 | EAX semantic oracle, tests, MTR, findings, requirements, research and handoff | PASS — E-083 / E-084; endpoint convention remains owner-controlled; post-report synchronization E-084 | Source schema accepts equal/reversed interval timestamps. Oracle enforces non-empty timezone-aware interval; start-inclusive/expiry-exclusive remains a candidate hypothesis. No Documents change. AC-020 remains NOT EXECUTED end-to-end. |


| NCGS-CHG-041 | Add typed evidence correction links and independent replacement-graph validation | CANDIDATE IMPLEMENTED / EXACT-HEAD CI VERIFIED / NOT NORMATIVE | NCGS-F-022; HRA-022; T-281..T-284; E-086; §24.5 | EAX candidate evidence schema, semantic graph oracle, tests, MTR, findings, requirements, research and handoff | PASS — E-086 / E-087 / E-089 / E-090; owner review required before Documents adoption | Closed source schema cannot encode the §24.5 correction link. Candidate distinguishes ORIGINAL/CORRECTION and checks graph integrity. No normative source or Documents schema changed. |


| NCGS-CHG-042 | Add independent reference model for evidence revocation, requirement recomputation and dependent gate blocking | EAX ORACLE IMPLEMENTED / EXACT-HEAD CI VERIFIED / NOT PRODUCTION | NCGS-F-023; HRA-023; T-285..T-289; E-088; §24.5 / AC-019 | EAX reference oracle, tests, MTR, findings, requirements, research and handoff | PASS — E-088 / E-089 / E-090; issuer/authenticity and production persistence remain outside oracle scope | Oracle preserves historical records, derives REVOKED status, recomputes using injected sufficiency predicate, and blocks dependent gates on UNVERIFIED. AC-019 remains NOT EXECUTED end-to-end. |


| NCGS-CHG-043 | Add independent cross-record verifier for human attestation identity, artifact hashes and reviewed diff | EAX RESEARCH VERIFIER IMPLEMENTED / EXACT-HEAD CI VERIFIED / NOT PRODUCTION | NCGS-F-024; HRA-024; T-290..T-293; E-091; §24.8 / AC-021 | EAX verifier, tests, MTR, evidence, findings, requirements, research and handoff | PASS — E-091 / E-092; production cryptographic trust and integration remain open | HRA-019 only checked a non-empty attestation reference. New checker resolves a supplied attestation object and compares record identities/artifact hashes/diff digest. No Documents change. |


## NCGS-CHG-044 execution and corrective history — E-093 / E-094

- Initial commit `228e6f9c61e499f6b1c915b66024e78e56fec33b` failed push/PR/GigaChat because two lifecycle test methods had an unexpected indent (Python ImportError at line 100). Failed evidence is retained in E-094; no failure was hidden.
- Syntax correction commit `f5ba2c6cdd57dd71bfdab5074cb30ba1849a4c55` passed push run 49324238258/job 151775575951, PR run 49324255793/job 151775636088 and GigaChat run 49324255813/job 151775636630. This fixed test collection only; the lifecycle oracle self-comparison remained until the next correction.
- Final research-oracle correction commit `6bb6a3e30485caf2cfc797bef0ba102fe70b291c` removes the event-self-hash fallback and requires externally supplied contract ID, revision and spec hash for every event type. Push run 49324597877/job 151776891701: 567 tests SUCCESS; PR run 49324616610/job 151776960048: 595 tests SUCCESS; GigaChat run 49324616561/job 151776958905: 595 tests SUCCESS (analyze skipped). Exact run SHA is the branch HEAD; PR merge checkout and parents are recorded in E-093.
- T-294..T-300 are source-schema counterexample characterization, not conformance passes. T-301/T-302 are corrected oracle regression tests. No Documents source/schema change, no normative candidate promotion and no AC PASS.


| NCGS-CHG-045 | Add exact Git-blob integrity test for current Rev0.3.2-candidate-02 source snapshot | EXACT-HEAD CI VERIFIED / REGISTER SYNCED | NCGS-T-303; E-095; Documents HEAD 3250d017b83ae67d3f2e97bdfa0fb4641f070054; source manifest blob 1605ae18c2dbfd79918c693e7261a652fd1c0c6f | EAX snapshot verifier and test registry only | PASS — E-095: 570 push / 598 PR / 598 GigaChat tests | No owner policy decision; no normative Documents mutation |


## NCGS-CHG-045 exact-head verification — E-095

- EAX HEAD `33e63d3c3313e9bac900fc7c7c8b6e3e90e2805e`.
- Push run 49325545041/job 151780261884: 570 tests, SUCCESS; checked out exact HEAD 33e63d3...
- PR run 49325573846/job 151780356186: 598 tests, SUCCESS; merge checkout 34393d41faf2842ef3854445f5ff6b0ca3e6023c, parents main 65627f204275f984e2b133f7a7e912062b7a4a4c + branch HEAD 33e63d...
- GigaChat run 49325573947/job 151780357370: 598 tests, SUCCESS; analyze skipped.
- All three source snapshot integrity checks passed: manifest source identity, every file's Git blob SHA, and contract/test inclusion.
- No Documents file changed. T-303 is source-provenance verification only; no NCGS acceptance criterion closed.


| NCGS-CHG-046 | Add cross-section regression characterization for lifecycle authority, typed guard evidence, review records, revision provenance, verification vocabulary and actor/writer distinction | EXACT-HEAD CI VERIFIED / REGISTER SYNCED | NCGS-T-304..T-309; E-096/E-097/E-098/E-099/E-100/E-101/E-102/E-103; exact Rev0.3.2-candidate-02 source snapshot | EAX tests and research registers only | PASS — E-096/E-097/E-098/E-099/E-100/E-101/E-102/E-103: 576 push / 604 PR / 604 GigaChat tests | No owner policy decision; no normative Documents mutation |


## NCGS-CHG-046 exact-head verification — E-096

- EAX HEAD `f6a0a664cb9ef6148125b8b47e21f8f62270377d`.
- Push run 49326245677/job 151782739827: 576 tests, SUCCESS.
- PR run 49326266284/job 151782816805: 604 tests, SUCCESS; merge checkout `637b5da2c5ecdba5e9dfddacb46eeba93ff0ec95`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49326266240/job 151782816523: 604 tests, SUCCESS; analyze skipped.
- All six cross-section characterization tests passed. No source schema or normative contract was changed. No acceptance criterion is closed.


## NCGS-CHG-046 synchronized-head confirmation — E-097

After the research findings, MTR and handoff were synchronized in commit `a4099176edd15bd2811b1bd9eb9e725a5777261d`, the full EAX suite was rerun on that exact head: push 49326629400/job 151784143494, 576 tests SUCCESS; PR 49326637934/job 151784169787, 604 tests SUCCESS; GigaChat 49326637907/job 151784169632, 604 tests SUCCESS (analyze skipped). PR merge checkout `aa69dcde9a0b0b2e36cf44d9cdd00302b37b22ea`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. T-304..T-309 remain characterization findings; no normative Documents mutation or AC closure.


## NCGS-CHG-046 final synchronized-head confirmation — E-098

After the final research report/evidence synchronization at `1f6c3924ec946476539389e69fcecc7b04f79a80`, the complete suite passed again: push 49327121837/job 151785896539 (576 tests); PR 49327138476/job 151785954366 (604 tests); GigaChat 49327138410/job 151785954850 (604 tests). PR merge checkout `8bed39ce6b173d1edfbce9486b01a1d2c189d62f`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. GigaChat analyze skipped. T-304..T-309 remain characterization only; no NCGS acceptance criterion closed.


## Final synchronized-head regression confirmation — E-099

- Exact EAX branch HEAD `bd10c4536b81ea18a2363da043e740f04c74d951`.
- Push run 49327501269/job 151787254582: 576 tests SUCCESS; checkout exact HEAD bd10c453...
- PR run 49327518051/job 151787318613: 604 tests SUCCESS; merge checkout `6b65f00ff5bad662d0dba25c32e09bc640e75d62`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49327518042/job 151787318527: 604 tests SUCCESS; analyze skipped.
- Full current suite includes T-294..T-309 and T-303 source snapshot integrity. All passed. These results remain research/characterization evidence only; no NCGS AC closed and no Documents source/schema changed.


## Final research-head test confirmation — E-100

- Exact EAX branch HEAD `f67432892897ef61d76a2454080d338bc3cc6275`.
- Push run 49328028330/job 151789137607: 576 tests SUCCESS; checkout exact HEAD f674328...
- PR run 49328046450/job 151789202627: 604 tests SUCCESS; merge checkout `2227c27e05bc843fc78fb4f50087c16ec1f536ab`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49328046424/job 151789201601: 604 tests SUCCESS; analyze skipped.
- This confirms the final report/evidence synchronization on the same exact head as the passing full test suite. No normative Documents artifact changed; no NCGS AC closed.


## Exact final-branch confirmation — E-101

- EAX branch HEAD `3a35a6fd5d8ac8af532bc8b35e5529e951b46f96`.
- Push run 49328388420/job 151790437216: 576 tests SUCCESS; checkout exact HEAD 3a35a6...
- PR run 49328409058/job 151790511420: 604 tests SUCCESS; merge checkout `0e52fa2d6415b51cce25897cd7c8b9e2cfec0bbc`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49328408644/job 151790510133: 604 tests SUCCESS; analyze skipped.
- This is the final exact-head run for the synchronized package. T-294..T-309 and T-303 all passed. No normative Documents artifact changed; no NCGS AC closed.


## Final exact synchronized-head CI — E-102

- Exact EAX branch HEAD `dbf660753608fdfbbef05136150932c2515370c4`.
- Push run 49328872319/job 151792199015: 576 tests SUCCESS; checkout exact HEAD dbf660...
- PR run 49328893236/job 151792273696: 604 tests SUCCESS; merge checkout `dd26d2bc6c3765128559e9e0fcc8d4e8ca6468bc`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49328893232/job 151792274215: 604 tests SUCCESS; analyze skipped.
- T-294..T-309 and T-303 passed. This is research/test evidence only; no normative Documents artifact changed and no AC closed.


## Final exact branch-head CI verification — E-103

- Exact EAX branch HEAD `ab910d438c12f0cf5138401bb52b0098cbd7d7d1`.
- Push run 49329278940/job 151793624259: 576 tests SUCCESS; checkout exact HEAD ab910...
- PR run 49329300199/job 151793699536: 604 tests SUCCESS; merge checkout `919db4a48b43dd27051f44d460b45645efc9cca7`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD.
- GigaChat run 49329300109/job 151793700545: 604 tests SUCCESS; analyze skipped.
- This confirms the final branch head and complete current suite. No normative Documents artifact changed; no NCGS AC closed.


## NCGS-CHG-047 — strict duplicate-key parsing for owner-decision research verifiers

**Scope:** EAX research verifier and regression tests only.

The owner-decision and approval-binding oracles previously used Python `json.loads` without `object_pairs_hook`. Python therefore accepted duplicate object properties using last-value-wins behavior. A crafted immutable decision byte sequence could parse to the same Python object as the separately supplied decision while remaining ambiguous as JSON. Added duplicate-key rejecting object-pairs hooks to both oracles and regression tests that retain a matching exact-byte digest, proving rejection is due to duplicate properties rather than digest mismatch.

**Evidence:** NCGS-T-310/T-311; E-104. Code commit `456a0727a1a89e118f95bdfd862d26d7c534d85e`; push 578 tests, PR 606 tests, GigaChat 606 tests, all SUCCESS. The exact CI logs show both new tests passing in all three contexts.

**Boundary:** This corrects EAX research-verifier parsing. It does not modify Documents source/schemas, establish a production defect, resolve signature/authority verification, or close NCGS-AC-016/AC-013/AC-015.


## NCGS-CHG-047 final synchronized-head verification — E-105

After synchronizing T-310/T-311, E-104, F-025, Master Research, Document Sync, Audit Handoff and the whole-contract report, the exact synchronized EAX HEAD `7a3d4f9ebac8fa6de1c98a5bb268c6d4d79bbf4e` passed the complete suite: push 49358514915/job 151898837237 (578), PR 49358527082/job 151898885224 (606), GigaChat 49358527093/job 151898885715 (606), all SUCCESS. PR merge checkout `eade6624d14121a3edd21ed7f29166337bf51cfa`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD. This verifies the synchronized documentation and unchanged code/tests on that exact head. GigaChat analyze skipped. No Documents normative change; no NCGS AC closed.

## NCGS-CHG-048 — deterministic baseline and bootstrap approval binding
Added an EAX-only baseline manifest generator/verifier with deterministic registry projection, canonical JCS hashing, strict duplicate-key/non-finite JSON rejection and provenance shape checks. Corrected bootstrap to NAGAPLAS-CGF-001 Rev0.2.0, exactly one APPROVED registry row and matching spec_hash. Fixture corrected from Rev0.3.2 to the §24.10 Rev0.2.0 exception. T-312 / E-106. Actual artifact resolution and real baseline generation remain NOT EXECUTED.

## NCGS-CHG-049 — typed lifecycle evidence and conditional guards
Added exact-byte typed evidence resolution and explicit conditional guard evaluation: AI/MIXED approvals require HUMAN_ATTESTATION; withdrawals from APPROVED/ACTIVE/DEPRECATED require WITHDRAWAL_IMPACT. Missing policy/context and invalid author_type fail closed. T-313/T-319 / E-107. Caller-supplied context is not authenticated.

## NCGS-CHG-050 — reviewer authority blank-identity correction
Reviewer authority oracle/schema reject whitespace-only reviewer IDs, identity refs, scopes and key IDs. Membership, scope, validity, revocation, self-review and key authorization tested. T-314 / E-108. Cryptographic signature verification and trusted key custody remain NOT EXECUTED.

## NCGS-CHG-051 — revision lineage malformed-input correction
Lineage oracle rejects malformed predecessor/classification types and catches oversized SemVer numeric conversion without uncaught TypeError/ValueError. T-315 / E-109. Semantic diff classification and migration compatibility remain NOT EXECUTED.

## NCGS-CHG-052 — structured event address candidate
Added address tuple binding store identity, contract/revision/spec_hash, stream, sequence, event ID/hash and raw-byte digest. T-316 / E-110. No normative URI/path or durable storage.

## NCGS-CHG-053 — cross-section gap characterization
Added eight tests covering provenance, typed event refs, review records, event address resolution and identity-role separation. T-317 / E-111. PASS means gap reproduced, not conformance.

## NCGS-CHG-054 — transition_head representation conflict
Differential test proves baseline generator expects SHA-256 transition_head while approval-binding oracle expects event_id. Source §24.6/schema do not specify representation. T-318 / E-111. Owner decision required.

## NCGS-CHG-055 — iterative CI failure preservation and final exact-head verification
Failed workflow attempts in E-112 remain preserved. Exact EAX HEAD 20151806bdd0f4f6c3c2eb93ed26cf33f6b35d82 passed push 696, PR 724 and GigaChat validate 724; analyze skipped. E-113. No NCGS acceptance criterion closed.


## NCGS-CHG-056 — evidence-register identity reconciliation

A read-back/uniqueness scan found that two distinct HRA-021 CI evidence groups shared NCGS-E-084. The first group (push run 49266957256) retains E-084. The second group (push run 49267518250, PR run 49267530324, GigaChat validate run 49267530113) is re-identified as NCGS-E-115. No evidence content was deleted or altered; only the duplicate identifier was corrected. Register read-back and uniqueness verification recorded in the reconciliation report.


## NCGS-CHG-057 — non-normative Documents research synchronization

Persisted HRA-025 audit synchronization memo at contracts/NCGS/research/NCGS_AUDIT_SYNC_2026-12-14_HRA-025.md on Documents PR #4 branch. Read-back confirmed memo blob 3b2095e7801859534e553dcbdb446cad3f62194b. Documents push and PR validation each passed 13 tests. Normative Rev0.3.2 and historical Rev0.2.0 source blobs remain unchanged. E-116. PR #4 remains OPEN / DRAFT / UNMERGED.


## NCGS-CHG-058 — exact-pin baseline provenance resolution candidate

Extended both immutable baseline candidate schemas so each source artifact and test-evidence item carries its own repository URL, full commit SHA and repository-relative path. This avoids assuming that normative source artifacts and EAX test evidence live in one repository/commit. Added a fail-closed callback-driven resolver: source artifact bytes are checked against Git object SHA-1 (blob header + exact bytes); test-evidence bytes are checked against SHA-256. Resolver exceptions, missing files, non-byte values, malformed paths and digest mismatches reject. Seven resolver unit tests pass. Exact EAX HEAD `a338240a3ba1dda9f90267edbf8c758c8d24a191`; E-117 records push/PR/GigaChat 703/731/731 tests, all SUCCESS. This remains an EAX candidate: no live GitHub API adapter or real complete baseline evidence resolution was executed; no normative Documents source/schema changed; no NCGS AC closed.

### NCGS-CHG-058 synchronized-head and Documents sidecar verification — E-118

After synchronizing HRA-026, MTR T-320, F-026, E-117, CHG-058, Master Research, Document Sync and Audit Handoff, exact EAX HEAD `ea10f685464b7f84ed7640df7e0aa02d3af59f3c` passed push 49385891374/job 151996702995 (703 tests), NCGS PR 49385906254/job 151996760274 (731 tests) and GigaChat validate 49385906217/job 151996760491 (731 tests); all SUCCESS, analyze skipped. Documents PR #4 received a separate NON-NORMATIVE HRA-026 memo at commit `67fedf396a6befb6e3ae4175267362ec724202de`, blob `d324af33ac43f909be4c79960f898092a129a179`; read-back matched exactly. Documents push 49386147185/job 151997619065 and PR 49386162312/job 151997668903 each passed 13 tests. Rev0.3.2 source blob `2eab2b84e087d60aba96e736aa000d7ae119d95d` and historical Rev0.2.0 blob `d5daba603be0a4a0ee81073b936bedb9f8170b91` remain unchanged. No normative source/schema change; T-320 remains PARTIAL; no NCGS AC closed.


## NCGS-CHG-059 — authenticated conditional guard context provenance candidate

Implemented a fail-closed public verifier that derives `author_type` from exact contract metadata bytes and `from_state` from exact transition-event bytes. It recomputes RFC 8785 JCS meta/event hashes, checks them against independent trusted pins, binds contract identity and verifies metadata current-event/state projection binding. Added an EAX candidate transition-event schema extension for typed guard evidence and 13 regression tests, including forged-context, stale-event, identity, projection, duplicate-key and missing-pin cases. Exact EAX HEAD `d389ad1215478980465ed27fe0a757f17d9fb09b`; push 716, PR 744 and GigaChat validate 744 tests all SUCCESS (E-119). Two failed intermediate revisions and all failed runs are preserved in HRA-027/E-119. **Boundary:** trust-pin acquisition is not implemented; real metadata/event records are absent; T-321 remains PARTIAL. No Documents normative source/schema change, no independent audit closure, no AC closure.


## NCGS-CHG-060 — auditor finding Issue intake reconciliation

Imported all 34 registered NCGS Finding IDs into GitHub Issues while preserving each original ID and current register disposition. Each canonical Issue has an engineering ACKNOWLEDGED comment and remains OPEN. Canonical mapping is recorded in `docs/ncgs/NCGS_FINDINGS_REGISTER.md` and E-120. Duplicate intake Issue #137 for F-011 was marked DUPLICATE, labelled `duplicate`, and closed with canonical F-011 Issue #138 referenced; its history remains. Severity distribution is 17 HIGH, 15 MEDIUM, 2 UNCLASSIFIED. No finding was independently closed; no normative source was modified. Domain-specific labels are absent from the repository; no misleading generic labels were applied.


## NCGS-CHG-061 — candidate Ed25519 human-review attestation verifier

Added a Python fail-closed wrapper and Node.js built-in Ed25519 verifier for the source human-review-attestation signature envelope. Candidate canonical payload is domain-separated RFC 8785 JCS with only `signature.value` omitted; algorithm and key ID remain signed. A candidate trusted reviewer registry binds identity, scope, key IDs, public keys, validity and revocation and is checked against an external digest pin. Eighteen regression tests, including RFC 8032 known-answer and tampering/replay/revocation/expiry/identity/scope cases, pass on EAX HEAD `a5469c2877e2b5e0ef81801981e129b012f54701`: push 734, PR 762, GigaChat validate 762 all SUCCESS (E-121). **Boundary:** trust-root origin/custody, real registry, key enrollment/rotation/revocation event history, owner-approval signatures, delegation signatures and review-record lifecycle remain open. T-322 PARTIAL; no source amendment, no independent closure, no AC closure.


| NCGS-CHG-062 | Consolidate the complete NCGS EAX research/evidence snapshot into Documents PR #4 | DOCUMENTATION / EVIDENCE SYNCHRONIZATION — NON-NORMATIVE | NCGS-E-122; HRA-001…HRA-029 research history; Documents source identity | 164 exact EAX research artifacts, master dossier, snapshot manifest, archive pointer and package README | Documents push 49428021928 and PR 49428030285: 13 tests each, SUCCESS; 164/164 source/destination Git blob SHAs matched | No normative contract or source schema bytes changed; PR #4 remains OPEN / DRAFT / UNMERGED; no NCGS AC closed; no Owner approval or implementation authorization. |


| NCGS-CHG-063 | Add general review-record lifecycle research candidate for F-033 / T-323 | EAX RESEARCH CANDIDATE / NON-NORMATIVE | HRA-030; E-123; source §12.3, §24.3 and §24.8 | Candidate review-record schema, cross-record lifecycle oracle, 34 regression tests | Exact HEAD `5e3e5edc298216b463cb10f48c1a19bbd85f806f`: push 49716233774 (768) SUCCESS; PR 49716241353 (796) SUCCESS; GigaChat validate 49716241355 (796) SUCCESS | No Documents source/schema change; T-323 PARTIAL; F-033 OPEN; external identity/decision/evidence resolution and durable storage remain open; no AC closed. |

| NCGS-CHG-064 | Reconcile stale T-324 MTR status against existing event-store/witness research | REGISTER / EVIDENCE RECONCILIATION — NON-NORMATIVE | HRA-031; E-124; HRA-012…HRA-016; T-316 | T-324 status corrected from NOT IMPLEMENTED / NOT EXECUTED to PARTIAL based on 94 current-head passing store/witness tests plus T-316 address candidate | Exact HEAD `5e3e5edc298216b463cb10f48c1a19bbd85f806f`: push 49716233774 (768) SUCCESS; PR 49716241353 (796) SUCCESS; GigaChat validate 49716241355 (796) SUCCESS | Register label correction only. F-030/F-017/F-018 remain OPEN; independent witness custody, trusted anchor, cross-host consensus and end-to-end AC-016 remain unverified. |


| NCGS-CHG-065 | Verify synchronized HRA-030/HRA-031 reports, MTR, evidence and traceability registers | EAX RESEARCH / REGISTER VERIFICATION — NON-NORMATIVE | HRA-030, HRA-031, E-123, E-124, E-125 | Exact-head full-suite verification of the consolidated review-record and event-store reconciliation snapshot | HEAD `7656c5dd864f4a1e3d61128ef0c9bef58c9cf9fd`: push 49716905159 (768) SUCCESS; PR 49716911325 (796) SUCCESS; GigaChat validate 49716911267 (796) SUCCESS; analyze SKIPPED | MTR remains DRAFT / NOT FROZEN; T-323/T-324 PARTIAL; affected findings OPEN; no normative change, owner approval or AC closure. |


| NCGS-CHG-066 | Add explicit actor-role separation and cross-record binding candidate for F-034 / T-325 | EAX RESEARCH CANDIDATE / NON-NORMATIVE | HRA-032; E-126; §12.3 / §18 / §24.3 / §24.8 | Candidate schema/oracle for 12 role slots, typed external identity/authentication/authority/decision/event/write/signature references, explicit policy mappings and 32 regression tests | Exact HEAD `7655937e85906ce8879fa47b86c5f0778fcee52c`: push 49727041880 (800) SUCCESS; PR 49727049270 (828) SUCCESS; GigaChat validate 49727049289 (828) SUCCESS; analyze SKIPPED | Initial six-test failure preserved in runs 49726685185 / 49726691372 / 49726691399; corrections retested. Candidate only; trust roots, production cryptography/persistence and Owner policy remain unresolved. F-034 OPEN; T-325 PARTIAL; no normative source/schema change or AC closure. |


| NCGS-CHG-067 | Pin current Documents-main NCGS Rev0.3.2 source identity in EAX and record missing external lifecycle authority artifacts | EAX SOURCE ALIGNMENT / NON-NORMATIVE | HRA-033; E-127; D-025 | Added a source manifest pinned to Documents main and a bounded source-authority gap report; preserved historical and PR #4 source snapshots without overwriting them | Documents main `32c829fca9c33a6fcc44867ee819f3586f3a6679`, tree `d216ef507f4fba5a0262f82dac01a659ad8d3b93`, canonical Markdown blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`; EAX current-main source manifest blob `7780aed4c89b6451d8c56e8e04188c40af539053` | Metadata sidecar, append-only event chain and current canonical schema package absent from Documents main. No approval/activation may be inferred under §27. Owner confirmation required. |


| NCGS-CHG-068 | Implement read-only GitHub exact-pin Git-object resolver for T-320 | EAX RESEARCH CANDIDATE / NON-NORMATIVE | HRA-034; E-128; F-026 / §14.3 / §24.6 | Added commit/tree/path/blob resolver with Git blob SHA-1 validation, strict URL/commit/path checks, read-only workflow token injection and 9 unit tests + 1 live same-repository test | Exact code HEAD `e9a3df468c57ff42d3d1f3884377d63948d393e7`; push 49729228858 (810) SUCCESS; PR 49729235203 (838) SUCCESS; GigaChat validate 49729235210 (838) SUCCESS | Live EAX same-repo sample verified. Private Documents remains inaccessible to EAX GITHUB_TOKEN; no cross-repository credential created. Full real evidence set and §14.3 source schema provenance remain incomplete. |


| NCGS-CHG-069 | Integrate T-321 authenticated guard-context oracle with live exact-pin GitHub schema/policy acquisition | EAX RESEARCH CANDIDATE / NON-NORMATIVE | HRA-035; E-129; F-032 / §24.3 / §24.8 | Added one live integration test that resolves exact pinned metadata schema, candidate transition-event schema and guard policy, then validates synthetic authenticated context and typed evidence | Exact code HEAD `0821e8ea5e471198f588b82a7fab2c1b588c032b`; push 49730639594 (811) SUCCESS; PR 49730645717 (839) SUCCESS; GigaChat validation 49730645761 (839) SUCCESS | Live integration uses synthetic metadata/event records and nonnormative EAX schema/policy. Real Documents records and independent trusted-pin root remain absent. T-321 PARTIAL; F-032 OPEN. |


| NCGS-CHG-070 | Integrate the EAX SQLite lifecycle event projection with the SQLite witness prototype and exercise witness-first recovery | EAX RESEARCH CANDIDATE / NON-NORMATIVE | HRA-036; E-130; F-030 / F-017 / F-018; T-324 | Added `SQLiteWitnessedEventStore` candidate and 12 integration tests for witness-first append, exact retry, trusted-prefix verification, event authority/schema checks, projection divergence and recovery after local projection failure | Exact branch HEAD `789f0bef276dec2a47333930e730241606643bf0`; push 49736642461 (823) SUCCESS; PR 49736649409 (851) SUCCESS; GigaChat validation 49736649291 (851) SUCCESS, 2 skipped | Two SQLite files remain same-host/same-administration. External checkpoint and authority verifier are injected; no independent witness custody, trusted anti-rollback root, cross-host consensus, production integration or AC-016 end-to-end. T-324 PARTIAL; findings remain OPEN. |


HRA-036/CHG-070 register synchronization was committed at `845222b4be65f1af643ba92bbe1444596cd84c73`; exact sync-head CI push 49737118427 (823) SUCCESS, PR 49737126322 (851) SUCCESS, GigaChat 49737126265 (851) SUCCESS with 2 skipped.

| NCGS-CHG-071 | Add an EAX candidate that binds exact before/after revision bytes and changed-section coverage to declared semantic class and migration evidence | EAX RESEARCH CANDIDATE / NON-NORMATIVE | HRA-037; E-131; F-029; T-326; §§13.1 / 14.1 / 24.6 | Added semantic revision-diff oracle/schema and 24 tests: exact source/section hashes, complete changed-section set, unknown-impact rejection, MAJOR/MINOR/PATCH consistency, version bump and required evidence refs | Implementation/test HEAD `214efd908d5897e14545d802739d223f8c42e7ee`; push 49739027996 (847) SUCCESS; PR 49739034564 (875) SUCCESS; GigaChat 49739034354 (875) SUCCESS, 2 skipped | Only current Rev0.3.2 source snapshot exists; no real predecessor diff. Semantic class is a reviewed declaration; evidence references are not resolved/authenticated. No migration or Owner approval executed. T-326 PARTIAL; F-029 OPEN. |

| NCGS-CHG-072 | Bind general review-record human-attestation references to exact signed evidence using the T-322 Ed25519 verifier | EAX RESEARCH CANDIDATE / NON-NORMATIVE | HRA-038; E-132; F-033 / F-028; T-323 / T-322; §§12.3 / 24.8 | Added a fail-closed resolver boundary and cross-record oracle: strict attestation parsing, assigned-reviewer match, exact contract/revision/spec_hash, exact record+scope artifact set, canonical review-record digest excluding only attestation refs, ATTESTED decision, pinned-registry Ed25519 verification; 22 regression tests | Implementation/test HEAD `1d03df5d6b707bb68ad90423b0d7f9a837f99754`; push 49797871164 (869) SUCCESS; PR 49797880385 (897) SUCCESS; GigaChat validation 49797880423 (897) SUCCESS, 2 skipped | Synthetic test attestations and injected resolver/registry trust inputs only. No real trust-root custody, external identity/key registry, production resolver, canonical metadata/event records, durable store or independent closure. T-323 PARTIAL; F-033/F-028 OPEN. |

| NCGS-CHG-073 | Add a domain-separated Ed25519 verifier and trusted-owner registry candidate for immutable approval decisions | EAX RESEARCH CANDIDATE / NON-NORMATIVE | HRA-039; E-133; F-011; T-329 / T-322; §§12.3 / 18 / 24.3 / 24.8 / 28.3 | Added strict decision/registry parsing, exact decision-byte and event digest binding, distinct owner-approval signature domain, owner identity/authority/scope/validity/revocation checks, schema-invalid registry fail-closed handling, and 15 regression tests | Latest implementation/test HEAD `64d404eeef82126b29be162483257a4cca79585f`; push 49803268110 (884) SUCCESS; NCGS PR 49803282300 (912) SUCCESS; GigaChat validation 49803281814 (912) SUCCESS, analyze SKIPPED | Synthetic fixtures and injected owner-registry trust pin only. No real trust-root custody, identity proofing, owner key lifecycle, Owner-approved signature policy, canonical Documents schema or durable lifecycle record. F-011 OPEN; T-329 PARTIAL. |


## HRA-039 register synchronization verification — EAX commit e0a75b9c28116f1a4063da88a6ad254588eb9398

The HRA-039 report, Findings Register, Master Test Register, Evidence Register, Change Ledger, Master Research, Document Sync and Audit Handoff were committed together at EAX research branch HEAD `e0a75b9c28116f1a4063da88a6ad254588eb9398`, parent implementation/test HEAD `11f39385835428f8174a488153ee443ff46ab6ae`. Read-back confirmed all eight files contain the HRA-039 update.
- Push run [49802524165](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802524165), job `153438125320`: SUCCESS; 883 tests; checked-out SHA exactly equals sync commit.
- NCGS PR run [49802535467](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802535467), job `153438163077`: SUCCESS; 911 tests; PR head equals sync commit. Merge checkout `c54fe8cee415ad2e98c87bdfe7bbbf2c01d26e7d`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + sync commit; PR event base `5a913d3b42721c7be047d9f1177a9f023a0c4c2c`.
- GigaChat PR validation [49802535477](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49802535477): SUCCESS; 911 tests; analyze SKIPPED.

This verifies the synchronized register/report snapshot, not normative NCGS acceptance. F-011 remains OPEN; T-329 PARTIAL; no Owner approval, independent closure or Documents source change.


HRA-039 final synchronization: implementation/test HEAD `64d404eeef82126b29be162483257a4cca79585f` (15 tests; push 49803268110 / 884 SUCCESS; NCGS PR 49803282300 / 912 SUCCESS; GigaChat 49803281814 / 912 SUCCESS, analyze SKIPPED). Final register/report sync commit `2eb2a56ec912b8d799936e89f08e3dc980e053bb`: push 49803715092 / 884 SUCCESS; NCGS PR 49803727540 / 912 SUCCESS; GigaChat 49803727699 / 912 SUCCESS, analyze SKIPPED. All final run heads and PR head were checked against the exact commit.


| NCGS-CHG-074 | Conduct bounded static research of §24.8 protected governance actor-role enforcement in the EAX T-325 candidate | EAX RESEARCH / NON-NORMATIVE | HRA-040; E-134; F-034; T-325 / T-330; §§18 / 24.8 / 28.1 / 28.5 | Compared exact canonical source wording with actor-separation oracle/schema/tests; identified conditional AUTOMATION author path and missing event_creator/signer actor-type guards; specified finite negative-test matrix | Static inspection only at Documents commit ecbdbd8784aa63882b3ae900c39596fce8a330b3 and EAX inspected HEAD c7626503cd19a839e7358fdc0564c2e6530a44c1; no code change or test run | Candidate gap only. No runtime proof, no canonical source/schema change, no Owner policy selection, no independent closure. T-330 NOT EXECUTED; F-034 OPEN / UNDERSPECIFIED. |


| NCGS-CHG-075 | Preserve an append-only correction to HRA-040's overbroad AI/automation interpretation | EAX RESEARCH / NON-NORMATIVE | HRA-040-CORR-001; E-135; F-034; T-330 / T-331; §24.8 lines 770 and 778 | Corrected the actor scope: AI-only prohibition for creating/modifying/signing protected records; automation authority remains underspecified under the inspected clauses; separated persistence writer from author/creator/signer | Exact canonical source reinspection at Documents commit ecbdbd8784aa63882b3ae900c39596fce8a330b3, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d | Historical HRA-040 retained. T-331 NOT EXECUTED; automation policy unresolved; no canonical changes or acceptance. |
