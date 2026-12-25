# Validation and Synchronization
Status: IMPLEMENTED IN FEATURE BRANCH / READ-ONLY PILOT ENABLED / AUDIT PENDING / OWNER APPROVAL REQUIRED.

- Validate the UITS Core JSON Schema against the official Draft 2020-12 meta-schema.
- Meta-validate every schema embedded in `registry_schemas.json`.
- Validate each registry record against closed JSON Schema definitions.
- Enforce qualified identity uniqueness, authority/namespace references, exact source revision and blob bindings, mapping/relationship/revision-binding references, and event hash-chain continuity.
- A `VERIFIED_MATCH` requires an independent review reference; no automatic mapping promotion is permitted.
- SQLite uses transactions, foreign keys, persistent WAL/FULL sync, and database triggers preventing UPDATE/DELETE of immutable registry rows and event history.
- Allocator is disabled by default. Test namespace allocation is explicit, atomic and idempotent. Production allocation requires a trusted owner-decision verifier; no production verifier is configured.
- The read-only pilot computes input-tree SHA-256 before/after, rejects output paths inside the source registry, validates the registry, and never allocates IDs or mutates a database or source file.
- Package synchronization validates INDEX membership and Git blob SHA-1 for each file; all files must be read back from one commit.
- Git blob SHA-1 is not artifact SHA-256 and does not prove WORM custody, cryptographic authorship or independent custody.
- Any schema failure, dangling reference, stale source pin, ambiguous mapping, event-chain error, file-hash mismatch or input mutation fails closed.
