"""Finding transition guard and durable event-store integration."""
from __future__ import annotations

from copy import deepcopy

ALLOWED = {
 "NEW":{"ACKNOWLEDGED":{"ENGINEERING","AUDITOR"}},
 "ACKNOWLEDGED":{"UNDER_INVESTIGATION":{"ENGINEERING","AUDITOR"}},
 "UNDER_INVESTIGATION":{"CONFIRMED":{"ENGINEERING","AUDITOR"},"DISPUTED":{"ENGINEERING","AUDITOR"},"NEEDS_CLARIFICATION":{"ENGINEERING","AUDITOR"}},
 "CONFIRMED":{"PROPOSED_CORRECTION":{"ENGINEERING"}},
 "PROPOSED_CORRECTION":{"CORRECTED":{"ENGINEERING"}},
 "CORRECTED":{"TESTED":{"VERIFICATION"}},
 "TESTED":{"INDEPENDENTLY_VERIFIED":{"AUDITOR"}},
 "INDEPENDENTLY_VERIFIED":{"OWNER_DECISION_REQUIRED":{"ENGINEERING","AUDITOR"}},
 "OWNER_DECISION_REQUIRED":{"OWNER_ACCEPTED":{"OWNER"},"OWNER_REJECTED":{"OWNER"}},
 "OWNER_ACCEPTED":{"CLOSED":{"OWNER"}},
 "OWNER_REJECTED":{"CLOSED":{"OWNER"}},
}
EVIDENCE_REQUIRED={"TESTED","INDEPENDENTLY_VERIFIED","OWNER_ACCEPTED","OWNER_REJECTED"}


def check_finding_transition(current: str,target: str,actor: str,evidence_refs=(),*,
                             actor_identity: dict|None=None,authority_resolver=None,
                             record: dict|None=None,event: dict|None=None) -> tuple[bool,str]:
    """Role labels and caller-supplied booleans are insufficient; invoke the trusted resolver."""
    actors=ALLOWED.get(current,{}).get(target)
    if actors is None: return False,f"Forbidden transition: {current} -> {target}"
    if actor not in actors: return False,f"Actor {actor} is not authorized for {target}"
    if authority_resolver is None or not actor_identity:
        return False,f"Actor identity/authority is not authenticated for {target}"
    transition_event=event or {"event_type":target,"actor":actor,"evidence_refs":list(evidence_refs)}
    try: authenticated=bool(authority_resolver(actor,actor_identity,record or {},transition_event))
    except Exception: authenticated=False
    if not authenticated: return False,f"Actor identity/authority verification failed for {target}"
    if target in EVIDENCE_REQUIRED and not evidence_refs: return False,f"{target} requires evidence"
    return True,"Transition permitted; persistence has not been performed"


def persist_finding_transition(store, *, stream_id: str, event_id: str,
                               current: str, target: str, actor: str,
                               evidence_refs=(), actor_identity: dict|None=None,
                               authority_resolver=None, record: dict|None=None) -> tuple[bool,dict|str]:
    """Authenticate and atomically append a finding transition plus its state projection.

    Repeating the same event ID and exact transition payload is idempotent.
    A competing transition is rejected by the event store's expected-version CAS.
    """
    from .event_store import IdempotencyConflict

    payload = {
        "from": current,
        "to": target,
        "actor": actor,
        "actor_identity": actor_identity,
        "evidence_refs": list(evidence_refs),
    }
    existing = store.get_event(event_id)
    if existing is not None:
        if (existing["stream_id"] == stream_id
                and existing["event_type"] == "FINDING_TRANSITION"
                and existing["payload"] == payload):
            existing["idempotent"] = True
            return True, existing
        raise IdempotencyConflict(f"Event ID {event_id} is already bound to another transition")

    snapshot = store.get_stream(stream_id)
    if snapshot is None:
        state_before = {"status": current, "lifecycle_history": []}
        expected_version = 0
        initial_state = state_before
    else:
        state_before = snapshot["state"]
        expected_version = snapshot["version"]
        initial_state = None
        if state_before.get("status") != current:
            return False, f"Current persisted state is {state_before.get('status')}; caller supplied {current}"

    transition_event = {
        "event_type": target,
        "actor": actor,
        "actor_identity": actor_identity,
        "evidence_refs": list(evidence_refs),
    }
    allowed, reason = check_finding_transition(
        current, target, actor, evidence_refs,
        actor_identity=actor_identity, authority_resolver=authority_resolver,
        record=record, event=transition_event,
    )
    if not allowed:
        return False, reason

    state_after = deepcopy(state_before)
    state_after["status"] = target
    history = list(state_after.get("lifecycle_history", []))
    history.append({
        "event_id": event_id,
        "event_type": target,
        "actor": actor,
        "actor_identity": actor_identity,
        "evidence_refs": list(evidence_refs),
    })
    state_after["lifecycle_history"] = history
    result = store.append_event(
        stream_id=stream_id,
        event_id=event_id,
        event_type="FINDING_TRANSITION",
        payload=payload,
        state_after=state_after,
        expected_version=expected_version,
        initial_state=initial_state,
        expected_state=state_before if snapshot is not None else None,
    )
    return True, result
