# NAGAPLAS Contract Governance Standard (NCGS)

**Contract ID:** NAGAPLAS-CGF-001  
**Short name:** NCGS  
**Revision:** 0.3.2  
**Document class:** Contract Governance / Meta-Contract  
**Applies to:** All NAGAPLAS product, architecture, engineering, interface, data, security, verification, delivery and lifecycle contracts  
**Repository location:** `contracts/NCGS/`

> **Normative-effect notice.** The current lifecycle and approval state of this contract MUST be determined exclusively from its validated metadata sidecar and append-only lifecycle-event records. This Markdown file MUST NOT carry a mutable current lifecycle or approval status. If the required external records are absent, invalid or unverifiable, approval and activation MUST NOT be inferred.

## 0. Document control

### 0.1 Purpose of this document

NCGS establishes the governance system for all NAGAPLAS contracts. It defines how contracts are identified, classified, authored, sourced, related, reviewed, approved, changed, verified, superseded and archived.

NCGS governs the **contract system**, not the detailed behavior of every product feature. It must not duplicate or silently replace the requirements of product, architecture, subsystem, function, geometry, interface, data, security or verification contracts.

### 0.2 Governing rule

Every normative NAGAPLAS requirement MUST have:
1. one stable requirement identifier;
2. one authoritative source or an explicitly recorded owner decision;
3. a defined scope and applicability;
4. an identified owning contract;
5. traceability to dependent requirements and, where verifiable, tests or other evidence;
6. a known lifecycle and approval state.

A requirement without sufficient source, scope or acceptance meaning MUST be marked `UNDERSPECIFIED`, `UNKNOWN` or `CONFLICTED`. It MUST NOT be completed by guesswork.

### 0.3 Contract-system objective

The objective is a coherent, distributed set of small-enough, independently reviewable contracts that collectively define the product and its engineering obligations. Document count is not a quality metric. A contract is split when doing so creates a meaningful ownership, interface, lifecycle, risk, verification or change boundary.

## 1. Scope

### 1.1 In scope

NCGS applies to:
- the NAGAPLAS product-level contract and the F001–F120 function registry;
- product and capability contracts;
- roadmap-stage and work-package contracts;
- architecture and architecture-decision records when they carry normative decisions;
- subsystem and component contracts;
- per-function contracts;
- geometry, topology, numerical and computational contracts;
- API, ABI, JNI, AI Copilot ↔ C++20 Core and other interface contracts;
- project-file, serialization, persistence, migration, recovery and interchange contracts;
- security, privacy, intellectual-property, licensing and provenance contracts;
- verification, test-oracle, quality, performance and reliability contracts;
- build, release, delivery and compatibility contracts;
- cross-cutting constraints that apply to multiple contract families.

It applies to documents stored in the `Documents` repository and to normative contract artifacts stored in other authorized NAGAPLAS repositories. The authoritative location of each artifact MUST be recorded in the contract index.

### 1.2 Out of scope

NCGS does not:
- decide product features or priorities on behalf of the owner;
- replace the canonical roadmap or function registry;
- prescribe a particular implementation unless an approved technical contract does so;
- grant permission to modify protected branches, merge, release, deploy or change credentials;
- convert a proposal, draft, audit report, test plan or generated document into an approved contract;
- prove that implementation conforms merely because the documentation exists.

## 2. Normative language

The terms **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **MAY** and **OPTIONAL** are to be interpreted as requirement-strength keywords.

- MUST / MUST NOT: mandatory for conformance.
- SHOULD / SHOULD NOT: expected default; deviation requires a recorded rationale and impact assessment.
- MAY / OPTIONAL: permitted choice, not a requirement.

A contract MUST identify whether a statement is normative, informative, an assumption, a hypothesis, an example or an unresolved issue. Informative text MUST NOT silently become a normative requirement.

## 3. Core governance principles

### CG-01 — Distributed ownership

Each contract MUST have one bounded subject, one accountable owner role and explicit interfaces to neighboring contracts. Separate folders do not imply separate authority domains unless the contract index says so.

### CG-02 — Single authoritative requirement

A normative requirement MUST have one canonical home. Other documents MAY quote a short extract for context but MUST link to the owning requirement ID and revision. Duplicated normative copies are prohibited unless generated from a canonical source and identified as generated.

### CG-03 — No silent invention

Missing or ambiguous source material MUST remain visible as `UNKNOWN`, `UNDERSPECIFIED` or `CONFLICTED`. An author MUST NOT fabricate behavior, thresholds, dependencies, legal conclusions, test outcomes or owner approval to make a document appear complete.

### CG-04 — Explicit authority

A document's authority comes from its approved status, scope and recorded approval, not its filename, length, commit date, author confidence or presence in Git.

### CG-05 — Separation of decisions

The following are distinct decisions and MUST be recorded separately:
1. approval of contract text;
2. authorization to implement the contract;
3. verification that implementation conforms;
4. integration and delivery verification;
5. owner acceptance of the delivered result.

None implies another.

### CG-06 — Evidence over assertion

`VERIFIED`, `PASS`, `CONFORMANT` and equivalent claims MUST be supported by retained evidence tied to exact source, implementation and test identities. A proposed test is not an executed test. A timeout is not a pass. An absent log is not evidence of success.

### CG-07 — Change impact is transitive

A change to an approved requirement MUST trigger impact analysis across all linked child contracts, interfaces, tests, evidence, implementation components, data formats and delivery artifacts. A local document edit MUST NOT be treated as isolated until the graph has been checked.

### CG-08 — Preserve history

Approved and superseded revisions, decisions, exceptions, review findings and evidence references MUST remain traceable. Corrections are new records or revisions; historical evidence MUST NOT be silently overwritten.

### CG-09 — Product integrity

Contracts MUST preserve accepted NAGAPLAS architectural boundaries and project-wide invariants. In particular, a lower-level contract MUST NOT create a second source of truth for canonical project geometry or domain state where an approved architecture contract assigns that authority to C++20 Core.

### CG-10 — Proportionality

Create a separate contract when the subject has a distinct owner, interface, risk, lifecycle, verification regime or change cadence. Otherwise keep related requirements together. More documents do not automatically mean a better system.

## 4. Terms and definitions

| Term | Definition |
|---|---|
| Contract | A controlled normative artifact defining obligations, boundaries, interfaces, constraints and acceptance conditions for a declared scope. |
| Meta-contract | A contract governing the lifecycle and relationships of other contracts. NCGS is the NAGAPLAS meta-contract. |
| Contract family | A classification grouping contracts by subject, such as product, interface or verification. |
| Parent contract | A contract that establishes requirements or boundaries refined by one or more child contracts. |
| Child contract | A contract that refines an explicitly identified parent requirement without silently changing it. |
| Cross-cutting contract | A contract whose requirements apply across multiple domains or levels, such as security or numerical policy. |
| Requirement | A uniquely identified, testable or otherwise assessable obligation. |
| Source artifact | The original file, decision, standard, registry or other evidence from which a requirement is derived. |
| Baseline | A specifically identified revision set used as the controlled reference for work or review. |
| Evidence | A retained artifact that supports a claim, such as a test log, proof, schema validation report or review record. |
| Deviation | An approved, bounded departure from a requirement, with rationale, owner, impact and expiry/review condition. |
| Waiver | A formal decision not to satisfy a requirement within a stated scope and period. |
| Conflict | Two or more applicable requirements or decisions that cannot all be satisfied as written. |
| Implementation authorization | An explicit permission to implement a specified approved contract scope. |

## 5. Contract-system architecture

### 5.1 Two independent dimensions

The contract index MUST classify each contract along two dimensions:

**A. Subject family**
- `GOVERNANCE`
- `PRODUCT`
- `ROADMAP_STAGE`
- `ARCHITECTURE`
- `SUBSYSTEM`
- `FUNCTION`
- `GEOMETRY_NUMERICAL`
- `INTERFACE_PROTOCOL`
- `DATA_PERSISTENCE`
- `SECURITY_PRIVACY_IP`
- `VERIFICATION_QUALITY`
- `PERFORMANCE_RELIABILITY`
- `BUILD_RELEASE_DELIVERY`
- `CROSS_CUTTING`

**B. Refinement level**
- `L0_GOVERNANCE`: rules for the contract system;
- `L1_PRODUCT`: product outcomes and global product requirements;
- `L2_ARCHITECTURE_OR_STAGE`: architecture boundaries or stage exit conditions;
- `L3_SUBSYSTEM_OR_INTERFACE`: subsystem responsibilities and interoperation;
- `L4_FUNCTION_OR_COMPONENT`: detailed behavior of a feature or component;
- `L5_VERIFICATION`: executable or assessable conformance obligations.

