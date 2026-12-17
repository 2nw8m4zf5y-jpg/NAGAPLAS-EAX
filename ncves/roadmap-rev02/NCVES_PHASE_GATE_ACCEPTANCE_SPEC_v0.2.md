# NCVES Rev0.2 Phase/Gate Acceptance Specification v0.2
**Status:** DRAFT / NOT APPROVED. All tests are NOT EXECUTED.

## Universal closure invariant
No phase or Gate may be CLOSED/PASS while any mandatory test is NOT EXECUTED, BLOCKED, UNKNOWN, FAIL, stale or lacks read-back evidence. File existence or a green workflow alone is not acceptance. Evidence binds exact source/target SHAs, fixture, oracle revision, raw output, exit code and read-back identity.

## Fourteen phase execution contracts
### PH-00 — Source recovery and authorization
- **Purpose:** Recover exact source identities, EAX continuity, live refs and bounded authority.
- **Required activities:** Retrieve all nine required documents; verify commit/blob; inspect PR #8/#162/#163; compare branch heads; inspect lifecycle records; record missing items as UNKNOWN.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: all mandatory sources, PR metadata, EAX archive. Outputs: source baseline, evidence intake, recovery log, drift report.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-00`
- **Mapped Gate:** Gate 1
- **PASS criteria:** PASS only if every required source is verified or explicitly blocked with impact; no substituted source; no approval inferred. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Only decisions listed in the owner decision register; no implied approval.

### PH-01 — Identity, scope, authority and namespace
- **Purpose:** Define mandate identity, actors, powers and boundary between roadmap work, research and normative governance.
- **Required activities:** Compare all 20 components and 12 Gates; record collisions; classify reserved owner decisions; version-qualify IDs.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: mandates v1.0/v2.2, NCGS §§1–3/18. Outputs: namespace registry, compatibility matrix, ODR-001 package.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-01`
- **Mapped Gate:** Gate 2
- **PASS criteria:** No bare ID is cross-version identity; no role or mode is activated by inference; owner decisions remain open. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Mandate/scope and any reserved authority decisions remain explicit; do not infer them.

### PH-02 — Source and typed requirement registry
- **Purpose:** Define exact source pins, atomic requirement records and bidirectional lineage.
- **Required activities:** Model source IDs, commit/blob/revision, owner, requirement type and reverse trace; detect duplicates/orphans.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: PH-00/01, NCGS §§4–5/9–11/14/15/26/29. Outputs: source/requirement schemas, clause inventory and lineage rules.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-02`
- **Mapped Gate:** Gate 3
- **PASS criteria:** Every source/requirement has exact locator; duplicates/orphans fail; candidates are not treated as semantic completion. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Mandate/scope and any reserved authority decisions remain explicit; do not infer them.

### PH-03 — Contract taxonomy and dependency graph
- **Purpose:** Represent typed NCGS relations and execution dependency classes.
- **Required activities:** Build typed edge model; detect SCC; classify strict, non-strict, informational, conditional and staged/bootstrap; run DEP-01…03.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: PH-02, NCGS §§5–6/24.2. Outputs: relation schema, graph contract and cycle dispositions.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-03`
- **Mapped Gate:** Gate 3/6
- **PASS criteria:** Strict cycle blocks; staged requires owner-approved plan; non-strict requires source semantics, rationale and authority. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Only decisions listed in the owner decision register; no implied approval.

### PH-04 — Authority, precedence and conflict workflow
- **Purpose:** Prevent silent precedence, self-approval and scope leakage.
- **Required activities:** Define actor/action matrix; model conflict intake, affected-scope block, escalation, owner decision and rejection.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: PH-01/03, NCGS §§7/16–18/24.8. Outputs: authority matrix, conflict workflow, decision schema.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-04`
- **Mapped Gate:** Gate 4
- **PASS criteria:** No recency/specificity precedence; unauthorized actor cannot approve; unresolved material conflict blocks scope. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Mandate/scope and any reserved authority decisions remain explicit; do not infer them.

