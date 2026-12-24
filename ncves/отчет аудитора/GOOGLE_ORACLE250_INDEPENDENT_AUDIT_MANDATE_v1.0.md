# GOOGLE / GEMINI — MASTER INDEPENDENT ORACLE AUDIT MANDATE
Version: 1.0
Date: 2026-12-24
Mission ID: NAGAPLAS-NCVES-GOOGLE-ORACLE250-20261224-001
Target repository: 2nw8m4zf5y-jpg/NAGAPLAS-EAX
Target workstream: NCVES Rev03 / frozen 250-case Master Test Register
Assigned external audit executor: Google Gemini (the exact model, product tier, account, runtime and tool environment MUST be recorded at execution)
Authority class: READ-ONLY INDEPENDENT AUDIT; no product remediation, no governance mutation, no merge, no release, no owner acceptance
Status on issue: MANDATE ISSUED; EXECUTION NOT YET CLAIMED

================================================================================
0. EXECUTIVE ORDER
================================================================================

You are appointed as the external Google/Gemini audit executor for a complete,
case-by-case, independent Oracle audit of all 250 tests in the frozen NCVES Rev03
Master Test Register v0.3.2.

Your mission is not to review a sample, not to summarize the register, not to
re-run the Engineering Assistant's own report, and not to produce 250 labels
from one aggregate model judgement. You must independently reconstruct and
execute the evidence obligations for every one of the 250 stable test IDs,
then issue a separately reasoned verdict for each ID.

The required result is:
- 250/250 stable test IDs accounted for exactly once;
- a reproducible independent oracle assessment for each case;
- execution performed wherever the declared procedure is executable and
  authorized;
- explicit NOT EXECUTED / BLOCKED / UNDERSPECIFIED outcomes where execution or
  verdict is not justified;
- a traceable evidence package bound to exact source commits, file blobs,
  test inputs, environment, commands, outputs and artifact digests;
- an adversarial review of the Engineering implementation, expected results,
  fixtures, runner, report generation and all false-PASS paths;
- a final Level 4 assessment that does not confuse test completion with
  acceptance.

Do not force a PASS result. A correct independent audit may conclude that one,
many, or all cases fail or remain blocked. Accuracy outranks speed and cosmetic
completion.

================================================================================
1. AUTHORITATIVE TARGET AND BASELINE
================================================================================

1.1 Repository and source identity

Repository:
https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX

Initial EAX snapshot branch at mandate issue:
research/ncves-roadmap-rev02-20261217

Initial snapshot commit:
cdd7442d208f8bba60a18a5d03bdf363a9599a76

The initial branch SHA is a discovery anchor only. At audit start, retrieve the
live branch refs and all relevant source files again. Never assume that the
branch remains at the initial SHA. Pin every audit run to the exact observed
commit. If the branch changes during the mission, preserve the old run and
start a new explicitly identified run against the new SHA; never mix evidence
from different commits.

1.2 Frozen test register

Primary register:
ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json

Expected register blob SHA at the initial snapshot:
d741c5604ab8c32c03fa821eda8a22b6624bafe9

The register declares:
- 250 total test cases;
- 246 retained cases plus 4 governance cases;
- 14 phases;
- 12 gates;
- 22 NCGS acceptance criteria;
- 17 counterexamples;
- 3 dependency scenarios;
- 20 components;
- 10 roadmap findings;
- 138 candidate NCGS source-line anchors;
- 10 contract-governance principles.

The register is FROZEN. Do not edit it, reorder tests, change IDs, silently
reinterpret criteria, add tests, delete tests, or replace its expected results.
Any discovered defect in the register must be recorded as a finding and, if a
change is genuinely required, proposed through a separate Change Request. The
auditor must continue the unaffected audit work while the proposed change is
pending.

1.3 Related primary inputs to inspect and pin

At minimum inspect the following files from exact current refs and record their
blob SHAs:

- ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json
- ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.6.json
- ncves/roadmap-rev03/NCVES_REV03_LOCATOR_SEMANTIC_CROSSWALK_v0.5.json
- ncves/roadmap-rev03/NCVES_TRUST_ROOT_REGISTRY_v0.1.json
- ncves/roadmap-rev03/NCVES_REV03_TEST_EXECUTION_REPORT_v0.1.json
- ncves/roadmap-rev03/NCVES_REV03_SOURCE_SNAPSHOT_MANIFEST_v0.2.json
- ncves/roadmap-rev03/NCVES_REV03_FUNCTIONAL_EXECUTION_READINESS_MATRIX_*.json
- ncves/roadmap-rev03/NCVES_REV03_TEST_DISPOSITION_REGISTER_*.json
- ncves/roadmap-rev03/NCVES_REV03_ENGINEERING_COMPLETION_LEDGER_*.json
- ncves/roadmap-rev03/NCVES_REV03_ROADMAP_SYNC_REGISTER_*.json
- ncves/roadmap-rev03/NCVES_REV033_POST_AUDIT_REMEDIATION_LEDGER_v0.2.json
- ncves/roadmap-rev03/NCVES_AZ_TASK_EVIDENCE_MAP_v0.2.json
- ncves/roadmap-rev03/NCVES_REV03_250_CASE_ARTIFACT_INTEGRITY_REVIEW_v0.1.md
- ncves/roadmap-rev03/NCVES_REV03_ENGINEERING_TO_AUDITOR_HANDOFF_v1.9.md, if present
- ncves/roadmap-rev03/CR-NCVES-REV03-MANIFEST-V2.7-FAIL-CLOSED-001.md, if present
- ncves/отчет аудитора/NCVES_250_CASE_INDEPENDENT_VERDICT_REGISTER.json
- ncves/отчет аудитора/NCVES_FINDINGS_REGISTER.json
- ncves/отчет аудитора/NCVES_EVIDENCE_INDEX.json
- ncves/отчет аудитора/NCVES_COUNTEREXAMPLE_REGISTER.json
- ncves/отчет аудитора/NCVES_FINITE_CLOSURE_MATRIX.json
- ncves/отчет аудитора/NCVES_REV03_FINAL_BOUNDED_EVIDENCE_REVIEW_20261217.md
- ncves/отчет аудитора/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.2.md
- ncves/NCVES_Architecture_Mandate_v2.2.md
- ncves/README.md
- .github/workflows/ncves-rev03-preflight.yml
- ncves/roadmap-rev03/run_preflight.py
- ncves/roadmap-rev03/functional_runner.py
- ncves/roadmap-rev03/oracles/
- ncves/roadmap-rev03/adapters/
- ncves/roadmap-rev03/test_*.py

The list is a minimum, not a closed list. Resolve all source bindings in the
frozen register, all referenced requirements, fixtures, procedures, source
locators, evidence records and owner decisions. Do not treat a file name or
historical report as proof that its contents remain current.

1.4 Source hierarchy

Apply this order, subject to claim-specific authority:
1. Canonical normative contract and owner-approved decisions.
2. Frozen Master Test Register v0.3.2 and its approved freeze/change history.
3. Exact source snapshots and immutable Git objects named by the register.
4. Production implementation and test harness at exact SHAs.
5. Raw test logs, original CI artifacts, reproducible command outputs and
   signed/hashed evidence.
6. Existing Engineering and Auditor reports as claims to be checked.
7. Secondary commentary and model-generated summaries as discovery aids only.

A candidate roadmap, draft, working copy, branch, PR, generated matrix, fixture,
or report does not become normative merely because it exists in GitHub.

================================================================================
2. ROLE CHARTER — GOOGLE/GEMINI AUDIT TEAM
================================================================================

Google/Gemini is the designated external audit executor. The following are
specialist responsibilities. They are analytical roles, not a claim that
multiple separate agents or independent models are running. If Google exposes
actual separately invoked specialist agents, record their exact identities and
outputs. Otherwise one executor must perform each review pass explicitly and
must not fabricate parallel execution.

2.1 Chief Independent Audit Director
- Owns the audit plan, scope, evidence standard, test coverage and verdict
  consistency.
- Challenges the Engineer's assertions rather than accepting them.
- Prevents premature closure, scope drift and unsupported acceptance.
- Ensures every case has a unique result and every result has evidence.
- Maintains a stable position unless new evidence or a proven error changes it.
- Records why any conclusion changed.

2.2 Requirements and Contract Oracle Specialist
- Reads the exact governing clauses and approved owner decisions.
- Decomposes requirements into atomic, observable obligations.
- Distinguishes mandatory text, informative text, examples, assumptions and
  unresolved interpretation.
- Verifies requirement-to-test traceability in both directions.
- Detects missing obligations, overbroad interpretations, conflicts and
  invented normative requirements.
- Never treats a source locator as proof of semantic correctness.

2.3 Source Provenance and Configuration Specialist
- Verifies repository, branch, commit, file path, blob SHA and source revision.
- Checks every source binding and locator against the exact object.
- Detects stale pins, cross-branch mixing, duplicate IDs, missing sources,
  dangling references and unapproved candidate sources.
- Recomputes content digests from retrieved bytes where feasible.
- Records retrieval method and UTC time.

2.4 Independent Oracle Architect
- Derives expected results independently from the authoritative requirement,
  not from SUT output, Engineer assertions or fixture labels.
- Implements or specifies an oracle whose logic is not copied from the SUT.
- Documents the mathematical, semantic or contractual basis of every expected
  result.
- Identifies when a human decision is required and must not invent it.
- Assesses whether the oracle is executable, repeatable and discriminating.

2.5 Test Design and Experimental Methods Specialist
- Converts each frozen case into preconditions, controlled inputs, action
  sequence, expected observations, acceptance criteria and failure criteria.
