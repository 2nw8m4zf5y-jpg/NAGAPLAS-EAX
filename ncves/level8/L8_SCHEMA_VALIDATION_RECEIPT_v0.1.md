# NCVES Level 8 Schema Validation Receipt v0.1

Mission: `NCVES-L8-AUTONOMOUS-CONTRACT-RESEARCH-001`

Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`

Branch: `engineering/ncves-l8-autonomous-contract-research-20261220`

Validated source commit: `20df4e420ef39df5c0bc985cc45986c2f54308a1`

## Scope

- 12 JSON Schema Draft 2020-12 definitions.
- Schema registry integrity and schema-ID matching.
- Synthetic Level 8 record bundle validation.
- Cross-reference checks against the canonical NCVES registry fixture.
- Requirement/source revision and path binding.
- Relation-aware dependency cycle checks.
- Work-package dependency cycle checks.
- Worker fencing-token acceptance checks.
- RFC 8785 canonical JSON SHA-256 event payload and envelope checks.
- Authority-boundary constraints for Owner, Engineer and Auditor roles.

## Exact CI evidence

- Workflow: `NCVES Level 8 Schema and Contract Validation`
- Run number: **4**
- Run ID: `50595527883`
- Job ID: `156118591912`
- Head SHA: `20df4e420ef39df5c0bc985cc45986c2f54308a1`
- Level 8 tests: **21/21 PASS**
- Complete NCVES engine tests: **110/110 PASS**

## Historical failure retained

Initial run ID `50595421613`, head SHA `086d00b842ee63d4aeac10d75fca3838c235ffb9`, failed because the COMPOUND requirement conditional constrained `child_requirement_ids` only when present and did not require the property. The schema was corrected to require the property and at least one child. Regression test: `test_compound_requirement_requires_children`. The corrected run #4 passed.

## Verdict boundary

This receipt establishes engineering CI validation of the schema and validator increment only. It is not an independent Auditor verdict, does not prove runtime ingestion or extraction, and does not establish operational Level 8 completion.
