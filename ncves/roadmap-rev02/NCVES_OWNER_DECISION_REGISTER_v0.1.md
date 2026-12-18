# NCVES Roadmap Rev0.2 — Owner Decision Register v0.1

**Status:** OPEN / OWNER DECISION REQUIRED. No decision is made by Engineering.

## ODR-NCVES-001 — Controlling mandate and namespace

**Question:** Which NCVES mandate governs the operating scope and identifier namespace?
**Sources:** v1.0 Documents/Prompts/002_NCVES.md, blob `cdd575404e3501025fb6ebb32f206177e1c6e140`; v2.2 EAX/ncves/NCVES_Architecture_Mandate_v2.2.md, blob `ca403eef0038da3d074d17f020893925d98ba2b2`.
**Conflict:** v1.0 supports the research-first roadmap lineage; v2.2 Phase A prohibits selecting or substantively analyzing individual contracts until bootstrap acceptance and Phase B owner selection. NCVES-010, -014 and -018 reuse IDs for different subjects; NCVES-020 also materially changes scope. Gate 9 and Gate 10 differ.
**Options:**
- A. Retain v1.0 as controlling planning namespace and authorize bounded Research Mode. Advantage: preserves Rev0.1 continuity and allows NCGS research. Risk: v2.2 Phase-A restrictions cannot be assumed satisfied; requires an explicit scoped owner mandate and clear separation from v2.2.
- B. Adopt v2.2 for bootstrap and defer NCGS processing until Phase B. Advantage: preserves current EAX architecture and Phase-A boundary. Risk: NCVES cannot be used to complete NCGS before bootstrap acceptance, so the circular sequencing problem remains.
- C. Approve a successor mandate with a new versioned namespace and staged bootstrap/research bridge. Advantage: resolves collision without pretending either unapproved source supersedes the other. Risk: requires owner-controlled design, migration and approval.
**Affected components:** all 20 components, especially NCVES-010, -014, -018, -020.
**Affected Gates:** all 12; especially Gate 9 and Gate 10.
**Affected artifacts:** all v1.0 roadmap mappings, v2.2 EAX traceability, test catalog, prior reports and future IDs.
**Engineering recommendation:** Option C is the cleanest long-term model if the owner wants NCGS research to proceed before full NCVES bootstrap acceptance; this is a recommendation only, not a decision.
**Status:** OWNER DECISION REQUIRED.

## ODR-NCVES-002 — AC-018 for NCGS Rev0.3.2 and later

**Question:** What is the valid ordinary approval/activation sequence for AC-018 in NCGS Rev0.3.2+?
**Sources:** NCGS Rev0.3.2 blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`; §19 NCGS-AC-018; §24.10; §§24.3–24.6; §§27–29.
**Conflict:** §24.10 permits a one-time exception only for initial ratification of Rev0.2.0. §§27–29 require external metadata and append-only lifecycle events, but the normal order for later revisions is not safely inferred from the exception.
**Options:**
- A. Accept a source-supported ordinary sequence only if authorized interpretation identifies exact clause basis and objective test.
- B. Issue a controlled NCGS amendment clarifying the AC-018 ordering for later revisions.
- C. Keep PH-11 and ROADMAP-GATE-11 BLOCKED until owner/contract authority resolves the interpretation.
**Advantages/risks:** A avoids unnecessary text changes but requires unambiguous source interpretation; B removes ambiguity but changes normative text and needs controlled review; C avoids invented rules but blocks normative readiness.
**Affected components:** NCVES-003, -013, -018, -020 (version-qualified; final namespace mapping pending ODR-001).
**Affected Gates:** ROADMAP-GATE-05, -09, -11, -12.
**Engineering recommendation:** C until A is demonstrably source-supported; if not, prepare B as a separate NCGS change proposal. Never reuse §24.10's Rev0.2.0 exception.
**Status:** OWNER DECISION REQUIRED.

## ODR-NCVES-003 — Proposed canonical roadmap folder

**Question:** Accept `Documents/дорожные карты контрактов/` as the canonical home?
**Source:** Documents PR #8, currently OPEN/DRAFT/NOT MERGED.
**Options:** approve and merge PR #8; select another location; defer.
**Affected artifacts:** Rev0.1, Rev0.2 and future contract roadmaps.
**Recommendation:** retain as proposed location pending owner review; do not call canonical-on-main until merged.
**Status:** PENDING OWNER.

## ODR-NCVES-004 — Research Mode authorization

**Question:** Is a bounded non-normative Research Mode authorized, with what scope, expiry and revocation?
**Conflict:** v1.0 research-first path vs v2.2 Phase-A restriction.
**Options:** separately authorize bounded research; remain Phase-A-only; approve successor staged mandate.
**Required record:** exact source revisions, repository/branch/path scope, read/write limits, contract selection boundary, allowed tests, evidence retention, expiry, revocation and stop conditions.
**Recommendation:** no activation until ODR-001 is resolved and an exact owner mandate is recorded.
**Status:** NOT AUTHORIZED / OWNER DECISION REQUIRED.