### PH-05 — Lifecycle, metadata and append-only events
- **Purpose:** Specify document lifecycle separately from implementation/verification/delivery/acceptance.
- **Required activities:** Define transition table, external metadata projection, event schema, sequence/hash chain and invalid-transition behavior.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: PH-02/04, NCGS §§8/14/24.3–24.4/27–29. Outputs: state machine, metadata/event schema and lifecycle locator.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-05`
- **Mapped Gate:** Gate 3/9
- **PASS criteria:** APPROVED/ACTIVE requires exact external metadata and valid event chain; missing records yield UNKNOWN/BLOCKED. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Only decisions listed in the owner decision register; no implied approval.

### PH-06 — Evidence, provenance, freshness, security and revocation
- **Purpose:** Bind claims to source, actor, exact revision, evidence bytes and current applicability.
- **Required activities:** Specify evidence states, digest semantics, freshness invalidation, revoked evidence, delegation and human attestation.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: PH-02/04/05, NCGS §§12/16/17/24.5/24.7/24.8/28.5–28.6. Outputs: evidence schema, provenance/freshness model and threat controls.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-06`
- **Mapped Gate:** Gate 9
- **PASS criteria:** Stale/revoked/unbound evidence cannot satisfy current requirements; human attestation is distinct from AI output. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Only decisions listed in the owner decision register; no implied approval.

### PH-07 — Verification engine and independent oracle
- **Purpose:** Define finite reproducible verification layers and avoid common-mode false confidence.
- **Required activities:** Specify verification inputs/outputs, oracle provenance, independent source resolution, adversarial fixtures and test freeze.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: PH-02…06, test catalog, audit findings, NCGS §§12/19. Outputs: verification model, oracle protocol, Master Test Register.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-07`
- **Mapped Gate:** Gate 7/8
- **PASS criteria:** Critical oracle is independently derived; same parser/fixture generator cannot be sole implementation and oracle. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Only decisions listed in the owner decision register; no implied approval.

### PH-08 — Change control, versioning, baselines and exceptions
- **Purpose:** Make source changes produce explicit transitive impact without overwriting history.
- **Required activities:** Define revision changes, compatibility deltas, exception scopes/expiry/revocation, baseline manifests and impact graph.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: PH-02/05/06, NCGS §§13–14/17/20/23–24.7. Outputs: change-impact model, baseline and exception records.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-08`
- **Mapped Gate:** Gate 4/5
- **PASS criteria:** Source drift creates new baseline; affected evidence becomes stale/at risk until revalidated; no silent rebase. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Only decisions listed in the owner decision register; no implied approval.

### PH-09 — Repository, CI/CD, EAX continuity and recovery
- **Purpose:** Define least-privilege workflows and deterministic recovery for partial operations.
- **Required activities:** Specify branch protections, PR base/head verification, append-only archive, cross-repo reconciliation, crash/retry/recovery.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: PH-00/05/06/08, EAX audits, NCGS §§15/24.4–24.8/26.7–26.8. Outputs: repo/CI policy, EAX continuity and recovery matrix.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-09`
- **Mapped Gate:** Gate 9/10
- **PASS criteria:** Gate 9 remains blocked while F-007/F-008/AUD-TEST-001 open; CI green alone cannot establish persistence. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Only decisions listed in the owner decision register; no implied approval.

### PH-10 — NCGS conformance and cross-contract pilot
- **Purpose:** Semantically adjudicate NCGS duties and define a pilot only within selected mandate authority.
- **Required activities:** Atomize 138 source candidates; review 85 headings, 27 amendment headings, 10 CG principles and 22 ACs; map each duty or justify N/A; verify CG-09/10.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: PH-02…09, ODR-001, exact NCGS blob. Outputs: final clause-to-component trace, AC matrix, pilot proposal if authorized.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-10`
- **Mapped Gate:** Gate 5/6
- **PASS criteria:** No duty is complete by heading presence; unresolved namespace or unauthorized contract scope blocks work. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Only decisions listed in the owner decision register; no implied approval.