These dimensions MUST NOT be confused. For example, a security contract can be cross-cutting at L1–L4; a geometry contract can be a domain-specific L3 or L4 contract.

### 5.2 Recommended hierarchy

The default relationship is:

1. **NCGS / L0:** governs contract identity, authority, lifecycle and traceability.
2. **Product contract / L1:** defines product outcomes, product-wide invariants and capability boundaries.
3. **Architecture and stage contracts / L2:** define system decomposition, architecture constraints and stage entry/exit conditions.
4. **Subsystem and interface contracts / L3:** define ownership, APIs, data exchange and subsystem obligations.
5. **Function and component contracts / L4:** define detailed behavior, inputs, outputs, state transitions and failure semantics.
6. **Verification contracts / L5:** define the evidence required to demonstrate conformance.

This is a relationship model, not an automatic priority ladder. Cross-cutting contracts can constrain several levels simultaneously. A child contract cannot overrule its parent merely because it is more detailed.

### 5.3 Existing contract families

The following are known contract areas and MUST be registered with their actual revision and status:
- `NAGAPLAS-PRODUCT-120`: F001–F120 product requirements baseline.
- `NAGAPLAS-AI-INTEROP-001`: AI Copilot & C++20 Core Interop Protocol, source version 1.2.0 with review wrapper.
- `NAGAPLAS-SEC-001`: Security & IP Protection / SHIELD.
- `ADR-006`: architecture decision contract and its controlled revision history.

Their current approval state MUST be read from the live artifact and approval record. NCGS does not retroactively approve, reject, rewrite or supersede them.

## 6. Contract relationships and dependency semantics

Every inter-contract relationship MUST use one of the following typed relations:

| Relation | Meaning | Required control |
|---|---|---|
| `GOVERNS` | Governance standard applies to a contract | Scope and applicable clauses |
| `DERIVES_FROM` | Requirement is derived from a source or parent requirement | Source ID, exact revision and rationale |
| `REFINES` | Child adds detail without changing parent meaning | Parent requirement IDs and refinement proof |
| `CONSTRAINS` | One contract imposes a boundary on another | Exact constrained scope and resolution rule |
| `IMPLEMENTS` | Implementation artifact claims to realize a contract | Commit/build identity and traceability |
| `VERIFIES` | Test or proof checks a requirement | Test ID, oracle, inputs and evidence |
| `INTERFACES_WITH` | Two contracts define connected sides of an interface | Both owners, schema/version and compatibility |
| `SUPERSEDES` | A new approved revision replaces an older one | Explicit replacement scope and migration |
| `CONFLICTS_WITH` | Requirements cannot currently be reconciled | Conflict record and affected scope |
| `INFORMS` | Non-normative source provides context | Must not be treated as authority |

The generic word `Depends On` MUST NOT be used as the sole normative relationship type. Where dependencies affect implementation order, they MUST be classified as:
- `HARD_PREREQUISITE`
- `API_OR_DATA_CONTRACT`
- `RUNTIME_DEPENDENCY`
- `INTEGRATION_DEPENDENCY`
- `VERIFICATION_DEPENDENCY`
- `OPTIONAL_RELATIONSHIP`

A dependency edge MUST identify source, target, type, rationale, owner, version and exit condition. Cycles MUST be detected and recorded. A cycle is not automatically a defect, but it MUST NOT be hidden by arbitrary topological sorting. The responsible owners MUST provide either a valid staged/bootstrap strategy or a justified declaration that the relation is not a strict prerequisite.

## 7. Authority, precedence and conflict resolution

### 7.1 Authority is scoped, not merely hierarchical

No universal document ordering can resolve every conflict. Authority MUST be evaluated by:
1. explicit owner decisions and approvals that apply to the exact subject and scope;
2. the canonical registry for stable identities and names;
3. the approved contract that owns the specific requirement;
4. approved parent contracts for requirements that the child is refining;
5. approved architecture and interface contracts for their declared boundaries;
6. roadmap artifacts for sequencing and work selection, not for silently redefining product behavior;
7. implementation, tests and audit reports as evidence of actual state, not as automatic sources of normative requirements;
8. external standards and law within their actual applicability, with legal interpretation reserved for qualified review where required.

NCGS controls the process and document system. It does not outrank a product contract on product semantics merely because it is the meta-contract.

### 7.2 Conflict procedure

When a conflict is detected:
1. assign a unique `CONFLICT-ID`;
2. quote the exact conflicting requirement IDs and revisions;
3. record the affected product, subsystem, interfaces, tests and implementation;
4. classify severity: `BLOCKING`, `MAJOR`, `MINOR` or `INFORMATIONAL`;
5. identify the decision owner and required evidence;
6. mark the affected requirements `CONFLICTED`;
7. block implementation or release of the affected scope when the conflict can change correctness, safety, security, data integrity, compatibility or acceptance;
8. record the explicit resolution, rationale, approver, date and affected revisions;
9. update all impacted contracts and traceability links.

A lower-level contract MUST NOT resolve a parent conflict by unilateral reinterpretation. An auditor or assistant MAY recommend a resolution but MUST NOT impersonate the owner or mark the conflict owner-resolved.

### 7.3 No silent precedence by recency or specificity

A newer timestamp, later commit, narrower scope, longer explanation or more detailed algorithm does not automatically override an approved requirement. Supersession requires an explicit approved change record.

## 8. Contract lifecycle and state model

### 8.1 Contract document states

Each contract MUST have exactly one current lifecycle state:

| State | Meaning |
|---|---|
| `DRAFT` | Work in progress; incomplete and not authoritative. |
| `PROPOSED` | Complete enough for formal review; not approved. |
| `IN_REVIEW` | Review is active; comments and findings are being resolved. |
| `APPROVED` | Owner has explicitly approved this exact revision. |
| `ACTIVE` | Approved revision is the current normative baseline for its scope. |
| `SUPERSEDED` | Replaced by a specified later approved revision; retained for history. |
| `WITHDRAWN` | Withdrawn by an authorized owner; reason and impact recorded. |
| `REJECTED` | Owner rejected this proposal; retained with rationale. |

A draft or proposal MUST NOT be cited as an approved normative baseline. `APPROVED` and `ACTIVE` MUST be supported by a recorded owner decision tied to the exact revision or content hash.

### 8.2 Separate execution and evidence states

Contract lifecycle MUST NOT be used to represent implementation progress. Track these dimensions separately:

- Implementation: `NOT_AUTHORIZED`, `NOT_STARTED`, `IN_PROGRESS`, `IMPLEMENTED`, `BLOCKED`.
- Verification: `NOT_PLANNED`, `PLANNED`, `NOT_EXECUTED`, `IN_PROGRESS`, `PASS`, `FAIL`, `INCONCLUSIVE`, `NOT_APPLICABLE`.
- Integration: `NOT_ASSESSED`, `NOT_INTEGRATED`, `IN_PROGRESS`, `INTEGRATED`, `BLOCKED`.
- Delivery: `NOT_DELIVERED`, `DELIVERED`, `REJECTED`.
- Owner acceptance: `PENDING`, `ACCEPTED`, `REJECTED`.

These states are not interchangeable. In particular:
- contract approval does not authorize implementation;
- implementation does not prove verification;
- verification does not prove integration;
- delivery does not prove acceptance;
- silence does not mean approval or acceptance.

### 8.3 Mandatory lifecycle gates

The standard lifecycle is:

`DRAFT → PROPOSED → IN_REVIEW → APPROVED → ACTIVE → SUPERSEDED/WITHDRAWN`

A transition MAY be rejected or returned to an earlier working state, but prior review and approval events MUST remain in history. The approval record MUST identify the exact revision, approving owner, decision timestamp and scope.

## 9. Required contract structure

Every contract MUST contain, or explicitly mark as not applicable with rationale, the following sections:

1. Document control: stable ID, title, revision, status, owner, reviewers, dates and canonical location.
2. Purpose and scope: included and excluded behavior, affected systems and users.
3. Normative language and definitions.
4. Authority and source provenance: exact source file, version, commit/blob/hash or stable external citation.
5. Assumptions and preconditions.
6. Requirements: unique IDs, normative strength, rationale, applicability and acceptance condition.
7. Interfaces and ownership: inputs, outputs, data types, units, coordinate frames, state ownership and side effects.
8. Invariants and postconditions.
9. Failure semantics: errors, rejection behavior, rollback, recovery and observability.
10. Dependencies and typed relationships.
11. Security, privacy, IP and licensing implications.
12. Compatibility, migration and versioning.
13. Verification strategy: test cases, proofs, independent oracles, fixtures and evidence expectations.
14. Acceptance criteria and exit gates.
15. Open issues, conflicts, deviations and risks.
16. Change history and approval record.

A contract MUST NOT claim completeness while required sections remain unaddressed. It MAY be proposed with explicit gaps if those gaps are visible and do not make the review misleading.