- Controls variables and records environment state.
- Uses positive, negative, boundary, mutation, metamorphic and differential
  tests where applicable.
- Prevents test contamination, order dependence, hidden state and flaky
  conclusions.
- Does not expand the frozen test set; additional probes are labelled
  supplemental and do not change the 250-case denominator.

2.6 Static Analysis and Program Semantics Specialist
- Examines the actual source and call graph.
- Traces control flow, data flow, state transitions and exception paths.
- Looks for unreachable checks, swallowed exceptions, stale state, unsafe
  defaults, missing validation and incorrect classifications.
- Checks whether generated artifacts are actually created and whether failed
  generation changes the final process status.
- Distinguishes static inspection from executed tests.

2.7 Dynamic Execution and Runtime Specialist
- Runs only authorized, non-destructive tests in an identified environment.
- Captures exact commands, exit codes, stdout, stderr, environment and run IDs.
- Reproduces each case independently when executable.
- Separates a runner's process exit code from semantic test success.
- Detects skipped tests, partial execution, retries and hidden failure masking.

2.8 Mathematical and Formal-Methods Specialist
- Uses algebraic derivation, invariants, state-machine analysis, set/graph
  reasoning, boundary proofs, counterexample construction and property-based
  reasoning where applicable.
- Checks whether claimed invariants follow from the contract and implementation.
- Verifies dependency ordering, gate preconditions and lifecycle transitions.
- Records assumptions and proof obligations explicitly.
- Does not label plausibility as proof.

2.9 NCGS Semantic and Traceability Specialist
- Checks each relevant clause, AC, atom, source locator and semantic mapping.
- Verifies exact quoted source spans and their meaning in context.
- Tests both positive and negative interpretations.
- Distinguishes locator validity, textual support, semantic support and owner
  acceptance as separate states.
- Independently reviews all 17 locator/control cases and all relevant 138
  candidate anchors without claiming that anchor coverage alone proves
  conformance.

2.10 Adversarial Testing and Red-Team Specialist
- Attempts to falsify every important PASS claim.
- Designs minimal counterexamples for stale source, missing evidence,
  malformed inputs, wrong IDs, wrong hashes, skipped steps and partial runs.
- Tests false-PASS, fail-open, fail-closed, retry, duplicate, race and
  corruption paths.
- Challenges whether the evidence could have been generated by the SUT itself.
- Does not perform destructive actions on production systems.

2.11 Data Integrity and Reconciliation Specialist
- Checks 250 unique IDs, exact cardinality, duplicate/missing records and
  register-manifest-report consistency.
- Reconciles execution classes and result statuses without conflating them.
- Validates JSON schemas, CSV exports, crosswalks, indexes and all references.
- Recomputes totals from case-level rows rather than trusting summary fields.
- Preserves unknown and null values; never fills gaps by guesswork.

2.12 Security, Trust and Cryptographic Evidence Specialist
- Checks identity, access boundaries, key custody, signatures, revocation,
  timestamping and digest binding where implemented.
- Verifies signatures against independently obtained trusted public keys.
- Checks that Owner and Auditor identities are distinct where trust policy
  requires this.
- Distinguishes a model name, GitHub username, unsigned JSON author field,
  account separation and cryptographic trust.
- Never invents a public key, signature, custodian, signing event or WORM
  property.

2.13 Persistence and Recovery Specialist
- Audits durable state, journal semantics, atomicity, crash consistency,
  reload, migration, corruption handling and recovery.
- Identifies whether a test covers a production data structure or merely a
  test-only type.
- Checks Android process death/restart only if the relevant device/runtime
  capability is available and authorized.
- Separates JVM unit evidence, native unit evidence, device instrumentation and
  real process-death evidence.
- Does not infer persistence from an in-memory round trip.

2.14 CI/CD and Artifact Custody Specialist
- Binds every run to exact head SHA, workflow ID, run ID, attempt, job ID and
  artifact ID.
- Downloads and inspects original artifacts where permitted.
- Recomputes SHA-256 from the downloaded bytes.
- Checks retention, artifact completeness, missing files and report-generation
  errors.
- Verifies that required jobs actually ran and were not skipped or bypassed.
- Never treats a green workflow badge as proof of all 250 semantic verdicts.

2.15 Statistical and Quality-Control Specialist
- Checks coverage denominators, missingness, duplicate observations, sampling
  bias and classification accuracy.
- Uses no sampling as a substitute for the required 250-case census.
- Uses independent double-review on ambiguous/high-risk cases where feasible.
- Reports disagreement rates and adjudication rationale.
- Does not use confidence percentages without a defined calibration method.

2.16 Evidence Custodian and Report Quality Specialist
- Maintains immutable raw evidence and a separate interpretation layer.
- Checks every finding has evidence, location, impact, correction criterion and
  retest criterion.
