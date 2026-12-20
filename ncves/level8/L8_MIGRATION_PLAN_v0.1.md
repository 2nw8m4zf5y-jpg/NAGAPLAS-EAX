# NCVES Level 8 Migration Plan v0.1

**Status:** SPECIFIED / NOT EXECUTED.

1. Preserve existing registry.schema v0.1.0 and all historical records.
2. Add Level 8 sidecar schemas and a versioned schema registry. Do not edit core records in place.
3. Build a read-only importer that validates existing source/requirement/dependency/evidence records and emits a migration preview.
4. Assign sidecar IDs deterministically and bind each to existing canonical IDs plus exact source SHA.
5. Detect duplicate, missing, ambiguous and orphaned references before writing.
6. Publish a migration manifest with input commit SHA, schema versions, record counts, warning counts and output digests.
7. Apply migration only on a dedicated feature branch with compare-and-swap publication.
8. Run old and new validators against the same historical fixtures (dual-read).
9. Run rollback and idempotency tests.
10. Enable new sidecar writes only after schema and compatibility checks pass.
11. Never migrate owner decisions, independent Auditor verdicts or acceptance states by inference.
12. Keep old records and migration manifests append-only; corrections create new versions.
