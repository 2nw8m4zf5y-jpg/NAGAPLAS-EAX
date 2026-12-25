"""Candidate reviewer-authority policy model for NCGS §12.3 / §24.8.

This checks membership in an explicitly supplied authority snapshot, scope,
validity interval, revocation and configured independence. It does NOT verify
Ed25519 signatures or establish custody/authenticity of the supplied registry.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping


def _timestamp(value: Any):
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def validate_reviewer_authority(
    attestation: Mapping[str, Any],
    trusted_reviewers: Mapping[str, Mapping[str, Any]],
    *,
    required_scope: str,
    artifact_author_ids: tuple[str, ...] | list[str],
    independent_review_required: bool,
    at_time: str,
) -> tuple[str, ...]:
    errors = []
    if not isinstance(attestation, Mapping):
        return ("ATTESTATION_OBJECT_REQUIRED",)
    if not isinstance(trusted_reviewers, Mapping) or not trusted_reviewers:
        return ("TRUSTED_REVIEWER_REGISTRY_REQUIRED",)
    if not isinstance(required_scope, str) or not required_scope.strip():
        errors.append("REQUIRED_REVIEW_SCOPE_REQUIRED")
    if type(independent_review_required) is not bool:
        errors.append("INDEPENDENCE_POLICY_MUST_BE_BOOLEAN")
    if not isinstance(artifact_author_ids, (tuple, list)) or any(
        not isinstance(value, str) or not value.strip() for value in artifact_author_ids
    ):
        errors.append("ARTIFACT_AUTHOR_IDENTITIES_INVALID")
        artifact_author_ids = ()
    instant = _timestamp(at_time)
    reviewed_at = _timestamp(attestation.get("reviewed_at"))
    if instant is None:
        errors.append("AUTHORITY_CHECK_TIME_INVALID")
    if reviewed_at is None:
        errors.append("ATTESTATION_REVIEWED_AT_INVALID")
    elif instant is not None and reviewed_at != instant:
        errors.append("AUTHORITY_CHECK_TIME_MISMATCH")

    if attestation.get("reviewer_type") != "HUMAN":
        errors.append("REVIEWER_MUST_BE_HUMAN")
    if attestation.get("review_scope") != required_scope:
        errors.append("ATTESTATION_REVIEW_SCOPE_MISMATCH")
    reviewer_id = attestation.get("reviewer_id")
    if not isinstance(reviewer_id, str) or not reviewer_id.strip():
        errors.append("REVIEWER_ID_REQUIRED")
        reviewer = None
    else:
        reviewer = trusted_reviewers.get(reviewer_id)
        if not isinstance(reviewer, Mapping):
            errors.append("REVIEWER_NOT_IN_TRUSTED_REGISTRY")
            reviewer = None

    if reviewer is not None:
        if reviewer.get("reviewer_id") != reviewer_id:
            errors.append("TRUSTED_REVIEWER_ID_MISMATCH")
        identity_ref = attestation.get("authenticated_identity_ref")
        trusted_identity_ref = reviewer.get("identity_ref")
        if (
            not isinstance(identity_ref, str) or not identity_ref.strip()
            or not isinstance(trusted_identity_ref, str) or not trusted_identity_ref.strip()
            or identity_ref != trusted_identity_ref
        ):
            errors.append("REVIEWER_IDENTITY_BINDING_MISMATCH")
        if reviewer.get("revoked") is not False:
            errors.append("REVIEWER_AUTHORITY_REVOKED_OR_INVALID")
        key_ids = reviewer.get("key_ids")
        signature = attestation.get("signature")
        if not isinstance(signature, Mapping) or signature.get("algorithm") != "Ed25519":
            errors.append("REVIEW_SIGNATURE_ENVELOPE_INVALID")
        else:
            key_id = signature.get("key_id")
            if (
                not isinstance(key_ids, list)
                or any(not isinstance(item, str) or not item.strip() for item in key_ids)
                or not isinstance(key_id, str)
                or not key_id.strip()
                or key_id not in key_ids
            ):
                errors.append("REVIEW_SIGNING_KEY_NOT_AUTHORIZED")
            value = signature.get("value")
            if not isinstance(value, str) or not value.strip():
                errors.append("REVIEW_SIGNATURE_VALUE_REQUIRED")
        scopes = reviewer.get("scopes")
        if (
            not isinstance(scopes, list)
            or any(not isinstance(item, str) or not item.strip() for item in scopes)
            or required_scope not in scopes
        ):
            errors.append("REVIEWER_SCOPE_NOT_AUTHORIZED")
        valid_from = _timestamp(reviewer.get("valid_from"))
        valid_until = _timestamp(reviewer.get("valid_until"))
        if valid_from is None or valid_until is None or valid_from >= valid_until:
            errors.append("REVIEWER_VALIDITY_INTERVAL_INVALID")
        elif instant is not None and not (valid_from <= instant < valid_until):
            errors.append("REVIEWER_AUTHORITY_OUTSIDE_VALIDITY_INTERVAL")

    if independent_review_required is True and not artifact_author_ids:
        errors.append("ARTIFACT_AUTHOR_IDENTITIES_REQUIRED_FOR_INDEPENDENCE")
    if independent_review_required is True and reviewer_id in artifact_author_ids:
        errors.append("INDEPENDENT_REVIEWER_MUST_NOT_BE_ARTIFACT_AUTHOR")
    return tuple(sorted(set(errors)))
