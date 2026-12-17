# F-007 — Derived Atom Correction Record

**Record ID:** NCVES-REV033-F007-DERIVED-ATOM-CORRECTION-001  
**Classification:** NON-NORMATIVE DERIVED-ARTIFACT CORRECTION  
**Status:** IMPLEMENTED IN DERIVED ARTIFACT / INDEPENDENT CONTEXT REVIEW PENDING  
**Date:** 2026-12-17 (UTC date; exact wall-clock time not asserted)

## Exact source

- Source: NCGS Rev0.3.2, §0, line 10.
- Documents commit: `ecbdbd8784aa63882b3ae900c39596fce8a330b3`.
- Source blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`.
- Derived artifact: `ncves/roadmap-rev03/NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION.json`.

Exact normative sentence:

> If the required external records are absent, invalid or unverifiable, approval and activation MUST NOT be inferred.

## Before

- `normative_subject`: `If the`
- `action`: `external records are absent, invalid or unverifiable, approval and activation MUST NOT be inferred.`
- `conditions`: the complete conditional sentence, including the normative predicate.

## After

- `normative_subject`: `approval and activation`
- `actor`: `UNSPECIFIED_IN_SOURCE` (unchanged; no actor invented)
- `action`: `be inferred`
- `normative_strength`: `MUST NOT` (unchanged)
- `conditions`: `required external records are absent, invalid or unverifiable`

## Scope and guardrails

Only the derived atom is corrected. The source sentence and source blob are unchanged. The actor remains unspecified because the passive construction does not identify it. The attached source context spans lines 9–22; the full applicability and object scope require independent review. The atom remains ambiguous/pending independent context review and is not promoted to PASS.

No canonical NCGS file, frozen Master Test Register, owner-decision record, AC-018 state, ODR-NCVES-002 state or Normative Mode state is changed.

## Validation and traceability

- Verify the source blob identity above.
- Verify the exact atom ID `NCGS-REQ-0004` and source candidate `NCGS-OBL-0001`.
- Verify that the corrected subject/action/condition fields preserve the exact source modal strength.
- Verify all other atom records and candidate counts are unchanged.
- Require the Independent Auditor to inspect the full source context and decide semantic support independently.

This is an Engineering correction to a derived research artifact, not a canonical contract amendment.