## 10. Requirement quality and identifiers

### 10.1 Stable identifiers

Each requirement MUST receive a stable ID that does not change when its wording is edited. Recommended pattern:

`<CONTRACT-ID>-<SECTION>-<NNN>`

Examples:
- `NAGAPLAS-CGF-001-LIF-001`
- `NAGAPLAS-PRODUCT-120-F022-REQ-003`
- `NAGAPLAS-AI-INTEROP-001-WRITE-REQ-004`

Deleted or withdrawn IDs MUST NOT be reused. A replacement requirement MUST link to the superseded ID.

### 10.2 Requirement quality

A requirement SHOULD be:
- atomic and unambiguous;
- necessary and scoped;
- feasible and internally consistent;
- verifiable by a named method;
- measurable where numeric behavior is involved;
- explicit about input domain, units, coordinate system, precision and edge cases where relevant;
- explicit about failure behavior and state mutation;
- traceable to a source or owner decision.

Avoid subjective words such as “fast”, “robust”, “secure”, “intuitive” or “precise” unless the contract defines how they are assessed.

### 10.3 Requirement status

Use one status per requirement:
- `PROPOSED`
- `APPROVED`
- `UNDERSPECIFIED`
- `UNKNOWN`
- `CONFLICTED`
- `DEPRECATED`
- `WITHDRAWN`

A requirement can be approved while its implementation remains unverified. Requirement status and implementation status MUST be separate fields.

## 11. Traceability and contract index

### 11.1 Required traceability chain

For every in-scope normative requirement, maintain the applicable chain:

`SOURCE / OWNER DECISION → REQUIREMENT → CONTRACT → IMPLEMENTATION → TEST / PROOF → EVIDENCE → INTEGRATION → DELIVERY → OWNER ACCEPTANCE`

Not every requirement requires executable code. For legal, governance or architectural requirements, the verification method MAY be review, inspection, formal analysis or other suitable evidence. The method and rationale MUST be explicit.

### 11.2 Contract index

The repository MUST maintain a contract index with, at minimum:
- contract ID and title;
- subject family and refinement level;
- current revision and lifecycle state;
- owner and approver;
- canonical repository/path and exact revision identity;
- parent and child contract links;
- typed inter-contract relationships;
- implementation authorization state;
- verification, integration, delivery and acceptance states;
- open conflicts, deviations and unresolved blockers.

The index is a navigation and status artifact. It MUST NOT duplicate full normative text. Where generated from metadata, its source and generation method MUST be declared.

### 11.3 Bidirectional traceability

A parent contract MUST identify its child contracts and their coverage. Each child MUST identify the parent requirements it refines. A test MUST identify the requirement it verifies, and each verifiable requirement MUST identify its planned or executed verification method.

Unmapped requirements and orphan tests MUST be reported. A missing link MUST NOT be filled by guessing.

## 12. Verification, evidence and independent review

### 12.1 Evidence requirements

Evidence MUST be:
- tied to exact contract revision and, where relevant, source commit/build SHA;
- reproducible or independently inspectable;
- retained at a stable location;
- explicit about tool/version, inputs, environment and result;
- distinguishable from a plan, claim, screenshot or summary.

For executable tests, retain command, exit code, stdout, stderr, test identity, source SHA and environment. For mathematical claims, retain definitions, assumptions, domain, proof or counterexample analysis, and independent oracle results where appropriate.

### 12.2 Evidence states

Use:
- `PLANNED`: verification method defined, not run;
- `NOT_EXECUTED`: no run occurred;
- `PASS`: acceptance condition passed with complete evidence;
- `FAIL`: acceptance condition failed;
- `INCONCLUSIVE`: run did not establish pass or fail;
- `BLOCKED`: required source, permission, tool or environment unavailable;
- `NOT_APPLICABLE`: justified as outside scope.

Timeout, crash, missing output, partial run or unavailable oracle MUST NOT be reported as `PASS`.

### 12.3 Review roles

Where risk or complexity warrants it, review MUST include:
- domain/contract author review;
- architecture/interface review;
- verification/evidence review;
- security/IP review;
- independent review by a reviewer not responsible for the original claim.

The review record MUST distinguish findings, recommendations, owner decisions and verified corrections. An independent reviewer does not become the owner of the contract.

## 13. Change control and impact analysis

Every change to an approved contract MUST create a change record containing:
1. change ID and requester;
2. affected contract and requirement IDs;
3. reason and source evidence;
4. before/after semantic description;
5. compatibility and migration impact;
6. affected parent/child contracts and interfaces;
7. affected implementation, tests, proofs, datasets and release artifacts;
8. required reviewers;
9. approval decision and exact revision;
10. verification and rollout requirements.

A change MUST NOT be considered complete until its transitive impact set has been inspected. If downstream artifacts cannot yet be updated, record them as `AT_RISK` or `BLOCKED`; do not imply consistency.

### 13.1 Breaking changes

A change is breaking if it alters an approved externally observable behavior, interface, data interpretation, invariant, acceptance criterion, compatibility guarantee or security boundary.

Breaking changes require:
- a new major revision;
- explicit migration/deprecation strategy;
- affected consumer inventory;
- regression and compatibility tests;
- owner approval before activation.

### 13.2 Emergency changes

An emergency deviation MAY be used only to contain an immediate safety, security, data-integrity or release-blocking risk. It MUST have an owner, narrow scope, rationale, expiry/review date and retrospective review. Emergency handling MUST NOT become a routine path for bypassing review.

## 14. Versioning and baseline management

### 14.1 Version format

Use `MAJOR.MINOR.PATCH`:
- MAJOR: incompatible normative change, scope/authority change or breaking interface/acceptance change;
- MINOR: backward-compatible normative additions or refinements;
- PATCH: editorial correction or clarification that demonstrably does not change normative meaning.

If an editorial change could alter interpretation, it is not PATCH-only.

### 14.2 Pre-approval revisions

Revisions below `1.0.0` are pre-approval proposals unless an explicit owner decision states otherwise. They MUST NOT be treated as active product obligations.

### 14.3 Immutable baselines

A baseline MUST identify:
- exact contract IDs and revisions;
- repository and branch/tag/commit SHA;
- source artifact identities;
- approved exceptions and conflicts;
- associated test/evidence baseline.

A branch name alone is not an immutable baseline.

## 15. Repository organization and naming

Each contract MUST have its own directory. Recommended structure:

```text
contracts/
  README.md
  NCGS/
    README.md
    NCGS_Contract_Governance_Standard_Rev0.1.md
    templates/
      CONTRACT_TEMPLATE_Rev0.1.md
    schemas/
      contract-record.schema.json
    records/
      approvals/
      changes/
      conflicts/
      deviations/
  <CONTRACT-FAMILY>/
    README.md
    <CONTRACT-ID>_<ShortTitle>_Rev<version>.md
    sources/
    schemas/
    tests/
    evidence/
    records/
```

Rules:
- one contract family or independently governed contract per folder;
- immutable source snapshots belong under `sources/`;
- schemas belong under `schemas/`;
- test specifications and fixtures belong under `tests/`;
- actual verification outputs belong under `evidence/`;
- approvals, changes, conflicts and deviations belong under `records/`;
- do not place secrets, private credentials or restricted personal data in the repository;
- generated documents MUST identify their source and generator/version;
- old approved revisions MUST remain retrievable and clearly marked superseded.

The actual layout MAY be simplified for small contracts, but source, normative document and evidence MUST remain distinguishable.

## 16. Security, privacy, intellectual property and provenance

All contracts MUST comply with applicable approved security/IP policies, including SEC-001 SHIELD when active for the relevant scope.

Every source-derived requirement or implementation reference MUST preserve provenance. Unknown code, specification, dataset or document provenance MUST be marked `IP-UNRESOLVED` and quarantined from protected release paths until resolved under the applicable policy.

Contracts MUST NOT instruct contributors or AI systems to copy protected implementations, remove notices, bypass licenses or disguise provenance. Lawfully licensed dependencies remain possible subject to documented license and notice compliance.

Secrets MUST NOT be embedded in contracts, examples, schemas, logs or evidence bundles. Privacy-sensitive information MUST be minimized and handled under the applicable data policy.

## 17. Exceptions, deviations and waivers

A deviation or waiver MUST identify:
- unique ID;
- exact requirement and scope;
- reason and supporting evidence;
- risk and impact;
- compensating controls;
- accountable owner and approver;
- start date and expiry/review date;
- affected implementation, tests and release baselines;
- closure condition.

A waiver MUST be narrow and time-bounded. It MUST NOT silently rewrite the original requirement. Expired waivers MUST be treated as unresolved nonconformance until renewed or closed.

