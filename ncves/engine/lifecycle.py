"""Pure finding-transition guard; identity must be authenticated by the caller."""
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

def check_finding_transition(current: str, target: str, actor: str, evidence_refs=(), *, identity_verified: bool = False) -> tuple[bool,str]:
    """A role label is not identity. Caller must supply a trusted identity-verification result."""
    actors=ALLOWED.get(current,{}).get(target)
    if actors is None: return False,f"Forbidden transition: {current} -> {target}"
    if actor not in actors: return False,f"Actor {actor} is not authorized for {target}"
    if not identity_verified: return False,f"Actor identity/authority is not authenticated for {target}"
    if target in EVIDENCE_REQUIRED and not evidence_refs: return False,f"{target} requires evidence"
    return True,"Transition permitted; persistence has not been performed"
