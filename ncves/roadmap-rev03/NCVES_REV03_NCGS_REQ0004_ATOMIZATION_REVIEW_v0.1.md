# NCGS-REQ-0004 — Atomization Correction Review

**Review ID:** NCVES-REV03-F007-ATOMIZATION-REVIEW-001  
**Classification:** NON-NORMATIVE DERIVED-ARTIFACT CORRECTION PROPOSAL  
**Status:** ENGINEERING FINDING CONFIRMED / INDEPENDENT AUDITOR REVIEW REQUIRED  
**Canonical source:** NCGS Rev0.3.2, exact blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`, §0, line 10.

## Exact source sentence

> If the required external records are absent, invalid or unverifiable, approval and activation MUST NOT be inferred.

## Defect reproduced

The derived atom `NCGS-REQ-0004` sets `normative_subject = "If the"`. This is the opening of the conditional clause, not the grammatical subject of the normative prohibition. The extracted action also absorbs the condition into the action text.

## Proposed corrected extraction

| Field | Proposed value | Basis |
|---|---|---|
| normative_subject | approval and activation | Grammatical subject of “MUST NOT be inferred” |
| actor | UNSPECIFIED_IN_SOURCE | Passive construction does not identify who must refrain from inference |
| action | MUST NOT be inferred | Exact normative predicate |
| condition | required external records are absent, invalid or unverifiable | Conditional clause introduced by “If” |
| normative_strength | MUST NOT | Exact modal force |
| object_scope | Current lifecycle/approval state of NCGS, bounded by §0 context | Requires adjacent-clause review |

## Guardrails

This corrects an extraction defect in a derived research artifact, not NCGS source text. No canonical NCGS file or frozen test-register definition is changed. The complete surrounding clause and applicability require independent review. Actor remains unspecified rather than invented. This does not establish AC-018, approval, activation or Normative Mode.
