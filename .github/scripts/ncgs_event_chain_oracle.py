"""Independent NCGS lifecycle event-chain hash verifier.

The event hash input is RFC 8785 JCS UTF-8 bytes after omitting only
event_hash. previous_event_hash remains part of the hashed object.
"""
import hashlib
import json
import re
from typing import Any, Iterable

import rfc8785

_HASH_RE = re.compile(r"^[a-f0-9]{64}$")


class DuplicatePropertyError(ValueError):
    pass


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicatePropertyError(f"duplicate JSON property: {key}")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError(f"non-finite JSON number: {value}")


def parse_event_bytes(raw: bytes) -> dict[str, Any]:
    if not isinstance(raw, bytes):
        raise TypeError("event record must be raw bytes")
    text = raw.decode("utf-8", errors="strict")
    value = json.loads(
        text,
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
    )
    if not isinstance(value, dict):
        raise ValueError("event record must be a JSON object")
    return value


def canonical_event_bytes(event: dict[str, Any]) -> bytes:
    if not isinstance(event, dict):
        raise TypeError("event must be a JSON object")
    body = {key: value for key, value in event.items() if key != "event_hash"}
    return rfc8785.dumps(body)


def compute_event_hash(event: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_event_bytes(event)).hexdigest()


def verify_event_chain(
    raw_events: Iterable[bytes],
    event_schema: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Verify raw-byte JCS hash linkage and, when supplied, the event schema.

    The schema is a separate policy input. Supplying the current owner-decision
    candidate schema additionally requires immutable decision references and
    digests on approve/reject/reopen/withdraw/reinstate events.
    """
    validator = None
    if event_schema is not None:
        from jsonschema import Draft202012Validator, FormatChecker
        Draft202012Validator.check_schema(event_schema)
        validator = Draft202012Validator(event_schema, format_checker=FormatChecker())
    raw_events = list(raw_events)
    errors = []
    if not raw_events:
        return {"errors": ["EMPTY_EVENT_CHAIN"], "event_count": 0, "head_hash": None}

    seen_event_ids = set()
    chain_identity = None
    previous_hash = None
    previous_state = None
    parsed_events = []

    for index, raw in enumerate(raw_events):
        prefix = f"EVENT[{index}]"
        try:
            event = parse_event_bytes(raw)
        except (UnicodeDecodeError, json.JSONDecodeError, DuplicatePropertyError, ValueError, TypeError) as exc:
            errors.append(f"{prefix}:INVALID_EVENT_JSON:{type(exc).__name__}")
            continue

        parsed_events.append(event)
        if validator is not None:
            for issue in validator.iter_errors(event):
                location = "/".join(str(part) for part in issue.absolute_path)
                errors.append(
                    f"{prefix}:EVENT_SCHEMA_INVALID:{location}:{issue.validator}:{issue.message}"
                )
        event_id = event.get("event_id")
        if not isinstance(event_id, str) or not event_id:
            errors.append(f"{prefix}:EVENT_ID_MISSING")
        elif event_id in seen_event_ids:
            errors.append(f"{prefix}:DUPLICATE_EVENT_ID")
        else:
            seen_event_ids.add(event_id)

        sequence = event.get("sequence")
        if type(sequence) is not int or sequence != index + 1:
            errors.append(f"{prefix}:SEQUENCE_NOT_CONTIGUOUS")

        identity = (event.get("contract_id"), event.get("contract_revision"), event.get("spec_hash"))
        if any(not isinstance(part, str) or not part for part in identity):
            errors.append(f"{prefix}:CHAIN_IDENTITY_MISSING")
        elif chain_identity is None:
            chain_identity = identity
        elif identity != chain_identity:
            errors.append(f"{prefix}:CHAIN_IDENTITY_MISMATCH")

        declared_hash = event.get("event_hash")
        if not isinstance(declared_hash, str) or not _HASH_RE.fullmatch(declared_hash):
            errors.append(f"{prefix}:EVENT_HASH_INVALID")
        try:
            computed_hash = compute_event_hash(event)
            if declared_hash != computed_hash:
                errors.append(f"{prefix}:EVENT_HASH_MISMATCH")
        except Exception as exc:
            errors.append(f"{prefix}:JCS_CANONICALIZATION_FAILED:{type(exc).__name__}")

        linked_hash = event.get("previous_event_hash")
        if index > 0 and event.get("from_state") != previous_state:
            errors.append(f"{prefix}:STATE_CHAIN_DISCONTINUITY")
        if "previous_event_hash" not in event:
            errors.append(f"{prefix}:PREVIOUS_EVENT_HASH_FIELD_MISSING")
        if index == 0:
            if event.get("event_type") != "INITIALIZE":
                errors.append("EVENT[0]:GENESIS_NOT_INITIALIZE")
            if "from_state" not in event or event.get("from_state") is not None or event.get("to_state") != "DRAFT":
                errors.append("EVENT[0]:INITIALIZE_STATE_INVALID")
            if "previous_event_hash" not in event or linked_hash is not None:
                errors.append("EVENT[0]:GENESIS_PREVIOUS_HASH_NOT_NULL")
        else:
            if event.get("event_type") == "INITIALIZE":
                errors.append(f"{prefix}:MULTIPLE_INITIALIZE_EVENTS")
            if not isinstance(linked_hash, str) or not _HASH_RE.fullmatch(linked_hash):
                errors.append(f"{prefix}:PREVIOUS_EVENT_HASH_INVALID")
            elif linked_hash != previous_hash:
                errors.append(f"{prefix}:PREVIOUS_EVENT_HASH_MISMATCH")

        previous_hash = declared_hash if isinstance(declared_hash, str) else None
        previous_state = event.get("to_state")

    if len(parsed_events) != len(raw_events):
        errors.append("EVENT_CHAIN_CONTAINS_UNPARSEABLE_RECORDS")

    return {
        "errors": sorted(set(errors)),
        "event_count": len(raw_events),
        "head_hash": previous_hash if len(parsed_events) == len(raw_events) else None,
    }
