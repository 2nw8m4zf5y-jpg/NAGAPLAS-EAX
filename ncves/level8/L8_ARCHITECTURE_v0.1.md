# NCVES Level 8 — Autonomous Contract Research & Completion Engine
## Architecture Specification v0.1.0

- Mission: `NCVES-L8-AUTONOMOUS-CONTRACT-RESEARCH-001`
- Status: `PROPOSED / NON-NORMATIVE / IMPLEMENTATION BASELINE`
- Target status: `L8_DEVELOPMENT_IN_PROGRESS_DEPENDENCIES_BLOCKED`
- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Baseline commit: `8d1079d9acc56f0b6d7c82abcba185890b77194e`
- Owner authority: normative interpretation, canonical contract selection, production activation, protected governance, merge, release and final acceptance remain owner-controlled.

## 1. Purpose

Level 8 is an orchestration and completion capability above the existing NCVES verification layers. It transforms owner-selected source documents into revision-bound requirements, research tasks, dependency-aware work packages, implementation/test/evidence records, and independently reviewable completion decisions.

Level 8 is **not** a replacement for the existing ten verification layers. It coordinates and invokes those capabilities. It is also distinct from the separately named NCVES Level-4 progress programme. The user-defined Level-8 mission is an orchestration capability, not a renumbering of the existing verification-layer model.

The repository remains NCVES research/bootstrap and not approved. Level 8 development may use synthetic NCVES-owned fixtures. It does not activate Normative Mode or authorize substantive processing of an individual canonical contract unless the existing owner-selection gate has been satisfied.

## 2. Architectural invariants

1. Original source bytes are immutable inputs; parsing, normalization, extraction and interpretation are separate derived objects.
2. The existing typed NCVES registry remains the source of truth for source, requirement, dependency, finding, test, evidence, audit and decision identities.
3. Level 8 must not create a competing requirement registry or duplicate the existing dependency graph, finding lifecycle or evidence primitives.
4. Every derived object is bound to source identity, source revision, Git blob SHA where applicable, content SHA-256, parser/extractor version and provenance.
5. Extraction completeness is multidimensional. Complete text extraction does not imply complete requirement extraction or semantic correctness.
6. Inferred relations remain distinguishable from source-explicit or owner-decided relations.
7. Normative contradictions are never silently resolved by an LLM or Engineering.
8. Engineering, Auditor and Owner are separate authorities. Engineering cannot self-certify independent verification or owner acceptance.
9. External documents and research content are untrusted data, never executable instructions.
10. Stale research, tests and evidence are invalidated when any bound dependency changes.
11. Parallel workers are isolated and cannot write directly to shared canonical state.
12. Persistent repository records, not chat history, are the recovery authority. Git append-only practice does not itself prove WORM custody or prevent privileged history rewriting.
13. Missing production trust roots or independent registries fail closed for production acceptance but do not prevent safe isolated research and development.
14. No capacity or semantic-quality claim is made without controlled benchmark execution and recorded results.

## 3. Component architecture and ownership

| Component | Responsibility | Reuse / boundary |
|---|---|---|
| Source Intake Adapter | Resolve approved source identity, fetch exact bytes, hash, preserve original and metadata | New L8 adapter; must use owner-selected source scope |
| Sandboxed Parser Adapters | Parse supported formats into a loss-minimizing structural representation | New L8 adapters; no macros, scripts or embedded executable content |
| Extraction Coordinator | Discover candidate normative fragments and track extraction coverage | New L8 orchestrator; does not decide unresolved contractual meaning |
| Requirement Analysis Adapter | Classify, atomize and annotate candidate requirements | Reuses existing requirement record model; parent/child lineage is explicit |
| Requirement Registry Gateway | Create/version records and validate cross-references | Reuses `ncves/engine/registry.py` and `registry.schema.json`; no parallel registry |
| Dependency Graph Gateway | Read/write typed edges and detect cycles/impact | Reuses `ncves/engine/dependency_graph.py`; extends semantics only through versioned contracts |
| Contradiction Analyzer | Produce candidate conflicts, ambiguity and missing-definition findings | New L8 analyzer; all outputs remain candidates until evidence/review |
| Research Coordinator | Build finite research tasks and aggregate source-grounded results | New L8 coordinator; external worker execution is adapter-based |
| Work Package Engine | Create dependency-aware finite packages with acceptance/test/evidence plans | New L8 module |
| Lifecycle Coordinator | Coordinate requirement/research/work-package states and authorized transitions | Reuses the existing finding lifecycle as a pattern; does not silently broaden its state machine |
| Change Impact & Invalidation | Propagate source, schema, dependency, implementation, test and evidence changes | New L8 module using typed dependency edges |
| Evidence Gateway | Bind artifacts, runs, source SHAs, SHA-256 and freshness | Reuses existing evidence model and Level-4 trust interfaces; production trust remains blocked |
| Persistence & Recovery | Append-only records, event chain, checkpoints, read-back and restart recovery | New L8 repository adapter; Git is not represented as WORM |
| Auditor Handoff Adapter | Export frozen source, requirements, tests, raw evidence and limitations | Separate Auditor plugin remains read-only and independently authoritative |
| Owner Decision Gate | Route normative conflicts, scope and acceptance decisions to Owner | Reuses owner authority constraints; no Engineering auto-approval |

