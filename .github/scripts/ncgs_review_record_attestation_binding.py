"""Cross-bind NCGS general review records to signed human attestations.

NON-NORMATIVE EAX research candidate. This module verifies referenced
attestation bytes with the T-322 verifier and binds them to one immutable
review-record snapshot. It does not establish trusted-registry custody.
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping
from typing import Any

import rfc8785

from ncgs_review_record_oracle import validate_review_record
from ncgs_review_signature_oracle import verify_human_review_attestation_signature


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON property: {key}")
        result[key] = value
    return result


def _parse_attestation(raw: bytes) -> dict[str, Any]:
    if type(raw) is not bytes:
        raise TypeError("attestation bytes required")
    value = json.loads(
        raw.decode("utf-8"),
        object_pairs_hook=_unique_pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)),
    )
    if not isinstance(value, dict):
        raise ValueError("attestation object required")
    return value


def review_record_attestation_digest(record: Mapping[str, Any]) -> str:
    """SHA-256(JCS(review snapshot without its own attestation-reference list).

    Excluding reviewer_attestation_refs breaks the otherwise circular
    dependency: the attestation signs the record snapshot, while the record
    points to the resulting attestation. All other record fields remain bound.
    """
    if not isinstance(record, Mapping):
        raise TypeError("review record object required")
    payload = dict(record)
    payload.pop("reviewer_attestation_refs", None)
    return hashlib.sha256(rfc8785.dumps(payload)).hexdigest()


def verify_review_record_attestations(
    record: Mapping[str, Any],
    review_record_schema: Mapping[str, Any],
    *,
    attestation_resolver: Callable[[str], bytes | None],
    trusted_registry_raw: bytes,
    trusted_registry_sha256: str,
    attestation_schema: Mapping[str, Any],
    registry_schema: Mapping[str, Any],
    required_scope: str,
    independent_review_required: bool,
    artifact_author_ids: tuple[str, ...] | list[str] | None = None,
    signature_verifier: Callable[..., tuple[str, ...]] = verify_human_review_attestation_signature,
) -> tuple[str, ...]:
    """Resolve and verify every attestation ref, then bind it to the review.

    The expected reviewed_diff_sha256 is computed from the exact candidate
    review-record snapshot using review_record_attestation_digest(). The
    resolver is deliberately injected: this function performs no network or
    repository lookup and makes no claim about reference custody.
    """
    if not isinstance(record, Mapping):
        return ("REVIEW_RECORD_OBJECT_REQUIRED",)
    if not callable(attestation_resolver):
        return ("ATTESTATION_RESOLVER_REQUIRED",)
    if not isinstance(trusted_registry_raw, bytes):
        return ("TRUSTED_KEY_REGISTRY_BYTES_REQUIRED",)
    if not isinstance(review_record_schema, Mapping):
        return ("REVIEW_RECORD_SCHEMA_REQUIRED",)
    if not isinstance(attestation_schema, Mapping):
        return ("ATTESTATION_SCHEMA_REQUIRED",)
    if not isinstance(registry_schema, Mapping):
        return ("TRUSTED_KEY_REGISTRY_SCHEMA_REQUIRED",)
    if not callable(signature_verifier):
        return ("SIGNATURE_VERIFIER_REQUIRED",)
    if type(independent_review_required) is not bool:
        return ("INDEPENDENCE_POLICY_MUST_BE_BOOLEAN",)
    if not isinstance(required_scope, str) or not required_scope.strip():
        return ("REQUIRED_REVIEW_SCOPE_REQUIRED",)

    errors = list(validate_review_record(record, review_record_schema))
    refs = record.get("reviewer_attestation_refs")
    if not isinstance(refs, list):
        return tuple(sorted(set(errors + ["REVIEWER_ATTESTATION_REFS_INVALID"])))
    if any(not isinstance(ref, str) or not ref.strip() for ref in refs):
        errors.append("REVIEWER_ATTESTATION_REFS_INVALID")
    if len(refs) != len(set(ref for ref in refs if isinstance(ref, str))):
        errors.append("REVIEWER_ATTESTATION_REFS_NOT_UNIQUE")

    status = record.get("review_status")
    author_type = record.get("author_type")
    completion_statuses = {
        "REVIEW_COMPLETE", "OWNER_DECISION_PENDING", "CORRECTION_IN_PROGRESS",
        "CORRECTION_PENDING_VERIFICATION", "CLOSED",
    }
    attestation_required = author_type in {"AI", "MIXED"} and status in completion_statuses
    if attestation_required and not refs:
        errors.append("AI_REVIEW_ARTIFACT_REQUIRES_HUMAN_ATTESTATION_REFERENCE")
    if not refs:
        return tuple(sorted(set(errors)))
    if errors:
        return tuple(sorted(set(errors)))

    scope = record.get("review_scope")
    if not isinstance(scope, Mapping):
        return ("REVIEW_SCOPE_OBJECT_REQUIRED",)
    scope_artifacts = scope.get("artifact_refs")
    if not isinstance(scope_artifacts, list) or any(
        not isinstance(item, str) or not item.strip() for item in scope_artifacts
    ):
        return ("REVIEW_SCOPE_ARTIFACT_REFS_INVALID",)

    expected_artifacts = set(scope_artifacts)
    expected_artifacts.add(record.get("record_ref"))
    try:
        expected_diff = review_record_attestation_digest(record)
    except Exception as exc:
        return (f"REVIEW_RECORD_ATTESTATION_DIGEST_FAILED:{type(exc).__name__}",)

    assignments = record.get("reviewer_assignments", [])
    assigned_reviewers = {
        item.get("reviewer_id") for item in assignments if isinstance(item, Mapping)
    } if isinstance(assignments, list) else set()
    authors = list(artifact_author_ids) if artifact_author_ids is not None else []
    record_author = record.get("record_author_id")
    if isinstance(record_author, str) and record_author.strip() and record_author not in authors:
        authors.append(record_author)

    seen_attestation_ids: set[str] = set()
    seen_reviewer_ids: set[str] = set()
    valid_count = 0

    for ref in refs:
        if not isinstance(ref, str) or not ref.strip():
            continue
        try:
            raw = attestation_resolver(ref)
        except Exception as exc:
            errors.append(f"ATTESTATION_RESOLVER_FAILED:{type(exc).__name__}")
            continue
        if raw is None:
            errors.append("ATTESTATION_REFERENCE_UNRESOLVED")
            continue
        if type(raw) is not bytes:
            errors.append("ATTESTATION_RESOLVER_RESULT_INVALID")
            continue
        try:
            attestation = _parse_attestation(raw)
        except (UnicodeDecodeError, ValueError, TypeError, json.JSONDecodeError) as exc:
            errors.append(f"ATTESTATION_RECORD_INVALID:{type(exc).__name__}")
            continue

        attestation_id = attestation.get("attestation_id")
        reviewer_id = attestation.get("reviewer_id")
        if not isinstance(attestation_id, str) or not attestation_id.strip():
            errors.append("ATTESTATION_ID_REQUIRED")
        elif attestation_id in seen_attestation_ids:
            errors.append("REVIEW_ATTESTATION_ID_DUPLICATE")
        else:
            seen_attestation_ids.add(attestation_id)

        if not isinstance(reviewer_id, str) or not reviewer_id.strip():
            errors.append("ATTESTATION_REVIEWER_ID_REQUIRED")
        elif reviewer_id not in assigned_reviewers:
            errors.append("ATTESTATION_REVIEWER_NOT_ASSIGNED")
        elif reviewer_id in seen_reviewer_ids:
            errors.append("REVIEWER_HAS_MULTIPLE_ATTESTATIONS")
        else:
            seen_reviewer_ids.add(reviewer_id)

        identity_fields = (
            ("contract_id", "CONTRACT_ID"),
            ("contract_revision", "CONTRACT_REVISION"),
            ("spec_hash", "SPEC_HASH"),
        )
        for field, label in identity_fields:
            if attestation.get(field) != record.get(field):
                errors.append(f"REVIEW_ATTESTATION_{label}_MISMATCH")

        if attestation.get("review_scope") != required_scope:
            errors.append("REVIEW_ATTESTATION_SCOPE_MISMATCH")
        if attestation.get("decision") != "ATTESTED":
            errors.append("REVIEW_ATTESTATION_DECISION_NOT_ATTESTED")

        reviewed_artifacts = attestation.get("reviewed_artifact_refs")
        if (
            not isinstance(reviewed_artifacts, list)
            or any(not isinstance(item, str) or not item.strip() for item in reviewed_artifacts)
            or len(reviewed_artifacts) != len(set(reviewed_artifacts))
            or set(reviewed_artifacts) != expected_artifacts
        ):
            errors.append("REVIEW_ATTESTATION_ARTIFACT_SET_MISMATCH")

        if attestation.get("reviewed_diff_sha256") != expected_diff:
            errors.append("REVIEW_ATTESTATION_DIFF_DIGEST_MISMATCH")

        reviewed_at = attestation.get("reviewed_at")
        expected_identity = {
            "contract_id": record.get("contract_id"),
            "contract_revision": record.get("contract_revision"),
            "spec_hash": record.get("spec_hash"),
            "reviewed_diff_sha256": expected_diff,
        }
        try:
            verification_errors = signature_verifier(
                attestation_raw=raw,
                trusted_registry_raw=trusted_registry_raw,
                expected_identity=expected_identity,
                trusted_registry_sha256=trusted_registry_sha256,
                attestation_schema=attestation_schema,
                registry_schema=registry_schema,
                required_scope=required_scope,
                artifact_author_ids=authors,
                independent_review_required=independent_review_required,
                at_time=reviewed_at,
            )
        except Exception as exc:
            errors.append(f"REVIEW_SIGNATURE_VERIFIER_FAILED:{type(exc).__name__}")
            continue
        errors.extend(verification_errors)
        if not verification_errors:
            valid_count += 1

    if attestation_required and valid_count == 0:
        errors.append("AI_REVIEW_COMPLETION_REQUIRES_VERIFIED_HUMAN_ATTESTATION")
    return tuple(sorted(set(errors)))
