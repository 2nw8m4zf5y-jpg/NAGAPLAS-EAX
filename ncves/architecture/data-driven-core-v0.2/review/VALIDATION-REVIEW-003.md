# NCVES Data-Driven Core v0.2 — Validation Review 003

**Status:** PYTHON VALIDATOR EXECUTED SUCCESSFULLY; LIMITED SPECIFICATION VALIDATION ONLY  
**Branch:** `research/ncves-data-driven-core-v0.2-20261223`  
**Exact tested commit:** `ec781199dec5bbe16b1695a52f3f80734d3971ed`  
**Workflow:** NCVES DDC v0.2 Specification Validation  
**Run ID:** `51237700059`  
**Run URL:** https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/51237700059

## 1. Target identity and provenance

The v0.2 package is under `ncves/architecture/data-driven-core-v0.2/`. The tested source revision is the exact workflow `head_sha` above.

- Validator Git blob: `7e808c594efeeb70b02ebfc722b8b801333e4803`
- Validator SHA-256 from the runner: `34d207f8b2dee48cd813ed7cda4db4b4c0d1dd1bf8d3d9994fe9a719e865c9a5`
- Fixtures SHA-256 from the runner: `9c468f4c5c5061c57a4a83730ed8652edb3e7ac60dea38bf6db18ac6dc9ac4a6`
- Requirements SHA-256 from the runner: `cb9e5058abe248be8579db704a1c9e30e655b30cb7d5dd093bebf97f44766591`
- Runtime: Python 3.12.16
- Direct dependency: `jsonschema==4.23.0`
- Resolved dependencies recorded in the workflow log: `referencing==0.37.0`, `jsonschema-specifications==2025.9.1`, `attrs==26.1.0`, `rpds-py==2026.9.1`, `typing_extensions==4.16.0`

## 2. Failed first execution retained

Run `51237542244`, tested commit `6b076b4edd683ec7913079160ac8f3bb4be530e8`, failed at the validator entry point with `KeyError: 'sequence'`.

Cause: both positive and negative rule dispatchers used dictionary literals whose values were eagerly evaluated. A V-01 scope fixture therefore attempted to read V-02-only fields before rule selection.

This failed attempt is retained as evidence and is not counted as a passing run.

## 3. Correction and successful execution

The validator was corrected to dispatch through rule-specific conditional branches. It now accesses only fields required by the fixture's selected rule. SHA-256 inputs are checked against lowercase hexadecimal syntax rather than length alone.

Run `51237700059` completed with **SUCCESS** on exact `head_sha` `ec781199dec5bbe16b1695a52f3f80734d3971ed`.

Observed output:

```
PASS: 8 Draft 2020-12 schemas; 6 positive + 8 negative fixtures; 28 unique acceptance IDs
```

All workflow steps completed successfully:
- checkout exact pushed revision;
- setup Python 3.12;
- install pinned validator dependency;
- record source/environment hashes;
- execute committed validator;
- upload validation evidence artifact.

Artifact:
- ID: `17622598967`
- Name: `ncves-ddc-v02-validation-ec781199dec5bbe16b1695a52f3f80734d3971ed`
- Size: 755 bytes
- GitHub-reported archive SHA-256: `b896cd6661119e69f9d0c54499d442cb89368a24b98f4f0c424dd7f728e539d1`
- Download: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/51237700059/artifacts/17622598967

The artifact was reported as uploaded by GitHub Actions. Its archive bytes were not downloaded and independently re-hashed in this review.

## 4. Exact limits of this result

The successful run proves only the checks actually implemented by `run_validation.py`:

1. All 8 schema documents pass `Draft202012Validator.check_schema`.
2. The script constructs validators using the local registry.
3. The 6 positive and 8 negative fixtures pass the script's five semantic rule families.
4. The acceptance suite has 28 unique IDs and each map key matches its embedded ID.

It does **not** prove:
- that the positive/negative fixture fragments are themselves validated as complete CaseSpec, RunContext, FixtureSnapshot, Observation, OracleResult or EvidenceEvent instances against the corresponding schemas;
- that every local `$ref` is resolved through an executed instance-validation path in this Python run;
- that the 28 acceptance scenarios were implemented or executed;
- mypy/pyright compatibility of `ports.pyi`;
- cross-language agreement with RFC 8785/JCS canonicalization (the current digest helper uses Python `json.dumps(sort_keys=True, separators=...)`);
- independent Auditor acceptance, production trust-root provisioning, external evidence custody, or Owner acceptance.

The earlier static inspection recorded 34 local schema-reference occurrences with no unresolved filenames, but that is a separate static check, not a result of this workflow run.

## 5. Scope and governance

Only the v0.2 validation harness and its dedicated branch workflow were changed in this validation cycle. The eight v0.2 schema files and architecture README were not modified by the validator correction.

No NCVES Runner or adapter was modified or executed. NCGS, frozen Master Test Register v0.3.2, `main`, and protected product branches were not modified. No merge was performed.

## 6. Verdict

**CONDITIONAL — validator execution PASS; specification remains DRAFT / NOT APPROVED.**

The Python validator now executes successfully on an exact recorded SHA. The five v0.1 findings have corresponding v0.2 corrections and targeted fixtures, but the current validator still does not perform complete record-instance validation or execute the 28 behavioral acceptance scenarios.

Implementation authorization, NCVES Level-4 completion, Level-5 authorization, independent Auditor acceptance, and Owner acceptance remain **NOT GRANTED / NOT ESTABLISHED**.