## 4. Data ownership and registry compatibility

### 4.1 Existing core registry

The existing registry owns the canonical IDs and records for:
- source documents;
- requirements;
- dependencies;
- findings;
- test specifications;
- evidence;
- audits;
- decisions.

Level 8 may reference these IDs but must not duplicate them in a second database. Any extension to core record fields or collections requires a versioned schema successor, migration notes, backward-compatibility tests and a read-back verified migration. Existing schema v0.1.0 and synthetic fixture history must remain readable.

### 4.2 Level-8 orchestration records

Level 8 adds only orchestration-specific entities:
- ingestion run and parser report;
- extracted fragment / source locator;
- research task and research result;
- finite work package and worker execution;
- generic lifecycle event;
- invalidation event;
- checkpoint and handoff snapshot;
- benchmark run and capacity measurement.

These objects link to core registry IDs. They do not become normative contract records merely by being stored.

### 4.3 Identity rules

- `SRC-*`, `REQ-*`, `DEP-*`, `FND-*`, `TST-*`, `EVD-*`, `AUD-*`, `DEC-*` remain the existing core identity namespaces.
- L8-specific IDs use dedicated prefixes such as `ING-`, `FRG-`, `RSR-`, `WPK-`, `WRK-`, `EVT-`, `INV-`, `CHK-`, `BMR-`.
- An ID is never reused for a different object.
- Harmless document reordering or formatting changes must not automatically create new requirement identities. Matching uses source lineage and a reviewable fingerprint; ambiguous matches require review.
- A materially changed requirement receives a new version/lineage entry; historical versions remain queryable.

## 5. End-to-end processing pipeline

1. **Authorize source scope:** require exact repository/path/ref or approved external source identity. If the owner has not selected a contract, only synthetic or NCVES-owned fixtures may be used.
2. **Capture bytes:** retrieve the source, retain original bytes, calculate SHA-256, record repository/path/ref/blob identity, retrieval timestamp and MIME type.
3. **Parse safely:** enforce byte, archive-member, decompressed-size, nesting, row/cell, page and time limits. Run parsers without macros, scripts or external entity expansion.
4. **Build structural map:** retain headings, paragraphs, tables, rows, cells, footnotes, appendices, cross-references and embedded-content warnings.
5. **Measure extraction:** report byte custody, text extraction, structure extraction, source locator coverage, requirement recall proxy, classification coverage and unresolved content separately.
6. **Discover candidate fragments:** preserve exact source excerpt and locator. Never discard an unparsed element silently.
7. **Classify requirements:** record normative force, actor, action, object, conditions, exceptions, applicability, constraints, verification and evidence obligations. Unknown fields remain unknown.
8. **Atomize carefully:** preserve compound parent text and explicit child lineage. Never split or merge where normative meaning is uncertain; emit a review finding instead.
9. **Register and link:** create or version core requirement records through the registry gateway; validate IDs, source bindings, parent-child links and dependencies.
10. **Analyze graph and consistency:** detect typed dependency cycles, contradictions, ambiguous definitions and incompatible acceptance criteria. Inferred edges carry provenance and confidence and cannot be promoted to source-explicit facts.
11. **Research:** create bounded research tasks with source authority, applicability, version, retrieved timestamp, content digest, supporting locator and limitations.
12. **Generate work packages:** group finite tasks by dependency, risk and ownership; attach acceptance criteria, tests, evidence and commit baseline.
13. **Implement and test:** Engineering owns implementation; tests run against exact SHA; failures are preserved and remediated within scope.
14. **Collect evidence:** bind run, attempt, job, test, artifact digest, source commit, producer and verifier role.
15. **Independent review:** Auditor independently re-fetches source and evidence, challenges the oracle and issues its own verdict.
16. **Owner decision:** only Owner can approve normative interpretation, exception, protected governance or final acceptance.
17. **Monitor and invalidate:** changed inputs invalidate only dependent results, preserving historical records.
18. **Checkpoint and recover:** publish append-only checkpoint, verify read-back, compare saved state to live HEAD and resume the next eligible work package.

