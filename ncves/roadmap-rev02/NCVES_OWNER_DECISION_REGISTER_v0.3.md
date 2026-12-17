# NCVES Owner Decision Register v0.3 — Research Pilot Update

**Status:** ODR DECISIONS PRESERVED / LIMITED RESEARCH PILOT IN PROGRESS / NORMATIVE MODE OFF  
**Supersedes for current decision-state presentation:** v0.2 (preserved unchanged).  
**Prior decision record:** `NCVES_OWNER_DECISIONS_2026-12-17_v0.1.md`.  
**Prior Research Mode authorization:** `NCVES_RESEARCH_MODE_AUTHORIZATION_v0.1.md`.

## ODR-NCVES-001 — Mandate priority and Phase A boundary

**Decision:** OPTION C, successor mandate plus one narrow research bridge.  
**Status:** DECIDED / RECORDED.  
**Current boundary:** v1.0 remains historical lineage; v2.2 remains bootstrap/security/role-separation baseline. Only the NCGS Rev0.3.2 pilot is permitted. General Phase B remains CLOSED.

## ODR-NCVES-002 — AC-018 sequence for NCGS Rev0.3.2+

**Decision:** OPTION C, do not invent or silently extend the Rev0.2.0 exception. Keep normative readiness blocked until the source order is unambiguous or a controlled amendment is approved.  
**Status:** DECIDED / GATE BLOCKED.

**Research result:** Rev0.3.2 does not unambiguously define whether AC-018 must pass before APPROVED or is a post-approval/pre-activation gate. §24.3 and §24.6 support a post-approval manifest, but §19's conformance rule and §24.10's explicit Rev0.2.0-only exception prevent treating that interpretation as settled. §24.10 says the exception is not reusable for later revisions.

**Research artifacts:**
- `ncves/research-mode/ncgs-rev0.3.2/NCGS_REV0.3.2_AC018_SEQUENCE_ANALYSIS_v0.1.md`
- `ncves/research-mode/ncgs-rev0.3.2/NCGS_REV0.3.2_AC018_CONTROLLED_AMENDMENT_PROPOSAL_v0.1.md`
- `ncves/research-mode/ncgs-rev0.3.2/NCGS_REV0.3.2_AC018_SEQUENCE_TEST_SPEC_v0.1.json`

**Recommended next governance step:** independent review of the proposed amendment and then an explicit owner decision on the exact amended wording. No NCGS source edit is authorized by the research pilot.

## ODR-NCVES-003 — Canonical roadmap folder

**Decision:** APPROVE `Documents/дорожные карты контрактов/` as target canonical location.  
**Status:** APPROVED AS TARGET / PR #8 PENDING MERGE.  
No claim that this path is already canonical on main.

## ODR-NCVES-004 — Research Mode

**Decision:** authorize one bounded non-normative pilot for NCGS Rev0.3.2 only, pinned to Documents commit `ecbdbd8784aa63882b3ae900c39596fce8a330b3`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`.  
**Status:** AUTHORIZED / LIMITED PILOT IN PROGRESS.  
Permitted research outputs are confined to `NAGAPLAS-EAX/ncves/research-mode/ncgs-rev0.3.2/`. Expiry remains 2027-01-16 23:59:59 UTC. The source contract remains read-only.

## ODR-NCVES-005 — Normative Mode

**Decision:** DEFER.  
**Status:** NORMATIVE MODE NOT ACTIVATED.  
A fresh explicit owner approval for exact revisions and scope remains mandatory after all required gates and independent review.

## Current research execution state

- Exact source tree inventory: inspected at pinned commit.
- Source-tree entries: 11; contract Markdown files: 5.
- Metadata sidecar, event records, schema, generated registry and baseline manifest: NOT FOUND in the pinned source tree.
- AC-018: NOT EXECUTED.
- NCGS-AC-001…022: NOT EXECUTED by this research.
- Research authoring/read-back validation: 12/12 PASS (structural only).
- Independent audit: NOT PERFORMED.
- NCGS lifecycle: UNKNOWN / NOT VERIFIED.
- NCGS APPROVED/ACTIVE: NOT ESTABLISHED.
- General Phase B: CLOSED.
- Normative Mode: OFF.

This register is append-only in governance meaning. Corrections and later decisions require new linked records, not silent edits to earlier versions.
