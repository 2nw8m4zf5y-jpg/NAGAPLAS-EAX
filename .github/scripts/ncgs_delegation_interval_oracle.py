"""Independent semantic checks for NCGS delegation validity intervals.

Candidate research oracle only. It checks temporal interval validity and
evaluation-time boundaries. It does not verify signatures, trusted issuer
authority, approval records, scope, capabilities, revocation or persistence.
"""
from datetime import datetime, timezone


def _parse_aware_datetime(value, field):
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field}:MISSING_OR_INVALID")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field}:INVALID_DATETIME") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}:TIMEZONE_REQUIRED")
    return parsed.astimezone(timezone.utc)


def validate_delegation_interval(record):
    errors = []
    try:
        valid_from = _parse_aware_datetime(record.get("valid_from"), "valid_from")
    except ValueError as exc:
        errors.append(str(exc))
        valid_from = None
    try:
        expires_at = _parse_aware_datetime(record.get("expires_at"), "expires_at")
    except ValueError as exc:
        errors.append(str(exc))
        expires_at = None
    if valid_from is not None and expires_at is not None and valid_from >= expires_at:
        errors.append("EMPTY_OR_REVERSED_VALIDITY_INTERVAL")
    return tuple(sorted(set(errors)))


def delegation_time_status(record, instant):
    interval_errors = validate_delegation_interval(record)
    if interval_errors:
        return "INVALID_INTERVAL", interval_errors
    try:
        now = _parse_aware_datetime(instant, "evaluation_instant")
        valid_from = _parse_aware_datetime(record["valid_from"], "valid_from")
        expires_at = _parse_aware_datetime(record["expires_at"], "expires_at")
    except (ValueError, KeyError) as exc:
        return "INVALID_TIME_INPUT", (str(exc),)
    if now < valid_from:
        return "NOT_YET_VALID", ()
    if now >= expires_at:
        return "EXPIRED", ()
    return "WITHIN_VALIDITY_WINDOW", ()