No waiver may authorize infringement, concealment of provenance, credential exposure or violation of applicable law.

## 18. Roles and decision rights

| Role | Responsibility | Authority boundary |
|---|---|---|
| Product owner | Product scope, priority, product acceptance | Approves owner-controlled requirements and product decisions |
| Contract owner | Completeness and maintenance of a contract | Authors and proposes; cannot self-approve where independent approval is required |
| System architect | Architecture coherence and boundaries | Recommends/approves within delegated architecture authority |
| Domain specialist | Technical correctness in domain | Provides analysis and domain review |
| Verification owner | Test design, oracle quality and evidence | Reports evidence; cannot convert missing evidence into PASS |
| Security/IP reviewer | Security, licensing and provenance review | Raises blockers and recommendations within assigned scope |
| Independent auditor | Challenges requirements and evidence | Does not approve owner decisions or alter requirements unilaterally |
| Engineering agent/AI | Drafting, analysis, implementation when authorized | No owner approval, acceptance, merge or release authority unless separately delegated |
| Owner | Final project authority | Approves controlled requirements, authorizes implementation and accepts delivered outcomes |

The repository MUST record actual delegated authority. A role title alone does not establish permission.

## 19. Compliance and acceptance criteria for NCGS

NCGS itself may be considered conformant only when all mandatory criteria below have evidence:

| ID | Acceptance criterion | Required evidence | Initial status |
|---|---|---|---|
| NCGS-AC-001 | Every contract has a unique stable ID and revision | Contract index/schema validation | NOT EXECUTED |
| NCGS-AC-002 | Every contract has one current lifecycle state and separate execution/evidence states | Metadata validation | NOT EXECUTED |
| NCGS-AC-003 | Every approved requirement has a source/owner decision and owning contract | Traceability audit | NOT EXECUTED |
| NCGS-AC-004 | Parent/child links are bidirectional | Graph consistency test | NOT EXECUTED |
| NCGS-AC-005 | Typed relationships and dependencies are used; untyped dependency ambiguity is visible | Contract graph validation | NOT EXECUTED |
| NCGS-AC-006 | Conflicts are recorded and affected scope is blocked when material | Conflict workflow test | NOT EXECUTED |
| NCGS-AC-007 | Approval, implementation authorization, verification and owner acceptance are separate | Lifecycle state-machine tests | NOT EXECUTED |
| NCGS-AC-008 | Version changes preserve history and include impact analysis | Change-control review | NOT EXECUTED |
| NCGS-AC-009 | Verification claims bind to exact evidence and source identity | Evidence provenance audit | NOT EXECUTED |
| NCGS-AC-010 | Repository structure separates normative text, sources, schemas, tests and evidence | Repository inspection | NOT EXECUTED |
| NCGS-AC-011 | No existing contract is retroactively approved by NCGS publication | Status and approval audit | NOT EXECUTED |
| NCGS-AC-012 | Contract exceptions are scoped, approved, time-bounded and traceable | Deviation workflow test | NOT EXECUTED |
| NCGS-AC-013 | AI/automation cannot self-approve requirements, claim owner acceptance or bypass change gates | Role/authorization tests | NOT EXECUTED |
| NCGS-AC-014 | The contract registry schema validates representative valid and invalid records | JSON Schema Draft 2020-12 validation | NOT EXECUTED |
| NCGS-AC-015 | A sample end-to-end traceability chain can be followed from source to owner acceptance without invented links | Demonstration audit | NOT EXECUTED |

A table containing `NOT EXECUTED` is a test plan, not evidence of conformance. NCGS MUST remain `PROPOSED` until owner approval. Approval MUST NOT be inferred from a PR, commit or assistant statement.

## 20. Initial adoption plan

Adoption MUST be incremental and must not silently change existing contract status.

1. Owner reviews and approves or rejects NCGS Rev0.1.
2. Establish the contract index and assign accountable owners.
3. Register existing contracts with their actual revision, source and lifecycle state.
4. Record conflicts, unknowns and missing provenance without reconstructing them.
5. Apply the contract template to new contracts.
6. Migrate existing contracts only through controlled revisions and impact analysis.
7. Add schema validation and graph/traceability checks to documentation CI when the repository has an approved CI workflow.
8. Begin enforcement for new contracts; migrate legacy documents by risk and priority.
9. Review NCGS after the first real contract lifecycle has exercised its rules.

No migration step may mark a contract approved, implementation authorized, verified or accepted without the corresponding evidence and decision.

## 21. Open issues at Rev0.1

The following remain explicit:
- The complete canonical NAGAPLAS contract inventory has not yet been established.
- The current canonical roadmap and all of its stage/axis mappings require live source verification before index entries can be finalized.
- Existing ADR-006, SEC-001, Product F001–F120 and AI Interop artifacts have different revisions and approval states; no global approval is implied.
- The exact owner/delegate matrix for architecture, security and subsystem approvals remains to be recorded.
- Automated contract-index generation and graph validation have not been implemented or tested.
- NCGS conformance acceptance criteria have not been executed.
- Legal review of applicable statutory requirements is outside this document and has not been performed.

These issues do not prevent review of this proposal, but they prevent claims of complete operational adoption.

## 22. Approval record

| Field | Value |
|---|---|
| Proposed revision | 0.1.0 |
| Proposed status | PROPOSED / NOT OWNER-APPROVED |
| Authoring state | Drafted for owner review |
| Independent review | NOT CONDUCTED |
| Schema validation | NOT EXECUTED |
| Workflow/state-machine tests | NOT EXECUTED |
| Owner approval | PENDING |
| Implementation authorization | NOT GRANTED |
| Effective date | NONE |

An approval record MUST identify the approving owner, exact revision, approval timestamp and any conditions. Until then, this document is a proposal.

## 23. Change history

| Revision | Date | Change | Status |
|---|---|---|---|
| 0.1.0 | 2026-12-13 | Initial governance proposal defining contract taxonomy, authority, lifecycle, traceability, evidence, change control and repository organization | PROPOSED |

---

**End of NAGAPLAS Contract Governance Standard (NCGS), Rev0.2.0.**


---

## 24. Rev0.2.0 normative amendment register

**Amendment precedence.** This section is part of NCGS Rev0.2.0. It preserves Rev0.1 wording for historical traceability while amending it. The clauses below are normative replacements or additions to the corresponding Rev0.1 sections. Where an amendment conflicts with the retained Rev0.1 text, this Rev0.2 amendment controls. The original Rev0.1 approval record and acceptance statuses remain historical and do not establish approval of Rev0.2.

### 24.1 Amendment to §2: contract language

English is the sole normative language for all NAGAPLAS contracts. Normative requirements, definitions, state names, schemas, identifiers, acceptance criteria and machine-readable values MUST be authored in English.

Translations MAY be prepared for comprehension only. A translation MUST preserve requirement IDs, identifiers, tables, values and cross-references; identify the exact source revision and spec_hash; state that English is normative; and MUST NOT introduce, remove, weaken or reinterpret an obligation. If translations conflict, the English source controls.

### 24.2 Amendment to §6: typed graph and lifecycle integrity

The contract registry is a directed, typed, version-aware graph. Inter-contract relations MUST use one of: GOVERNS, DERIVES_FROM, REFINES, CONSTRAINS, IMPLEMENTS, VERIFIES, INTERFACES_WITH, SUPERSEDES, CONFLICTS_WITH or INFORMS.

Dependency ordering is a separate attribute and MUST use one of: HARD_PREREQUISITE, API_OR_DATA_CONTRACT, RUNTIME_DEPENDENCY, INTEGRATION_DEPENDENCY, VERIFICATION_DEPENDENCY or OPTIONAL_RELATIONSHIP. Each edge MUST identify a stable relation ID, source/target contract and requirement, target revision, owner, rationale and exit condition. The generic phrase "Depends On" MUST NOT be a machine-readable edge type.

A graph validator MUST detect dangling references, duplicate relation IDs, non-reciprocal parent/child links where reciprocity is required, supersession cycles and unresolved normative dependencies. Only HARD_PREREQUISITE edges MUST form a directed acyclic graph within a release baseline. Other relation cycles are not automatically defects. Hard-prerequisite cycles MUST be reported as strongly connected components and resolved by changing edge semantics or recording an owner-approved bootstrap strategy. Arbitrary topological sorting MUST NOT conceal a cycle.

A lifecycle change MUST trigger impact analysis for every incoming normative edge:
- WITHDRAWN creates a BLOCKING dependency conflict for each active dependent, except non-normative INFORMS links.
- SUPERSEDED creates a BLOCKING conflict for each active dependent not explicitly migrated to a compatible successor.
- DEPRECATED creates a migration-required conflict; it becomes BLOCKING immediately if no approved migration path exists and otherwise no later than the sunset date.
- A successor never automatically migrates dependent contracts.

