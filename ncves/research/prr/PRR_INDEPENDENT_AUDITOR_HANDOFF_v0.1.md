# NAGAPLAS NCVES Level-4 Independent Auditor Handoff

Classification: AUDITOR REQUEST / READ-ONLY / NON-NORMATIVE HANDOFF  
Status: READY FOR INDEPENDENT REVIEW / NO ACCEPTANCE CLAIM  
Research branch: `research/ncves-prr-history-import-20261222`  
Engineering PR: #225 (Draft, stacked on PR #224)  
Current decision: NCVES Level 4 NOT ACCEPTED; Level 5 CLOSED.

## 1. Auditor mandate

Perform an independent, source-first, exact-SHA audit of the NCVES Level-4 evidence. Do not accept Engineering summaries, candidate oracles, generated fixtures, or CI-green status as truth. Independently retrieve authoritative sources and independently author expected results. Do not import or call Engineering's SUT, functional adapters, or `l4_reference_oracle.py` when authoring independent expected outcomes.

The Auditor is read-only with respect to normative contracts and production code. Do not modify `main`, NCGS Rev0.3.2, frozen Master Test Register v0.3.2, Normative Mode, General Phase B, or Level-5 gates. Do not merge any PR. Do not infer Owner acceptance.

## 2. Source-bound Engineering candidate evidence

### 2.1 84 SUT_EXECUTED cases

- Candidate replay: `ncves/research/prr/PRR_84_ENGINEERING_ORACLE_REPLAY_v0.1.json`
- Git blob: `f12d92841ed0002bff00554ebf16546ccd89267a`
- SHA-256: `0ed4109e2ae88921d05b9faa330aac867dd73ea4d4d802579f0370dbe3a24b3b`
- Functional execution: GitHub Actions Run #2 `51070591910`, Job `157689864031`.
- Artifact ID: `17551649927`; ZIP SHA-256: `8d2266f9be6c1209321b559a5e69f85be388e7af9324f4dcc798e0cd55b57356`.
- Functional report SHA-256: `41d339f4cb407630a6cdc9b568c95d0c67bec83ea63b62ebb646141df3174b5f`.
- Frozen register blob: `d741c5604ab8c32c03fa821eda8a22b6624bafe9`.
- Active execution manifest v4.23 blob: `6dd7b7de00c9ecb8092839cb758ed5b48ee1c45f`.
- Engineering reference oracle source: `ncves/roadmap-rev03/l4_reference_oracle.py`, blob `70f1068d6d51b220c510917e541e2f8f7e9db6e6`.
- Engineering replay result: 84/84 matches, zero mismatches, zero validation errors across PHASE 14, GATE 12, AC 22, DEP 2, FINDING 10, COMP 20, GOV 4.

**Critical limitation:** this is an Engineering differential replay. It uses the same fixtures and captured SUT observations as the Engineering runner. It is not an Independent Auditor oracle and issues no functional PASS. Independent verdicts remain 0/84.

Auditor actions:
1. Independently retrieve all 84 exact fixture and SUT-evidence objects from artifact #17551649927.
2. Independently retrieve and interpret the authoritative source clauses and frozen test definitions.
3. Author separate expected-result functions/data without importing the Engineering oracle or SUT/adapter modules.
4. Challenge every family-specific boundary, including negative/fail-closed cases and source applicability.
5. Reproduce each case and record exact source SHA, oracle SHA, test ID, expected result, observed result, mismatch analysis and verdict.
6. Treat any result dependent on shared Engineering fixture assumptions as common-mode risk, not proof.

### 2.2 17 CONTROL_OBSERVED cases

- Engineering cross-check: `ncves/roadmap-rev03/NCVES_REV03_17_CONTROL_REFERENCE_ORACLE_CROSSCHECK_v0.1.md`
- Blob: `189dec7345aa28c8fccbfb3c7c8b1958f98cb392`.
- The existing semantic traceability review recorded 0 PASS, 1 FAIL, 13 PARTIAL and 3 INDETERMINATE. Do not collapse these into functional execution.
- Independent functional/semantic verdicts remain 0/17.

Auditor actions:
1. Reopen each frozen ADV case and independently retrieve the exact locator, crosswalk, roadmap and NCGS sources.
2. Determine whether the registered scenario accurately represents the source trigger and whether the locator supports the claimed semantic conclusion.
3. Distinguish exact string matches from semantic sufficiency.
4. Issue a per-case PASS / FAIL / PARTIAL / INDETERMINATE verdict with exact source lines and reasons.
5. Preserve failed or partial cases; do not normalize them into PASS to satisfy counts.

