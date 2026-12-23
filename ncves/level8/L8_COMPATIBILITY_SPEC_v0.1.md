# NCVES Level 8 Compatibility Specification v0.1

**Status:** SPECIFIED / NOT IMPLEMENTED.

- Existing NCVES registry schema v0.1.0 remains immutable during initial Level 8 work.
- Existing IDs and record types remain canonical. Level 8 sidecars reference existing SRC/REQ/DEP/FND/TST/EVD/AUD/DEC IDs.
- Existing Level 1–7 frozen register, execution classes, test IDs, acceptance semantics and workflows must not be changed by Level 8.
- NCGS-specific analyzers remain adapters. Generic requirement extraction must not inherit NCGS-only assumptions.
- New schemas are independently versioned and reject unknown fields.
- Minor schema revisions may add optional fields only. Major revisions require migration and compatibility tests.
- Dual-read is required before dual-write. Historical records remain readable.
- Migration must be idempotent, reversible and preserve raw source bytes, exact SHA, IDs, event sequence and provenance.
- No silent field rename, enum redefinition, ID reuse, requirement merge or evidence promotion is permitted.
- Any future core registry schema extension requires an architecture decision, full transitive impact analysis, regression suite and independent review where the trust boundary changes.
