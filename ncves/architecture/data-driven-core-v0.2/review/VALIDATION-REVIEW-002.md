# NCVES Data-Driven Core v0.2 — Validation Review 002

**Status:** STATIC READ-BACK AND TARGETED FIXTURE PROBES PASSED; FULL VALIDATOR NOT EXECUTED
**Branch:** `research/ncves-data-driven-core-v0.1-20261223`
**Exact reviewed HEAD before this report:** `6a3a8df5a4d098ee7bce602cdeec46e84b1b5ff0`
**Source revision:** v0.1 review findings at `4ce24dbe3a7564565f9370a6e5844b14b7642bc7`

## 1. Changes in v0.2

- `schemas/case-spec.schema.json` and `schemas/observation.schema.json`: scope is now a typed object with controlled `STRUCTURAL`, `CONTROL`, or `FUNCTIONAL` kind. `SOURCE_CAPTURE_ONLY` rejects `FUNCTIONAL` scope.
- `schemas/evidence-event.schema.json`: sequence 0 requires a null predecessor; sequence >= 1 requires a SHA-256 predecessor. Full stream continuity remains a cross-event check.
- `schemas/acceptance-suite.schema.json` and `acceptance/acceptance-tests.json`: tests are keyed by DDC ID. The semantic loader rejects duplicate raw JSON keys and key/id mismatch.
- `interfaces/ports.pyi`: `SourcePin.content_sha256` and `ArtifactRef.uri` are `NotRequired`, matching the JSON Schema optional fields.
- `schemas/oracle-result.schema.json`: replaces unbound `input_digests` with explicit `input_bindings` for source-pin content digests, fixture digest, and Observation digest. The cross-record validator compares these against CaseSpec, RunContext, FixtureSnapshot and Observation.

## 2. Exact committed-byte read-back

All 15 files in `ncves/architecture/data-driven-core-v0.2/` were fetched back from the target branch. Their exact returned Git blob IDs and byte lengths were recorded during validation.

- 8/8 schema documents parsed as JSON and identify Draft 2020-12 / v0.2.
- 34 local schema-reference occurrences inspected; no unresolved local schema filenames.
- All five corrective structures were present in the fetched bytes.
- Acceptance suite contains 28 entries: original DDC-001…DDC-022 preserved, DDC-023…DDC-028 added; all keys are unique and match embedded IDs.

## 3. Targeted positive/negative probes

The exact fetched `validation/fixtures.json` was evaluated against the five semantic rule families:

- Positive fixtures: 6/6 accepted.
- Negative fixtures: 8/8 rejected.
- Oracle binding probes use concrete CaseSpec, RunContext, FixtureSnapshot and Observation records; the expected canonical Observation SHA-256 is `850277d7853ac52958a4e278b1190c784fbe5db38cf4655e7de8db262afac4e7`.

These are targeted JavaScript probes against the fetched fixture data, not execution of `validation/run_validation.py`.

## 4. Not executed / limitations

- The committed Python validator `validation/run_validation.py` was not executed in this session.
- Therefore full Draft 2020-12 metaschema validation of the v0.2 committed bytes is NOT VERIFIED, despite the validator being included.
- No mypy/pyright check of `ports.pyi` was run.
- No CI workflow was run.
- The 28 acceptance scenarios remain `SPECIFICATION_ONLY_NOT_EXECUTED`; the 14 positive/negative fixtures are not a substitute for behavioral SUT tests.
- No NCVES Runner or adapter was modified or executed.

## 5. Verdict

**CONDITIONAL — specification correction package prepared; implementation gate remains closed.**

The five v0.1 findings have corresponding v0.2 schema/interface/semantic-rule corrections and targeted positive/negative fixtures. Full validator execution and independent review are still required before this revision can be considered an implementation contract.

No approval, implementation authorization, Level-4 completion, Level-5 authorization, or Owner acceptance is implied. NCGS, frozen Master Test Register, PR #214, `main`, Runner and adapters were not changed.