The validator MUST NOT silently rewrite dependent lifecycle states. It MUST create linked conflict records, mark affected requirements at risk/conflicted and block activation or release while a BLOCKING conflict remains open. Conflict events are append-only.

### 24.3 Amendment to §8: lifecycle state machine

Add lifecycle state DEPRECATED. It means the contract remains identifiable but is scheduled for replacement or withdrawal by a declared sunset date.

The authoritative lifecycle history MUST be an append-only sequence of immutable transition-event records. A mutable lifecycle_state MAY be maintained as a generated projection but MUST NOT be the sole source of truth. Every event binds contract_id, revision, spec_hash, sequence, event type, actor, timestamp, decision/evidence references, previous_event_hash and event_hash.

The following transition table supersedes the general lifecycle description in Rev0.1:

| From | Event | Required guard | To |
|---|---|---|---|
| DRAFT | submit_for_review | Required sections complete; unresolved fields explicitly marked; spec_hash computed | PROPOSED |
| PROPOSED | start_review | Reviewers assigned; scope and contract-specific SLA recorded | IN_REVIEW |
| IN_REVIEW | approve | Authorized owner decision; zero open BLOCKING conflicts; required reviews complete; exact spec_hash matches; AI attestation satisfied where applicable | APPROVED |
| IN_REVIEW | reject | Authorized owner decision and rationale | REJECTED |
| IN_REVIEW | return_for_revision | Review finding identifies required changes; review record retained | DRAFT |
| IN_REVIEW | escalate_timeout | Contract-specific review SLA exceeded without owner decision | IN_REVIEW |
| REJECTED | reopen_for_revision | Authorized decision; new revision; rejection history retained | DRAFT |
| APPROVED | activate | Valid baseline manifest; zero BLOCKING conflicts; hard prerequisites ACTIVE or covered by approved bootstrap | ACTIVE |
| APPROVED | withdraw | Authorized owner decision and impact record | WITHDRAWN |
| ACTIVE | deprecate | Notice, reason, successor/migration path, owner and sunset date | DEPRECATED |
| ACTIVE | supersede | Compatible successor APPROVED and activated in controlled baseline; migration record | SUPERSEDED |
| ACTIVE | withdraw | Authorized owner decision; graph impact evaluated | WITHDRAWN |
| DEPRECATED | reinstate | Before sunset; owner decision; compatibility and graph checks pass | ACTIVE |
| DEPRECATED | supersede | Compatible successor ACTIVE; dependent migrations recorded | SUPERSEDED |
| DEPRECATED | withdraw | Authorized owner decision; graph impact evaluated | WITHDRAWN |
| DRAFT / PROPOSED / IN_REVIEW / REJECTED | withdraw | Authorized owner decision and reason | WITHDRAWN |

escalate_timeout is an escalation event, not an approval or rejection. It MUST NOT change state, approve by silence or extend the SLA automatically. It records the breached SLA, escalation target, timestamp and next owner action. Review SLA duration and escalation cadence are contract-specific; NCGS defines no universal duration.

SUPERSEDED and WITHDRAWN are terminal. REJECTED may be reopened only through reopen_for_revision. DEPRECATED is non-terminal until superseded, withdrawn or reinstated. Any transition out of SUPERSEDED/WITHDRAWN, direct transition from DRAFT/PROPOSED/REJECTED to APPROVED/ACTIVE, automatic approval on timeout, or transition without valid actor authority, event-chain integrity and matching spec_hash is forbidden. Failed transitions MUST NOT mutate the current state.

### 24.4 Amendment to §11: metadata and deterministic hashing

Every contract MUST have a sibling machine-readable metadata record named <CONTRACT-ID>.meta.json conforming to schemas/contract-record.schema.json. JSON is the canonical metadata format for Rev0.2; YAML is not an alternative canonical source. The contract index MUST be generated deterministically from metadata and validated transition/evidence records. Hand-maintained duplicate entries are prohibited.

The normative Markdown document and mutable governance metadata MUST have separate identities:
- spec_hash: SHA-256 of the normative Markdown file after the canonicalization algorithm below.
- meta_hash: SHA-256 of canonical JSON metadata after removing the meta_hash property from the hash input.
- Git blob/commit SHA: repository identity; it MUST NOT substitute for spec_hash or meta_hash.

The normative Markdown MUST NOT contain mutable lifecycle state, approval state or generated timestamps. Those belong in metadata and append-only records. Lifecycle transitions MUST NOT alter spec_hash. A normative text or revision change creates a new controlled revision and spec_hash.

For spec_hash: require UTF-8 without BOM; reject invalid UTF-8; normalize CRLF and bare CR line endings to LF; preserve every other code point and distinction, including trailing spaces, indentation, blank lines, tabs, code fences and Unicode normalization form; encode as UTF-8 and compute SHA-256. Trimming trailing whitespace, collapsing blank lines and Unicode normalization are prohibited because they can change Markdown semantics.

For meta_hash and event hashes, use RFC 8785 JSON Canonicalization Scheme (JCS) over UTF-8 JSON. Reject duplicate keys, non-finite numbers, invalid Unicode and values not representable by JCS. For meta_hash omit only meta_hash. For event_hash omit only event_hash and retain previous_event_hash. Implementations MUST pass RFC 8785 test vectors.

Every evidence bundle binds to (contract_id, contract_revision, spec_hash, requirement_id). Evidence for another spec_hash MUST NOT satisfy the current revision unless a recorded impact assessment explicitly establishes continued applicability. Lifecycle-only metadata changes do not invalidate evidence; normative changes do.

### 24.5 Amendment to §12: evidence bundle and revocation

Every evidence item MUST be an immutable record conforming to schemas/evidence-bundle.schema.json. It binds evidence_id, contract_id, contract_revision, spec_hash, requirement_id, evidence type, method, result, actor, creation time, source identity and at least one immutable artifact reference.

For AUTOMATED_TEST evidence, command, environment, exit_code, stdout reference and stderr reference are REQUIRED. PASS requires exit_code == 0; stdout/stderr MUST be retained even when empty, using explicit empty-log artifacts or hashes. Exit code zero is necessary but not sufficient to establish correctness. The validator MUST verify artifact hashes and source identity, not merely field presence.

For non-test evidence, execution fields are not required. A formal proof may cite its immutable proof artifact; an audit may cite its review record. No universal execution-log requirement applies to every evidence type.

Evidence bundles are immutable. Corrections create a new evidence ID and link to the replaced record. Revocation uses a separate append-only record conforming to schemas/revocation-record.schema.json.

When evidence is revoked, preserve historical result and bytes; mark it REVOKED in the derived registry; recompute requirement verification from remaining valid evidence; if none is sufficient, set current verification to UNVERIFIED; and block approval, activation, release or acceptance gates depending on it until replacement evidence is accepted. Revocation does not rewrite a historical PASS as FAIL.

When a delegation is revoked, actions at/after effective_from under it are rejected. Retroactive revocation states the reason and interval; affected decisions are re-evaluated by the authorized owner. Revocation does not decide the substantive outcome. A revocation record MUST identify target, reason, issuer, effective_from, retroactive scope, supporting evidence and affected records. It MUST NOT delete or rewrite the target.

### 24.6 Amendment to §14: baseline and revision identity

Normative text changes require a new revision and spec_hash. Metadata-only changes update meta_hash but MUST NOT change spec_hash. Lifecycle state is derived from append-only events; metadata is a validated projection, not independent authority. A new revision identifies its predecessor and change classification. No revision overwrites earlier bytes or evidence.

A baseline manifest MUST be deterministic and machine-readable. It records the registry snapshot, all registered contract IDs/revisions/states, active normative set, unresolved conflicts, dependency graph status, spec_hash/meta_hash values and event-chain heads. It distinguishes ACTIVE from PROPOSED, IN_REVIEW, APPROVED-but-not-ACTIVE, DEPRECATED, SUPERSEDED and WITHDRAWN. Inventory inclusion does not imply approval.

For deterministic serialization, the contracts array MUST be sorted by contract_id and then revision using Unicode code-point order. active_normative_set and unresolved_conflicts MUST be sorted lexicographically and MUST contain no duplicates. registry_snapshot_sha256 MUST be SHA-256 of RFC 8785 JCS bytes for the sorted registry projection containing each contract's contract_id, revision, lifecycle_state, spec_hash, meta_hash and transition_head. manifest_sha256 MUST be SHA-256 of RFC 8785 JCS bytes for the manifest after removing manifest_sha256 and generated_at. The manifest_id remains part of the hash input. These rules make the content digest independent of generation time while retaining the timestamp as manifest metadata.

### 24.7 Amendment to §17: revocation control

