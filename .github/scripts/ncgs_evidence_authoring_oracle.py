"""Independent semantic checks for NCGS evidence authorship provenance.

Candidate research oracle only. It does not verify signatures, trusted reviewer
identity, attestation content, or persistence.
"""

ALLOWED_AUTHOR_TYPES = {"HUMAN", "AI", "MIXED"}


def validate_evidence_authorship(evidence):
    errors = []
    author_type = evidence.get("author_type")
    actor_type = evidence.get("actor_type")

    if author_type not in ALLOWED_AUTHOR_TYPES:
        errors.append("AUTHOR_TYPE_MISSING_OR_INVALID")

    if actor_type == "AI" and author_type not in {"AI", "MIXED"}:
        errors.append("AI_ACTOR_REQUIRES_AI_OR_MIXED_AUTHORSHIP")

    if author_type in {"AI", "MIXED"}:
        provenance = evidence.get("ai_provenance")
        if not isinstance(provenance, dict):
            errors.append("AI_PROVENANCE_REQUIRED")
        attestation_ref = evidence.get("human_review_attestation_ref")
        if not isinstance(attestation_ref, str) or not attestation_ref.strip():
            errors.append("HUMAN_REVIEW_ATTESTATION_REQUIRED")

    return tuple(sorted(set(errors)))
