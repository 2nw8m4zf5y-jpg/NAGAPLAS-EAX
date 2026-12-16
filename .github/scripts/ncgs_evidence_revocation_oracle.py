"""Independent reference model for NCGS evidence-revocation recomputation.

Audit oracle only. Assumes revocation records already passed issuer-authority
and authenticity checks. Preserves source evidence and computes derived state.
"""
from copy import deepcopy
from datetime import datetime, timezone


def _parse_aware(value, field):
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field}:MISSING_OR_INVALID")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field}:INVALID_DATETIME") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}:TIMEZONE_REQUIRED")
    return parsed.astimezone(timezone.utc)


def derive_evidence_validity(evidence_records, revocation_records, as_of):
    now = _parse_aware(as_of, "as_of")
    records = [deepcopy(item) for item in evidence_records]
    by_id = {}
    for item in records:
        evidence_id = item.get("evidence_id")
        if not isinstance(evidence_id, str) or not evidence_id.strip():
            raise ValueError("EVIDENCE_ID_MISSING_OR_INVALID")
        if evidence_id in by_id:
            raise ValueError(f"DUPLICATE_EVIDENCE_ID:{evidence_id}")
        by_id[evidence_id] = item

    revoked = set()
    for revocation in revocation_records:
        target_type = revocation.get("target_type")
        if target_type == "DELEGATION":
            continue
        if target_type != "EVIDENCE":
            raise ValueError("UNKNOWN_REVOCATION_TARGET_TYPE")
        target_id = revocation.get("target_id")
        if target_id not in by_id:
            raise ValueError(f"REVOCATION_TARGET_NOT_FOUND:{target_id}")
        effective_from = _parse_aware(revocation.get("effective_from"), "effective_from")
        if effective_from <= now:
            revoked.add(target_id)

    derived = []
    for evidence_id, record in by_id.items():
        derived.append({
            "evidence_id": evidence_id,
            "derived_status": "REVOKED" if evidence_id in revoked else "VALID",
            "historical_result": record.get("result"),
            "artifact_refs": deepcopy(record.get("artifact_refs", [])),
            "record": deepcopy(record),
        })
    return tuple(derived)


def recompute_requirement_verification(requirement_id, derived_records, is_sufficient):
    if not callable(is_sufficient):
        raise TypeError("is_sufficient must be callable")
    sufficient_ids = []
    for item in derived_records:
        if item.get("derived_status") != "VALID":
            continue
        record = item.get("record", {})
        if record.get("requirement_id") == requirement_id and is_sufficient(record):
            sufficient_ids.append(item["evidence_id"])
    return {
        "requirement_id": requirement_id,
        "verification": "VERIFIED" if sufficient_ids else "UNVERIFIED",
        "sufficient_evidence_ids": tuple(sorted(sufficient_ids)),
    }


def evidence_gate_status(required_requirement_ids, requirement_states):
    missing = [
        requirement_id for requirement_id in required_requirement_ids
        if requirement_id not in requirement_states
        or requirement_states[requirement_id] != "VERIFIED"
    ]
    if missing:
        return {"status": "BLOCKED", "unverified_requirements": tuple(sorted(missing))}
    return {"status": "EVIDENCE_SUFFICIENT", "unverified_requirements": ()}