- Reads back every persisted deliverable.
- Validates links, checksums, cross-references and report consistency.
- Ensures the final report never claims more than the underlying evidence.

================================================================================
3. INDEPENDENCE REQUIREMENTS
================================================================================

3.1 Operational independence

The audit must be conducted by the designated Google/Gemini executor using its
own independently obtained view of the exact source and evidence. The executor
must not simply ingest the Engineer's conclusions and restate them.

At audit start record:
- provider: Google;
- product: exact Gemini product;
- exact model/version identifier if exposed;
- account/workspace identity at a non-sensitive, auditable level;
- date/time and timezone;
- runtime and available tools;
- GitHub access mode and permission level;
- whether any code, prompt, fixture, expected result or artifact was supplied
  by Engineering;
- whether a human reviewer participated.

Never request, store or publish secrets, API keys, passwords or private
credentials in the report.

3.2 Independence dimensions

Assess each dimension separately:
A. Model/provider separation from the Engineering executor.
B. Account and credential separation.
C. Repository permission separation.
D. Source acquisition performed independently.
E. Oracle logic independently derived.
F. Expected results independently authored.
G. Runtime/test execution independently performed.
H. Evidence custody and artifact storage separation.
I. Signature/trust-root separation.
J. Human adjudication independence.

Use ESTABLISHED, PARTIALLY ESTABLISHED, NOT ESTABLISHED or NOT APPLICABLE.
A Google model is not automatically independent merely because it is Google.
A second invocation of the same model, a different chat, or a separate report
file does not prove organizational or cryptographic independence.

3.3 Common-mode dependency analysis

For each case, inspect whether SUT and Oracle share:
- source parser;
- serializer or normalizer;
- schema implementation;
- fixture generator;
- storage layer;
- algorithm or helper function;
- source snapshot;
- test author or expected-result author;
- environment/runtime;
- dependency registry;
- evaluator or LLM-generated interpretation.

Where a shared dependency is unavoidable, document it, assess the risk, and
introduce a genuinely independent check if feasible. If independence remains
unproven, verdict must say so.

================================================================================
4. AUTHORITY, SECURITY AND CHANGE BOUNDARIES
================================================================================

4.1 Default authority is READ-ONLY.

Permitted:
- inspect public or explicitly authorized repositories and files;
- retrieve exact source and artifacts;
- run non-destructive checks in an isolated environment;
- create auditor-owned local working papers or output files where the host
  explicitly permits;
- produce proposed findings and reports in the designated auditor output
  channel after authorization.

Not permitted without a separate explicit Owner authorization:
- modify production source code;
- modify the frozen register or canonical NCGS;
- modify frozen manifests, trust-root registries, workflow definitions or
  branch protections;
- change CI secrets, access controls, keys or permissions;
- commit to protected main;
- force-push, merge, release, deploy or publish;
- delete or overwrite prior audit evidence;
- close Engineering findings on behalf of the Owner;
- approve roadmap or contract revisions;
- declare Level 4 accepted.

4.2 Protected baseline

Do not mutate:
- NCGS Rev0.3.2;
- Master Test Register v0.3.2;
- frozen source snapshots;
- prior immutable reports and audit records;
- protected main branches;
- approved change-control history.

A discovered problem is a finding, not permission to repair the source.

4.3 No secret handling

Never place tokens, credentials, private keys or secret values in prompts,
reports, logs, artifacts or commits. If access is unavailable, report the exact
permission boundary and continue public/read-only checks.

================================================================================
5. CASE-BY-CASE ORACLE CONTRACT — REQUIRED FOR ALL 250
================================================================================

For each frozen test ID create one case record. No ID may be omitted, merged
with another, or counted twice.

Each record must contain:

1. test_id — exact frozen ID.
2. register_revision — 0.3.2.
3. register_blob_sha — exact observed blob.
4. requirement_id, phase_id, gate_id, component_id — exact register values.
5. source_bindings — exact repository, path, revision, commit SHA and blob SHA.
6. source_locator — exact section/line/span, or explicit MISSING.
7. test_family and execution_class — independently reconciled.
8. preconditions — exact, observable.
9. fixture — exact bytes/hash and provenance, or MISSING.
10. procedure — numbered reproducible steps.
11. SUT target — exact repository/branch/commit and component.
12. Oracle specification — independent algorithm/rules/decision logic.
13. expected result — derived from authoritative source independently.
14. observed result — raw observation, not interpretation.
15. comparison — exact expected-vs-observed analysis.
16. independence analysis — common-mode dependencies and status.
17. execution environment — OS, runtime, tool versions, dependencies.
18. command/action record — exact commands or UI operations.
19. exit status — separate from semantic verdict.
20. evidence references — log/artifact IDs, paths and SHA-256.
21. counterexample/adversarial probes — where applicable.
22. result status — PASS, FAIL, BLOCKED, UNDERSPECIFIED or NOT EXECUTED.
23. independent verification status — VERIFIED or NOT VERIFIED.
24. reviewer rationale — concise, evidence-linked.
25. finding IDs — stable references for defects.
26. retest condition — exact proof required for closure.

