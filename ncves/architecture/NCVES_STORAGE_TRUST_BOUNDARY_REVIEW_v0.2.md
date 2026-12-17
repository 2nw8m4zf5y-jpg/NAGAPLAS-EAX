# NCVES Storage and Trust-Boundary Review v0.2

**Status:** ENGINEERING REVIEW / RESEARCH ONLY / NOT APPROVED  
**Supersedes implementation-status table in:** v0.1  
**Implementation SHA:** `8bc0793cc3b31c1649fa796baa9b6e622bfffa17`  
**CI:** Run #100, SUCCESS, 108/108 tests  
**NBR-011:** PROPOSED / NOT APPROVED  
**AD-NCVES-008:** PROPOSED / NOT APPROVED  
**Gate 9:** BLOCKED / NOT PASSED

## 1. Implemented and engineering-tested controls

| Control | Engineering result | Evidence |
|---|---|---|
| Explicit create vs open-existing | PASS | CLI and API tests; existing paths are never initialized |
| Read-only verify and fail-closed open | PASS | Zero-byte/arbitrary/incomplete/incompatible DB tests; byte preservation |
| Event UPDATE/DELETE protection | PASS | SQLite triggers; direct SQL modification tests |
| Chain validation before duplicate/append | PASS | Payload/hash/previous/sequence/type/identity/head tamper tests |
| Independent oracle | PASS | Raw SQLite + independent canonicalization + hashlib; common-mode defect caught |
| Abrupt process termination | PASS | Child process killed before/after commit boundaries; fresh-process reopen |
| Independent process concurrency | PASS | Barrier-synchronized subprocesses; one success/one conflict; busy timeout |
| Runtime persistence | PASS | CLI validation requires existing store; registry freshness and finding transition persist |

## 2. Exact evidence binding

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Branch: `feature/ncves-bootstrap-audit-remediation`
- PR: #162, OPEN / DRAFT
- Commit: `8bc0793cc3b31c1649fa796baa9b6e622bfffa17`
- Workflow run: [#100](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49990355522)
- Test gate: `NCVES_TEST_GATE_PASS discovered=108 executed=108 skipped=0`
- Artifact: `ncves-bootstrap-evidence`, ID `17086342729`, 3,875 bytes
- Artifact SHA-256 from GitHub metadata: `00a8e28dac6cd4589337b00931df49f3c4e3d42c057463faa77e0aa5a53b8312`
- Downloaded ZIP SHA-256: exact match to GitHub metadata.

## 3. Supported storage model

The implementation supports one host using a persistent local filesystem with correct SQLite locking and shared-memory semantics. WAL, `synchronous=FULL`, bounded busy timeout and preservation of the database plus WAL/SHM sidecars are required.

The CI runner uses temporary ephemeral storage. It proves the tested local transaction/process-reopen behavior, not survival across destruction of the runner or deployment host.

## 4. Residual trust boundary

The event hash chain and database triggers detect ordinary tampering relative to the retained local head. A privileged actor able to drop triggers and rewrite all events and hashes, replace the whole file, or restore an earlier internally consistent copy may evade detection.

An externally retained signed checkpoint could strengthen rollback/full-rewrite detection, but no trusted signing identity, key custody/rotation/revocation process, timestamp service, monotonic checkpoint provider or owner-approved external retention boundary is established. External anchoring remains NOT IMPLEMENTED / BLOCKED.

## 5. Not executed / not established

- Persistent production filesystem provisioning.
- Backup/restore drill and WAL-safe backup procedure.
- Host restart with persistent deployment storage.
- Storage-volume loss and host replacement.
- Physical power-loss or storage-controller failure.
- Multi-host writer coordination.
- External signed checkpoints or trusted head.
- Independent auditor reproduction and verdict.

Process-kill tests must not be relabeled as physical power-loss testing. Same-host SQLite subprocess tests must not be relabeled as multi-host tests.

## 6. Governance disposition

This review does not approve NBR-011 or AD-NCVES-008 and does not pass Gate 9. Independent Auditor review and owner acceptance remain separate. No canonical contract, NCGS source, repository security setting, branch rule, release or production deployment was changed.
