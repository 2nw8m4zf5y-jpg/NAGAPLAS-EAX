# NCVES Owner Decisions ODR-NCVES-001…005 — Decision Record v0.1

**Decision date:** 2026-12-17  
**Decision authority:** Owner, explicitly delegated to the NAGAPLAS Engineering Assistant in the visible owner instruction archived as EAX conversation record sequence 55.  
**Decision status:** RECORDED / SUBJECT TO READ-BACK  
**Scope:** NCVES Roadmap Rev0.2 and the bounded NCGS Rev0.3.2 research pilot.  
**Normative effect:** NONE. These decisions authorize bounded research and governance direction; they do not approve NCGS, NCVES, or any contract text.

## Authority and source pins

- Documents repository: `2nw8m4zf5y-jpg/Documents`
- NCVES Roadmap Rev0.2: commit `e016c4923b16b19e846d21858c8e5036fd332ffd`, blob `a79866f5957abde0403c0044ffb5f7b8233fb0f2`.
- NCGS Rev0.3.2 source baseline: Documents main commit `ecbdbd8784aa63882b3ae900c39596fce8a330b3`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`.
- NCVES mandate v1.0: Documents main commit `ecbdbd8784aa63882b3ae900c39596fce8a330b3`, blob `cdd575404e3501025fb6ebb32f206177e1c6e140`.
- NCVES mandate v2.2: NAGAPLAS-EAX commit `aa98dde2e23dda5b1445743da411542540d57934`, blob `ca403eef0038da3d074d17f020893925d98ba2b2`.
- Existing decision register v0.1 preserved unchanged: blob `2f4087fe78fcb2da64734ff0b9b6426b4628ca27`.

## ODR-NCVES-001 — Mandate priority, namespace, and Phase A boundary

**Decision: OPTION C — successor mandate with a staged research bridge.**

1. Neither v1.0 nor v2.2 is silently promoted as the sole successor or rewritten.
2. v1.0 remains a historical research-lineage reference. v2.2 remains the controlling bootstrap/security/role-separation baseline except for the narrow owner-authorized bridge below.
3. Create a successor mandate through a separately versioned design and review. It must preserve both lineages, resolve all semantic ID collisions, use a distinct version-qualified namespace, and define an explicit Phase A / Research Mode / Phase B boundary. Do not assign the successor a final version or mark it approved before owner review.
4. A narrowly scoped Research Bridge is authorized for the single NCGS Rev0.3.2 pilot described in ODR-004. This is an explicit owner exception to the v2.2 Phase-A prohibition on substantive analysis of individual contracts, limited to that one source revision and the stated non-normative research activities.
5. No other contract is selected. General Phase B remains CLOSED pending NCVES bootstrap acceptance and a separate owner scope selection.

**Rationale:** resolves the sequencing deadlock without treating conflicting mandates as interchangeable or opening unrestricted contract processing.

**Consequences:** version-qualified identifiers remain mandatory; no legacy identifier is rewritten; the bridge does not change canonical NCGS text or confer normative authority.

## ODR-NCVES-002 — AC-018 sequence for NCGS Rev0.3.2+

**Decision: OPTION C — keep normative readiness blocked until the ordinary sequence is established from authoritative text.**

1. The one-time exception in NCGS §24.10 for initial ratification of Rev0.2.0 MUST NOT be reused for Rev0.3.2 or later.
2. Research Mode may investigate the exact clauses and lifecycle evidence relevant to AC-018.
3. If an unambiguous ordinary sequence is established, record exact clause locators, interpretation rationale, an independent oracle, and a deterministic acceptance test before proposing closure.
4. If ambiguity remains, prepare a controlled NCGS amendment proposal as a separate owner-reviewed change. Do not invent an ordering rule.
5. PH-11 and ROADMAP-GATE-11 remain BLOCKED until the interpretation or amendment is authorized and verified.

## ODR-NCVES-003 — Canonical roadmap folder

**Decision: APPROVE** `Documents/дорожные карты контрактов/` as the sole intended canonical home for NCVES contract roadmaps.

- PR #8 remains OPEN / DRAFT / NOT MERGED.
- The path becomes canonical on the repository's main branch only after the owner-controlled merge of PR #8 or an equivalent reviewed change.
- Until then, describe it as OWNER-APPROVED TARGET LOCATION / PENDING MERGE, not as already canonical on main.
- Preserve Rev0.1 and all historical revisions; do not relocate or delete history.

## ODR-NCVES-004 — Separate Research Mode authorization

**Decision: AUTHORIZE a bounded, non-normative Research Mode for one pilot only.**

**Authorized target**
- Contract/source: NCGS Rev0.3.2 only.
- Exact source: Documents main commit `ecbdbd8784aa63882b3ae900c39596fce8a330b3`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`.
- Research repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`.
- Authorized working branch for this authorization record and immediate pilot setup: `research/ncves-roadmap-rev02-20261217`.
- Authorized artifact root: `ncves/research-mode/ncgs-rev0.3.2/`.

**Permitted**
- Read and pin the exact NCGS source revision.
- Perform non-normative semantic, structural, lifecycle, authority, dependency, and traceability research on this NCGS revision only.
- Create derived research artifacts, findings, test specifications, synthetic fixtures, reproducible checks, and EAX evidence under the authorized EAX artifact root.
- Investigate AC-018 and prepare a controlled amendment proposal if source interpretation is insufficient.
- Request independent audit of the research artifacts.

**Prohibited**
- Modify, commit, or replace NCGS source text in Documents.
- Mark NCGS APPROVED or ACTIVE; infer lifecycle state from Markdown, PR metadata, or CI.
- Activate Normative Mode, production enforcement, or required checks.
- Select or analyze any other individual contract.
- Treat research findings, tests, CI, or audit as owner approval.
- Merge, approve, release, deploy, alter repository settings/secrets/access controls, or modify the Independent Auditor.
- Write to any protected branch or to main.

**Duration and revocation**
- Effective upon persistence and read-back of this authorization record on the EAX research branch.
- Expires at 2027-01-16 23:59:59 UTC, unless the owner renews it earlier.
- The owner may revoke it immediately. Any expiry, revocation, source drift, scope ambiguity, or permission-boundary violation requires work to stop and the evidence to be preserved.
- Any extension, additional source revision, additional contract, or broader scope requires a new explicit owner decision.

## ODR-NCVES-005 — Future Normative Mode activation

**Decision: DEFER activation now; establish a mandatory gated path for any future activation.**

Normative Mode is NOT ACTIVATED by this decision. Future activation requires all of the following, evidenced against exact immutable revisions:

1. NCVES bootstrap acceptance by the owner for the exact NCVES revision and scope.
2. Exact NCGS revision and `spec_hash`.
3. Valid authoritative external lifecycle metadata and append-only events proving that the exact NCGS revision is APPROVED and ACTIVE.
4. Completed compatibility and impact assessment for the selected scope.
5. All affected mandatory tests executed with reproducible evidence; no unresolved blocking or HIGH finding.
6. Independent Auditor review of the exact revisions, tests, evidence, and proposed enforcement boundary.
7. A fresh, explicit owner approval naming the exact NCVES revision, NCGS revision, scope, enforcement behavior, and activation date.

No pre-approval is implied. Passing tests, a green CI run, an audit conclusion, or a merged PR cannot substitute for the fresh owner decision.

## Global invariants

- Research Mode is non-normative and does not change the canonical source.
- Normative Mode remains OFF.
- General Phase B remains CLOSED; only the single NCGS Rev0.3.2 research bridge is authorized.
- No contract is approved, no NCGS lifecycle state is inferred, and no owner acceptance of NCVES bootstrap is implied.
- All five decisions are append-only governance evidence. Corrections must be new linked records, not silent edits.

**Recorded outcome:** ODR-001 DECIDED / ODR-002 DECIDED / ODR-003 APPROVED AS TARGET LOCATION / ODR-004 AUTHORIZED WITH LIMITS / ODR-005 DEFERRED WITH GATED FUTURE PATH.
