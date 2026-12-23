# NCVES Roadmap Rev0.2 — Owner Decision Register v0.2

**Status:** DECISIONS RECORDED / RESEARCH MODE LIMITED PILOT AUTHORIZED / NORMATIVE MODE OFF  
**Supersedes for current decision state:** v0.1 (preserved unchanged; historical baseline).  
**Decision record:** `ncves/roadmap-rev02/NCVES_OWNER_DECISIONS_2026-12-17_v0.1.md`  
**Research authorization:** `ncves/roadmap-rev02/NCVES_RESEARCH_MODE_AUTHORIZATION_v0.1.md`

## ODR-NCVES-001 — Controlling mandate and namespace

**Decision:** OPTION C, successor mandate with a staged research bridge.

- v1.0 remains historical research-lineage reference.
- v2.2 remains bootstrap/security/role-separation baseline, subject only to the narrow owner-authorized NCGS Rev0.3.2 research bridge.
- A successor mandate must preserve both lineages, resolve all semantic ID collisions, and use a distinct version-qualified namespace.
- The single NCGS Rev0.3.2 pilot is an explicit, limited exception to the v2.2 Phase-A individual-contract prohibition.
- General Phase B remains CLOSED until NCVES bootstrap acceptance and separate owner scope selection.

**Status:** DECIDED / RECORDED.

## ODR-NCVES-002 — AC-018 for NCGS Rev0.3.2+

**Decision:** OPTION C. Keep PH-11 and ROADMAP-GATE-11 BLOCKED until an ordinary sequence is established from exact authoritative text or a controlled NCGS amendment is approved. The §24.10 Rev0.2.0 one-time exception is not reusable.

**Status:** DECIDED / BLOCKED PENDING SOURCE INTERPRETATION OR AMENDMENT.

## ODR-NCVES-003 — Proposed canonical roadmap folder

**Decision:** APPROVE `Documents/дорожные карты контрактов/` as the sole intended canonical home. PR #8 remains OPEN/DRAFT/NOT MERGED; the location is not yet canonical on main.

**Status:** APPROVED AS TARGET LOCATION / PENDING MERGE.

## ODR-NCVES-004 — Research Mode authorization

**Decision:** AUTHORIZE a bounded, non-normative Research Mode for NCGS Rev0.3.2 only, pinned to Documents main commit `ecbdbd8784aa63882b3ae900c39596fce8a330b3`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`. Research artifacts only under `NAGAPLAS-EAX/ncves/research-mode/ncgs-rev0.3.2/` on branch `research/ncves-roadmap-rev02-20261217`. Effective upon persistence/read-back; expires 2027-01-16 23:59:59 UTC; revocable immediately by owner. No source edits, other contracts, normative approval, Normative Mode, merge, or main writes.

**Status:** AUTHORIZED / LIMITED PILOT.

## ODR-NCVES-005 — Future Normative Mode activation

**Decision:** DEFER activation. Future activation requires exact-revision NCVES bootstrap acceptance, exact NCGS revision/spec_hash, authoritative APPROVED and ACTIVE lifecycle records, compatibility assessment, affected tests executed, no unresolved blockers/HIGH findings, independent audit, and a fresh explicit owner approval naming exact revisions, scope, enforcement, and activation date.

**Status:** DEFERRED / NORMATIVE MODE NOT ACTIVATED.

## Global state

- Research Mode: AUTHORIZED for one NCGS Rev0.3.2 pilot only, effective after record read-back.
- Normative Mode: NOT ACTIVATED.
- NCGS approval/ACTIVE: UNKNOWN / NOT VERIFIED unless proven by authoritative external metadata and append-only events.
- NCVES bootstrap owner acceptance: NOT GRANTED.
- General Phase B: CLOSED.
- PR #8: OPEN/DRAFT/NOT MERGED.
- No main branch or canonical NCGS source modification is authorized by these decisions.