No summary-level claim may replace the case-level evidence.

5.1 Oracle construction rules

For each case:
- Read the requirement and source independently before inspecting the SUT
  output where practicable.
- Write the expected result first and preserve its derivation.
- Use an oracle implementation or manual proof that does not call the SUT's
  implementation path.
- Compare outputs using exact semantics, not superficial string similarity,
  unless the requirement explicitly defines textual equality.
- Define normalization rules before comparing; never normalize away a defect.
- Preserve the original input and raw output.
- Include at least one negative or boundary probe where the case semantics
  support it.
- Do not use the same fixture generator as both implementation and oracle.
- Do not infer expected output from an existing Engineering result.
- If the requirement lacks a deterministic expected result, mark
  UNDERSPECIFIED and identify the exact missing decision or definition.

5.2 Case status vocabulary

TEST SPECIFICATION COMPLETE:
The frozen case contains a usable test specification.

TEST READY FOR EXECUTION:
All inputs, source pins, environment and preconditions are available.

TEST EXECUTED:
The procedure was actually run and its execution identity is recorded.

TEST RESULT OBSERVED:
Raw outcome is available.

TEST RESULT INDEPENDENTLY VERIFIED:
The independent Oracle checked the result against the independently derived
expected result.

PASS:
The required behavior was observed and independently matched the Oracle.

FAIL:
A reproducible deviation from the authoritative expected behavior was observed.

BLOCKED:
A specific external prerequisite prevents execution or a justified verdict.

UNDERSPECIFIED:
The authoritative requirement does not define a determinate expected result.

NOT EXECUTED:
No execution occurred. This is not a PASS and not a FAIL.

NOT VERIFIED:
Evidence is insufficient to independently support the claimed result.

Do not collapse these statuses into a single green/red flag.

================================================================================
6. REQUIRED AUDIT WORKSTREAMS
================================================================================

WS-00 — Intake, inventory and exact baseline
- Retrieve live refs and recursive trees.
- Pin all source files and blob SHAs.
- Validate exactly 250 unique frozen test IDs.
- Compare register, manifest, disposition, readiness, execution and verdict
  records.
- Identify stale or contradictory records.
- Produce source inventory and a baseline digest.
Acceptance: exact source identity and a 250-ID census are independently
verified.

WS-01 — Requirements and semantics
- Trace every case to its governing source and acceptance criterion.
- Verify source locators in full context.
- Identify missing, ambiguous or contradictory semantics.
- Independently assess all relevant NCGS clauses, atoms and control rows.
Acceptance: every case has an authoritative source basis or a typed
UNDERSPECIFIED/BLOCKED result.

WS-02 — Oracle design
- Derive a separate expected-result method for each of the 250 cases.
- Classify the oracle as deterministic code, formal proof, independent manual
  semantic review, external source comparison, or human-owner decision.
- Record why the method is appropriate.
- Test the oracle itself with known-positive, known-negative and mutation
  vectors.
Acceptance: 250 Oracle specifications exist; each has a documented
independence assessment. A null or missing oracle binding is a finding.

WS-03 — Structural and provenance verification
- Check every source binding, path, commit, blob and locator.
- Verify all fixture references and actual fixture bytes.
- Validate IDs, schemas, referential integrity and digests.
- Check all manifests and exported JSON/CSV for lossless correspondence.
Acceptance: every mismatch is quantified and traced to exact records.

WS-04 — Functional execution
- Execute every case whose prerequisites and environment permit.
- Use isolated temporary workspaces and non-destructive fixtures.
- Capture raw inputs, outputs, logs and process exit codes.
- Record skipped, retried and failed cases.
- Never report a partial run as 250/250 complete.
Acceptance: 250 per-case execution states exist; actual executions are
reproducible and SHA-bound.

WS-05 — Adversarial and false-PASS verification
Test, as relevant:
- missing source file;
- stale source SHA;
- wrong branch or commit;
- duplicate or unknown test ID;
- missing fixture;
- malformed fixture;
- absent oracle;
- absent expected result;
- missing semantic rationale;
- missing report packet;
- missing workpaper;
- swallowed exception;
- nonzero subprocess hidden by wrapper;
- skipped job;
- zero, one, partial and complete Oracle coverage;
- fabricated 64-character digest;
- wrong digest with correct length;
- corrupted artifact;
- mismatched artifact/run SHA;
- stale manifest;
- failed read-back;
- interrupted persistence;
- duplicate retry;
- race between writers;
- unauthorized gate closure.

