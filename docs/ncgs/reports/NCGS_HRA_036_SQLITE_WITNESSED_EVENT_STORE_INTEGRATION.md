# HRA-036 — SQLite witnessed event-store integration candidate

Date: 2026-12-16  
Mission: NAGAPLAS-NCGS-AUDIT-001  
Findings: NCGS-F-030 (Issue #157), related F-017 / F-018  
Test: NCGS-T-324  
Related: T-316; HRA-012…HRA-016; AC-016; §§24.3–24.4 and §24.6  
Status: EAX RESEARCH CANDIDATE / EXACT-HEAD CI VERIFIED / NOT PRODUCTION-VERIFIED

## 1. Baseline and source boundary

Canonical source remains Documents main:
- Repository: `2nw8m4zf5y-jpg/Documents`
- Path: `contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`
- Documents main commit: `32c829fca9c33a6fcc44867ee819f3586f3a6679`
- Source blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`

The work is confined to EAX branch `research/ncgs-governance-audit-20261213`. No Documents source/schema, EAX main, or product repository file was modified.

## 2. Integration added

Added:
- `.github/scripts/ncgs_sqlite_store_pair.py` — blob `eda214b5c590d30910b393d2793c1b1671378c5c`.
- `.github/scripts/test_ncgs_sqlite_store_pair.py` — final blob `1d7b401b88d933bc7efffa969f73492e1449aa33`.

The `SQLiteWitnessedEventStore` candidate coordinates the existing local `SQLiteEventStore` projection and separate `SQLiteWitnessStore` log. It treats witness append as the commit point and the local store as a replayable projection; checks the supplied external checkpoint as an exact prefix; validates witness events against the contract event schema and injected authority verifier; rejects local projection divergence or a local projection ahead of the witness; replays witness-committed events missing from the local projection; returns the original receipt for exact retries and rejects event-ID reuse with different raw bytes; fails closed when the verifier rejects or throws; and reports a recoverable projection-pending state if the witness commit succeeds but local projection persistence fails.

The external checkpoint and authority verifier are explicit dependencies. The coordinator does not create, administer, authenticate or persist an independent trust root.

## 3. Regression coverage

Twelve integration tests cover:
1. witness-first append and local projection;
2. replay after witness commit without local projection;
3. replay of a verified witness suffix beyond a trusted prefix;
4. exact trusted-checkpoint prefix binding;
5. local/witness prefix divergence rejection;
6. rejection of an unverified witness suffix;
7. exact idempotent retry;
8. event-ID reuse with different bytes;
9. contract-schema validation of witness suffixes;
10. authority-verifier exception fail-closed behavior;
11. local projection commit failure after witness commit followed by successful recovery;
12. rejection of an unverified new event before witness commit.

The test authority callback is a synthetic fixture returning a boolean. It is not a production identity, authorization or signature service.

## 4. Exact-head CI

Implementation/test HEAD: `789f0bef276dec2a47333930e730241606643bf0`.

- Push run [49736642461](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49736642461), job 153215212743: SUCCESS; 823 tests; checked-out SHA equals exact branch HEAD.
- NCGS PR run [49736649409](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49736649409): SUCCESS; 851 tests; PR head equals exact branch HEAD; merge checkout `9120f60a9d027d66464ba48ad5e571f654c1818f`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` and tested branch HEAD.
- GigaChat validation [49736649291](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49736649291): SUCCESS; 851 tests; 2 skipped; analyze job SKIPPED.

Earlier exact-head candidate run at `316c9356257c3759ddca0c8b22010c10970d8b69` passed 821 push tests and 849 PR/GigaChat validation tests. Two additional regression tests were then added and passed on final HEAD. No assertion was weakened or filtered.

## 5. Remaining limits and disposition

T-324 remains PARTIAL; F-030, F-017 and F-018 remain OPEN. The integration does not prove independent administration/custody of the witness; authenticated witness receipts or an independently protected anti-rollback checkpoint; cross-host consensus, quorum implementation, view change/reconfiguration or network-partition behavior; hardware/power-loss durability or operational backup retention; integration with production event writers, lifecycle guards, owner-decision verification or baseline generation; or end-to-end AC-016.

The two SQLite files are separate databases but remain on the same host and under the same administrative control. A passing candidate test suite is not production conformance, independent audit closure, Owner approval or acceptance. MTR remains DRAFT / NOT FROZEN.


## 6. Final register synchronization

The report, MTR, evidence, change, research, findings, document-sync and handoff records were synchronized in EAX commit `845222b4be65f1af643ba92bbe1444596cd84c73`, parent implementation/test HEAD `789f0bef276dec2a47333930e730241606643bf0`.

Final register synchronization commit: `845222b4be65f1af643ba92bbe1444596cd84c73`.
- Push run [49737118427](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49737118427): 823 tests, SUCCESS; checked-out SHA exactly `845222b4be65f1af643ba92bbe1444596cd84c73`.
- NCGS PR run [49737126322](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49737126322): 851 tests, SUCCESS; PR head exactly `845222b4be65f1af643ba92bbe1444596cd84c73`; merge checkout `3d84d7303a91110d81d9c7aa6c8d1d7bdb2d0757`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` + `845222b4be65f1af643ba92bbe1444596cd84c73`.
- GigaChat validation [49737126265](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49737126265): 851 tests, SUCCESS, 2 skipped; analyze SKIPPED.
