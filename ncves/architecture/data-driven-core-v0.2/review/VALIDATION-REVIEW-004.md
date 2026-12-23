# NCVES Data-Driven Core v0.2 — Typed Interface Correction Review 004

**Status:** TYPEDDICT CORRECTIONS EXECUTED; STRICT MYPY PROBE PASS; LIMITED VALIDATION ONLY  
**Revision branch:** `research/ncves-data-driven-core-v0.2.1-20261223`  
**Exact tested commit:** `72e6133213d172584278ac2fd907d640caa18e57`  
**Workflow run:** `51237980142`  
**Run URL:** https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/51237980142

## 1. Findings against v0.2

A source-to-source comparison of `interfaces/ports.pyi` with the eight committed Draft 2020-12 schemas found:

1. RunContext, FixtureSnapshot, Observation and OracleResult declared `schema_version: Literal["0.1.0"]`, while their schemas require `"0.2.0"`.
2. Observation declared `execution_scope: Sequence[str]`, while CaseSpec and Observation schemas require an array of typed objects containing `scope_id` and `scope_kind`.
3. Optional schema properties were omitted from several TypedDict declarations: CaseSpec preconditions/procedure_ref/acceptance_criteria/supersedes_case_spec_sha256; RunContext environment_digest/workflow_run_id; FixtureSnapshot logical_path; Observation artifact_refs; OracleResult counterexamples/limitations/evidence_refs.
4. CaseSpec nested adapter/oracle/fixture policy structures were typed only as generic mappings, which did not preserve the schema's declared property contracts.

These are real interface-contract inconsistencies. The previous successful JSON Schema metaschema/semantic-fixture run did not detect them.

## 2. Correction

The isolated v0.2.1 branch updates `interfaces/ports.pyi`:

- all record schema versions now use Literal["0.2.0"];
- Observation.execution_scope uses Sequence[ExecutionScope];
- every optional schema property listed above is represented with NotRequired;
- AdapterBinding, OraclePolicy and FixturePolicy are explicit TypedDict contracts;
- optional SourcePin.content_sha256 and ArtifactRef.uri remain NotRequired.

A committed `validation/typecheck_probe.py` constructs representative records against these contracts, including omitted optional fields and typed execution scopes.

## 3. Exact-SHA CI result

GitHub Actions run `51237980142` completed **SUCCESS** on exact head SHA `72e6133213d172584278ac2fd907d640caa18e57`.

Environment:
- Python 3.12.16
- jsonschema 4.23.0
- mypy 1.15.0

Observed outputs:
```
PASS: 8 Draft 2020-12 schemas; 6 positive + 8 negative fixtures; 28 unique acceptance IDs
Success: no issues found in 1 source file
```

All workflow steps completed successfully, including schema/semantic validator, strict mypy probe, and evidence-artifact upload.

Artifact:
- ID: `17621634273`
- Name: `ncves-ddc-v02-validation-72e6133213d172584278ac2fd907d640caa18e57`
- Size: 932 bytes
- GitHub-reported archive SHA-256: `4a624956bf18d7d5aec3f460539e3037ce4846e7d1c24fbf30a3ff26fd7c8ec5`
- Download: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/51237980142/artifacts/17621634273

Artifact upload is confirmed by the workflow result. Archive bytes were not independently downloaded and re-hashed.

## 4. Limits

- Strict mypy ran against one committed probe source file importing the `ports.pyi` module. This is not a full application type check.
- The Python validator still checks JSON Schema metaschema validity and the 14 targeted semantic fixtures. It does not yet validate complete representative instances against each of the seven record schemas.
- All 28 DDC behavioral acceptance scenarios remain `SPECIFICATION_ONLY_NOT_EXECUTED`.
- Cross-language RFC 8785/JCS digest equivalence remains unverified.
- No Auditor independent acceptance, production trust-root provisioning, external evidence custody, or Owner acceptance is established.

## 5. Scope and governance

Changes are isolated to the v0.2 interface stub, its type-check probe, validation dependency list, and dedicated branch workflow. JSON Schemas, architecture README, NCVES Runner, adapters, NCGS, frozen Master Test Register v0.3.2, `main`, and protected product branches were not modified. No merge was performed.

## 6. Verdict

**CONDITIONAL — interface/type correction PASS on the tested SHA; architecture specification remains DRAFT / NOT APPROVED.**

The known TypedDict/schema mismatches listed in §1 are corrected and the committed strict mypy probe passes. Full schema-instance validation, the 28 behavioral acceptance scenarios, independent Auditor review, and Owner acceptance remain open. No implementation authorization, NCVES Level-4 completion, or Level-5 authorization is granted.