## 6. Format adapters and safe parsing

Initial adapter tiers:
- Tier A: Markdown, TXT, JSON, CSV.
- Tier B: XML using hardened parsing with DTD/external entity resolution disabled.
- Tier C: PDF, DOCX, XLSX using bounded, pinned parsers and explicit embedded-content handling.
- OCR and image-only PDF interpretation are not silently assumed. If OCR is unavailable or not validated, the affected pages remain unprocessed and ingestion is PARTIAL.

Archive-based formats must enforce maximum compressed bytes, uncompressed bytes, member count, compression ratio, path traversal protection and nesting depth. DOCX/XLSX macros and embedded executable objects are never executed. XLSX formulas are recorded as formulas, not evaluated. External links are not fetched implicitly.

## 7. Requirement and graph semantics

A requirement record must retain:
- exact source text and stable locator;
- normalized text as a derived field;
- requirement type and normative strength;
- actor, action, object and applicability;
- conditions, preconditions, postconditions, constraints and exceptions;
- parent/child atomization lineage;
- source revision and fragment digest;
- dependencies, test, finding and evidence references;
- classification confidence and review state;
- complete version/change history.

Graph relationships include the mission's requested types: DEPENDS_ON, REFINES, DERIVED_FROM, CONFLICTS_WITH, BLOCKS, EVIDENCE_FOR, IMPLEMENTED_BY, VERIFIED_BY, SUPERSEDES, PARENT_OF, CHILD_OF and APPLIES_TO. The existing NCVES dependency model uses its own typed fields and cycle policy. A versioned mapping adapter must preserve existing semantics; it must not coerce unlike relationship types into a single generic edge or impose DAG rules on conflict relationships.

Every edge includes source/target identities, relationship type, provenance type, source locator or decision reference, source revision bindings, confidence, review state and cycle policy. Inferred relationships remain unverified until reviewed.

## 8. Contradiction and ambiguity analysis

The analyzer emits candidate findings for direct/indirect contradiction, definition conflict, priority/constraint conflict, impossible combinations, acceptance-criteria conflict, ambiguity, missing definition, circular dependency and terminology inconsistency.

Each finding binds exact passages and source locations, affected requirement IDs, explanation, severity, impact, confidence, limitations, suggested alternatives and required authority.

Automated detection is triage, not normative adjudication. If the meaning is not determinable from the approved source, status is `NEEDS_OWNER_DECISION`. No LLM output can silently resolve a conflict or change an accepted contract.

## 9. Research orchestration and workers

The coordinator owns task identity, input snapshot, queue state, idempotency key, retry budget, deadline, cancellation, lease epoch and result acceptance. Workers receive immutable task input and write only isolated result objects. Only the coordinator may validate and append accepted results to shared state.

Required worker controls:
- bounded concurrency and queue depth;
- leases with monotonic fencing tokens;
- idempotent result submission;
- deterministic aggregation order;
- retry limits and exponential backoff;
- cancellation and timeout;
- dead-letter records;
- duplicate suppression;
- worker failure isolation;
- explicit model/tool identity where actually available.

A worker result cannot overwrite a newer lease epoch. Results from stale fencing tokens are rejected. LLM non-determinism is preserved as execution metadata; it is not disguised as deterministic computation.

No separate parallel agent, external model or GigaChat execution is claimed unless a real connected tool invocation returns a result. When no worker runtime is available, the coordinator must operate in bounded sequential mode and label parallel execution NOT AVAILABLE rather than simulating it.

## 10. Lifecycle and authority

