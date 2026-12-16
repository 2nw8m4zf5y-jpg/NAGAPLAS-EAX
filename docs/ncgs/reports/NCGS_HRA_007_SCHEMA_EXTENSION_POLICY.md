# HRA-007 — NCGS nested-schema extension policy analysis

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Findings: NCGS-F-007 / NCGS-F-005
Normative source: Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Source commit: 3250d017b83ae67d3f2e97bdfa0fb4641f070054
Status: TWO CANDIDATE POLICIES / NOT NORMATIVE / OWNER DECISION REQUIRED

## 1. Exact inventory

Seven current NCGS Draft 2020-12 schemas contain 13 nested data-object schemas in scope:
- 11 omit `additionalProperties`, which means unknown properties are accepted by JSON Schema default;
- 2 nested objects in `evidence-bundle.schema.json` already set `additionalProperties: false`.

The 11 open objects are:
1. baseline-manifest `contracts.items`;
2. contract-record `ai_provenance`;
3. contract-record `ai_provenance.tool_calls.items`;
4. contract-record `relations.items`;
5. delegation-record `scope.items`;
6. delegation-record `signature`;
7. evidence-bundle `source_identity`;
8. evidence-bundle `execution`;
9. evidence-bundle `artifact_refs.items`;
10. human-review-attestation `checklist_results.items`;
11. human-review-attestation `signature`.

Already closed:
- evidence-bundle `ai_provenance`;
- evidence-bundle `ai_provenance.tool_calls.items`.

The duplicated AI provenance shape in contract-record and evidence-bundle is the same at required/properties level but differs in unknown-property policy. Delegation and human-review signature shapes are also duplicated. This is a consistency/drift risk.

Only actual nested data-object schemas are counted. `if`, `then`, `oneOf` and other conditional/union schema fragments are deliberately excluded; setting `additionalProperties: false` on those fragments can reject fields defined elsewhere in the parent schema.

## 2. Candidate policy A — strict closure

Candidate files: `docs/ncgs/candidate/schema-policy/strict/*.schema.json`.

All 13 nested data-object schemas explicitly set `additionalProperties: false`. Unknown direct properties are rejected. There is no extension escape hatch; any new field requires a schema revision and validator update.

Advantages:
- strong typo/unknown-field rejection;
- deterministic closed shape;
- simplest verifier behavior.

Costs:
- no vendor/private extensions;
- every extension requires a governed schema update and version migration.

## 3. Candidate policy B — namespaced extensions

Candidate files: `docs/ncgs/candidate/schema-policy/namespaced-extensions/*.schema.json`.

All 13 nested data-object schemas are closed against unknown direct fields, but expose an optional `extensions` object. That object accepts only keys matching `x-[a-z0-9][a-z0-9.-]*`; unnamespaced keys are rejected.

Advantages:
- typo resistance for standard fields;
- bounded extension point;
- extension namespace can be separately registered and governed.

Costs / unresolved policy:
- namespace ownership and collision rules are not defined;
- extension value schemas and compatibility guarantees are not defined;
- extension data must not override normative fields;
- versioning, migration, signing and hash inclusion rules must be explicit.

The `x-` prefix and namespace grammar are candidate choices, not existing normative requirements.

## 4. Tests

Added `.github/scripts/test_ncgs_schema_extension_policy.py` (12 test methods):
- proves the exact 11-open / 2-closed inventory;
- demonstrates unknown direct properties are accepted by all 11 current open nested objects;
- strict candidate rejects unknown direct fields on all 13 objects;
- namespaced candidate rejects unknown direct fields, accepts registered-shape `x-` extension keys and rejects unnamespaced extension keys;
- strict candidate has no extension escape hatch;
- all 14 candidate schema files validate as Draft 2020-12;
- conditional/union schema fragments remain unchanged;
- source AI provenance drift is characterized, both candidate sets harmonize the duplicate shape, and signature definitions are compared for drift.

The inventory manifest records source schema blob identities.

## 5. Verdict

PROVEN FROM SOURCE: 11 nested data-object schemas accept unknown properties by default; 2 comparable objects are already closed. Root schemas are closed. Conditional schema fragments must not be mechanically closed.

NOT SELECTED: strict closure vs namespaced extension policy.
OWNER DECISION REQUIRED: extension namespace grammar, namespace registry, extension value schemas, compatibility/versioning and migration policy.

No Documents files changed. No normative schema policy was silently selected.

## 6. AI provenance duplicate-shape correction

The first CI run showed that contract-record and evidence-bundle AI provenance definitions are not identical beyond extension policy. Evidence-bundle requires non-empty provider/model_version/call_id/tool_name; contract-record does not. Both candidate sets now harmonize these four minLength constraints and closure/extension policy. Tests explicitly characterize source drift and verify candidate parity. The failed initial parity assertion is preserved as an audit finding, not hidden.

## 7. AI provenance source drift and candidate harmonization

The source comparison found:
- contract-record AI provenance omits `minLength:1` for `provider`, `model_version`, `tool_calls.call_id` and `tool_calls.tool_name`;
- evidence-bundle requires those minimums and sets `additionalProperties:false` on both AI provenance and tool-call items.

Both candidate policies now harmonize those four constraints and the extension behavior. The test suite characterizes source drift and separately verifies candidate parity.

## 8. Exact-head CI result

On EAX head `c368056bd4211dea5d75c6dcf3c903f6ff17269e`:
- Push run `49175280110`, job `151275240510`: SUCCESS; 298 tests in 0.491s.
- PR run `49175284981`, job `151275255631`: SUCCESS; 308 tests in 0.434s.
- All 12 schema-policy tests passed in both.
- PR merge checkout `ab4a9a472de19fe130a4c5b3a840df8ea3bffd72`, parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + branch head `c368056bd4211dea5d75c6dcf3c903f6ff17269e`; Git Data API confirms.
- E-045 first-run failure remains preserved; candidate drift test was corrected and candidate schemas harmonized.