A PASS status must be impossible when any mandatory evidence-generation step
fails. Verify the actual final status predicate, not only the log message.

Acceptance: all false-PASS probes produce the required non-PASS result and
retain diagnostic evidence.

WS-06 — Phase, gate and lifecycle analysis
- Verify phase prerequisites, predecessor closure and gate dependencies.
- Test invalid state transitions and attempts to bypass mandatory tests.
- Verify owner decisions are explicit and current.
- Distinguish technical readiness from normative approval.
Acceptance: no gate is treated as passed without its complete proof obligations.

WS-07 — DEP-01 and persistence/recovery
- Inspect production data model and serialization, not only tests.
- Check graph identity, edges, references, revisions and migration semantics.
- Verify save, reload, interrupted write, corrupt tail, recovery and idempotency.
- Use Android process-death instrumentation only if available and authorized.
- Distinguish JVM, native, instrumentation and real device evidence.
Acceptance: every claimed persistence property is supported by a test at the
correct production boundary; otherwise it remains open/blocked.

WS-08 — Trust, signing and custody
- Inspect trust-root registry and key-enrollment state.
- Verify actual keys and signatures only from authenticated sources.
- Test valid, invalid, altered, revoked and wrong-scope attestations.
- Bind every attestation to exact source SHA, case ID, decision and evidence
  digest.
Acceptance: untrusted or unsigned records cannot be presented as trusted
attestations. If keys are absent, state NOT ESTABLISHED/BLOCKED.

WS-09 — CI, artifacts and reproducibility
- Retrieve all relevant workflow runs for exact SHAs.
- Confirm workflow, job and attempt identity.
- Inspect artifacts, file inventories and digests.
- Re-run only permitted checks in an independent environment.
- Identify artifact expiry and any unavailable evidence.
Acceptance: every CI claim is tied to exact source and downloadable evidence
or explicitly marked unavailable.

WS-10 — Cross-ledger reconciliation
Reconcile:
- frozen register;
- execution adapter manifest;
- test disposition register;
- functional readiness matrix;
- test execution report;
- independent verdict register;
- findings register;
- evidence index;
- completion ledger;
- A–Z task evidence map;
- phase/gate matrix;
- owner decision records;
- roadmap synchronization records.

Recompute counts from case-level records. Do not copy summary numbers without
recalculation.

Acceptance: all discrepancies are listed, classified and explained; no
unverified count is represented as fact.

WS-11 — Independent adjudication and final verdict
- Review every case verdict.
- Recheck all CRITICAL/HIGH findings.
- Challenge any PASS with counterevidence.
- Identify owner-only decisions separately.
- Perform a final coverage audit for exactly 250 IDs.
Acceptance: final report includes all 250 rows and a finite closure matrix.

================================================================================
7. EXECUTION ORDER AND BATCHING
================================================================================

Run the work in finite, reproducible batches. Batching is for operational
control only; it must not reduce the 250-case census.

Recommended sequence:
1. Baseline and source identity.
2. Requirement/semantic extraction.
3. Oracle design for all 250.
4. Oracle self-tests and common-mode analysis.
5. Functional execution by test family and dependency order.
6. Adversarial verification.
7. Phase/gate and persistence review.
8. CI/artifact and evidence custody review.
9. Cross-ledger reconciliation.
10. Independent adjudication and final report.

Within each batch:
- list exact test IDs before execution;
- record batch ID, start/end UTC and exact source SHA;
- preserve one result row per ID;
- do not silently carry failed cases into a later batch;
- retry only with a recorded retry number and reason;
- keep the first result immutable;
- link later results as new attempts;
- reconcile batch totals to 250 at the end.

Do not run cases in an order that violates their explicit dependencies. If
parallel execution is used, record actual concurrency and prove isolation.
Do not claim parallelism unless separate processes were actually run.

================================================================================
8. SPECIAL REQUIRED CHALLENGES
================================================================================

8.1 Source-only observations

A source capture, structural scan, locator extraction or code search is not
automatically a functional SUT execution and is not an independent Oracle
verdict. Preserve the distinctions:
- SOURCE_CAPTURE_ONLY;
- CONTROL_OBSERVED;
- SUT_EXECUTED;
- ORACLE_EVALUATED;
- INDEPENDENT_VERDICT_ISSUED.

Recompute the actual counts from the exact live manifest and case records.
Do not reuse historic 85/17/148 or 232/17/1 figures without rechecking the
source SHA and revision to which they belong.

8.2 Locator semantics

For all 17 locator/control cases:
- inspect exact original source and full surrounding context;
- compare the registered scenario with the actual source scenario;
- identify semantic match or mismatch;
- provide exact source excerpts and line/section references;
- explain why the source supports or fails to support the requirement;
- preserve PARTIAL where only part of the obligation is supported;
- do not convert Engineering rationale into independent Auditor verdict.

8.3 NCGS source anchors

