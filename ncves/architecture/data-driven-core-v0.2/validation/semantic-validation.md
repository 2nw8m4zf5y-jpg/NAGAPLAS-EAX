# DDC v0.2 semantic validation rules

Status: DRAFT / NOT APPROVED. These are mandatory cross-record checks that standalone JSON Schema cannot prove.

- **V-01 Scope:** every scope item has exactly scope_id and scope_kind; kinds are STRUCTURAL, CONTROL, FUNCTIONAL. SOURCE_CAPTURE_ONLY cannot contain FUNCTIONAL. Observation scope and execution_class must exactly match the referenced CaseSpec.
- **V-02 Event chain:** first event sequence=0 and predecessor=null. Each later event sequence=previous.sequence+1 and predecessor digest equals the canonical digest of the immediately previous verified event. Gaps, duplicates, reorder, mismatch, mutation, or absent genesis fail closed.
- **V-03 Suite identity:** tests is an object keyed by DDC-NNN; each embedded id equals its key. The JSON loader rejects duplicate raw object keys before parsing.
- **V-04 Optionality:** SourcePin.content_sha256 and ArtifactRef.uri are optional in schema and TypedDict. Omission is valid; null is invalid; supplied values must satisfy their declared formats.
- **V-05 Oracle binding:** result.case_id matches CaseSpec and Observation; run_id matches RunContext and Observation. input_bindings.source_pin_content_sha256 equals the exact sorted set of content digests from all CaseSpec source pins; every required pin must provide one. fixture_sha256 equals both FixtureSnapshot.sha256 and Observation.fixture_sha256. observation_sha256 equals SHA-256 of canonical JSON (UTF-8, recursively sorted object keys, compact separators, arrays preserve order, no NaN/Infinity) for the exact Observation. Missing or extra values fail closed.

Schema-valid role labels, independence fields, or signature strings do not establish identity, authorization, trust-root pinning, or registry-head validity.
