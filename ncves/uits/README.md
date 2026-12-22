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
```

## Security and authority gates

- Input registry files are read-only; pilot report must be outside the input directory.
- Pilot performs schema and semantic checks only. It does not allocate IDs, make mapping decisions, mutate a database, or write source repositories.
- SQLite is an explicit persistent store supplied by the host. Event rows, identities, mappings, relationships and revision bindings reject UPDATE/DELETE through database triggers.
- UITS IDs are scoped as `UITS-{NAMESPACE}-{SEQUENCE}`; allocation is atomic and idempotent for a qualified native identity.
- Allocator defaults OFF. TEST namespace can be used only when explicitly enabled by the caller.
- PROD namespace requires an injected trusted owner-decision verifier, an approval reference, and the explicit production gate. No verifier is configured by this module; production allocation is therefore blocked by default.
- Git/SQLite append-only controls do not establish WORM custody, cryptographic authorship, external trust-root independence or resistance to an administrator replacing the database file.
- No source repository writes, migration, runtime activation, Level 4 changes, or owner/auditor acceptance are implied.