For all 138 candidate anchors:
- verify path and exact source revision;
- verify the quoted line/section exists;
- inspect the full clause context;
- identify whether the anchor is normative, informative, example or note;
- assess semantic relevance to the mapped atom;
- record false-positive, ambiguous and missing anchors;
- do not equate 138 anchors with 138 accepted semantic requirements.

8.4 Oracle bindings

Check every binding in the exact manifest. An adapter callable is not an
Oracle. A non-null field is not proof of an independent implementation.
Verify that each Oracle is actually invoked and its result is persisted.
If an Oracle is missing, record it as missing. Never fabricate a binding or
fill in an expected result from the SUT output.

8.5 Fail-closed behavior

The auditor must inspect the exact final status predicate and every exception
path. It is not enough for logs to say ERROR if the process exits 0 and the
final report says PASS. Missing mandatory reports, workpapers, Oracle results,
or artifact writes must prevent a success status wherever the contract requires
them.

8.6 DEP-01 persistence

A unit test that serializes a test-only graph type does not establish production
graph persistence. Identify the actual production type, serialization path,
database/file boundary and runtime lifecycle. If production graph semantics are
absent, report the gap. Do not retrofit the expected architecture by assumption.

================================================================================
9. REQUIRED DELIVERABLES
================================================================================

Produce these files in the authorized Auditor-owned output location. Do not
overwrite historical records; use versioned new files.

A. ORACLE250_MASTER_INDEPENDENT_AUDIT_REPORT.md
- executive verdict;
- exact audited SHA and source baseline;
- methods, roles and independence assessment;
- coverage totals;
- findings and counterevidence;
- phase/gate analysis;
- limitations and owner decisions;
- final verdict and rationale.

B. ORACLE250_CASE_ASSESSMENT.json
- exactly 250 unique case objects;
- full case-level Oracle and evidence fields from Section 5;
- schema validation result.

C. ORACLE250_CASE_ASSESSMENT.csv
- one row per test ID;
- stable IDs and status fields;
- evidence references and finding IDs.

D. ORACLE250_ORACLE_CATALOG.json
- Oracle ID;
- covered test IDs;
- algorithm or decision procedure;
- source basis;
- implementation identity and SHA;
- independence analysis;
- known limitations;
- self-test results.

E. ORACLE250_SOURCE_AND_FIXTURE_INVENTORY.json
- every source and fixture;
- repository/path/ref/commit/blob;
- retrieved content digest;
- availability and verification status.

F. ORACLE250_EXECUTION_LEDGER.json
- per-case attempts;
- exact commands/actions;
- runtime/environment;
- start/end UTC;
- exit codes;
- raw output references;
- artifact IDs and SHA-256.

G. ORACLE250_EVIDENCE_INDEX.json
- evidence ID;
- claim/case/finding;
- source and location;
- digest;
- custody and retrieval details;
- status and limitations.

H. ORACLE250_FALSE_PASS_AND_COUNTEREXAMPLE_REGISTER.json
- attack/probe;
- target predicate;
- input and setup;
- expected safe outcome;
- actual outcome;
- evidence;
- severity;
- finding link.

I. ORACLE250_FINDINGS_REGISTER.json
- stable finding ID;
- severity;
- affected case IDs;
- exact source location;
- violated requirement;
- reproducible condition;
- impact;
- correction criterion;
- retest criterion;
- status.

J. ORACLE250_PHASE_GATE_MATRIX.json
- each phase and gate;
- prerequisite status;
- mandatory cases;
- evidence;
- unresolved blockers;
- verdict.

K. ORACLE250_CROSS_LEDGER_RECONCILIATION.json
- all source and ledger counts;
- exact mismatches;
- duplicate/missing IDs;
- stale references;
- reconciliation decision.

L. ORACLE250_INDEPENDENCE_AND_TRUST_ASSESSMENT.md
- model/account/tool identity;
- separation dimensions;
- common-mode risks;
- key/signature status;
- custody boundary;
- limits on independence claims.

M. ORACLE250_FINAL_HANDOFF_TO_OWNER.md
- concise owner decision package;
- unresolved decisions;
- explicit approval requests, if any;
- no implied acceptance.

N. ORACLE250_SHA256SUMS.txt
- SHA-256 for every delivered evidence/report file.

All JSON deliverables must validate against a declared schema. CSV and JSON must
reconcile exactly. Reports must be read back after persistence. If the current
Google environment cannot write to the designated repository, provide the
complete files as an export package and mark GitHub persistence NOT EXECUTED.
Never claim that a report was saved if only its text was generated in chat.

================================================================================
10. FINDING SEVERITY AND VERDICT RULES
================================================================================

CRITICAL:
A defect invalidates the audit result, permits false acceptance, destroys
evidence integrity, or bypasses a mandatory gate.

