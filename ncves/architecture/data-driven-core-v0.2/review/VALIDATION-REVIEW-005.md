# NCVES Data-Driven Core v0.2 — Complete Record Validation and Acceptance Execution Plan

**Status:** IMPLEMENTED IN BRANCH / EXECUTION PENDING  
**Branch:** `research/ncves-data-driven-core-v0.2.2-20261223`  
**Pre-validation baseline:** `40f900c20b9c9e37ca6a187332cb11d26fe6abaa`  
**Scope:** schema-instance validation, reference resolution, and execution of all 28 acceptance scenarios.

## 1. Complete record-schema validation

Seven record schemas are treated as the record set; `common.schema.json` is the shared definition resource:

1. CaseSpec
2. RunContext
3. FixtureSnapshot
4. Observation
5. OracleResult
6. EvidenceEvent
7. AcceptanceSuite

The committed `validation/record-instances.json` supplies one complete positive record for each schema and one negative mutation for each record family. The validator uses Draft 2020-12 validators with format checking, not only metaschema checks.

Cross-record Oracle checks bind:
- CaseSpec source-pin content digests;
- Case/run identity;
- FixtureSnapshot and Observation fixture digests;
- canonical Observation digest.

## 2. Local reference resolution

The validator recursively enumerates every `$ref` occurrence in all eight schema documents and resolves it through a shared `referencing.Registry`. This is separate from metaschema validation and from instance validation.

## 3. Acceptance scenario execution

`acceptance/run_acceptance.py` executes the schema/semantic scenarios that are supported by the committed v0.2 contract validators and strict TypedDict probe.

It records all 28 stable IDs in `acceptance/acceptance-results.json`. Where the proposed production DDC Core component does not exist, the scenario is recorded as **BLOCKED**, with the exact missing component. A BLOCKED scenario is not counted as passed.

This distinction is material: the existing `ncves/roadmap-rev03/functional_runner.py` is a separate Rev0.3 runner. It is not silently treated as the proposed v0.2 Core.

## 4. CI execution

The dedicated workflow now includes a pull-request validation trigger against the isolated v0.2.1 feature branch. This is intended to execute the exact head/merge checkout and retain validator, scenario, and mypy logs as a workflow artifact.

**No CI result is claimed in this report.** The run, job logs, exact tested SHA, and artifact read-back must be appended after GitHub Actions completes.

## 5. Boundaries

No NCVES Runner or adapter implementation is changed. No NCGS, frozen Master Test Register v0.3.2, `main`, or protected product branch is modified. No merge is authorized or performed.

The current acceptance harness can expose the missing DDC Core capabilities; it does not implement those production services. The architecture remains DRAFT / NOT APPROVED until the actual Core and all acceptance gates are independently reviewed and accepted.
