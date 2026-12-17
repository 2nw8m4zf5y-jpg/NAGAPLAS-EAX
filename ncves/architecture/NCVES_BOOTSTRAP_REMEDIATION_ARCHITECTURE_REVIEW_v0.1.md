# NCVES Bootstrap Remediation — Architecture Review v0.1

**Scope:** NCVES Bootstrap Phase A only  
**Source mandate:** NCVES Architecture Mandate v2.2  
**Review baseline:** audit target `620fad5c7006509e83d0be55a7770f472ffacd9`  
**Review rule:** implementation, verification, independent audit and owner acceptance remain separate.

## 1. Architecture disposition matrix

| Capability | Mandate / gate | Current disposition | Evidence boundary and remaining work |
|---|---|---|---|
| Durable event store | §12, Gate 9 | IMPLEMENTED / ENGINEERING CI VERIFIED / INDEPENDENT AUDIT PENDING | ncves/engine/event_store.py adds SQLite WAL storage, append-only per-stream events, global idempotency IDs, canonical JSON and SHA-256 hash chains. Runtime durability depends on an explicitly persistent local filesystem; multi-host storage is not supported. |
| Atomic persistence | §12, Gate 9 | IMPLEMENTED / ENGINEERING CI VERIFIED / INDEPENDENT AUDIT PENDING | Event insertion and materialized stream projection update run in one BEGIN IMMEDIATE transaction with WAL and synchronous FULL. Fault-injection tests cover interruption before commit. |
| Concurrent updates | §12, §15 | IMPLEMENTED / ENGINEERING CI VERIFIED / INDEPENDENT AUDIT PENDING | Expected stream version/state compare-and-swap, SQLite writer serialization, global event-ID idempotency and conflict rejection are implemented. Concurrent-writer and stale-version tests are added. |
| Crash recovery | §12, §15, Gate 9 | IMPLEMENTED / ENGINEERING CI VERIFIED / INDEPENDENT AUDIT PENDING | SQLite WAL recovery plus verify()/recover() check database integrity and event hash chains, and reconstruct stale projections only from verified committed history. |
| Partial-write recovery | §12, §15, Gate 9 | IMPLEMENTED / ENGINEERING CI VERIFIED / INDEPENDENT AUDIT PENDING | Event and projection writes are one transaction. Pre-commit fault injection verifies rollback; post-commit lost acknowledgement retries resolve by exact event ID and content. Missing sequence or tampered history fails closed. |
| Generic read-only source adapter | NCVES-003, Phase A boundary | PARTIALLY ENGINEERING VERIFIED / INDEPENDENT AUDIT PENDING | `GitHubReadOnlySourceAdapter` requires an exact 40-character commit SHA, validates the requested path and returns exact bytes plus Git blob SHA; same-repository behavior is covered by CI. Cross-repository authorization and large-file fallback remain unverified. |
| Evidence freshness recomputation | §7, §15, Gate 9 | IMPLEMENTED / ENGINEERING CI VERIFIED / INDEPENDENT AUDIT PENDING | Freshness is recomputed from source revision/blob bindings and persist_evidence_freshness appends a revision-bound EVIDENCE_FRESHNESS_RECOMPUTED event. Registry source records are not silently rewritten. |
| Evidence provenance | §7, §12, §16 | REQUIRED NOW / VERIFIED for GitHub Actions artifact path | Registry source/commit bindings, authenticated run identity and actual archive-byte verification are exercised live. Run #86's resolver selected completed run #85 on the same workflow/branch and verified its artifact digest and source SHA. Broader cross-repository authorization and non-GitHub source provenance are outside this live test. |
| Formal / semantic verification | §11 | DEFERRED / HUMAN_REVIEWED | Cycle justification now has structured rationale, scope, consequence and current evidence references. Semantic sufficiency is not machine-claimed; it requires human review. No AI confidence is treated as proof. |
| Cross-source verification | Layer 8, NCVES-014 | OUT OF CURRENT SCOPE | Mandate §10 keeps Layer 8 dormant until the owner selects scope. No individual contract was selected or analyzed. |
| EAX continuity integration | NCVES-018, §22, Gate 9 | REQUIRED BEFORE GATE 9 / IMPLEMENTED / ENGINEERING CI VERIFIED / INDEPENDENT AUDIT PENDING | Read-only adapter validates EAX record/schema blob SHAs, record ID, conversation ID, sequence and predecessor chain. It does not write to the EAX archive or copy raw transcript content into NCVES. |

## 2. Security and authority boundary

- GitHub Actions token permissions remain read-only: `contents: read` and job-scoped `actions: read`.
- The token is exposed only to the registry-validation step as `github.token`; no repository write permission is granted to the workflow.
- OWNER identity is checked against the GitHub repository owner ID.
- ENGINEERING identity is checked against an authenticated GitHub push workflow run.
- VERIFICATION is checked against a completed successful NCVES workflow run and exact run metadata.
- AUDITOR remains fail-closed because no independently controlled, owner-approved auditor identity mapping is configured. A role label cannot bypass this block.
- Authority evidence must bind the run head SHA; duplicate use of the same workflow run/attempt is rejected within the registry history.
- No pull_request_target, write token, ruleset change, branch-protection change, merge, release or production enforcement is introduced.

## 3. Cycle justification boundary

The prior minimum-string-length test is removed. A cycle requiring justification now needs:
1. rationale;
2. bounded scope;
3. consequence;
4. at least one resolvable current evidence reference.

These are machine-checkable structural conditions only. They do not prove that the rationale is logically sufficient. Semantic acceptance remains HUMAN-REVIEWED and must not be reported VERIFIED by the validator.

## 4. Gate consequences

The five previously missing persistence capabilities have a concrete research implementation and exact-SHA engineering CI verification. Run #94 on SHA 8f8efb6831fd4c854f7ccdbfbc4b094255ec9f69 passed 102/102 tests, registry validation, event-store CLI append/verify/recover, and live prior-run artifact verification. Engineering verification is not independent audit. Gate 9 remains open pending independent auditor reproduction and confirmation of a deployment-supplied persistent local filesystem. The SQLite implementation is not a multi-host runtime service and is not production-approved. Physical power-loss/host-destruction testing and cross-process deployment testing were not executed.

## 5. Persistence and recovery invariants

1. An event ID is globally unique. An exact retry is idempotent; different content under the same ID is rejected.
2. Event sequence starts at one per stream and is contiguous. Each event hash binds canonical payload, state-after snapshot, timestamp, stream identity, sequence and predecessor hash.
3. Event insertion and current stream projection update commit in one SQLite transaction.
4. A writer must provide the expected stream version and, when loaded, the expected previous state. A stale writer never overwrites a newer version.
5. A pre-commit interruption rolls back both event and projection. A post-commit acknowledgement loss is recovered by retrying the same event ID.
6. Recovery may rebuild a stale projection only after the complete event chain verifies. Missing events, sequence gaps, invalid JSON, or hash mismatches fail closed and immutable event rows are never rewritten.
7. WAL mode, synchronous FULL, foreign keys and a bounded busy timeout are configured. WAL requires a supported local filesystem.
8. CI uses ephemeral runner storage only to exercise behavior. It does not prove that a deployed path survives runner/host destruction. No shared multi-host store, backup/replication service, signed attestation or production retention policy is claimed.

## 6. Explicit exclusions

- No individual NAGAPLAS contract was selected, enumerated or substantively analyzed.
- Documents/contracts/canonical/, ADR-006, NCGS, main, Independent Auditor plugin and repository security settings were not modified.
- EAX raw transcript records remain in their dedicated archive branch and schema.