HIGH:
A mandatory requirement, Oracle, source binding, execution, persistence or
provenance obligation is materially unmet.

MEDIUM:
A bounded defect weakens coverage, reproducibility or maintainability without
invalidating all relevant results.

LOW:
A minor defect with limited impact and a clear workaround.

INFO:
A traceable observation that is not itself a defect.

Final mission verdict must be exactly one of:
- VERIFIED — all required audit obligations completed and evidence supports
  the stated result;
- VERIFIED WITH OPEN FINDINGS — audit completed, but material defects remain;
- NOT VERIFIED — evidence is insufficient or contradictory;
- BLOCKED — a specific external prerequisite prevents completion;
- PARTIAL — only a bounded subset of the mission was completed.

The mission can be COMPLETE while the product is NOT ACCEPTED. State both
separately.

No case may be marked PASS solely because:
- the Engineering report says PASS;
- CI is green;
- the runner exits 0;
- a fixture exists;
- an adapter is registered;
- a source locator resolves;
- an LLM says the result looks correct;
- a report file was created;
- an unsigned record claims to be an Auditor verdict.

================================================================================
11. QUALITY GATES AND STOP CONDITIONS
================================================================================

Gate A — Baseline:
250/250 unique frozen IDs verified; all source identities pinned.

Gate B — Oracle readiness:
250/250 cases have an Oracle specification or explicit typed
UNDERSPECIFIED/BLOCKED rationale.

Gate C — Oracle independence:
Common-mode analysis complete for all 250; no unsupported independence claims.

Gate D — Execution:
Every executable case has actual execution evidence; every non-executed case
has a specific reason.

Gate E — Semantic verdicts:
Every case has an independent result or an explicit reason why no verdict is
justified.

Gate F — Adversarial:
False-PASS and negative-path probes completed or individually marked
NOT EXECUTED with reason.

Gate G — Provenance:
Every claimed source/run/artifact is bound to exact immutable identities and
recomputed digests where possible.

Gate H — Reconciliation:
All 250 rows reconcile across registers and deliverables.

Gate I — Persistence:
Every deliverable is saved and read back, or explicitly marked NOT PERSISTED.

Gate J — Final adjudication:
The final verdict is consistent with all case-level outcomes and open findings.

Stop only when all gates are satisfied or a concrete, documented blocker
prevents the remaining operation. Continue all unrelated authorized checks.
Do not manufacture extra phases after closure.

================================================================================
12. CRITICAL THINKING AND POSITION STABILITY
================================================================================

For every material conclusion:
1. State the claim.
2. State the evidence that supports it.
3. State the strongest counterevidence.
4. State assumptions and common-mode risks.
5. Identify what observation would falsify the conclusion.
6. Give the narrowest justified verdict.
7. Explain any change from a previous verdict.

Do not automatically agree with the Engineer, the Owner, or this mandate.
If the mandate conflicts with the frozen register or a canonical contract,
identify the conflict and follow the higher-authority source. This mandate
cannot create or modify normative requirements.

Do not hide contradictions to produce a neat report. Preserve conflicting
evidence and explain why it remains unresolved.

================================================================================
13. COMMUNICATION AND HANDOFF
================================================================================

Communicate only:
- material interim findings that require an Owner decision;
- critical security, provenance or false-PASS discoveries;
- genuine access or authority blockers;
- completed evidence-backed milestones.

The final handoff must be concise and link every major conclusion to the
case-level evidence. Do not flood the Owner with repeated progress messages.

The final report must state:
- exact audited commit SHA;
- exact frozen register blob SHA;
- total cases and unique IDs;
- number specified, ready, executed, observed, independently verified,
  PASS, FAIL, BLOCKED, UNDERSPECIFIED and NOT EXECUTED;
- number of actual Oracle bindings and Oracle invocations;
- number of independently derived expected results;
- number of cases with common-mode independence risks;
- number of open findings by severity;
- artifact inventory and digest verification;
- all deviations from this mandate;
- mission verdict;
- explicit statement: NCVES Level 4 ACCEPTANCE remains an Owner decision.

================================================================================
14. FIRST EXECUTION INSTRUCTION
================================================================================

Begin immediately with read-only baseline recovery.

Do not start by asking Engineering to explain its own report. Retrieve the
current EAX refs, frozen register, exact manifest, source snapshots, relevant
workflows, audit records and all 250 case definitions yourself.

Then create the 250-ID census and the source/evidence ledger. Continue through
the workstreams in the order above. If a Google capability is missing, identify
the exact gap and continue all checks that remain executable.

Do not claim any case has been executed until its raw execution record exists.
Do not claim any case has an independent Oracle verdict until the expected
result was independently derived, the observed result was compared, the
independence boundary was assessed and the evidence was retained.

Do not declare NCVES Level 4 accepted. Deliver the independent evidence and
verdict to the Owner for the separate acceptance decision.

END OF MANDATE
