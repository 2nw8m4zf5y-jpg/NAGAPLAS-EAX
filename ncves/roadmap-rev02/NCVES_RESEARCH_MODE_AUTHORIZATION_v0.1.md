# NCVES Research Mode Authorization v0.1

**Status:** OWNER-AUTHORIZED / NON-NORMATIVE / LIMITED PILOT  
**Effective date:** 2026-12-17, upon EAX commit and successful read-back  
**Expiry:** 2027-01-16 23:59:59 UTC  
**Decision authority:** Owner, via ODR-NCVES-001 and ODR-NCVES-004 in `NCVES_OWNER_DECISIONS_2026-12-17_v0.1.md`.

## Sole authorized source

NCGS Rev0.3.2 at Documents main commit `ecbdbd8784aa63882b3ae900c39596fce8a330b3`, blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`.

## Authorized execution boundary

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`.
- Branch: `research/ncves-roadmap-rev02-20261217`.
- Artifact root: `ncves/research-mode/ncgs-rev0.3.2/`.
- Mode: read-only source research; derived research artifacts may be written only under the EAX artifact root.
- Purpose: break the NCVES/NCGS research sequencing deadlock through one controlled, non-normative pilot.

Permitted work includes exact source recovery, semantic and structural research, clause-level traceability, lifecycle/authority/dependency analysis, AC-018 investigation, test specification, synthetic fixtures, deterministic non-enforcing checks, evidence capture, and independent-audit handoff.

## Hard prohibitions

No source edits in Documents; no normative interpretation promoted to approved policy; no APPROVED/ACTIVE status assignment; no Normative Mode; no production enforcement; no selection or analysis of other contracts; no merge/approval/release/deployment; no protected-branch or main writes; no repository settings, secrets, credentials, permissions, or Independent Auditor changes.

## Stop conditions

Stop and preserve evidence if the pinned source changes, the branch or permissions exceed this scope, an additional contract is introduced, the owner revokes authorization, the expiry is reached, or an activity would require normative approval or broader authority.

## Required reporting

Every research output must bind to the exact NCGS commit/blob, identify assumptions and limitations, distinguish PROPOSED/REPORTED/VERIFIED, retain negative results, and state that it has no normative effect. All tests remain NOT EXECUTED until actually run and evidenced. Independent audit remains separate from Engineering.

**This authorization does not accept the NCVES bootstrap, approve NCGS, begin general Phase B, or activate Normative Mode.**