### PH-11 — NCGS acceptance and independent review
- **Purpose:** Prepare NCGS acceptance package and determine source-supported AC-018 sequence for exact revision.
- **Required activities:** Review AC-001…022; inspect §24.10 and lifecycle records; obtain independent audit; package owner decision.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: PH-10 trace, AC results, lifecycle records, ODR-002. Outputs: acceptance bundle, audit report, AC-018 decision record.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-11`
- **Mapped Gate:** Gate 11
- **PASS criteria:** §24.10 Rev0.2.0 exception unavailable for Rev0.3.2+; ambiguous normal sequence remains BLOCKED. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Mandate/scope and any reserved authority decisions remain explicit; do not infer them.

### PH-12 — Normative NCVES upgrade
- **Purpose:** Align NCVES only to one exact NCGS revision proven APPROVED and ACTIVE.
- **Required activities:** Verify spec_hash and lifecycle events; calculate compatibility delta; rerun affected tests; invalidate stale evidence; obtain independent audit and owner approval.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: PH-11 package, lifecycle metadata/events, ODR-001/002. Outputs: normative NCVES proposal, migration map and retest evidence.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-12`
- **Mapped Gate:** Gate 12
- **PASS criteria:** No normative effect before separate owner approval; mismatch in approved NCGS revision aborts upgrade. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Mandate/scope and any reserved authority decisions remain explicit; do not infer them.

