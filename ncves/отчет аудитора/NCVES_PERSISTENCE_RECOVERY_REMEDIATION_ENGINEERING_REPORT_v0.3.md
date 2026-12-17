# NCVES Persistence & Recovery Audit Remediation — Engineering Report v0.3

**Status:** IMPLEMENTED / ENGINEERING-CI-VERIFIED / INDEPENDENT AUDIT PENDING  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `feature/ncves-bootstrap-audit-remediation`  
**PR:** [#162](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/pull/162), OPEN / DRAFT, base `research/ncves-bootstrap`  
**Implementation SHA:** `8bc0793cc3b31c1649fa796baa9b6e622bfffa17`  
**PR/documentation snapshot SHA at report preparation:** `72a83b0ccbb7e6ef2e4ba7bc710f316d3dd84c55`  
**Exact CI for that snapshot:** [Run #101](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49991054590), SUCCESS  
**NBR-011:** PROPOSED / NOT APPROVED  
**AD-NCVES-008:** PROPOSED / NOT APPROVED  
**Gate 9:** BLOCKED / NOT PASSED

## 1. Role and source boundary

This is an Engineering Assistant report, not an Independent Auditor verdict. The original independent report `NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.1.md` on `research/ncves-bootstrap` was read in full and was not modified.

The active working mandate read for this increment is `ncves/NCVES_Architecture_Mandate_v2.2.md`, blob SHA `ca403eef0038da3d074d17f020893925d98ba2b2`. `Documents/Prompts/002_NCVES.md` is a materially different VERSION 1.0 prompt; it was not treated as a replacement for the EAX v2.2 mandate.

## 2. Finding-by-finding disposition

| Finding | Implemented correction | Test | Exact engineering result |
|---|---|---|---|
| F-NCVES-PERSIST-001 | Explicit `create_new` vs `open_existing`; read-only verify; application/schema/table/column/trigger checks; unknown DBs fail closed | NCVES-T-103 | PASS |
| F-NCVES-PERSIST-002 | Verify relevant chain/projection before duplicate success or append; event UPDATE/DELETE triggers | NCVES-T-104 | PASS |
| F-NCVES-PERSIST-003 | Independent raw-SQLite oracle recomputes canonical envelope and SHA-256; common-mode defect mutation | NCVES-T-105 | PASS |
| F-NCVES-PERSIST-004 | Child-process termination at four transaction boundaries; fresh-process reopen, WAL integrity and lost-ack retry | NCVES-T-106 | PASS |
| F-NCVES-PERSIST-005 | Barrier-synchronized subprocess writers; one success/one conflict; bounded busy timeout | NCVES-T-107 | PASS |
| F-NCVES-PERSIST-006 | `NCVESRuntimeService`; CLI validation requires existing event store; registry freshness and finding transition persist | NCVES-T-108 | PASS |

These are engineering test results only. The Independent Auditor has not yet reproduced them.

## 3. Five persistence capability dispositions

| Capability | Engineering disposition | Residual limitation |
|---|---|---|
| Durable event store | IMPLEMENTED / ENGINEERING-CI-VERIFIED | CI uses ephemeral temporary storage; no deployment persistence claim |
| Atomic persistence | IMPLEMENTED / ENGINEERING-CI-VERIFIED | Event and projection share a SQLite transaction; physical power-loss not tested |
| Concurrent updates | IMPLEMENTED / ENGINEERING-CI-VERIFIED | Independent same-host processes only; not multi-host |
| Crash recovery | IMPLEMENTED / ENGINEERING-CI-VERIFIED | Abrupt process termination and fresh-process reopen only |
| Partial-write recovery | IMPLEMENTED / ENGINEERING-CI-VERIFIED | Pre-commit rollback and post-commit idempotent retry tested; backup restore not tested |

## 4. Exact CI and test evidence

Run #101:
- Workflow run ID: `49991054590`; run number #101; attempt 1.
- Exact run head SHA: `72a83b0ccbb7e6ef2e4ba7bc710f316d3dd84c55`.
- Conclusion: SUCCESS.
- Tests: 108 discovered / 108 executed / 108 passed / 0 skipped.
- Gate line: `NCVES_TEST_GATE_PASS discovered=108 executed=108 skipped=0`.
- Runtime validation: `NCVES_RUNTIME_PERSISTED ... sequence=1 idempotent=false`, then `NCVES_VALIDATION_PASS`.
- Event-store smoke: verified 1 stream / 1 event; recovery rebuilt 0 projections; second verification passed.
- Prior-run artifact verifier: `NCVES_ARTIFACT_VERIFIED`, previous run ID `49990355522`, actual SHA-256 `00a8e28dac6cd4589337b00931df49f3c4e3d42c057463faa77e0aa5a53b8312`.

### Evidence artifact

- Artifact name: `ncves-bootstrap-evidence`
- Artifact ID: `17085614967`
- Size: 3,875 bytes
- GitHub artifact metadata digest: `sha256:93d2709012781a90945d1bdcc2bad1c17a46052e4a371781a46072e89ca1432d`
- Actual downloaded ZIP SHA-256: `93d2709012781a90945d1bdcc2bad1c17a46052e4a371781a46072e89ca1432d` (exact match)
- Archive contains run metadata, test gate log, registry validation log, event-store log and prior-artifact verification log.
- Test log: 108 tests in 6.319 seconds; all passed.

Run #100 on the implementation SHA `8bc0793cc3b31c1649fa796baa9b6e622bfffa17` also passed 108/108 and its artifact bytes were independently checked. Run #101 additionally verified the documentation snapshot at `72a83b0...`. The final documentation-only update in this branch does not alter the implementation SHA; the workflow is rerun on the resulting branch head.

## 5. Storage and trust boundary

The supported model is single-host SQLite on a persistent local filesystem with correct locking/shared-memory semantics, WAL, synchronous FULL, bounded busy timeout and correct sidecar lifecycle.

Not established: persistent deployment volume, backup/restore, host/storage loss, physical power-loss, multi-host coordination, external trusted checkpoint/signature or protection against privileged full-database rewrite/rollback. See `NCVES_STORAGE_TRUST_BOUNDARY_REVIEW_v0.2.md`.

## 6. Canonical governance and source limitations

- The NCVES v2.2 working mandate was read from the EAX system root; the older, materially different Documents prompt v1.0 was not substituted.
- The canonical NCGS Markdown at `Documents/contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md` was read. It requires external metadata/lifecycle records for current approval state.
- NCGS §27 points to `contracts/NCGS/NAGAPLAS-CGF-001.meta.json` and `contracts/NCGS/events/`, but those paths were not found in the Documents main tree. The Markdown path is `contracts/canonical/` while its embedded repository-location field says `contracts/NCGS/`. Therefore current NCGS approval/activation state is UNKNOWN and was not inferred.
- No separate canonical NAGAPLAS product roadmap was found in the inspected Documents or Bimob main trees. NCVES v2.2 is the current working mandate, not proof that a separate product roadmap is complete.
- The 306-item A–Z completion-control baseline snapshot was unavailable for verified read-back. No item IDs or statuses were invented or changed.

No Documents files, canonical contracts, NCGS files, ADR-006, main, Independent Auditor plugin, repo settings or branch rules were modified.

## 7. Changed implementation paths in this increment

- `ncves/engine/event_store.py`
- `ncves/engine/cli.py`
- `ncves/engine/runtime.py` (new)
- `ncves/tests/test_event_store.py`
- `ncves/tests/TEST_CATALOG_v0.1.json`
- `.github/workflows/ncves-bootstrap.yml`
- `ncves/architecture/NCVES_DURABLE_EVENT_STORE_DESIGN_v0.2.md`
- `ncves/architecture/NCVES_STORAGE_TRUST_BOUNDARY_REVIEW_v0.2.md`
- `ncves/architecture/NCVES_BOOTSTRAP_REMEDIATION_ARCHITECTURE_REVIEW_v0.2.md`
- `ncves/architecture/NCVES_DELIVERABLE_TRACEABILITY_REMEDIATION_ADDENDUM_v0.1.md`
- `ncves/README.md`
- engineering report and auditor handoff versions.

## 8. Final engineering disposition

The six findings have engineering corrections and passing exact-SHA CI evidence. The five requested persistence capabilities are IMPLEMENTED / ENGINEERING-CI-VERIFIED within the tested local SQLite boundary. This does not equal independent verification or owner acceptance.

Gate 9 remains BLOCKED / NOT PASSED. NBR-011 and AD-NCVES-008 remain PROPOSED / NOT APPROVED. PR #162 remains OPEN / DRAFT. No merge, release, deployment, production enforcement, or Phase B contract selection occurred.
