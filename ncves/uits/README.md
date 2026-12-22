# NCVES UITS Core

**Module:** `ncves/uits/`  
**Revision:** 0.1.0  
**Status:** IMPLEMENTED IN FEATURE BRANCH / RESEARCH ONLY / NOT APPROVED / NOT ACTIVE.

The module implements qualified native identity, strict Draft 2020-12 schema meta-validation, cross-registry semantic validation, SQLite persistence, atomic test-namespace allocation, append-only hash-chained events, and a read-only pilot CLI.

## Commands

```sh
python -m pip install -r ncves/requirements-dev.txt
PYTHONPATH=. python -m ncves.uits.cli check-schemas
PYTHONPATH=. python -m unittest discover -s ncves/uits/tests -p "test_*.py" -v
PYTHONPATH=. python -m ncves.uits.cli validate /path/to/private/NCVES-Core-Registry-Rev0.1
PYTHONPATH=. python -m ncves.uits.cli pilot /path/to/private/NCVES-Core-Registry-Rev0.1 --output /tmp/uits-pilot-report.json
PYTHONPATH=. python -m ncves.uits.build_l4_test_identity_candidate --output /tmp/ncves-l4-250-identity-candidate.json
```

## Level-4 identity candidate

The Level-4 candidate generator verifies the exact frozen Master Test Register v0.3.2 blob and creates one qualified native identity, one `UITS-TEST` identity, one pending mapping and one pending relationship for each of its 250 test records. It uses the SQLite TEST allocator and emits a hash-chained event for each identity, allocation, mapping and relationship.

- Existing `NCVES-RM-*` IDs remain the authoritative native IDs; they are never replaced.
- Generated `UITS-TEST-########` values are test-namespace candidate IDs only.
- All mappings remain `NOT_REVIEWED`; no independent review or acceptance is implied.
- Production allocation remains disabled; no source write-back or runtime consumption occurs.
- The generated JSON and SHA-256 sidecar are CI artifacts, not the canonical production registry.
- Exact source commit/blob binding is verified before generation.

## Security and authority gates

- Input registry files are read-only; pilot report must be outside the input directory.
- Pilot performs schema and semantic checks only. It does not allocate IDs, make mapping decisions, mutate a database, or write source repositories.
- SQLite is an explicit persistent store supplied by the host. Event rows, identities, mappings, relationships and revision bindings reject UPDATE/DELETE through database triggers.
- UITS IDs are scoped as `UITS-{NAMESPACE}-{SEQUENCE}`; allocation is atomic and idempotent for a qualified native identity.
- Allocator defaults OFF. TEST namespace can be used only when explicitly enabled by the caller.
- PROD namespace requires an injected trusted owner-decision verifier, an approval reference, and the explicit production gate. No verifier is configured by this module; production allocation is therefore blocked by default.
- Git/SQLite append-only controls do not establish WORM custody, cryptographic authorship, external trust-root independence or resistance to an administrator replacing the database file.
- No source repository writes, migration, runtime activation, Level 4 register mutation, or owner/auditor acceptance are implied.