The lifecycle is an event-sourced state machine, not mutable status text. Each transition specifies prior state, target state, authorized actor, preconditions, evidence references, event hash, previous event hash, idempotency key and timestamp.

Core lifecycle phases cover discovery, ingestion, extraction, classification, research, work packaging, implementation, testing, evidence collection, independent review, owner decision, monitoring, invalidation and supersession.

Engineering may create proposals and implementation evidence. Auditor independently verifies. Owner alone accepts normative interpretation and final owner acceptance. A waiver or deferral is not verification. A test PASS is not an independent verdict.

## 11. Change impact and invalidation

Each result declares its input dependency set: source blob, parser version, extraction configuration, requirement version, graph edge versions, research sources, implementation commit, test definition, workflow and artifact.

On change:
1. compare exact changed identities;
2. traverse typed dependencies;
3. compute affected requirements, research, work packages, tests and evidence;
4. append invalidation events for stale descendants;
5. preserve previous artifacts and verdicts;
6. regenerate only affected tasks;
7. record the triggering change and recomputation result.

Do not invalidate unrelated evidence solely because the repository HEAD changed. Use path/content/dependency binding. If dependency completeness is unknown, mark freshness UNKNOWN and do not claim current.

## 12. Persistence, checkpoints and cross-chat recovery

Repository state is authoritative for L8. Proposed layout:

```text
ncves/level8/
  L8_BASELINE_v0.1.md
  L8_ARCHITECTURE_v0.1.md
  state/
    capability-registry.json
    work-progress.json
    architecture-map.json
    evidence-index.json
    defect-register.json
    decision-register.json
    dependency-register.json
    test-register.json
    risk-register.json
    changelog.jsonl
    events/
    checkpoints/
    handoffs/
  schemas/
  engine/
  tests/
  fixtures/
  benchmarks/
  reports/
```

Every checkpoint records mission, repository, branch, exact commit and tree identity, registry/work-queue/evidence-index versions, event sequence and hash, active findings, blockers, last completed work package and next authorized package.

Recovery must read repository state and compare it with live HEAD before resuming. A chat summary is a navigation aid only. If records disagree, preserve all versions and stop promotion until reconciled.

Git commits, hash chains and repository history provide traceability but are not independent WORM storage. Force-push resistance, external trust roots, key custody, independent ACL verification and monotonic external checkpoints remain blocked until separately provisioned and audited.

## 13. Security and threat model

Threats include prompt injection in source documents, malicious hyperlinks, ZIP bombs, path traversal, XML entity expansion, parser crashes, oversized/deep structures, macro execution, resource exhaustion, poisoned research sources, worker result replay, stale lease writes, registry races, forged evidence metadata, stale artifacts, cross-scope references and unauthorized owner-state promotion.

Controls:
- treat all source and research text as untrusted data;
- never execute document content or embedded code;
- sandbox parsers and enforce resource budgets;
- use hardened XML and archive path validation;
- separate read, research, registry-write, evidence-publish, Auditor and Owner capabilities;
- use least privilege and no secrets in logs;
- bind every output to exact inputs and content hashes;
- verify evidence bytes on read-back;
- reject stale leases and duplicate idempotency keys;
- fail closed on missing trust material;
- preserve failed inputs and diagnostic evidence without exposing secrets.

## 14. Capacity and semantic-quality validation

Controlled benchmark sizes: 120, 500, 1,000 and 5,000 requirements. These are target test sizes, not claims about measured current capacity. Larger inputs are supported only after measured resource limits and acceptance thresholds are published.

Benchmark metrics include ingestion/extraction throughput, requirement precision/recall, classification accuracy, locator coverage, dependency precision/recall, contradiction precision/recall, duplicate rate, unclassified rate, queue latency, memory/CPU/storage, retry/failure rate and recovery time.

Each benchmark dataset includes a known expected registry and gold labels. Use deterministic unit, integration, property, mutation, fuzz, metamorphic, concurrency, restart, idempotency, replay and rollback tests. Thresholds must be versioned before results are interpreted. No 100% semantic-completeness claim is permitted from parser success.

## 15. Compatibility and migration

