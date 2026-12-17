# NCVES Persistence & Recovery — Independent Auditor Handoff v0.2

**Role:** Engineering-to-Independent-Auditor handoff  
**Required mode:** READ-ONLY, independent reproduction and challenge  
**Target PR:** [#162](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/pull/162)  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `feature/ncves-bootstrap-audit-remediation`  
**Base:** `research/ncves-bootstrap`  
**Implementation SHA:** `8bc0793cc3b31c1649fa796baa9b6e622bfffa17`  
**PR/documentation snapshot at handoff preparation:** `72a83b0ccbb7e6ef2e4ba7bc710f316d3dd84c55`  
**CI for that snapshot:** [Run #101](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49991054590), SUCCESS  
**Audit baseline:** `12232c26bc234883adf2bf314c9693f782617c1f`

## 1. Independence and preservation rules

1. Do not rely on the Engineering report's PASS claims as audit conclusions.
2. Independently fetch and read the complete original report:
   [NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.1.md](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/research/ncves-bootstrap/ncves/%D0%BE%D1%82%D1%87%D0%B5%D1%82%20%D0%B0%D1%83%D0%B4%D0%B8%D1%82%D0%BE%D1%80%D0%B0/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.1.md)
3. Preserve that original report and all prior audit artifacts byte-for-byte. Record any new result as a new append-only/versioned artifact.
4. Before testing, fetch PR #162 live and bind the actual current head SHA. If it differs from the snapshot above, inspect the complete diff from the recorded snapshot, determine whether the changes are documentation-only or code-affecting, and bind all results to the exact current head. Never test a moving branch name.
5. Do not modify source, tests, CI, Engineering reports, EAX archive records or the Independent Auditor plugin during this read-only audit.
6. Do not mark NBR-011 approved, AD-NCVES-008 approved, Gate 9 passed, or owner acceptance achieved.
7. Do not claim physical power-loss, persistent deployment storage, backup/restore, host-loss or multi-host guarantees from CI evidence.

## 2. Primary source and code inventory

Original audit target:
- PR #162 at baseline SHA `12232c26bc234883adf2bf314c9693f782617c1f`
- CI run #95: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49982465924

Corrected implementation:
- Exact implementation SHA: `8bc0793cc3b31c1649fa796baa9b6e622bfffa17`
- Commit: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/commit/8bc0793cc3b31c1649fa796baa9b6e622bfffa17
- Event store: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/engine/event_store.py
- Runtime service: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/engine/runtime.py
- CLI: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/engine/cli.py
- Event-store tests: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/tests/test_event_store.py
- Test catalog: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/ncves/tests/TEST_CATALOG_v0.1.json
- Workflow: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/8bc0793cc3b31c1649fa796baa9b6e622bfffa17/.github/workflows/ncves-bootstrap.yml
- Design v0.2: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/72a83b0ccbb7e6ef2e4ba7bc710f316d3dd84c55/ncves/architecture/NCVES_DURABLE_EVENT_STORE_DESIGN_v0.2.md
- Trust boundary v0.2: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/72a83b0ccbb7e6ef2e4ba7bc710f316d3dd84c55/ncves/architecture/NCVES_STORAGE_TRUST_BOUNDARY_REVIEW_v0.2.md
- Engineering report v0.3: to be read from the live branch after its publication.

## 3. Exact CI and artifact evidence

Run #101:
- Run ID `49991054590`, attempt 1.
- Exact run head SHA: `72a83b0ccbb7e6ef2e4ba7bc710f316d3dd84c55`.
- Conclusion: SUCCESS.
- Test gate: 108 discovered / 108 executed / 108 passed / 0 skipped.
- Gate output: `NCVES_TEST_GATE_PASS discovered=108 executed=108 skipped=0`.
- Runtime validation persisted one freshness event at sequence 1 and returned `NCVES_VALIDATION_PASS`.
- Event-store CLI verified 1 stream / 1 event; recovery rebuilt 0 projections; second verification passed.
- Prior-run artifact resolver verified run #100 actual archive bytes with SHA-256 `00a8e28dac6cd4589337b00931df49f3c4e3d42c057463faa77e0aa5a53b8312`.

Artifact:
- Name: `ncves-bootstrap-evidence`
- ID: `17085614967`
- Size: 3,875 bytes
- GitHub metadata digest: `sha256:93d2709012781a90945d1bdcc2bad1c17a46052e4a371781a46072e89ca1432d`
- Downloaded ZIP SHA-256 independently recomputed by Engineering: exact match to GitHub metadata.
- Archive contains run metadata, test gate log, registry validation log, event-store log and prior-artifact verification log.

A previous run #99 failed because the independent oracle's domain-separation prefix was over-escaped. That failure remains in Actions history. The correction was committed as a new revision and run #100 passed on the exact corrected implementation SHA; run #101 then passed on the documentation snapshot.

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

Independently tamper with payload, event hash, previous hash, sequence, event type, event identity and stream head. Attempt exact duplicate event-ID retry and a new event append. Both must fail before success or extension. Confirm no event or projection changes. Challenge whether the relevant stream-chain validation is sufficient for the declared global event-ID semantics and whether lifecycle retry paths can bypass it.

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

Inspect WAL/synchronous behavior, filesystem locking and sidecar handling, process restart, file permissions and service identity, backup/restore, host restart/storage loss, full-database rewrite/truncation/rollback, and external trusted head/checkpoints/signatures.

The current design is explicitly single-host local SQLite. No production persistent volume, backup system, restore drill, external trusted head or signing identity was supplied. These must remain NOT EXECUTED / BLOCKED unless independently demonstrated.

## 6. Governance and provenance blockers

Engineering observed:
- The NCVES v2.2 working mandate exists at `ncves/NCVES_Architecture_Mandate_v2.2.md`, blob `ca403eef0038da3d074d17f020893925d98ba2b2`.
- `Documents/Prompts/002_NCVES.md` is materially different VERSION 1.0; do not silently substitute it for v2.2.
- The canonical NCGS Markdown at `Documents/contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md` says current lifecycle/approval must be read from external metadata and append-only event records. Its declared sidecar paths `contracts/NCGS/NAGAPLAS-CGF-001.meta.json` and `contracts/NCGS/events/` were not found in the Documents main tree. The file's embedded repository-location field says `contracts/NCGS/`, while the observed path is `contracts/canonical/`. Current NCGS approval/activation state is therefore UNKNOWN; no approval is inferred.
- No separate canonical product roadmap was found in the inspected Documents or Bimob main trees.
- The 306-item A–Z completion-control baseline snapshot was unavailable; Engineering made no invented status updates.

These are source/governance observations, not permission for the Auditor to repair Documents or modify canonical governance artifacts.

## 7. Required independent deliverables

Produce a new versioned auditor report with exact checked-out SHA, independent environment/tool versions, independent test commands/raw results, per-finding verdicts, counterexamples, independent oracle source/common-mode analysis, process/concurrency outcomes, runtime bypass analysis, storage/backup/trust-anchor residual risks, artifact bytes/digest verification, distinction between engineering PASS/independent audit/NBR-AD approval/owner acceptance, and explicit Gate 9 disposition.

Do not modify the original audit report. Do not merge or alter PR #162. Do not mark any finding closed based solely on Engineering's report. Return the new report path, exact commit and evidence references.

**Engineering handoff status:** Delivered for independent read-only review.  
**NBR-011:** PROPOSED / NOT APPROVED.  
**AD-NCVES-008:** PROPOSED / NOT APPROVED.  
**Gate 9:** BLOCKED / NOT PASSED.  
**Owner acceptance:** NOT GRANTED.