### 2.3 148 SOURCE_CAPTURE_ONLY cases

- Engineering triage: `ncves/research/prr/PRR_148_SEMANTIC_REVIEW_TRIAGE_v0.1.json`
- Blob: `f0166832a24d41573dc43ca9b11bb9354cd2de32`.
- Scope: 138 NCGS obligation cases + 10 NCGS core-principle cases.
- Current NCGS atomization v0.4 blob: `3d906d58ecfb42e1aee48a48d3686554c4047d10`.
- Current counts: 281 atoms; 60 candidate ambiguity flags; 64 atom ambiguity flags; 101 atoms with normative strength UNSPECIFIED; 259 atoms without an explicit actor; 130 obligation cases with review questions; 281/281 applicability statuses pending independent context review.
- The older source-anchor review v0.1 used an older atomization baseline (283 atoms / 103 UNSPECIFIED). Do not reuse those counts as current v0.4 counts.

**Critical classification:** these 148 frozen test procedures are semantic source-review tasks over NCGS, not 148 software SUT functions. Do not force them through a functional runner or label source capture as execution.

Auditor actions:
1. Independently retrieve canonical NCGS Rev0.3.2 from the Documents repository and verify the exact pinned blob.
2. For all 138 obligation candidates, assess normative modality, actor, action, object, conditions, exceptions, applicability, atomicity, source context and candidate disposition.
3. For all 10 principles, assess principle meaning, omitted normative duties, applicability and coverage targets.
4. Identify false positives, missed obligations, compound clauses, context-only fragments and ambiguous list/table items.
5. Issue a separate semantic verdict for each of the 148 cases. Do not adopt Engineering's atomization or triage as an oracle.

### 2.4 DEP-01 persistence and reload

- Execution addendum: `ncves/roadmap-rev03/NCVES_REV033_DEP01_EXECUTION_ADDENDUM_v0.3.md`, blob `1705da887591f654e6e4a1b07b7caec352da25cf`.
- Independent-oracle test source: `ncves/roadmap-rev03/test_dep01_independent_oracle.py`, blob `0ca14ddd95ee2b9284865fafc5672abf766f1864`.
- Persistence test source: `ncves/roadmap-rev03/test_dep01_persistence.py`, blob `72b33be4064a7e78e588f55e352d73f40d0ca81b`.
- Production dependency store source: `ncves/engine/dependency_store.py`, blob `066841fab01b7864fb0688224fd5142349fd6605`.
- Engineering PRR includes three experiments: two-process writes, abrupt process exit after COMMIT before explicit fsync, and synchronized `BEGIN IMMEDIATE` lock contention. All are runner-local engineering evidence only.

Auditor actions:
1. Independently inspect transaction boundaries, schema/version migration, write ordering, fsync semantics, reload validation, graph identity and edge preservation.
2. Reproduce the three existing experiments independently.
3. Challenge the difference between process termination and kernel crash, power loss, storage-controller cache loss, host loss and replication failure.
4. Verify the DEP-01 oracle checks observed edge data, not a trusted Boolean supplied by the SUT.
5. Do not issue durable-persistence PASS unless the required failure model is actually tested in an authorized environment.

## 3. Trusted workflow identity

The non-normative PRR research workflow correctly failed Level 2 host-context trust because its GitHub OIDC `workflow_ref` did not match the authorized protected preflight workflow. The protected workflow was restored to its exact pinned Git blob:

`e9a46dd6833e89c4a3e7ebe8837bf34c9796754c`

Do not weaken the OIDC verifier or alter the pinned workflow. Independent Auditor must establish its own verifiable trust root and evidence custody. The research workflow cannot issue Level-2 acceptance.

## 4. Required Auditor deliverables

For each of the 84 SUT cases, 17 controls and 148 semantic review cases:
- stable case ID;
- exact authoritative source repository, ref, commit and blob SHA;
- independent oracle source SHA or independently authored expected-result record;
- test/observation evidence SHA-256;
- expected versus observed result;
- independent reproduction procedure and result;
- per-case verdict and rationale;
- common-mode and independence analysis;
- unresolved assumptions and blockers.

For DEP-01, additionally provide an independently reproduced durability/failure-model report and a trust-root/custody statement.

Publish an append-only Auditor report and its exact SHA. Do not change Engineering artifacts in place. Do not merge. Owner acceptance remains a separate explicit decision.

## 5. Acceptance boundary

Until independent per-case verdicts, trusted Auditor root, DEP-01 persistence/reload evidence, regression proof and explicit Owner acceptance are all present:

- NCVES Level 4 = NOT ACCEPTED.
- Level 5 = CLOSED.
- No normative transition is authorized.