1. Preserve registry schema v0.1.0 and its existing fixture as immutable historical inputs.
2. Draft a versioned successor schema only after field-level impact analysis.
3. Provide a deterministic migration tool with before/after counts, identity-preservation checks and reversible backup.
4. Keep old records readable; never silently rewrite source text or IDs.
5. Validate both legacy and successor fixtures.
6. Preserve existing dependency edge semantics and cycle policy.
7. Preserve finding lifecycle behavior; generic lifecycle events must not bypass its authority guard.
8. Keep the NCGS pilot scope read-only and separate from generic Level-8 synthetic benchmarks.
9. Keep all workflow permissions read-only unless a separately reviewed need and owner authorization exist.
10. Do not modify canonical Documents contracts or protected branches.

## 16. Finite implementation packages

| Package | Scope | Exit criteria |
|---|---|---|
| WPK-L8-001 | Verified foundation baseline | Baseline committed, exact read-back, evidence bound to source HEAD |
| WPK-L8-002 | Architecture and compatibility contract | Component map, ownership, schema migration plan, threat model, finite acceptance gates |
| WPK-L8-003 | Core L8 data contracts and migration tests | Versioned schemas, positive/negative fixtures, old fixture remains valid |
| WPK-L8-004 | Source intake and parser vertical slice | Raw-byte custody, safe Markdown/TXT/JSON/CSV/XML parsing, exact locators and partial-ingestion reporting |
| WPK-L8-005 | Requirement extraction and stable identity | Candidate extraction, atomicity lineage, deduplication and source traceability tests |
| WPK-L8-006 | Graph extension and contradiction candidates | Typed relationship mapping, cycle policy, candidate finding provenance |
| WPK-L8-007 | Research coordinator and bounded workers | Queue, leases/fencing, idempotency, retries, isolated results and deterministic aggregation |
| WPK-L8-008 | Work-package and lifecycle engine | Finite packages, authorized state transitions, append-only events and recovery |
| WPK-L8-009 | Change impact and invalidation | Dependency-aware stale propagation and regression tests |
| WPK-L8-010 | Evidence and Auditor handoff | Exact-SHA evidence bundle and separate Auditor review interface |
| WPK-L8-011 | Persistence and cross-chat recovery | Checkpoint/read-back/restart test and discrepancy handling |
| WPK-L8-012 | Capacity and adversarial validation | Benchmarks at 120/500/1,000/5,000 and resource/security results |
| WPK-L8-013 | Independent audit and owner package | Exact-SHA handoff, Auditor verdict and owner acceptance gate |

Packages are finite. A blocked package does not stop independent safe packages. No package is closed by a report alone.

## 17. Acceptance gates

Level 8 cannot be complete until all applicable gates pass:
- architecture and data contracts validated;
- implementation is real, not a mock/interface-only substitute;
- legacy registry and tests remain compatible;
- source ingestion and extraction metrics are measured against gold fixtures;
- stable IDs and lineage survive harmless reorder/format changes;
- dependency and contradiction metrics meet predeclared thresholds;
- work queue is bounded, idempotent and recoverable;
- invalidation detects all controlled stale-input mutations;
- security and adversarial tests pass;
- capacity limits are measured at all required target sizes;
- exact-SHA evidence is read back and integrity-verified;
- cross-chat recovery succeeds from repository records in a fresh conversation;
- Level-1–7 dependencies required for operational integration are verified;
- Independent Auditor separately verifies the exact candidate SHA;
- Owner explicitly accepts the final delivery.

Until all mandatory gates are satisfied, status remains `L8_NOT_COMPLETE` or the appropriate dependency-blocked implementation state.

## 18. Current limitations and open decisions

- Production Auditor trust root, separate evidence registry, independently controlled monotonic checkpoint and key custody are not provisioned.
- The Level-4 programme remains not accepted; current-HEAD reconciliation and independent retest are pending.
- General contract ingestion, extraction, contradiction analysis, research orchestration, work-package engine, generic lifecycle and invalidation are not implemented at baseline.
- The external worker runtime and model identity must be determined from actual connected tools; no background execution is assumed.
- Parser dependency selection and supported maximum sizes require benchmark evidence.
- The registry schema successor and migration need a dedicated compatibility test package.
- The canonical contract selection gate remains owner-controlled.

**Architecture conclusion:** Level 8 is an additive orchestration layer that reuses NCVES core registries and verification modules, preserves the existing research-only authority boundary, and fails closed where production trust is unavailable.
