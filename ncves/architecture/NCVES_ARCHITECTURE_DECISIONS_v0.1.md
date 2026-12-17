# NCVES Architecture Decisions v0.1

**Status:** PROPOSED / RESEARCH ONLY  
**Scope:** Phase A bootstrap architecture.

## AD-NCVES-001 — Typed registry schema organization

- **Context:** NCVES needs eight typed record families with common status, provenance, history and identity rules.
- **Alternatives:** Eight independent schema files; one generic untyped record; one versioned registry schema with per-type definitions.
- **Evidence and assumptions:** The bootstrap uses one registry document and one executable validation entry point. The eight entity types share invariants but have distinct required fields.
- **Decision:** Use one Draft 2020-12 registry schema with explicit per-entity definitions and closed object shapes.
- **Consequences:** Shared versioning and validation are simpler; the schema is larger and requires careful cross-type tests.
- **Risks:** A monolithic schema may become difficult to maintain. Split schemas only if the change preserves shared definitions and compatibility.
- **Owner decision:** Proposal only; not approved as a normative standard.

## AD-NCVES-002 — Deterministic implementation baseline

- **Context:** Bootstrap verification must run consistently in CI and be locally reproducible.
- **Alternatives:** Shell-only checks; Python standard library only; Python plus a JSON Schema Draft 2020-12 validator.
- **Evidence and assumptions:** GitHub Actions provides a Python runtime; the typed model requires Draft 2020-12 validation.
- **Decision:** Use Python 3.14 and jsonschema 4.23.0 with direct dependencies pinned in requirements-dev.txt.
- **Consequences:** The schema validator is a declared dependency; runtime and dependency upgrades require regression CI.
- **Risks:** Hosted runner images and package indexes remain external dependencies; the current requirements file pins versions but does not yet include wheel hashes.
- **Owner decision:** Proposal only.

## AD-NCVES-003 — Pure lifecycle guard before durable event storage

- **Context:** Lifecycle transitions and actor authority must be testable before an event-store persistence design is approved.
- **Alternatives:** Direct mutable status updates; immediate Git-backed event store; pure transition guard with persistence explicitly deferred.
- **Evidence and assumptions:** GitHub storage operations exist, but no approved NCVES event-store protocol exists yet.
- **Decision:** Implement a pure transition guard that returns authorization decisions and performs no persistence.
- **Consequences:** Unauthorized transitions can be tested without pretending they were durably recorded.
- **Risks:** The guard alone does not provide atomicity, idempotency, concurrency control, crash recovery or immutable persisted history.
- **Owner decision:** Durable persistence architecture remains open.

## AD-NCVES-004 — Synthetic-only Phase A fixtures

- **Context:** The owner explicitly deferred selection and substantive analysis of individual contracts until bootstrap acceptance.
- **Alternatives:** Use existing contract text; create anonymized extracts; use synthetic NCVES-owned fixtures.
- **Evidence and assumptions:** Phase A validates NCVES itself, not any selected contract.
- **Decision:** Use only synthetic fixtures and NCVES-owned bootstrap requirements.
- **Consequences:** No contract-specific content or assumptions contaminate bootstrap tests.
- **Risks:** Synthetic fixtures cannot establish compatibility with any real contract. Phase B must begin with owner-selected source bindings.
- **Owner decision:** Contract selection remains owner-controlled.

## AD-NCVES-005 — Research-only GitHub workflow

- **Context:** NCVES requires automated checks without activating production enforcement.
- **Alternatives:** Required branch checks; privileged workflow; research-only push workflow with read-only permissions.
- **Evidence and assumptions:** The current scope permits a dedicated research branch but forbids rulesets and production enforcement.
- **Decision:** Use a push-triggered workflow on research/ncves-bootstrap, read-only contents permission, full-SHA-pinned official actions, no secrets and no artifact execution.
- **Consequences:** The branch receives reproducible test runs without changing protected-branch policy.
- **Risks:** This workflow is not a required check and does not prevent unverified changes from being proposed.
- **Owner decision:** Production enforcement requires separate approval.

## AD-NCVES-006 — Cycle detection before edge-policy classification

- **Context:** Filtering permitted edges before graph traversal can hide a cycle that also contains a prohibited edge.
- **Alternatives:** Traverse only non-permitted edges; detect cycles over all edges and then evaluate every edge in each cycle.
- **Evidence and assumptions:** A directed cycle is a property of the complete edge set; per-edge policy determines whether the cycle is acceptable.
- **Decision:** Detect cycles over all dependency edges first, then reject any cycle containing PROHIBITED edges and require justification for JUSTIFICATION_REQUIRED edges.
- **Consequences:** Mixed-policy cycles cannot bypass checks through a PERMITTED edge.
- **Risks:** The current implementation tests reachability for each edge to determine whether it belongs to any directed cycle. This is deterministic and complete for per-edge cycle membership, with O(E(V+E)) worst-case cost; larger graphs may need a strongly-connected-components implementation.
- **Owner decision:** Broader dependency semantics remain research.

## AD-NCVES-007 — Distinct hash and identity namespaces

- **Context:** Source, artifact and execution identities must not be conflated.
- **Alternatives:** Generic hash string; one digest field for every identity; typed commit/blob/artifact/run identity fields.
- **Evidence and assumptions:** Git commit/blob SHA-1, artifact SHA-256, workflow run IDs and check-run IDs identify different objects.
- **Decision:** Keep each identity in a distinct typed field and validate its shape and binding.
- **Consequences:** Invalid comparisons and accidental provenance substitution become detectable.
- **Risks:** Digest shape and binding do not prove trust or authorship; signed attestations remain future work.
- **Owner decision:** Proposal only.


 
## AD-NCVES-008 — SQLite transactional event store and recovery

- **Context:** The pure lifecycle guard does not persist events. Gate 9 requires durable append-only history, atomic persistence, concurrent-update control, crash recovery and partial-write recovery.
- **Alternatives:** Git commits as a runtime database; ad-hoc JSON append files; SQLite with WAL and full synchronous commits; a shared multi-host database service.
- **Decision:** Implement a research SQLite event store on an explicitly configured persistent local filesystem. Each stream has a monotonically increasing version and hash-chain head. Each immutable event binds stream ID, sequence, global event ID, type, canonical payload, state-after projection, previous hash and UTC timestamp. Event insertion and stream projection update execute in one BEGIN IMMEDIATE transaction. Use WAL, synchronous FULL, foreign keys and a bounded busy timeout. Writers provide an expected version and expected prior state; stale writes fail. Event IDs provide idempotent retry, while conflicting reuse is rejected. Recovery verifies SQLite integrity and every event hash/sequence, then rebuilds only a stale projection from verified immutable history.
- **Evidence and assumptions:** SQLite is part of Python's standard library. SQLite transactions and WAL provide atomic local-database commits and writer serialization on a single host. CI tests use temporary local files only and do not prove persistence across ephemeral runners.
- **Consequences:** Lifecycle transitions and evidence freshness can be persisted through one auditable append path. A process crash before commit leaves no partial event/projection; a crash after commit but before acknowledgement is resolved by retrying the same event ID. A valid event log can reconstruct the materialized projection.
- **Risks and limitations:** SQLite WAL requires a local filesystem with correct locking/shared-memory semantics. This is not a multi-host distributed store. Hash chaining is tamper-evident only while the trusted head is protected; it is not a digital signature or non-repudiation. Backups, replication, key management, operational retention, and deployment-specific storage provisioning remain outside this research increment.
- **Owner decision:** Proposed research architecture only; not an approved normative system contract or production deployment decision. This decision supplements the historical AD-NCVES-003 deferral without rewriting it.