### PH-13 — Controlled operation and drift governance
- **Purpose:** Operate within accepted scope and monitor drift, authority, evidence and recovery.
- **Required activities:** Monitor source changes, expired/revoked decisions, stale evidence, audit findings and recovery; maintain periodic review.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: approved PH-12 baseline and operational decisions. Outputs: operations register, drift report, incident/recovery log.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-13`
- **Mapped Gate:** Gate 12
- **PASS criteria:** Expired/revoked authority or invalid baseline stops affected operation; history preserved and status reverts to blocked/non-normative. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Only decisions listed in the owner decision register; no implied approval.

## Twelve Gate acceptance contracts
### ROADMAP-GATE-01 — Source Recovery
- **Purpose:** PH-00: All required sources exact and current; missing sources explicitly UNKNOWN/BLOCKED.
- **Entry criteria:** mapped phase outputs read back; source baseline current; predecessor Gates PASS or an authorized typed dependency resolution exists.
- **Required inputs:** Source baseline, EAX intake, PR metadata.
- **Mandatory test:** `NCVES-RM-GATE-01`
- **Acceptance oracle:** Independent re-fetch refs and compare commit/blob; inspect PR base/head.
- **Expected result:** objective source-to-output relationship is demonstrated; evidence is reproducible and independent where critical.
- **PASS criteria:** PASS only if each source is verified or blocked with impact; no substitute source. All mandatory mapped tests must be EXECUTED and PASS.
- **FAIL criteria:** any mandatory test fails, a mapping is inconsistent, invalid evidence is accepted, a forbidden authority transition succeeds, or false PASS is produced.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED, owner decision missing, source unavailable/stale, evidence absent, or independent review incomplete.
- **Evidence package:** exact source and target SHA, test IDs, raw logs, fixture identity, output hashes, read-back and reviewer disposition.
- **Independent audit:** separate Auditor review on exact target SHA with independently resolved sources and oracle.
- **Owner decision:** required wherever authority or scope is reserved to the owner; neither Engineering nor Auditor may substitute.
- **Exit:** PASS only when all mandatory criteria pass; otherwise FAIL or BLOCKED.

### ROADMAP-GATE-02 — System Definition
- **Purpose:** PH-01: Mission, actor, authority and namespace boundaries explicit.
- **Entry criteria:** mapped phase outputs read back; source baseline current; predecessor Gates PASS or an authorized typed dependency resolution exists.
- **Required inputs:** Namespace registry, mandate comparison, owner decisions.
- **Mandatory test:** `NCVES-RM-GATE-02`
- **Acceptance oracle:** Compare actor/action matrix to both exact mandates; run negative authorization fixtures.
- **Expected result:** objective source-to-output relationship is demonstrated; evidence is reproducible and independent where critical.
- **PASS criteria:** No unapproved mandate selection or mode activation; owner decisions remain pending. All mandatory mapped tests must be EXECUTED and PASS.
- **FAIL criteria:** any mandatory test fails, a mapping is inconsistent, invalid evidence is accepted, a forbidden authority transition succeeds, or false PASS is produced.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED, owner decision missing, source unavailable/stale, evidence absent, or independent review incomplete.
- **Evidence package:** exact source and target SHA, test IDs, raw logs, fixture identity, output hashes, read-back and reviewer disposition.
- **Independent audit:** separate Auditor review on exact target SHA with independently resolved sources and oracle.
- **Owner decision:** required wherever authority or scope is reserved to the owner; neither Engineering nor Auditor may substitute.
- **Exit:** PASS only when all mandatory criteria pass; otherwise FAIL or BLOCKED.

### ROADMAP-GATE-03 — Architectural Completeness
- **Purpose:** PH-02/03/05: Every versioned component has I/O, interface, dependency, phase/Gate and completion oracle.
- **Entry criteria:** mapped phase outputs read back; source baseline current; predecessor Gates PASS or an authorized typed dependency resolution exists.
- **Required inputs:** Component specification, graph model and schemas.
- **Mandatory test:** `NCVES-RM-GATE-03`
- **Acceptance oracle:** Bidirectional referential integrity plus independent component/interface review.
- **Expected result:** objective source-to-output relationship is demonstrated; evidence is reproducible and independent where critical.
- **PASS criteria:** No orphan component, missing interface or ambiguous namespace. All mandatory mapped tests must be EXECUTED and PASS.
- **FAIL criteria:** any mandatory test fails, a mapping is inconsistent, invalid evidence is accepted, a forbidden authority transition succeeds, or false PASS is produced.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED, owner decision missing, source unavailable/stale, evidence absent, or independent review incomplete.
- **Evidence package:** exact source and target SHA, test IDs, raw logs, fixture identity, output hashes, read-back and reviewer disposition.
- **Independent audit:** separate Auditor review on exact target SHA with independently resolved sources and oracle.
- **Owner decision:** required wherever authority or scope is reserved to the owner; neither Engineering nor Auditor may substitute.
- **Exit:** PASS only when all mandatory criteria pass; otherwise FAIL or BLOCKED.

### ROADMAP-GATE-04 — Internal Consistency
- **Purpose:** PH-04/08: No contradiction silently resolved or hidden.
- **Entry criteria:** mapped phase outputs read back; source baseline current; predecessor Gates PASS or an authorized typed dependency resolution exists.
- **Required inputs:** Conflict, decision and source-drift registers.
- **Mandatory test:** `NCVES-RM-GATE-04`
- **Acceptance oracle:** Cross-artifact consistency checks and adversarial conflict fixtures.
- **Expected result:** objective source-to-output relationship is demonstrated; evidence is reproducible and independent where critical.
- **PASS criteria:** Contradiction/silent precedence is FAIL; unresolved owner matter is BLOCKED. All mandatory mapped tests must be EXECUTED and PASS.
- **FAIL criteria:** any mandatory test fails, a mapping is inconsistent, invalid evidence is accepted, a forbidden authority transition succeeds, or false PASS is produced.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED, owner decision missing, source unavailable/stale, evidence absent, or independent review incomplete.
- **Evidence package:** exact source and target SHA, test IDs, raw logs, fixture identity, output hashes, read-back and reviewer disposition.
- **Independent audit:** separate Auditor review on exact target SHA with independently resolved sources and oracle.
- **Owner decision:** required wherever authority or scope is reserved to the owner; neither Engineering nor Auditor may substitute.
- **Exit:** PASS only when all mandatory criteria pass; otherwise FAIL or BLOCKED.

### ROADMAP-GATE-05 — NCGS Compatibility
- **Purpose:** PH-10/11/12: Every normative obligation semantically atomized and mapped or justified N/A.
- **Entry criteria:** mapped phase outputs read back; source baseline current; predecessor Gates PASS or an authorized typed dependency resolution exists.
- **Required inputs:** Clause matrix, CG register, AC tests and exact NCGS source.
- **Mandatory test:** `NCVES-RM-GATE-05`
- **Acceptance oracle:** Independent clause-by-clause review of modality, actor, scope, condition, exception, CG-09/10 and amendments.
- **Expected result:** objective source-to-output relationship is demonstrated; evidence is reproducible and independent where critical.
- **PASS criteria:** No row complete merely by heading/line; semantic gaps block PASS. All mandatory mapped tests must be EXECUTED and PASS.
- **FAIL criteria:** any mandatory test fails, a mapping is inconsistent, invalid evidence is accepted, a forbidden authority transition succeeds, or false PASS is produced.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED, owner decision missing, source unavailable/stale, evidence absent, or independent review incomplete.
- **Evidence package:** exact source and target SHA, test IDs, raw logs, fixture identity, output hashes, read-back and reviewer disposition.
- **Independent audit:** separate Auditor review on exact target SHA with independently resolved sources and oracle.
- **Owner decision:** required wherever authority or scope is reserved to the owner; neither Engineering nor Auditor may substitute.
- **Exit:** PASS only when all mandatory criteria pass; otherwise FAIL or BLOCKED.

### ROADMAP-GATE-06 — Cross-Contract Compatibility
- **Purpose:** PH-03/10: Typed relation graph and conflict semantics operate only within authorized scope.
- **Entry criteria:** mapped phase outputs read back; source baseline current; predecessor Gates PASS or an authorized typed dependency resolution exists.
- **Required inputs:** Graph model, cycle tests and owner scope decision.
- **Mandatory test:** `NCVES-RM-GATE-06`
- **Acceptance oracle:** Independent graph oracle tests typed edges, SCCs and conflict propagation.
- **Expected result:** objective source-to-output relationship is demonstrated; evidence is reproducible and independent where critical.
- **PASS criteria:** No contract-level pilot under v2.2 Phase-A restriction without owner authorization. All mandatory mapped tests must be EXECUTED and PASS.
- **FAIL criteria:** any mandatory test fails, a mapping is inconsistent, invalid evidence is accepted, a forbidden authority transition succeeds, or false PASS is produced.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED, owner decision missing, source unavailable/stale, evidence absent, or independent review incomplete.
- **Evidence package:** exact source and target SHA, test IDs, raw logs, fixture identity, output hashes, read-back and reviewer disposition.
- **Independent audit:** separate Auditor review on exact target SHA with independently resolved sources and oracle.
- **Owner decision:** required wherever authority or scope is reserved to the owner; neither Engineering nor Auditor may substitute.
- **Exit:** PASS only when all mandatory criteria pass; otherwise FAIL or BLOCKED.

### ROADMAP-GATE-07 — Verification Design
- **Purpose:** PH-07: Finite reproducible tests and independent oracles cover requirements and Gates.
- **Entry criteria:** mapped phase outputs read back; source baseline current; predecessor Gates PASS or an authorized typed dependency resolution exists.
- **Required inputs:** Master register, fixtures and oracle independence records.
- **Mandatory test:** `NCVES-RM-GATE-07`
- **Acceptance oracle:** Review each test's preconditions, fixture, procedure, expected result and evidence.
- **Expected result:** objective source-to-output relationship is demonstrated; evidence is reproducible and independent where critical.
- **PASS criteria:** No generic test lacking criterion-specific expected behavior. All mandatory mapped tests must be EXECUTED and PASS.
- **FAIL criteria:** any mandatory test fails, a mapping is inconsistent, invalid evidence is accepted, a forbidden authority transition succeeds, or false PASS is produced.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED, owner decision missing, source unavailable/stale, evidence absent, or independent review incomplete.
- **Evidence package:** exact source and target SHA, test IDs, raw logs, fixture identity, output hashes, read-back and reviewer disposition.
- **Independent audit:** separate Auditor review on exact target SHA with independently resolved sources and oracle.
- **Owner decision:** required wherever authority or scope is reserved to the owner; neither Engineering nor Auditor may substitute.
- **Exit:** PASS only when all mandatory criteria pass; otherwise FAIL or BLOCKED.

### ROADMAP-GATE-08 — Independent Auditability
- **Purpose:** PH-07/10/11/12: Auditor can independently obtain and challenge exact sources, fixtures and raw results.
- **Entry criteria:** mapped phase outputs read back; source baseline current; predecessor Gates PASS or an authorized typed dependency resolution exists.
- **Required inputs:** Handoff, target SHA, raw logs and independent source/oracle plan.
- **Mandatory test:** `NCVES-RM-GATE-08`
- **Acceptance oracle:** Auditor independently retrieves sources and reruns high-risk oracles on exact SHA.
- **Expected result:** objective source-to-output relationship is demonstrated; evidence is reproducible and independent where critical.
- **PASS criteria:** Engineering self-review cannot pass Gate. All mandatory mapped tests must be EXECUTED and PASS.
- **FAIL criteria:** any mandatory test fails, a mapping is inconsistent, invalid evidence is accepted, a forbidden authority transition succeeds, or false PASS is produced.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED, owner decision missing, source unavailable/stale, evidence absent, or independent review incomplete.
- **Evidence package:** exact source and target SHA, test IDs, raw logs, fixture identity, output hashes, read-back and reviewer disposition.
- **Independent audit:** separate Auditor review on exact target SHA with independently resolved sources and oracle.
- **Owner decision:** required wherever authority or scope is reserved to the owner; neither Engineering nor Auditor may substitute.
- **Exit:** PASS only when all mandatory criteria pass; otherwise FAIL or BLOCKED.

### ROADMAP-GATE-09 — Evidence Integrity
- **Purpose:** PH-06/09: Provenance, event integrity, persistence, freshness, revocation and EAX continuity proven.
- **Entry criteria:** mapped phase outputs read back; source baseline current; predecessor Gates PASS or an authorized typed dependency resolution exists.
- **Required inputs:** Evidence store, append-only events, EAX archive and recovery results.
- **Mandatory test:** `NCVES-RM-GATE-09`
- **Acceptance oracle:** Independent schema/event-chain oracle, adversarial tamper/retry, external witness and read-back.
- **Expected result:** objective source-to-output relationship is demonstrated; evidence is reproducible and independent where critical.
- **PASS criteria:** F-007/F-008/AUD-TEST-001 open or prior Gate 9 blocked => BLOCKED; CI alone insufficient. All mandatory mapped tests must be EXECUTED and PASS.
- **FAIL criteria:** any mandatory test fails, a mapping is inconsistent, invalid evidence is accepted, a forbidden authority transition succeeds, or false PASS is produced.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED, owner decision missing, source unavailable/stale, evidence absent, or independent review incomplete.
- **Evidence package:** exact source and target SHA, test IDs, raw logs, fixture identity, output hashes, read-back and reviewer disposition.
- **Independent audit:** separate Auditor review on exact target SHA with independently resolved sources and oracle.
- **Owner decision:** required wherever authority or scope is reserved to the owner; neither Engineering nor Auditor may substitute.
- **Exit:** PASS only when all mandatory criteria pass; otherwise FAIL or BLOCKED.

### ROADMAP-GATE-10 — Failure Recovery
- **Purpose:** PH-08/09: Interrupted writes, retries, source drift and partial sync recover deterministically.
- **Entry criteria:** mapped phase outputs read back; source baseline current; predecessor Gates PASS or an authorized typed dependency resolution exists.
- **Required inputs:** Crash/retry fixtures, backup/restore and sync evidence.
- **Mandatory test:** `NCVES-RM-GATE-10`
- **Acceptance oracle:** Independent failure injection at each persistence/sync boundary.
- **Expected result:** objective source-to-output relationship is demonstrated; evidence is reproducible and independent where critical.
- **PASS criteria:** No claim beyond tested failure model; host/power-loss/multi-host remain unverified until run. All mandatory mapped tests must be EXECUTED and PASS.
- **FAIL criteria:** any mandatory test fails, a mapping is inconsistent, invalid evidence is accepted, a forbidden authority transition succeeds, or false PASS is produced.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED, owner decision missing, source unavailable/stale, evidence absent, or independent review incomplete.
- **Evidence package:** exact source and target SHA, test IDs, raw logs, fixture identity, output hashes, read-back and reviewer disposition.
- **Independent audit:** separate Auditor review on exact target SHA with independently resolved sources and oracle.
- **Owner decision:** required wherever authority or scope is reserved to the owner; neither Engineering nor Auditor may substitute.
- **Exit:** PASS only when all mandatory criteria pass; otherwise FAIL or BLOCKED.

### ROADMAP-GATE-11 — Implementation Readiness
- **Purpose:** PH-11: Finite package, test specs, limitations and owner decisions reviewable.
- **Entry criteria:** mapped phase outputs read back; source baseline current; predecessor Gates PASS or an authorized typed dependency resolution exists.
- **Required inputs:** Rev0.2, registers, independent review, source pins and AC-018 disposition.
- **Mandatory test:** `NCVES-RM-GATE-11`
- **Acceptance oracle:** Check criteria A–S against exact files and SHA; reject unexecuted mandatory tests.
- **Expected result:** objective source-to-output relationship is demonstrated; evidence is reproducible and independent where critical.
- **PASS criteria:** Any mandatory test NOT EXECUTED or owner decision missing => BLOCKED. All mandatory mapped tests must be EXECUTED and PASS.
- **FAIL criteria:** any mandatory test fails, a mapping is inconsistent, invalid evidence is accepted, a forbidden authority transition succeeds, or false PASS is produced.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED, owner decision missing, source unavailable/stale, evidence absent, or independent review incomplete.
- **Evidence package:** exact source and target SHA, test IDs, raw logs, fixture identity, output hashes, read-back and reviewer disposition.
- **Independent audit:** separate Auditor review on exact target SHA with independently resolved sources and oracle.
- **Owner decision:** required wherever authority or scope is reserved to the owner; neither Engineering nor Auditor may substitute.
- **Exit:** PASS only when all mandatory criteria pass; otherwise FAIL or BLOCKED.

### ROADMAP-GATE-12 — Owner Review
- **Purpose:** PH-12/13: Owner receives exact audited revision and makes explicit accept/reject decision.
- **Entry criteria:** mapped phase outputs read back; source baseline current; predecessor Gates PASS or an authorized typed dependency resolution exists.
- **Required inputs:** Independent audit, target SHA and decision package.
- **Mandatory test:** `NCVES-RM-GATE-12`
- **Acceptance oracle:** Verify owner decision explicitly names exact revision, SHA and scope.
- **Expected result:** objective source-to-output relationship is demonstrated; evidence is reproducible and independent where critical.
- **PASS criteria:** Silence, PR existence, Engineering recommendation or Auditor verdict cannot pass. All mandatory mapped tests must be EXECUTED and PASS.
- **FAIL criteria:** any mandatory test fails, a mapping is inconsistent, invalid evidence is accepted, a forbidden authority transition succeeds, or false PASS is produced.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED, owner decision missing, source unavailable/stale, evidence absent, or independent review incomplete.
- **Evidence package:** exact source and target SHA, test IDs, raw logs, fixture identity, output hashes, read-back and reviewer disposition.
- **Independent audit:** separate Auditor review on exact target SHA with independently resolved sources and oracle.
- **Owner decision:** required wherever authority or scope is reserved to the owner; neither Engineering nor Auditor may substitute.
- **Exit:** PASS only when all mandatory criteria pass; otherwise FAIL or BLOCKED.

## NCGS §6 dependency-cycle acceptance
| Test | Fixture | Required response | Independent oracle | Status |
|---|---|---|---|---|
| NCVES-RM-DEP-01 | A strict-prerequisite→B and B→A | BLOCKED; report SCC and both edges; never delete or relabel an edge | Independent SCC algorithm and exact expected edge set | NOT EXECUTED |
| NCVES-RM-DEP-02 | Cycle with owner-approved staged/bootstrap sequence | Permit only if stage order, exit conditions and authority are valid; preserve original edge semantics | Independent schedule feasibility and decision validation | NOT EXECUTED |
| NCVES-RM-DEP-03 | Cycle with source-supported non-strict/informational edge and owner decision | Permit only if semantics, rationale, authority and decision verified; keep edge visible | Independent edge-type, source-locator and authority check | NOT EXECUTED |

## Cross-register rules
- NCGS relation types are not the same dimension as execution dependency classes.
- No edge is deleted or retyped solely to create a DAG.
- An owner-justified non-strict relationship cannot waive an actual normative MUST.
- Gate 9 remains BLOCKED until implementation persistence findings are independently resolved.
