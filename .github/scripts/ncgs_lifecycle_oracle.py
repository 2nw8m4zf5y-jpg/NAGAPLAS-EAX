"""Legacy transition-state oracle for the NCGS lifecycle table. Boolean context values are caller assertions, not immutable evidence resolution or conformance proof; use ncgs_typed_guard_evidence_oracle for candidate typed-reference checks."""
from typing import Any

TRANSITIONS = {
    ("DRAFT","submit_for_review"):"PROPOSED",
    ("PROPOSED","start_review"):"IN_REVIEW",
    ("IN_REVIEW","approve"):"APPROVED",
    ("IN_REVIEW","reject"):"REJECTED",
    ("IN_REVIEW","return_for_revision"):"DRAFT",
    ("IN_REVIEW","escalate_timeout"):"IN_REVIEW",
    ("REJECTED","reopen_for_revision"):"DRAFT",
    ("APPROVED","activate"):"ACTIVE",
    ("APPROVED","withdraw"):"WITHDRAWN",
    ("ACTIVE","deprecate"):"DEPRECATED",
    ("ACTIVE","supersede"):"SUPERSEDED",
    ("ACTIVE","withdraw"):"WITHDRAWN",
    ("DEPRECATED","reinstate"):"ACTIVE",
    ("DEPRECATED","supersede"):"SUPERSEDED",
    ("DEPRECATED","withdraw"):"WITHDRAWN",
    ("DRAFT","withdraw"):"WITHDRAWN",
    ("PROPOSED","withdraw"):"WITHDRAWN",
    ("IN_REVIEW","withdraw"):"WITHDRAWN",
    ("REJECTED","withdraw"):"WITHDRAWN",
}
STATES=("DRAFT","PROPOSED","IN_REVIEW","APPROVED","ACTIVE","DEPRECATED","SUPERSEDED","WITHDRAWN","REJECTED")

