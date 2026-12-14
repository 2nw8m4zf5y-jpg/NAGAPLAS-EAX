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


def verify_typed_guard_evidence(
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
                    elif field == "author_type" and actual not in {"HUMAN", "AI", "MIXED"}:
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
