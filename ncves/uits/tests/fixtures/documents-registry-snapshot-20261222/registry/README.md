# NCVES Core Registry Rev0.1

Artifact: NAGAPLAS-NCVES-CORE-REGISTRY-001  
Status: BOOTSTRAP_EMPTY / IMPLEMENTATION AVAILABLE / PROPOSED / NOT APPROVED / NOT ACTIVE.

The UITS core implementation is in the NAGAPLAS-EAX feature branch `engineering/ncves-uits-core-registry-20261222`, module `ncves/uits/`. It provides Draft 2020-12 schema meta-validation, typed qualified identity, semantic cross-registry checks, SQLite persistence, atomic test-namespace allocation, append-only hash-chained events, and a read-only pilot.

The Documents registry remains empty for production identities, mappings, relationships, and revision bindings. The pilot reads pinned input files only and writes its report outside the source directory. No source write-back or runtime activation is enabled. Production allocation is disabled and requires a separately supplied trusted owner-decision verifier.

Existing native IDs are catalogued as external namespaces only. NCGS, frozen register, ICM-001, Level 4, Oracle, evidence, audit verdicts and owner decisions remain unchanged. The package and implementation are proposals pending independent audit and owner acceptance.

`INDEX.json` lists all package files except itself. `GIT_BLOB_SHA_INDEX.json` covers every other file except itself. Git blob SHA-1 is not artifact SHA-256 and does not prove WORM custody or independent authorship.