def validate_event(event:dict[str,Any], context:dict[str,Any]|None=None)->list[str]:
    c=context or {}
    errors=[]
    kind,source,target=event.get("event_type"),event.get("from_state"),event.get("to_state")
    def need(key,code):
        if not c.get(key,False): errors.append(code)
    def need_field(key,code):
        value=event.get(key)
        if not isinstance(value,str) or not value.strip(): errors.append(code)
    if kind=="INITIALIZE":
        if source is not None or target!="DRAFT": errors.append("INITIALIZE_MUST_BE_NULL_TO_DRAFT")
        if event.get("sequence")!=1: errors.append("INITIALIZE_SEQUENCE_MUST_BE_ONE")
        if event.get("previous_event_hash") is not None: errors.append("INITIALIZE_PREVIOUS_HASH_MUST_BE_NULL")
        if not c.get("actor_authorized_to_create",False): errors.append("INITIALIZE_ACTOR_NOT_AUTHORIZED")
    elif kind=="TRANSITION_REJECTED":
        if source not in STATES or target!=source: errors.append("REJECTED_ATTEMPT_MUST_PRESERVE_STATE")
        need_field("reason","REJECTED_ATTEMPT_REQUIRES_REASON")
    else:
        expected=TRANSITIONS.get((source,kind))
        if expected is None or expected!=target: errors.append("INVALID_STATE_EVENT_TRANSITION")
    expected_identity = (
        ("contract_id", "current_contract_id", "EXPECTED_CONTRACT_ID_MISSING", "CONTRACT_ID_MISMATCH"),
        ("contract_revision", "current_contract_revision", "EXPECTED_CONTRACT_REVISION_MISSING", "CONTRACT_REVISION_MISMATCH"),
        ("spec_hash", "current_spec_hash", "EXPECTED_SPEC_HASH_MISSING", "SPEC_HASH_MISMATCH"),
    )
    for event_field, context_field, missing_code, mismatch_code in expected_identity:
        expected = c.get(context_field)
        if not isinstance(expected, str) or not expected.strip():
            errors.append(missing_code)
        elif event.get(event_field) != expected:
            errors.append(mismatch_code)
    if kind=="submit_for_review":
        need("required_sections_complete","REQUIRED_SECTIONS_INCOMPLETE")
        need("unresolved_fields_marked","UNRESOLVED_FIELDS_NOT_MARKED")
        need("spec_hash_computed","SPEC_HASH_MISSING")
    elif kind=="start_review":
        need("reviewers_assigned","REVIEWERS_NOT_ASSIGNED")
        need("scope_recorded","REVIEW_SCOPE_MISSING")
        need("sla_recorded","REVIEW_SLA_MISSING")
    elif kind=="approve":
        if event.get("actor_type")!="HUMAN": errors.append("APPROVAL_ACTOR_MUST_BE_HUMAN")
        need_field("owner_decision_ref","OWNER_DECISION_REFERENCE_MISSING")
        need("actor_is_authorized_owner","APPROVER_NOT_AUTHORIZED_OWNER")
        if c.get("blocking_conflicts",0)!=0: errors.append("BLOCKING_CONFLICTS_REMAIN")
        need("required_reviews_complete","REQUIRED_REVIEWS_INCOMPLETE")
        if c.get("author_type") in ("AI","MIXED"): need("human_attestation_valid","HUMAN_ATTESTATION_INVALID_OR_MISSING")
    elif kind=="reject":
        need_field("owner_decision_ref","OWNER_DECISION_REFERENCE_MISSING")
        need_field("reason","REJECTION_REASON_MISSING")
        need("actor_is_authorized_owner","REJECTOR_NOT_AUTHORIZED_OWNER")
    elif kind=="return_for_revision":
        need("review_finding_ref","REVIEW_FINDING_REFERENCE_MISSING")
    elif kind=="escalate_timeout":
        need_field("sla_ref","SLA_REFERENCE_MISSING")
        need_field("escalation_target","ESCALATION_TARGET_MISSING")
        need("sla_exceeded","REVIEW_SLA_NOT_EXCEEDED")
    elif kind=="reopen_for_revision":
        need_field("owner_decision_ref","OWNER_DECISION_REFERENCE_MISSING")
        need("actor_is_authorized_owner","REOPENER_NOT_AUTHORIZED_OWNER")
        need("new_revision","NEW_REVISION_MISSING")
        need("rejection_history_retained","REJECTION_HISTORY_NOT_RETAINED")
    elif kind=="activate":
        need("baseline_manifest_valid","BASELINE_MANIFEST_INVALID")
        if c.get("blocking_conflicts",0)!=0: errors.append("BLOCKING_CONFLICTS_REMAIN")
        need("hard_prerequisites_satisfied","HARD_PREREQUISITES_UNSATISFIED")
    elif kind=="withdraw":
        need_field("owner_decision_ref","OWNER_DECISION_REFERENCE_MISSING")
        need_field("reason","WITHDRAWAL_REASON_MISSING")
        need("actor_is_authorized_owner","WITHDRAWER_NOT_AUTHORIZED_OWNER")
        if source in ("APPROVED","ACTIVE","DEPRECATED"): need("impact_recorded","WITHDRAWAL_IMPACT_NOT_RECORDED")
    elif kind=="deprecate":
        need_field("reason","DEPRECATION_REASON_MISSING")
        for key,code in (("notice_recorded","DEPRECATION_NOTICE_MISSING"),("successor_or_migration_path","SUCCESSOR_OR_MIGRATION_PATH_MISSING"),("owner_identified","DEPRECATION_OWNER_MISSING"),("sunset_date","SUNSET_DATE_MISSING")): need(key,code)
    elif kind=="supersede":
        need("successor_active","SUCCESSOR_NOT_ACTIVE")
        need("migrations_recorded","DEPENDENT_MIGRATIONS_NOT_RECORDED")
    elif kind=="reinstate":
        need_field("owner_decision_ref","OWNER_DECISION_REFERENCE_MISSING")
        need("before_sunset","SUNSET_ALREADY_REACHED")
        need("actor_is_authorized_owner","REINSTATE_ACTOR_NOT_AUTHORIZED_OWNER")
        need("compatibility_passed","COMPATIBILITY_CHECK_FAILED")
        need("graph_checks_passed","GRAPH_CHECK_FAILED")
    return sorted(set(errors))