Revocation of evidence or delegation MUST use an immutable revocation-record.json. It MUST include revocation ID, target type/ID, reason code/rationale, effective_from, retroactive flag and rationale where applicable, issuer/authority, supporting evidence, affected contracts/requirements/decisions/baselines and replacement reference if available.

A revocation does not delete or rewrite its target. Current validity is recomputed from the original record and all revocations. If issuer authority or authenticity cannot be verified, the revocation remains pending and MUST NOT be silently applied.

### 24.8 Amendment to §18: AI provenance, human attestation and delegation

AI/automation MAY draft specifications, analyze impacts, propose patches, generate candidate evidence, execute deterministic validators and collect tool outputs when authorized.

AI MUST NOT approve contracts or owner decisions; authorize implementation; accept delivery; issue waivers or resolve owner-controlled conflicts; mark evidence PASS without required deterministic execution/review evidence; create/modify/sign human approval, attestation, delegation or transition records; or bypass CI, schema, graph, provenance or change-control gates.

Every AI-generated or materially AI-assisted contract, patch, evidence bundle or review artifact MUST record actor_id, author_type (AI or MIXED), provider/model and exact model version where exposed, prompt_hash of the exact input package without storing secrets, tool_calls[] with tool name/call ID/timestamp/argument hash/result hash/outcome, source identities and generated artifact hash. Missing or invalid provenance MUST fail validation before approval/evidence gates. Missing provenance MUST NOT be reconstructed by guesswork.

A boolean human_reviewed flag is insufficient. AI-authored or materially AI-assisted normative artifacts and evidence MUST have a separate human review-attestation record conforming to schemas/human-review-attestation.schema.json. It binds exact contract ID, revision, spec_hash, artifact hashes and reviewed diff; identifies an authenticated human reviewer, review scope, checklist/results, findings, decision and timestamp. The reviewer attests that the exact identified content was examined.

The validator rejects missing, stale or hash-mismatched attestations; AI/automation reviewers; attestations for another revision/diff; attestations without scope/decision; and self-review where policy requires independence. Human attestation is evidence of review, not owner approval. Approval remains a separate owner decision bound to the exact spec_hash and attestation. Automated self-approval is prohibited.

Every delegated action MUST be supported by an immutable, signed, least-privilege, time-bounded delegation record conforming to schemas/delegation-record.schema.json. It identifies principal, delegate, exact scope, allowed capabilities, constraints, validity interval, issuer, approval record and cryptographic signature verifiable against a trusted key registry. Expired, revoked, out-of-scope or unverifiable delegations MUST be rejected. No delegation may grant AI/automation authority to approve contracts, authorize implementation, accept delivery, issue waivers or resolve owner-controlled conflicts.

### 24.9 Additional NCGS acceptance criteria

The original NCGS-AC-001 through NCGS-AC-015 remain in force. Add the following criteria:

| ID | Acceptance criterion | Required evidence | Initial status |
|---|---|---|---|
| NCGS-AC-016 | Every lifecycle transition is checked against the transition table and append-only event chain | State-machine tests and event-chain evidence | NOT EXECUTED |
| NCGS-AC-017 | spec_hash, meta_hash and event hashes are deterministic across environments | RFC 8785 vectors and cross-platform hash tests | NOT EXECUTED |
| NCGS-AC-018 | A deterministic baseline manifest is generated and validated for the initial approved contract set | Baseline manifest and validator output | NOT EXECUTED |
| NCGS-AC-019 | Revoked evidence no longer satisfies current requirements; historical records remain intact | Evidence-revocation workflow tests | NOT EXECUTED |
| NCGS-AC-020 | Delegations are scope/time checked, cryptographically verified and revocable | Delegation authorization and revocation tests | NOT EXECUTED |
| NCGS-AC-021 | AI artifacts require valid provenance and exact human review attestation before approval | AI provenance and anti-rubber-stamping tests | NOT EXECUTED |
| NCGS-AC-022 | At least two representative pilot contracts pass metadata, graph, lifecycle, evidence and baseline validation | Pilot validation report | NOT EXECUTED |

A NOT EXECUTED entry is a test plan, not evidence. Schema parsing is not conformance, independent review or owner approval.

### 24.10 Initial NCGS bootstrap exception

The initial ratification of NCGS Rev0.2.0 MAY use a one-time exception limited to NCGS-AC-018. The owner MAY approve the exact revision only if AC-001 through AC-017 and AC-019 through AC-022 have independently recorded PASS evidence. AC-018 MUST then be completed within 24 hours of owner approval and is a mandatory gate for APPROVED → ACTIVE.

The bootstrap manifest MUST include NCGS Rev0.2.0's exact spec_hash, approval record and APPROVED event; inventory every known contract with actual revision/state; place only verified ACTIVE contracts in the active normative set; preserve all other states as recorded; and include graph status, conflicts, hashes and event-chain heads. It MUST NOT fabricate an ACTIVE contract.

This removes the circular dependency: the manifest is generated after approval, while activation waits for it. It does not require NCGS to already be ACTIVE.

If AC-018 is not PASS within 24 hours, NCGS remains APPROVED but NOT ACTIVE. No automatic activation or rollback occurs. An extension requires an explicit owner decision, rationale and new deadline. Until activation, NCGS is not an active project baseline. This exception is not reusable for other contracts or later NCGS revisions.

### 24.11 Adoption and operational limitations

Adoption MUST proceed through metadata sidecars, deterministic index generation, schema/hash/state-machine tests, graph validation, evidence/revocation handling, delegation verification, AI attestation validation, at least two pilot contracts, baseline-manifest generation and CI integration. Existing contracts retain their actual lifecycle state and MUST NOT be retroactively approved.

The trusted identity/key registry, signing-key custody/rotation, selected JCS implementation, cross-platform test vectors, production graph validator, revocation service, metadata/index generator, baseline manifest and pilot validation are not established merely by publishing this proposal. Until their evidence exists, they remain NOT EXECUTED or UNKNOWN as applicable.

## 25. Rev0.2.0 approval record

| Field | Value |
|---|---|
| Proposed revision | 0.2.0 |
| Proposed status | PROPOSED / NOT OWNER-APPROVED |
| Independent review | NOT CONDUCTED |
| Schema Draft 2020-12 meta-validation | NOT EXECUTED |
| Fixture and state-machine tests | NOT EXECUTED |
| Canonical hash test vectors | NOT EXECUTED |
| Baseline manifest / bootstrap AC-018 | NOT EXECUTED |
| Pilot contract validation | NOT EXECUTED |
| Owner approval | PENDING |
| Implementation authorization | NOT GRANTED |
| Effective date | NONE |

An approval record MUST identify the approving owner, exact revision, spec_hash, approval timestamp, scope and conditions. Until then, this document is a proposal. Repository presence, commits, pull requests, automated checks or assistant statements do not constitute owner approval.

## 26. Rev0.3.0 amendment — Initial observed contract inventory and tree

### 26.1 Inventory snapshot scope and provenance

This section records the contract artifacts directly observed in every branch returned by the repository branch listing on 2026-12-13. The recursive Git tree responses were complete (`truncated=false`). The inventory is the union of the five observed branch trees below; it is not a claim about unlisted external repositories or uncommitted local files.

| Branch | HEAD commit | Recursive tree SHA | Observed files |
|---|---|---|---:|
| `main` | `58b4bc2b2f5ee63867f4d8f878b17379c7d3b102` | `44264a841254cc29bff06798f0ba7963e992e932` | 1 |
| `docs/sec-001-shield-rename` | `56f46a1e3d428bbbe575bc824da792b6ce16ef07` | `44264a841254cc29bff06798f0ba7963e992e932` | 1 |
| `docs/sec-001-shield-ip-zero-violation` | `df51555670a5e249cae78a6bddcfc61f65683058` | `2e200d3d2d63755a327c28d370760de4585cecd2` | 2 |
| `docs/adr006-main-contract-20261213` | `a78f0b67a4a7e31e9def26714af1fcc52c7db22b` | `8da81c5818c126d9908efb55ec5c9fc2d49600b1` | 10 |
| `contracts/120-functions-and-ai-copilot-20261213` | `5c4d972d85ca7eff667ab4c6aacf24f427d0f8ef` | `8214a9050911d47371d5f9b0b22ae1dfd47a8e4e` | 23 |

The `docs/sec-001-shield-rename` tree is identical to `main`; it contributes no additional contract artifact. Pull requests #2, #3 and #4 were observed as OPEN / DRAFT / NOT MERGED at inventory time. Their contents are branch proposals and are not part of `main` unless and until merged.

This inventory is a controlled observation snapshot, not a generated live registry. It does not imply approval, activation, implementation authorization, verification, integration, delivery or acceptance.

### 26.2 Contract tree

