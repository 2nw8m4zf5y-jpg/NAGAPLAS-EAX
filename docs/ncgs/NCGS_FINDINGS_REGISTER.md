# NCGS Findings Register

| ID | Severity | Category | Evidence | Root cause | False-PASS risk | Required correction | Status |
|---|---|---|---|---|---|---|---|
| NCGS-F-001 | HIGH | Normative identity / hash | Rev0.3 header and §27 carry mutable status; §24.4 forbids mutable approval state in normative Markdown | Current lifecycle state remains embedded in hashed normative bytes | Approval changes spec_hash or leaves stale status | Move current status/approval to metadata and append-only records; preserve old blob | VERIFIED |
| NCGS-F-002 | HIGH | Lifecycle schema false positive | Source schema accepts DRAFT / approve / ACTIVE, forbidden by §24.3 | Schema omits complete state/event/target matrix | Schema-only CI can accept impossible lifecycle records | Encode transition matrix and add independent semantic oracle | VERIFIED |
| NCGS-F-003 | MEDIUM | Lifecycle completeness | INITIALIZE and TRANSITION_REJECTED exist in schema but lack full semantics in §24.3 | Schema vocabulary and normative state machine diverge | Bootstrap and rejected attempts may be interpreted inconsistently | Define fail-closed event semantics and tests | VERIFIED / REMEDY PROPOSED |
| NCGS-F-004 | MEDIUM | Bootstrap / acceptance | AC-022 baseline validation vs AC-018 approved baseline; exception explicitly names Rev0.2.0 | Pre-approval pilot manifest and Rev0.3 adoption path undefined | Provisional manifest may be mistaken for approved baseline | Define provisional pilot manifest and exact exception scope | UNDERSPECIFIED |
| NCGS-F-005 | MEDIUM | Nested schema strictness | Nested objects in multiple schemas omit additionalProperties | Extension policy is not explicit | Unknown nested fields may be silently ignored | Decide closed schemas vs versioned extension points | INVESTIGATING |

Detailed finding records must add affected requirements, components, acceptance conditions, test/evidence IDs, exact source line ranges and final disposition before the final audit verdict. This register is append-only.
