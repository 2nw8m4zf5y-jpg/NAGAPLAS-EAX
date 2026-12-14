"""Typed lifecycle guard-evidence resolver for NCGS research candidates.

The per-event evidence-kind policy is an explicit caller input because Rev0.3.2
does not enumerate canonical evidence record types or reference fields. This
module verifies reference shape, exact bytes, declared type and contract
identity. It does not judge the substantive sufficiency of evidence.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Mapping

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_KIND = re.compile(r"^[A-Z][A-Z0-9_]{1,63}$")
_REF_FIELDS = {"kind", "ref", "sha256"}
_IDENTITY_FIELDS = ("contract_id", "contract_revision", "spec_hash")


def _unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"DUPLICATE_JSON_PROPERTY:{key}")
        value[key] = item
    return value


def _reject_constant(value):
    raise ValueError(f"NON_FINITE_JSON_NUMBER:{value}")


def _parse_record(raw: bytes) -> dict[str, Any]:
    if type(raw) is not bytes:
        raise TypeError("EVIDENCE_RECORD_MUST_BE_BYTES")
    value = json.loads(
        raw.decode("utf-8", errors="strict"),
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
    )
    if not isinstance(value, dict):
        raise ValueError("EVIDENCE_RECORD_ROOT_NOT_OBJECT")
    return value


def _verify_typed_guard_evidence_with_context(
    event: Mapping[str, Any],
    expected_identity: Mapping[str, str],
    required_kinds_by_event: Mapping[str, Mapping[str, int]],
    evidence_resolver: Mapping[str, bytes],
    event_reference_fields: Mapping[str, Mapping[str, str]] | None = None,
    conditional_guards: Mapping[str, Any] | None = None,
    guard_context: Mapping[str, Any] | None = None,
) -> tuple[str, ...]:
    """Resolve and verify all typed guard references for one lifecycle event.

    Evidence references are candidate immutable record IDs. Each resolved JSON
    record must carry record_id, record_type, contract_id, contract_revision
    and spec_hash. Required evidence kinds and minimum multiplicities are
    supplied explicitly. Conditional guards are evaluated only from the separately supplied candidate policy and caller-supplied guard context; this oracle does not authenticate that context, and author_type is never inferred from event actor_type.
    """
    errors = []
    if not isinstance(event, Mapping):
        return ("EVENT_OBJECT_REQUIRED",)
    if not isinstance(expected_identity, Mapping):
        return ("EXPECTED_CONTRACT_IDENTITY_REQUIRED",)
    for field in _IDENTITY_FIELDS:
        expected = expected_identity.get(field)
        if not isinstance(expected, str) or not expected.strip():
            errors.append(f"EXPECTED_IDENTITY_{field.upper()}_REQUIRED")
        elif event.get(field) != expected:
            errors.append(f"EVENT_{field.upper()}_MISMATCH")

    event_type = event.get("event_type")
    if not isinstance(event_type, str) or not event_type:
        errors.append("EVENT_TYPE_REQUIRED")
        policy = None
    else:
        policy = required_kinds_by_event.get(event_type) if isinstance(required_kinds_by_event, Mapping) else None
    if not isinstance(policy, Mapping):
        errors.append("GUARD_EVIDENCE_POLICY_MISSING")
        policy = {}

    normalized_policy = {}
    for kind, minimum in policy.items():
        if not isinstance(kind, str) or not _KIND.fullmatch(kind):
            errors.append("GUARD_EVIDENCE_POLICY_KIND_INVALID")
            continue
        if type(minimum) is not int or minimum < 0:
            errors.append(f"GUARD_EVIDENCE_POLICY_COUNT_INVALID:{kind}")
            continue
        normalized_policy[kind] = minimum

    if conditional_guards is None:
        errors.append("CONDITIONAL_GUARD_POLICY_REQUIRED")
    elif not isinstance(conditional_guards, Mapping):
        errors.append("CONDITIONAL_GUARD_POLICY_INVALID")
    else:
        rules = conditional_guards.get(event_type, [])
        if not isinstance(rules, list):
            errors.append(f"CONDITIONAL_GUARD_POLICY_INVALID:{event_type}")
        else:
            for rule_index, rule in enumerate(rules):
                prefix = f"CONDITIONAL_GUARD[{rule_index}]"
                if not isinstance(rule, Mapping) or set(rule) != {"when", "require"}:
                    errors.append(f"{prefix}:POLICY_SHAPE_INVALID")
                    continue
                when = rule.get("when")
                required = rule.get("require")
                if (
                    not isinstance(when, Mapping) or not when
                    or not isinstance(required, list) or not required
                ):
                    errors.append(f"{prefix}:POLICY_SHAPE_INVALID")
                    continue
                matched = True
                rule_valid = True
                for field, allowed in when.items():
                    if (
                        not isinstance(field, str) or not field.strip()
                        or not isinstance(allowed, list) or not allowed
                        or any(not isinstance(value, str) or not value.strip() for value in allowed)
                    ):
                        errors.append(f"{prefix}:CONDITION_INVALID")
                        rule_valid = False
                        matched = False
                        continue
                    if field == "from_state":
                        actual = event.get("from_state")
                    else:
                        actual = guard_context.get(field) if isinstance(guard_context, Mapping) else None
                    if not isinstance(actual, str) or not actual.strip():
                        errors.append(f"CONDITIONAL_GUARD_CONTEXT_MISSING:{field}")
                        rule_valid = False
                        matched = False
                    elif field == "author_type" and actual not in {"HUMAN", "AI", "AUTOMATION", "MIXED"}:
                        errors.append("CONDITIONAL_GUARD_CONTEXT_VALUE_INVALID:author_type")
                        rule_valid = False
                        matched = False
                    elif actual not in allowed:
                        matched = False
                normalized_required = []
                for kind in required:
                    if not isinstance(kind, str) or not _KIND.fullmatch(kind):
                        errors.append(f"{prefix}:REQUIRED_KIND_INVALID")
                        rule_valid = False
                    else:
                        normalized_required.append(kind)
                if rule_valid and matched:
                    for kind in normalized_required:
                        normalized_policy[kind] = max(normalized_policy.get(kind, 0), 1)

    refs = event.get("guard_evidence_refs")
    if not isinstance(refs, list):
        errors.append("GUARD_EVIDENCE_REFS_REQUIRED")
        refs = []

    if not isinstance(evidence_resolver, Mapping):
        errors.append("EVIDENCE_RESOLVER_REQUIRED")
        evidence_resolver = {}

    counts = {kind: 0 for kind in normalized_policy}
    resolved_refs_by_kind: dict[str, set[str]] = {}
    seen_refs = set()
    for index, item in enumerate(refs):
        prefix = f"GUARD_REF[{index}]"
        if not isinstance(item, dict) or set(item) != _REF_FIELDS:
            errors.append(f"{prefix}:REFERENCE_SHAPE_INVALID")
            continue
        kind, ref, declared_sha = item.get("kind"), item.get("ref"), item.get("sha256")
        if not isinstance(kind, str) or not _KIND.fullmatch(kind):
            errors.append(f"{prefix}:KIND_INVALID")
            continue
        if kind not in normalized_policy:
            errors.append(f"{prefix}:KIND_NOT_ALLOWED_FOR_EVENT")
            continue
        if not isinstance(ref, str) or not ref.strip():
            errors.append(f"{prefix}:REFERENCE_ID_INVALID")
            continue
        if ref in seen_refs:
            errors.append(f"{prefix}:DUPLICATE_REFERENCE_ID")
            continue
        seen_refs.add(ref)
        if not isinstance(declared_sha, str) or not _SHA256.fullmatch(declared_sha):
            errors.append(f"{prefix}:SHA256_INVALID")
            continue
        raw = evidence_resolver.get(ref)
        if type(raw) is not bytes:
            errors.append(f"{prefix}:REFERENCE_UNRESOLVED")
            continue
        actual_sha = hashlib.sha256(raw).hexdigest()
        if actual_sha != declared_sha:
            errors.append(f"{prefix}:RAW_BYTES_SHA256_MISMATCH")
            continue
        try:
            record = _parse_record(raw)
        except (UnicodeDecodeError, ValueError, TypeError) as exc:
            errors.append(f"{prefix}:EVIDENCE_JSON_INVALID:{type(exc).__name__}")
            continue
        if record.get("record_id") != ref:
            errors.append(f"{prefix}:RECORD_ID_MISMATCH")
        if record.get("record_type") != kind:
            errors.append(f"{prefix}:RECORD_TYPE_MISMATCH")
        for field in _IDENTITY_FIELDS:
            if record.get(field) != expected_identity.get(field):
                errors.append(f"{prefix}:RECORD_{field.upper()}_MISMATCH")
        if not any(code.startswith(f"{prefix}:") for code in errors):
            counts[kind] += 1
            resolved_refs_by_kind.setdefault(kind, set()).add(ref)

    field_policy = {}
    if event_reference_fields is not None:
        if not isinstance(event_reference_fields, Mapping):
            errors.append("EVENT_REFERENCE_FIELD_POLICY_INVALID")
        else:
            candidate_fields = event_reference_fields.get(event_type, {})
            if not isinstance(candidate_fields, Mapping):
                errors.append("EVENT_REFERENCE_FIELD_POLICY_INVALID")
            else:
                field_policy = candidate_fields
    for field, kind in field_policy.items():
        if not isinstance(field, str) or not isinstance(kind, str) or kind not in normalized_policy:
            errors.append("EVENT_REFERENCE_FIELD_POLICY_ENTRY_INVALID")
            continue
        value = event.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"EVENT_REFERENCE_FIELD_MISSING:{field}")
        elif value not in resolved_refs_by_kind.get(kind, set()):
            errors.append(f"EVENT_REFERENCE_FIELD_NOT_BOUND:{field}")

    for kind, minimum in normalized_policy.items():
        if counts.get(kind, 0) < minimum:
            errors.append(f"REQUIRED_GUARD_EVIDENCE_MISSING:{kind}")
    return tuple(sorted(set(errors)))


def _jcs_sha256_without(record: Mapping[str, Any], omitted_field: str) -> str:
    import rfc8785
    payload = {key: value for key, value in record.items() if key != omitted_field}
    return hashlib.sha256(rfc8785.dumps(payload)).hexdigest()


def resolve_authenticated_guard_context(
    metadata_raw: bytes,
    event_raw: bytes,
    expected_identity: Mapping[str, str],
    trusted_meta_hash: str,
    trusted_event_hash: str,
    metadata_schema: Mapping[str, Any],
    event_schema: Mapping[str, Any],
) -> tuple[tuple[str, ...], dict[str, Any] | None, dict[str, Any] | None]:
    """Derive conditional-guard context from pinned metadata and event bytes.

    trusted_meta_hash MUST come from an independently verified baseline or
    registry pin. trusted_event_hash MUST come from an independently trusted
    event-chain checkpoint or witness. Self-declared hashes are not trust
    anchors. Metadata must be the current projection for this exact event.
    """
    errors: list[str] = []
    metadata = None
    event = None
    try:
        metadata = _parse_record(metadata_raw)
    except (UnicodeDecodeError, ValueError, TypeError, json.JSONDecodeError) as exc:
        errors.append(f"METADATA_RECORD_INVALID:{type(exc).__name__}")
    try:
        event = _parse_record(event_raw)
    except (UnicodeDecodeError, ValueError, TypeError, json.JSONDecodeError) as exc:
        errors.append(f"EVENT_RECORD_INVALID:{type(exc).__name__}")

    if not isinstance(expected_identity, Mapping):
        errors.append("EXPECTED_CONTRACT_IDENTITY_REQUIRED")
        expected_identity = {}
    for field in _IDENTITY_FIELDS:
        value = expected_identity.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"EXPECTED_IDENTITY_{field.upper()}_REQUIRED")

    if not isinstance(trusted_meta_hash, str) or not _SHA256.fullmatch(trusted_meta_hash):
        errors.append("TRUSTED_META_HASH_REQUIRED")
    if not isinstance(trusted_event_hash, str) or not _SHA256.fullmatch(trusted_event_hash):
        errors.append("TRUSTED_EVENT_HASH_REQUIRED")
    if not isinstance(metadata_schema, Mapping):
        errors.append("METADATA_SCHEMA_REQUIRED")
    if not isinstance(event_schema, Mapping):
        errors.append("EVENT_SCHEMA_REQUIRED")

    if isinstance(metadata, dict):
        try:
            from jsonschema import Draft202012Validator, FormatChecker
            Draft202012Validator.check_schema(dict(metadata_schema))
            validator = Draft202012Validator(dict(metadata_schema), format_checker=FormatChecker())
            for issue in validator.iter_errors(metadata):
                location = "/".join(str(part) for part in issue.absolute_path)
                errors.append(f"METADATA_SCHEMA_INVALID:{location}:{issue.validator}")
        except Exception as exc:
            errors.append(f"METADATA_SCHEMA_VALIDATION_FAILED:{type(exc).__name__}")

        for source_field, identity_field in (
            ("contract_id", "contract_id"),
            ("revision", "contract_revision"),
            ("spec_hash", "spec_hash"),
        ):
            if metadata.get(source_field) != expected_identity.get(identity_field):
                errors.append(f"METADATA_{source_field.upper()}_MISMATCH")

        declared_meta_hash = metadata.get("meta_hash")
        if not isinstance(declared_meta_hash, str) or not _SHA256.fullmatch(declared_meta_hash):
            errors.append("METADATA_META_HASH_INVALID")
        else:
            try:
                computed_meta_hash = _jcs_sha256_without(metadata, "meta_hash")
                if computed_meta_hash != declared_meta_hash:
                    errors.append("METADATA_META_HASH_MISMATCH")
                if isinstance(trusted_meta_hash, str) and computed_meta_hash != trusted_meta_hash:
                    errors.append("METADATA_TRUSTED_PIN_MISMATCH")
            except Exception as exc:
                errors.append(f"METADATA_JCS_FAILED:{type(exc).__name__}")

    if isinstance(event, dict):
        try:
            from jsonschema import Draft202012Validator, FormatChecker
            Draft202012Validator.check_schema(dict(event_schema))
            validator = Draft202012Validator(dict(event_schema), format_checker=FormatChecker())
            for issue in validator.iter_errors(event):
                location = "/".join(str(part) for part in issue.absolute_path)
                errors.append(f"EVENT_SCHEMA_INVALID:{location}:{issue.validator}")
        except Exception as exc:
            errors.append(f"EVENT_SCHEMA_VALIDATION_FAILED:{type(exc).__name__}")

        for field in _IDENTITY_FIELDS:
            if event.get(field) != expected_identity.get(field):
                errors.append(f"EVENT_{field.upper()}_MISMATCH")

        event_id = event.get("event_id")
        if not isinstance(event_id, str) or not event_id.strip():
            errors.append("EVENT_ID_INVALID")
        elif isinstance(metadata, dict):
            if metadata.get("current_transition_event_id") != event_id:
                errors.append("METADATA_CURRENT_EVENT_ID_MISMATCH")
            refs = metadata.get("lifecycle_event_refs")
            if not isinstance(refs, list) or refs.count(event_id) != 1:
                errors.append("METADATA_EVENT_REFERENCE_NOT_UNIQUE")

        if isinstance(metadata, dict) and metadata.get("lifecycle_state") != event.get("to_state"):
            errors.append("METADATA_EVENT_STATE_PROJECTION_MISMATCH")

        declared_event_hash = event.get("event_hash")
        if not isinstance(declared_event_hash, str) or not _SHA256.fullmatch(declared_event_hash):
            errors.append("EVENT_HASH_INVALID")
        else:
            try:
                computed_event_hash = _jcs_sha256_without(event, "event_hash")
                if computed_event_hash != declared_event_hash:
                    errors.append("EVENT_HASH_MISMATCH")
                if isinstance(trusted_event_hash, str) and computed_event_hash != trusted_event_hash:
                    errors.append("EVENT_TRUSTED_PIN_MISMATCH")
            except Exception as exc:
                errors.append(f"EVENT_JCS_FAILED:{type(exc).__name__}")

    if errors:
        return tuple(sorted(set(errors))), None, None
    context = {"author_type": metadata["author_type"], "from_state": event["from_state"]}
    return (), event, context


def verify_typed_guard_evidence(
    metadata_raw: bytes,
    event_raw: bytes,
    expected_identity: Mapping[str, str],
    trusted_meta_hash: str,
    trusted_event_hash: str,
    metadata_schema: Mapping[str, Any],
    event_schema: Mapping[str, Any],
    required_kinds_by_event: Mapping[str, Mapping[str, int]],
    evidence_resolver: Mapping[str, bytes],
    event_reference_fields: Mapping[str, Mapping[str, str]] | None = None,
    conditional_guards: Mapping[str, Any] | None = None,
) -> tuple[str, ...]:
    """Public fail-closed verifier; conditional context is never caller supplied."""
    provenance_errors, event, guard_context = resolve_authenticated_guard_context(
        metadata_raw, event_raw, expected_identity, trusted_meta_hash,
        trusted_event_hash, metadata_schema, event_schema,
    )
    if provenance_errors:
        return provenance_errors
    if event is None or guard_context is None:
        return ("AUTHENTICATED_GUARD_CONTEXT_UNAVAILABLE",)
    return _verify_typed_guard_evidence_with_context(
        event, expected_identity, required_kinds_by_event, evidence_resolver,
        event_reference_fields, conditional_guards, guard_context,
    )