The tree below classifies contract packages by the NCGS subject-family and refinement-level model. Cross-cutting contracts are deliberately shown outside the strict parent-child ladder.

```text
NAGAPLAS CONTRACT SYSTEM
|
+-- L0 GOVERNANCE
|   |
|   +-- NAGAPLAS-CGF-001 — NCGS
|       Rev0.3.0 (this proposal)
|       |-- Rev0.2.0 (previous proposal)
|       |-- Rev0.1.0 (initial proposal)
|       |-- Authoring templates Rev0.1 / Rev0.2
|       |-- 7 JSON Schemas (Draft 2020-12)
|       |-- Schema / structure tests
|       +-- GitHub Actions validation workflow
|
+-- L1 PRODUCT
|   |
|   +-- NAGAPLAS-PRODUCT-120 — F001-F120 Product Requirements
|       Rev0.1.0 (proposal)
|       |-- Machine-readable 120-function JSON baseline
|       +-- Source CSV snapshot
|       |
|       +-- F001-F120 individual child contracts: NOT FOUND
|
+-- L2 ARCHITECTURE / ENGINEERING
|   |
|   +-- ADR-006 — Engineering / Geometry / Topology candidate
|       Rev2.7 (current working entry point in inspected branch)
|       |-- Rev2.6 (preserved prior candidate)
|       |-- Rev2.1 (selected source working copy; non-normative)
|       |-- Source manifest
|       +-- Stage 3 research and proof/test evidence
|
+-- L3 SUBSYSTEM / INTERFACE
|   |
|   +-- NAGAPLAS-AI-INTEROP-001
|       AI Copilot & C++20 Core Interop Protocol
|       Source v1.2.0 + review wrapper Rev0.1.0
|       |-- Preserved source JSON
|       +-- Conformance gaps / acceptance requirements
|
+-- CROSS-CUTTING SECURITY / PRIVACY / IP (L1-L4)
|   |
|   +-- NAGAPLAS-SEC-001 (registry identity listed by NCGS)
|       SEC-001 SHIELD Rev0.5 (latest observed proposal)
|       +-- SEC-001 SHIELD Rev0.4 (earlier proposal, retained)
|
+-- L4 FUNCTION / COMPONENT
|   |
|   +-- No separate function/component contract packages found
|       beyond the F001-F120 parent catalog and its JSON/CSV sources.
|
+-- L5 VERIFICATION
    |
    +-- No standalone L5 verification contract found.
        Existing NCGS tests/schemas and ADR-006 research evidence
        are supporting governance or verification artifacts, not
        independent verification contracts.
```

### 26.3 Observed contract register

The following table registers every distinct contract family found in the five branch trees. Revisions and statuses are copied from the inspected artifacts; no lifecycle state is inferred from branch names or commit recency.

| Contract ID / identity | Subject family | Level | Observed revision(s) | Observed status | Canonical artifact and source ref |
|---|---|---|---|---|---|
| `NAGAPLAS-CGF-001` | GOVERNANCE | L0 | 0.1.0, 0.2.0, 0.3.0 | PROPOSED / NOT OWNER-APPROVED | `contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md`, branch `contracts/120-functions-and-ai-copilot-20261213` |
| `NAGAPLAS-PRODUCT-120` | PRODUCT | L1 | 0.1.0 | PROPOSED / SOURCE-BASED BASELINE / NOT OWNER-APPROVED | `contracts/NAGAPLAS-120-FUNCTIONS/NAGAPLAS_120_Functions_Product_Contract_Rev0.1.md`, PR #4 branch |
| `ADR-006` | ARCHITECTURE | L2 | Rev2.1 source working copy; Rev2.6 candidate; Rev2.7 candidate | NON-NORMATIVE / NOT OWNER-APPROVED / IMPLEMENTATION NOT AUTHORIZED | `contracts/ADR-006/ADR-006_Main_Contract.md`, branch `docs/adr006-main-contract-20261213` |
| `NAGAPLAS-AI-INTEROP-001` | INTERFACE_PROTOCOL | L3 | Source v1.2.0; review wrapper Rev0.1.0 | SOURCE BASELINE PRESERVED / NEEDS REVISION / NOT VERIFIED AS IMPLEMENTED | `contracts/AI-COPILOT-CPP20/AI_Copilot_CPP20_Interop_Protocol_v1.2.0.md`, PR #4 branch |
| `NAGAPLAS-SEC-001` / `SEC-001` | SECURITY_PRIVACY_IP | Cross-cutting L1-L4 | Rev0.4; Rev0.5 | PROPOSED / DRAFT FOR REVIEW | `contracts/SEC-001_SHIELD_Rev0.5.md`, branch `docs/sec-001-shield-ip-zero-violation`; Rev0.4 remains on `main` |

**Identity and metadata gaps requiring controlled correction:**

1. The NCGS §5.3 registry names the security contract `NAGAPLAS-SEC-001`, while the SEC-001 document headers identify it as `SEC-001` and do not yet contain a complete NCGS metadata record. The two labels are treated as one candidate registry identity pending explicit normalization in a controlled SEC-001 revision.
2. ADR-006 is identified by its document title and NCGS §5.3, but its main contract does not yet contain the complete NCGS contract metadata header or sidecar. Do not invent a new prefixed ID without owner confirmation.
3. SEC-001 Rev0.5 is the latest observed proposal, but Rev0.4 is not marked SUPERSEDED. Neither revision is owner-approved; therefore the register does not declare a formally active or approved revision.
4. ADR-006 Rev2.7 is the current working entry point in the inspected branch. Rev2.6 and the Rev2.1 source working copy remain preserved; no revision is promoted to an approved normative baseline.

### 26.4 Contract relationships and hierarchy limits

The following relationships are supported or explicitly bounded by the inspected sources:

| Source | Target | Relationship | Status / constraint |
|---|---|---|---|
| NCGS | All registered contract families | GOVERNS | Proposed scope only; NCGS is not owner-approved or ACTIVE. |
| NAGAPLAS-PRODUCT-120 | F001-F120 registry entries | Declared scope coverage (not an inter-contract edge) | The product contract explicitly binds requirements to canonical F001-F120 IDs; this does not create 120 separate child contract files. |
| NAGAPLAS-PRODUCT-120 | AI Copilot functions F097-F103 and F109 | Candidate REFINES / INTERFACES_WITH | Function scope is stated in the AI source, but exact parent requirement IDs and formal relation records remain to be added. |
| SEC-001 | Applicable product, architecture, interface, data and delivery contracts | Candidate CONSTRAINS | Broad cross-cutting scope is stated in SEC-001; exact per-contract applicability and relation records remain to be registered. |
| ADR-006 | Product / geometry / topology scope | Candidate architecture refinement | Exact parent requirement IDs and function mappings are not established in the inspected ADR-006 contract. Do not invent them. |

All candidate relationships other than those explicitly described as established in source text MUST remain `PROPOSED_RELATIONSHIP` or `OWNER_CONFIRMATION_REQUIRED` until exact requirement IDs, revisions, rationale, owners and exit conditions are recorded. The tree is a classification view, not proof that every parent-child edge has passed graph validation.

### 26.5 Missing contract families and coverage gaps

The following packages were not found in any of the five branch trees inspected:

- separate contracts for individual functions F001-F120;
- roadmap-stage or work-package contracts;
- subsystem/component contracts other than the AI interop protocol wrapper;
- standalone geometry/numerical contracts separate from ADR-006;
- project-file, serialization, persistence, migration and recovery contracts;
- standalone verification, test-oracle or quality contracts;
- performance/reliability contracts;
- build, release, delivery and compatibility contracts.

This is an inventory finding, not a declaration that these subjects are unnecessary. They remain unregistered or not yet authored. The Product Requirements Contract explicitly requires detailed per-function contracts; the absence of those files is therefore a visible coverage gap, not permission to assume that the parent catalog fully specifies all 120 functions.

### 26.6 Supporting artifacts are not separate contracts

The following artifact types are included in the tree for traceability but MUST NOT be counted as independent contracts unless separately registered with their own contract ID and lifecycle:

- NCGS templates, schemas, tests and CI workflow;
- Product F001-F120 JSON and CSV source snapshot;
- AI Interop source JSON;
- ADR-006 source working copy, manifest, prior candidate revisions, research reports and test evidence;
- SEC-001 prior revision snapshots.

Research reports and test evidence may support a contract requirement through `INFORMS` or `VERIFIES` relations. Their existence does not create a normative requirement or prove implementation conformance by itself.

### 26.7 Registry implementation boundary

This Rev0.3.0 tree is an initial observed inventory snapshot embedded in the governance contract. It is **not** the canonical generated contract index required by Rev0.2 §24.2.

The following prerequisites remain open before the generated registry can be called operational:

1. create and validate a metadata sidecar for each registered contract revision using `contract-record.schema.json`;
2. create immutable lifecycle transition events and establish trusted approval/actor records;
3. compute and verify `spec_hash` and `meta_hash` for every registered normative artifact;
4. resolve missing/ambiguous contract IDs and canonical locations;
5. implement deterministic registry generation from metadata and event records;
6. validate typed relationships, target revisions, unresolved conflicts and graph integrity;
7. generate and validate a baseline manifest under the deterministic rules in §24.6.

Until those prerequisites are completed, this appendix is the authoritative *observed inventory snapshot for this revision only*, while the canonical generated registry remains `NOT IMPLEMENTED / NOT VERIFIED`. Do not claim NCGS-AC-001, AC-002, AC-004, AC-005 or AC-018 has passed on the strength of this table.

### 26.8 Required workflow for creating and registering a new contract

A new contract MUST be registered before it is treated as part of the normative contract system:

1. **Check for an existing owner.** Search the current register and repository for an existing contract that already owns the requirement. Extend that contract unless a distinct ownership, interface, risk, lifecycle, verification or change boundary justifies a new one.
2. **Reserve identity.** Assign one stable Contract ID, short name, subject family and refinement level. Check for collisions. Do not infer IDs from folder names.
3. **Declare scope and authority.** Name the accountable owner, source artifacts, exact parent requirement IDs, out-of-scope topics and approval authority.
4. **Create the package.** Create `contracts/<CONTRACT-ID>/` with a normative document, README, immutable source snapshots, schemas, tests, evidence and records as applicable. Start from the current NCGS template.
5. **Write traceable requirements.** Give each requirement a stable ID, normative strength, source, rationale, applicability and verification/acceptance method. Keep unknowns and conflicts explicit.
6. **Register typed relationships.** Use the relation types in §6 and distinguish contract relations from dependency types. Identify exact target revisions and exit conditions. Do not create speculative hard prerequisites.
7. **Create metadata and lifecycle records.** Add a schema-valid metadata sidecar, calculate hashes under §24, and append the initial lifecycle event. Missing identity, provenance or actor data blocks registration as a conformant record.
8. **Validate the package.** Run schema, link, graph, provenance and document-structure checks. Preserve exact commands, exit codes, stdout, stderr and artifact identities.
9. **Review and submit.** Open a Draft PR with source provenance, change-impact analysis, test evidence, unresolved issues and the exact proposed revision.
10. **Obtain owner decision.** Only an explicit owner approval bound to the exact revision and `spec_hash` can move a contract to APPROVED. Implementation authorization, verification, integration, delivery and owner acceptance remain separate decisions.

A PR, commit, generated document, green CI run or assistant statement is not approval. A new contract MUST NOT silently alter an existing contract's requirements or lifecycle state.

## 27. Rev0.3.2 revision identity and external lifecycle record

| Field | Value |
|---|---|
| Revision | 0.3.2 |
| Predecessor revision | 0.3.1 |
| Predecessor source blob | 3d11af10bd26cc26ca5cd3a1fe55aee54f1a9c7c |
| Current lifecycle state | NOT EMBEDDED IN THIS FILE |
| Current approval decision | NOT EMBEDDED IN THIS FILE |
| Metadata record location | contracts/NCGS/NAGAPLAS-CGF-001.meta.json |
| Lifecycle event location | contracts/NCGS/events/ |
| Lifecycle authority | Validated metadata projection plus append-only transition-event chain under §24.3 and §24.4 |

This section is a static pointer, not a lifecycle or approval record. The current state MUST be derived from the exact external records and MUST NOT be copied into this Markdown. If the metadata record or event chain is missing, invalid, stale or unverifiable, the contract MUST NOT be treated as APPROVED or ACTIVE. Historical approval records in prior revision sections are immutable historical snapshots and MUST NOT be edited to reflect current state.

## 28. Rev0.3.1 corrective normative amendments

### 28.1 Clarification to §24.3: initialization and rejected-transition events

The transition-event schema and semantic validator MUST enforce the complete allowed tuple (from_state, event_type, to_state) defined by the §24.3 transition table. A record with any other tuple MUST be rejected before it can enter the authoritative event chain. Schema validation and semantic validation are separate controls; passing JSON Schema does not prove actor authority, conflict status, event-chain integrity or cross-contract guards.

The event types INITIALIZE and TRANSITION_REJECTED have the following semantics:

- INITIALIZE is the first event for a contract lifecycle. It MUST have sequence 1, from_state null, to_state DRAFT and previous_event_hash null. It MUST identify an actor with recorded authority to create the contract record. INITIALIZE creates only the DRAFT lifecycle record; it MUST NOT imply PROPOSED, APPROVED, ACTIVE, implementation authorization or owner acceptance.
- TRANSITION_REJECTED records an attempted transition that failed validation. It MUST be append-only, identify the unchanged current state in both from_state and to_state, include a non-empty reason and link to the previous event hash. It increments the event sequence but MUST NOT mutate the lifecycle-state projection or satisfy any successful transition guard.
- Every successful transition MUST match exactly one row in the transition table. The validator MUST reject unknown event types, illegal source/event/target combinations, invalid sequence/hash linkage and failed authorization or transition guards.
- A failed transition MUST NOT mutate the current lifecycle state. If the attempt is retained as TRANSITION_REJECTED, it is an audit event only and not a lifecycle transition.

### 28.2 Clarification to §24.4: immutable normative identity

The normative Markdown MUST NOT contain a mutable current lifecycle state, approval state, generated timestamp or current decision outcome. A static statement identifying the external metadata/event-record locations is permitted. The current lifecycle/approval state MUST exist only in the validated metadata projection and append-only decision/transition records.

A lifecycle-only change MUST update the external metadata/event records and MUST NOT modify the normative Markdown bytes or spec_hash. A change to normative text MUST create a new controlled revision and a new spec_hash. A stale status field MUST NOT be retained in the Markdown as a substitute for missing external records.

### 28.3 Clarification to §27: approval evidence is external

The current approval record MUST be a separate immutable decision artifact bound to contract_id, exact revision and spec_hash. The transition event that records approval MUST reference that decision artifact. The normative Markdown MUST NOT be edited to change PENDING to APPROVED or to add a mutable current approval timestamp. The absence of a valid external approval decision means no approval is established.

### 28.4 Refinement to NCGS-AC-016

NCGS-AC-016 includes exhaustive validation of the complete state/event/target matrix, initialization semantics, rejected-transition state preservation, required transition guards and append-only event-chain integrity. Positive and negative fixtures MUST cover every defined transition and every forbidden state/event/target combination. The criterion remains NOT EXECUTED until the complete validator and event-chain evidence are retained.

### 28.5 Evidence and implementation boundary

The research candidate schema and independent oracle are supporting research artifacts. Their local test results do not by themselves establish full NCGS-AC-016 conformance. The canonical event-chain verifier, trusted actor/authority registry, event-hash verifier, graph validator and persistent append-only storage remain separate acceptance obligations. No lifecycle state or owner approval is inferred by this amendment.

### 28.6 Revision provenance

Rev0.3.1 is a corrective revision of Rev0.3.0. The predecessor bytes remain preserved in Git history under blob f57473e73ec14195c8fb7b674033590f75fcf404. This amendment removes mutable current status from the normative Markdown, defines the two schema-visible lifecycle event types and requires the complete transition relation to be enforced. It does not approve NCGS or activate the contract.


## 29. Rev0.3.2 corrective normative amendment

### 29.1 Amendment to §9: document control and mutable workflow state

Replace item 1 in §9, "Document control", with:

1. **Document identity:** stable contract ID, title, revision, accountable owner role and canonical location. Current lifecycle state, approval decision, reviewer assignments, current review outcome and generated timestamps MUST be maintained only in validated metadata and append-only records; they MUST NOT be embedded as mutable fields in normative Markdown. Static historical dates MAY be included only when they are immutable properties of that revision and are not represented as a current generated timestamp. Each contract MUST provide a static pointer to the authoritative metadata and lifecycle-record locations.

This amendment reconciles §9 with §24.4 and §28.2. A contract's current lifecycle or approval state MUST NOT be inferred from a status label in its normative Markdown. Missing, invalid or unverifiable external records MUST NOT be replaced by a Markdown status field. Reviewer identities, review assignments, findings and decisions belong in the applicable review/attestation records.

### 29.2 Revision provenance

Rev0.3.2 is a corrective clarification of Rev0.3.1. Its predecessor bytes remain preserved in Git history under blob `3d11af10bd26cc26ca5cd3a1fe55aee54f1a9c7c`. This amendment resolves the conflict between the generic document-control checklist in §9 and the immutable normative identity rules in §24.4 and §28.2. It does not establish an approval decision, activate NCGS or authorize implementation.
