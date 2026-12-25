"""Independent semantic oracle for NCGS owner lifecycle decision binding."""
import hashlib
import json
from datetime import datetime

class DuplicateDecisionPropertyError(ValueError):
    """Raised when an immutable decision JSON artifact repeats an object key."""


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateDecisionPropertyError(f"duplicate JSON property: {key}")
        result[key] = value
    return result


TRANSITIONS = {
    "reject": ("REJECT", {"IN_REVIEW"}, "REJECTED"),
    "reopen_for_revision": ("REOPEN", {"REJECTED"}, "DRAFT"),
    "withdraw": ("WITHDRAW", {"DRAFT", "PROPOSED", "IN_REVIEW", "REJECTED", "APPROVED", "ACTIVE", "DEPRECATED"}, "WITHDRAWN"),
    "reinstate": ("REINSTATE", {"DEPRECATED"}, "ACTIVE"),
}

def _parse_time(value):
    if not isinstance(value, str): return None
    try:
        parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
        return parsed if parsed.tzinfo is not None else None
    except ValueError: return None

def verify_owner_decision_binding(decision,event,decision_bytes,authorized_owner_ids):
    errors=[]
    try:
        decoded=json.loads(decision_bytes.decode("utf-8"), object_pairs_hook=_unique_object)
        if decoded!=decision: errors.append("DECISION_BYTES_OBJECT_MISMATCH")
    except (UnicodeDecodeError,json.JSONDecodeError,DuplicateDecisionPropertyError):
        errors.append("DECISION_BYTES_INVALID_JSON")
    digest=hashlib.sha256(decision_bytes).hexdigest()
    event_type=event.get("event_type")
    transition=TRANSITIONS.get(event_type)
    if transition is None:
        errors.append("EVENT_TYPE_HAS_NO_OWNER_DECISION_PROFILE")
    else:
        expected_type,allowed_from,expected_to=transition
        if decision.get("decision_type")!=expected_type: errors.append("DECISION_TYPE_EVENT_MISMATCH")
        if event.get("from_state") not in allowed_from or event.get("to_state")!=expected_to:
            errors.append("OWNER_DECISION_STATE_PAIR_INVALID")
    for dk,ek,code in (
        ("contract_id","contract_id","CONTRACT_ID_MISMATCH"),
        ("contract_revision","contract_revision","REVISION_MISMATCH"),
        ("spec_hash","spec_hash","SPEC_HASH_MISMATCH")):
        if decision.get(dk)!=event.get(ek): errors.append(code)
    if event.get("owner_decision_ref")!=decision.get("decision_id"): errors.append("DECISION_REFERENCE_MISMATCH")
    if event.get("owner_decision_sha256")!=digest: errors.append("DECISION_DIGEST_MISMATCH")
    if decision.get("decision_maker_id") not in set(authorized_owner_ids): errors.append("DECISION_MAKER_NOT_AUTHORIZED")
    decision_time=_parse_time(decision.get("decision_at"))
    event_time=_parse_time(event.get("occurred_at"))
    if decision_time is None or event_time is None: errors.append("DECISION_OR_EVENT_TIME_INVALID")
    elif decision_time>event_time: errors.append("OWNER_DECISION_EVENT_PRECEDES_DECISION")
    if event.get("actor_type") == "AI":
        errors.append("OWNER_DECISION_EVENT_ACTOR_AI_FORBIDDEN")
    if event.get("actor_type")=="HUMAN" and event.get("actor_id")!=decision.get("decision_maker_id"):
        errors.append("HUMAN_EVENT_ACTOR_MISMATCH")
    return sorted(set(errors))

def verify_rejection_binding(decision,event,decision_bytes,authorized_owner_ids):
    return verify_owner_decision_binding(decision,event,decision_bytes,authorized_owner_ids)
