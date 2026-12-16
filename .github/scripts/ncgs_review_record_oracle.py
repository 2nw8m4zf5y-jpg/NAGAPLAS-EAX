"""NON-NORMATIVE NCGS general review-record lifecycle candidate.

The model is deliberately separate from the NCGS contract lifecycle, reviewer
authority, owner-decision authority, and physical event-store implementation.
References to external records are opaque here and are not authenticated.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


_REVIEW_TRANSITIONS = {
    "DRAFT": {"ASSIGNED"},
    "ASSIGNED": {"IN_REVIEW"},
    "IN_REVIEW": {"REVIEW_COMPLETE"},
    "REVIEW_COMPLETE": {"OWNER_DECISION_PENDING", "CLOSED"},
    "OWNER_DECISION_PENDING": {"CORRECTION_IN_PROGRESS", "CLOSED"},
    "CORRECTION_IN_PROGRESS": {"CORRECTION_PENDING_VERIFICATION"},
    "CORRECTION_PENDING_VERIFICATION": {"CORRECTION_IN_PROGRESS", "CLOSED"},
    "CLOSED": set(),
}


def _nonblank(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _string_set(values: Any) -> set[str]:
    if not isinstance(values, list):
        return set()
    return {value for value in values if _nonblank(value)}


def validate_review_record(
    record: Mapping[str, Any],
    schema: Mapping[str, Any],
    *,
    required_review_roles: tuple[str, ...] | list[str] = (),
    require_independent_reviewer: bool = False,
) -> tuple[str, ...]:
    """Validate candidate schema plus cross-field review invariants."""
    if not isinstance(record, Mapping):
        return ("REVIEW_RECORD_OBJECT_REQUIRED",)
    if not isinstance(schema, Mapping):
        return ("REVIEW_RECORD_SCHEMA_REQUIRED",)

    errors: list[str] = []
    try:
        Draft202012Validator.check_schema(dict(schema))
        validator = Draft202012Validator(dict(schema), format_checker=FormatChecker())
        for issue in validator.iter_errors(dict(record)):
            location = "/".join(str(part) for part in issue.absolute_path)
            errors.append(f"REVIEW_RECORD_SCHEMA_INVALID:{location}:{issue.validator}")
    except Exception as exc:
        return (f"REVIEW_RECORD_SCHEMA_VALIDATION_FAILED:{type(exc).__name__}",)

    findings = record.get("findings", [])
    recommendations = record.get("recommendations", [])
    corrections = record.get("corrections", [])
    assignments = record.get("reviewer_assignments", [])
    status = record.get("review_status")

    def unique_ids(items: Any, key: str, label: str) -> set[str]:
        if not isinstance(items, list):
            return set()
        values = [item.get(key) for item in items if isinstance(item, Mapping)]
        valid = [value for value in values if _nonblank(value)]
        if len(valid) != len(values) or len(valid) != len(set(valid)):
            errors.append(f"{label}_IDS_MUST_BE_NONEMPTY_AND_UNIQUE")
        return set(valid)

    finding_ids = unique_ids(findings, "finding_id", "FINDING")
    unique_ids(recommendations, "recommendation_id", "RECOMMENDATION")
    unique_ids(corrections, "correction_id", "CORRECTION")
    assignment_ids = unique_ids(assignments, "assignment_id", "REVIEWER_ASSIGNMENT")

    reviewer_ids = [
        item.get("reviewer_id") for item in assignments if isinstance(item, Mapping)
    ] if isinstance(assignments, list) else []
    valid_reviewer_ids = [value for value in reviewer_ids if _nonblank(value)]
    if len(valid_reviewer_ids) != len(reviewer_ids):
        errors.append("REVIEWER_IDENTITIES_MUST_BE_NONEMPTY")
    if len(valid_reviewer_ids) != len(set(valid_reviewer_ids)):
        errors.append("REVIEWER_ASSIGNMENTS_MUST_NOT_DUPLICATE_REVIEWER")
    if isinstance(assignments, list) and len(assignment_ids) != len(assignments):
        errors.append("REVIEWER_ASSIGNMENT_IDENTITY_INVALID")

    scope = record.get("review_scope")
    raw_scope_requirements = scope.get("requirement_ids", []) if isinstance(scope, Mapping) else []
    scope_requirements = _string_set(raw_scope_requirements)
    if isinstance(raw_scope_requirements, list) and len(scope_requirements) != len(raw_scope_requirements):
        errors.append("REVIEW_SCOPE_REQUIREMENT_IDS_INVALID")

    for finding in findings if isinstance(findings, list) else ():
        if not isinstance(finding, Mapping):
            continue
        raw_required = finding.get("source_requirement_ids", [])
        required = _string_set(raw_required)
        if isinstance(raw_required, list) and len(required) != len(raw_required):
            errors.append("FINDING_REQUIREMENT_IDS_INVALID")
        if scope_requirements and not required.issubset(scope_requirements):
            errors.append("FINDING_REQUIREMENT_OUTSIDE_REVIEW_SCOPE")

    for recommendation in recommendations if isinstance(recommendations, list) else ():
        if not isinstance(recommendation, Mapping):
            continue
        refs = recommendation.get("finding_ids", [])
        if not isinstance(refs, list) or any(
            not _nonblank(value) or value not in finding_ids for value in refs
        ):
            errors.append("RECOMMENDATION_REFERENCES_UNKNOWN_FINDING")

    for correction in corrections if isinstance(corrections, list) else ():
        if not isinstance(correction, Mapping):
            continue
        finding_ref = correction.get("finding_id")
        if not _nonblank(finding_ref) or finding_ref not in finding_ids:
            errors.append("CORRECTION_REFERENCES_UNKNOWN_FINDING")

    roles = {
        item.get("review_role") for item in assignments
        if isinstance(item, Mapping) and _nonblank(item.get("review_role"))
    } if isinstance(assignments, list) else set()
    if not isinstance(required_review_roles, (tuple, list)):
        errors.append("REQUIRED_REVIEW_ROLES_INVALID")
        required_review_roles = ()
    for role in required_review_roles:
        if not _nonblank(role):
            errors.append("REQUIRED_REVIEW_ROLE_INVALID")
        elif role not in roles:
            errors.append(f"REQUIRED_REVIEW_ROLE_MISSING:{role}")
    if type(require_independent_reviewer) is not bool:
        errors.append("INDEPENDENT_REVIEW_POLICY_MUST_BE_BOOLEAN")
    elif require_independent_reviewer and "INDEPENDENT" not in roles:
        errors.append("INDEPENDENT_REVIEWER_ASSIGNMENT_REQUIRED")

    author_type = record.get("author_type")
    if isinstance(status, str) and status in {
        "REVIEW_COMPLETE", "OWNER_DECISION_PENDING", "CORRECTION_IN_PROGRESS",
        "CORRECTION_PENDING_VERIFICATION", "CLOSED",
    } and author_type in {"AI", "MIXED"}:
        if not record.get("reviewer_attestation_refs"):
            errors.append("AI_REVIEW_ARTIFACT_REQUIRES_HUMAN_ATTESTATION_REFERENCE")

    if isinstance(status, str) and status in {"CORRECTION_IN_PROGRESS", "CORRECTION_PENDING_VERIFICATION"}:
        if not record.get("owner_decision_refs"):
            errors.append("CORRECTION_REQUIRES_OWNER_DECISION_REFERENCE")
        if not corrections:
            errors.append("CORRECTION_STAGE_REQUIRES_CORRECTION_RECORD")

    if status == "CORRECTION_PENDING_VERIFICATION":
        if any(not correction.get("artifact_ref") or not correction.get("implementation_sha")
               for correction in corrections if isinstance(correction, Mapping)):
            errors.append("CORRECTION_ARTIFACT_AND_IMPLEMENTATION_SHA_REQUIRED")

    if status == "CLOSED":
        if not record.get("closure_basis_refs"):
            errors.append("CLOSED_REVIEW_REQUIRES_CLOSURE_BASIS")
        if any(finding.get("status") != "RESOLVED"
               for finding in findings if isinstance(finding, Mapping)):
            errors.append("CLOSED_REVIEW_CANNOT_CONTAIN_UNRESOLVED_FINDINGS")
        if recommendations and not record.get("owner_decision_refs"):
            errors.append("CLOSED_REVIEW_REQUIRES_OWNER_DECISION_REFERENCES")
        if any(not correction.get("verification_refs")
               for correction in corrections if isinstance(correction, Mapping)):
            errors.append("CLOSED_REVIEW_REQUIRES_VERIFIED_CORRECTION_REFERENCES")

    revision = record.get("record_revision")
    if type(revision) is int and revision == 1 and record.get("previous_record_ref") is not None:
        errors.append("INITIAL_REVIEW_RECORD_MUST_NOT_HAVE_PREDECESSOR")
    if type(revision) is int and revision > 1:
        if not _nonblank(record.get("previous_record_ref")):
            errors.append("REVIEW_RECORD_REVISION_REQUIRES_PREDECESSOR")

    return tuple(sorted(set(errors)))


def validate_review_transition(
    previous: Mapping[str, Any],
    current: Mapping[str, Any],
    schema: Mapping[str, Any],
    *,
    required_review_roles: tuple[str, ...] | list[str] = (),
    require_independent_reviewer: bool = False,
) -> tuple[str, ...]:
    """Check a transition between immutable candidate review-record snapshots.

    This does not prove append-only persistence or authenticate referenced
    reviewer, owner-decision, correction, or evidence artifacts.
    """
    if not isinstance(previous, Mapping) or not isinstance(current, Mapping):
        return ("REVIEW_RECORD_SNAPSHOTS_REQUIRED",)
    errors: list[str] = []
    errors.extend(validate_review_record(
        previous, schema, required_review_roles=required_review_roles,
        require_independent_reviewer=require_independent_reviewer,
    ))
    errors.extend(validate_review_record(
        current, schema, required_review_roles=required_review_roles,
        require_independent_reviewer=require_independent_reviewer,
    ))

    for field in ("review_id", "contract_id", "contract_revision", "spec_hash", "review_scope"):
        if previous.get(field) != current.get(field):
            errors.append(f"REVIEW_IDENTITY_OR_SCOPE_CHANGED:{field}")

    previous_revision = previous.get("record_revision")
    current_revision = current.get("record_revision")
    if type(previous_revision) is not int or type(current_revision) is not int or current_revision != previous_revision + 1:
        errors.append("REVIEW_RECORD_REVISION_MUST_INCREMENT_BY_ONE")
    if current.get("previous_record_ref") != previous.get("record_ref"):
        errors.append("REVIEW_RECORD_PREDECESSOR_REFERENCE_MISMATCH")
    if current.get("record_ref") == previous.get("record_ref"):
        errors.append("REVIEW_RECORD_REFERENCE_MUST_BE_IMMUTABLE_PER_REVISION")

    before = previous.get("review_status")
    after = current.get("review_status")
    allowed = _REVIEW_TRANSITIONS.get(before, set()) if isinstance(before, str) else set()
    if not isinstance(after, str) or after not in allowed:
        errors.append(f"ILLEGAL_REVIEW_STATUS_TRANSITION:{before}->{after}")

    if after == "OWNER_DECISION_PENDING":
        if not current.get("findings") and not current.get("recommendations"):
            errors.append("OWNER_DECISION_STAGE_REQUIRES_FINDING_OR_RECOMMENDATION")
    if after == "CORRECTION_IN_PROGRESS" and not current.get("owner_decision_refs"):
        errors.append("CORRECTION_REQUIRES_OWNER_DECISION_REFERENCE")

    return tuple(sorted(set(errors)))
