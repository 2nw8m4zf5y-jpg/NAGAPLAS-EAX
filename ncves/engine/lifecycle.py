"""Finding transition guard that delegates identity/authority to a trusted resolver."""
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
