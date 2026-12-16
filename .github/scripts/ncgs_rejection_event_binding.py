"""Resolve and verify a reject event's exact immutable owner-decision bytes.

EAX-only research candidate. This composes the existing owner-decision
semantic oracle with strict event/decision parsing and candidate schemas.
It does not authenticate the injected resolver or owner-ID set, and it does
not verify the decision signature cryptographically.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

from ncgs_event_chain_oracle import compute_event_hash, parse_event_bytes
from ncgs_owner_decision_oracle import verify_owner_decision_binding

_SHA256 = re.compile(r"^[a-f0-9]{64}$")


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON property: {key}")
        result[key] = value
    return result


def _reject_constant(value: str):
    raise ValueError(f"non-finite JSON constant: {value}")


def _parse_decision_bytes(raw: bytes) -> dict[str, Any]:
    if type(raw) is not bytes:
        raise TypeError("owner decision must be exact bytes")
    value = json.loads(
        raw.decode("utf-8", errors="strict"),
        object_pairs_hook=_unique_pairs,
        parse_constant=_reject_constant,
    )
    if not isinstance(value, dict):
        raise ValueError("owner decision root must be an object")
    return value


def _schema_errors(value: Mapping[str, Any], schema: Mapping[str, Any], label: str) -> tuple[str, ...]:
    try:
        Draft202012Validator.check_schema(dict(schema))
        validator = Draft202012Validator(dict(schema), format_checker=FormatChecker())
        errors = []
        for issue in validator.iter_errors(value):
            location = "/".join(str(part) for part in issue.absolute_path)
            errors.append(f"{label}_SCHEMA_INVALID:{location}:{issue.validator}:{issue.message}")
        return tuple(sorted(set(errors)))
    except Exception as exc:
        return (f"{label}_SCHEMA_VALIDATION_FAILED:{type(exc).__name__}",)


def verify_rejection_event_binding(
    event_raw: bytes,
    decision_resolver: Mapping[str, bytes],
    authorized_owner_ids: tuple[str, ...] | list[str] | set[str] | frozenset[str],
    event_schema: Mapping[str, Any],
    owner_decision_schema: Mapping[str, Any],
    rejection_decision_schema: Mapping[str, Any],
) -> tuple[str, ...]:
    """Resolve event.owner_decision_ref and bind the exact decision bytes.

    The event's event_hash is checked using the existing NCGS JCS rule
    (omit only event_hash). The referenced decision is separately bound by
    SHA-256 of its exact stored bytes, not by re-serialized JSON.
    """
    if type(event_raw) is not bytes:
        return ("EVENT_BYTES_REQUIRED",)
    if not isinstance(decision_resolver, Mapping):
        return ("OWNER_DECISION_RESOLVER_REQUIRED",)
    if isinstance(authorized_owner_ids, (str, bytes)) or not isinstance(
        authorized_owner_ids, (tuple, list, set, frozenset)
    ):
        return ("AUTHORIZED_OWNER_IDS_INVALID",)
    if any(not isinstance(item, str) or not item.strip() for item in authorized_owner_ids):
        return ("AUTHORIZED_OWNER_IDS_INVALID",)
    for label, schema in (
        ("EVENT", event_schema),
        ("OWNER_DECISION", owner_decision_schema),
        ("REJECTION_DECISION", rejection_decision_schema),
    ):
        if not isinstance(schema, Mapping):
            return (f"{label}_SCHEMA_REQUIRED",)

    try:
        event = parse_event_bytes(event_raw)
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError) as exc:
        return (f"EVENT_BYTES_INVALID:{type(exc).__name__}",)

    errors = list(_schema_errors(event, event_schema, "EVENT"))
    if errors:
        return tuple(sorted(set(errors)))

    if event.get("event_type") != "reject":
        errors.append("EVENT_TYPE_NOT_REJECT")
    if event.get("from_state") != "IN_REVIEW" or event.get("to_state") != "REJECTED":
        errors.append("REJECTION_EVENT_STATE_PAIR_INVALID")

    declared_event_hash = event.get("event_hash")
    if not isinstance(declared_event_hash, str) or not _SHA256.fullmatch(declared_event_hash):
        errors.append("EVENT_HASH_INVALID")
    else:
        try:
            if compute_event_hash(event) != declared_event_hash:
                errors.append("EVENT_HASH_MISMATCH")
        except Exception as exc:
            errors.append(f"EVENT_HASH_CANONICALIZATION_FAILED:{type(exc).__name__}")

    decision_ref = event.get("owner_decision_ref")
    if not isinstance(decision_ref, str) or not decision_ref.strip():
        errors.append("OWNER_DECISION_REFERENCE_REQUIRED")
        return tuple(sorted(set(errors)))
    decision_digest = event.get("owner_decision_sha256")
    if not isinstance(decision_digest, str) or not _SHA256.fullmatch(decision_digest):
        errors.append("OWNER_DECISION_DIGEST_INVALID")
        return tuple(sorted(set(errors)))

    decision_raw = decision_resolver.get(decision_ref)
    if type(decision_raw) is not bytes:
        errors.append("OWNER_DECISION_REFERENCE_UNRESOLVED")
        return tuple(sorted(set(errors)))
    actual_digest = hashlib.sha256(decision_raw).hexdigest()
    if actual_digest != decision_digest:
        errors.append("OWNER_DECISION_RAW_BYTES_DIGEST_MISMATCH")
        return tuple(sorted(set(errors)))

    try:
        decision = _parse_decision_bytes(decision_raw)
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError) as exc:
        errors.append(f"OWNER_DECISION_BYTES_INVALID:{type(exc).__name__}")
        return tuple(sorted(set(errors)))

    if decision.get("decision_id") != decision_ref:
        errors.append("OWNER_DECISION_ID_REFERENCE_MISMATCH")
    errors.extend(_schema_errors(decision, owner_decision_schema, "OWNER_DECISION"))
    errors.extend(_schema_errors(decision, rejection_decision_schema, "REJECTION_DECISION"))
    if errors:
        return tuple(sorted(set(errors)))

    try:
        errors.extend(
            verify_owner_decision_binding(
                decision,
                event,
                decision_raw,
                authorized_owner_ids,
            )
        )
    except Exception as exc:
        errors.append(f"OWNER_DECISION_ORACLE_FAILED:{type(exc).__name__}")
    return tuple(sorted(set(errors)))
