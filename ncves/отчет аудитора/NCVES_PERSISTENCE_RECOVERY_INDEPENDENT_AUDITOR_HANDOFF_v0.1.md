# NCVES Persistence & Recovery — Independent Auditor Handoff v0.1

**Role:** Engineering-to-Independent-Auditor handoff  
**Required mode:** READ-ONLY, independent reproduction and challenge  
**Target PR:** [#162](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/pull/162)  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `feature/ncves-bootstrap-audit-remediation`  
**Base:** `research/ncves-bootstrap`  
**Exact target HEAD:** `8bc0793cc3b31c1649fa796baa9b6e622bfffa17`  
**Audit baseline:** `12232c26bc234883adf2bf314c9693f782617c1f`  
**CI:** [Run #100](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49990355522), SUCCESS

## 1. Independence and preservation rules

1. Do not rely on the Engineering report's PASS claims as audit conclusions.
2. Independently fetch and read the complete original report:
   [NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.1.md](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/research/ncves-bootstrap/ncves/%D0%BE%D1%82%D1%87%D0%B5%D1%82%20%D0%B0%D1%83%D0%B4%D0%B8%D1%82%D0%BE%D1%80%D0%B0/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.1.md)
3. Preserve that original report and all prior audit artifacts byte-for-byte. Record any new result as a new append-only/versioned artifact.
4. Check out the exact target SHA, not a moving branch name. Confirm PR #162 still points to this SHA before testing.
5. Do not modify source, tests, CI, Engineering reports, EAX archive records or the Independent Auditor plugin during this read-only audit.
6. Do not mark NBR-011 approved, AD-NCVES-008 approved, Gate 9 passed, or owner acceptance achieved.
7. Do not claim physical power-loss, persistent deployment storage, backup/restore, host-loss or multi-host guarantees from CI evidence.

## 2. Primary source and code inventory

Original audit target:
- PR #162 at baseline SHA `12232c26bc234883adf2bf314c9693f782617c1f`
- CI run #95: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49982465924

Corrected target:
- Exact head: `8bc0793cc3b31c1649fa796baa9b6e622bfffa17`
- Commit: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/commit/8bc0793cc3b31c1649fa796baa9b6e622bfffa17
- Event store: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/engine/event_store.py
- Runtime service: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/engine/runtime.py
- CLI: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/engine/cli.py
- Event-store tests: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/tests/test_event_store.py
- Test catalog: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/tests/TEST_CATALOG_v0.1.json
- Workflow: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/.github/workflows/ncves-bootstrap.yml
- Design v0.2: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/architecture/NCVES_DURABLE_EVENT_STORE_DESIGN_v0.2.md
- Trust boundary v0.2: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/architecture/NCVES_STORAGE_TRUST_BOUNDARY_REVIEW_v0.2.md
- Engineering report v0.2: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/%D0%BE%D1%82%D1%87%D0%B5%D1%82%20%D0%B0%D1%83%D0%B4%D0%B8%D1%82%D0%BE%D1%80%D0%B0/NCVES_PERSISTENCE_RECOVERY_REMEDIATION_ENGINEERING_REPORT_v0.2.md

## 3. Exact CI evidence

Run #100:
- Run ID: `49990355522`, attempt 1.
- Exact head SHA: `8bc0793cc3b31c1649fa796baa9b6e622bfffa17`.
- Conclusion: SUCCESS.
- Test gate: 108 discovered / 108 executed / 108 passed / 0 skipped.
- Gate output: `NCVES_TEST_GATE_PASS discovered=108 executed=108 skipped=0`.
- Runtime registry validation: persisted one freshness event at sequence 1 and returned `NCVES_VALIDATION_PASS`.
- Event-store CLI: verified 1 stream / 1 event; recovery rebuilt 0 projections; second verification passed.
- Previous-run artifact resolver verified run #95 actual archive bytes with SHA-256 `e98696265ec37d1ae9a096db489a9b560817820a090f5bcb9d67b27155bad4e5`.

Artifact:
- Name: `ncves-bootstrap-evidence`
- ID: `17086342729`
- Size: 3,875 bytes
- GitHub metadata digest: `sha256:00a8e28dac6cd4589337b00931df49f3c4e3d42c057463faa77e0aa5a53b8312`
- Engineering independently downloaded the ZIP and computed SHA-256 over the actual bytes; the result exactly matched the GitHub metadata digest.
- Archive files: run metadata, test gate log, registry validation log, event-store log and prior-artifact verification log.

A prior run #99 failed because the test oracle's domain-separation prefix was over-escaped. That run remains preserved. The correction was committed as a new revision and run #100 passed on the exact corrected SHA.

## 4. Required independent challenge by finding

### F-NCVES-PERSIST-001 — Existing database initialization

Independently test:
- existing zero-byte file;
- arbitrary SQLite file;
- missing or dropped `streams` / `events` tables;
- wrong `application_id`;
- unsupported `user_version`;
- malformed required columns;
- empty-but-uninitialized schema;
- valid explicitly created empty database.

Verify/recover must not initialize unknown files. Compare actual file bytes before and after failed verify/recover. Verify must use a genuinely read-only open path.

### F-NCVES-PERSIST-002 — Chain validation before append/retry

Independently tamper with payload, event hash, previous hash, sequence, event type, event identity and stream head. Attempt:
1. exact duplicate event-ID retry;
2. a new event append.

Both must fail before success or extension. Confirm no event or projection changes. Challenge whether the relevant stream-chain validation is sufficient for the declared global event-ID semantics and whether lifecycle retry paths can bypass it.

### F-NCVES-PERSIST-003 — Independent oracle

Do not call production canonicalization, digest, verifier, event loader or stream API to compute the expected answer. Use raw SQLite SELECTs, a separately authored canonical envelope and independent SHA-256. Verify every event digest, sequence, previous-hash link, stream head and projection. Reproduce the common-mode mutation case and consider additional canonicalization ambiguities.

### F-NCVES-PERSIST-004 — Abrupt process termination

Run child processes and terminate them at the actual transaction boundaries. Reopen from a fresh process. Confirm pre-commit rollback, post-commit persistence, WAL integrity and lost-ack exact retry. Explicitly distinguish process termination from OS crash, power loss and storage failure.

### F-NCVES-PERSIST-005 — Cross-process concurrency

Use independent OS processes, not threads or multiple connections in one process. Synchronize both writers on the same expected version. Confirm one success and one deterministic conflict. Verify bounded busy timeout and no partial mutation. Do not infer multi-host coordination.

### F-NCVES-PERSIST-006 — Mandatory runtime persistence path

Exercise the public registry validation CLI with a newly and explicitly created store. Verify that:
- validation without `--event-store` cannot enter the normal runtime path;
- missing/unrecognized event store fails closed;
- successful registry validation persists freshness event and projection;
- identical repeated validation is idempotent;
- authenticated finding transitions persist through the same runtime service;
- pure/offline validation helpers are not mistaken for state-changing runtime operations.

Challenge whether the public CLI/service boundary is sufficient for every normal NCVES runtime consumer and identify any state-changing bypass path.

## 5. Additional storage/trust boundary audit

Inspect:
- WAL mode and `synchronous=FULL` behavior;
- filesystem locking and sidecar handling;
- process restart and ephemeral CI limitations;
- file permissions and service identity;
- backup/restore consistency;
- host restart and storage loss;
- full-database rewrite, truncation and rollback;
- external trusted head/checkpoints/signatures and their identity/key governance.

The current design is explicitly single-host local SQLite. No production persistent volume, backup system, restore drill, external trusted head or signing identity was supplied. These must remain NOT EXECUTED / BLOCKED unless independently demonstrated.

## 6. Governance and provenance blockers to report

Engineering observed:
- The NCVES v2.2 working mandate exists at `ncves/NCVES_Architecture_Mandate_v2.2.md`, blob `ca403eef0038da3d074d17f020893925d98ba2b2`.
- `Documents/Prompts/002_NCVES.md` is materially different VERSION 1.0; do not silently substitute it for v2.2.
- The canonical NCGS Markdown at `Documents/contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md` says current lifecycle/approval must be read from external metadata and append-only event records. Its declared sidecar paths `contracts/NCGS/NAGAPLAS-CGF-001.meta.json` and `contracts/NCGS/events/` were not found in the Documents main tree. The file's embedded repository-location field says `contracts/NCGS/`, while the observed path is `contracts/canonical/`. Current NCGS approval/activation state is therefore UNKNOWN; no approval is inferred.
- No separate canonical product roadmap was found in the inspected Documents or Bimob main trees.
- The 306-item A–Z completion-control baseline snapshot was unavailable; Engineering made no invented status updates.

These are source/governance observations, not permission for the Auditor to repair Documents or modify canonical governance artifacts.

## 7. Required independent deliverables

Produce a new versioned auditor report with:
1. exact checked-out SHA and PR head confirmation;
2. independent environment/tool versions;
3. independent test commands and raw results;
4. per-finding verdict: VERIFIED / PARTIALLY VERIFIED / NOT VERIFIED / BLOCKED;
5. exact counterexamples or reproduction steps;
6. independent oracle source and common-mode analysis;
7. process termination and concurrency outcomes;
8. runtime bypass analysis;
9. storage/backup/trust-anchor residual risks;
10. artifact bytes/digest verification;
11. distinction between engineering PASS, independent audit, NBR/AD approval and owner acceptance;
12. explicit Gate 9 disposition.

Do not modify the original audit report. Do not merge or alter PR #162. Do not mark any finding closed based solely on Engineering's report. Return the new report path, exact commit and evidence references.

**Engineering handoff status:** Delivered for independent read-only review.  
**NBR-011:** PROPOSED / NOT APPROVED.  
**AD-NCVES-008:** PROPOSED / NOT APPROVED.  
**Gate 9:** BLOCKED / NOT PASSED.  
**Owner acceptance:** NOT GRANTED.
