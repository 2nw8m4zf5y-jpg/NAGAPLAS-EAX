"""EAX-only Ed25519 verifier for immutable NCGS owner approval decisions.

Non-normative research candidate. The expected owner-registry digest must come
from an independently trusted Owner-controlled root. A caller-supplied digest
does not by itself establish authority or key custody.
"""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Mapping
import rfc8785
from jsonschema import Draft202012Validator, FormatChecker
from ncgs_approval_binding_oracle import verify_approval_binding
from ncgs_review_signature_oracle import verify_ed25519_signature

_OWNER_APPROVAL_CONTEXT = "NCGS/OWNER-APPROVAL-DECISION/v1"

def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON property: {key}")
        result[key] = value
    return result

def _reject_constant(value: str):
    raise ValueError(f"non-finite JSON constant: {value}")

def _parse_strict(raw: bytes, label: str) -> dict[str, Any]:
    if type(raw) is not bytes:
        raise TypeError(f"{label} must be exact bytes")
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs, parse_constant=_reject_constant)
    if not isinstance(value, dict):
        raise ValueError(f"{label} root must be an object")
    return value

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

def _schema_errors(instance: Mapping[str, Any], schema: Mapping[str, Any], label: str):
    errors = []
    try:
        Draft202012Validator.check_schema(dict(schema))
        validator = Draft202012Validator(dict(schema), format_checker=FormatChecker())
        for issue in validator.iter_errors(instance):
            location = "/".join(str(part) for part in issue.absolute_path)
            errors.append(f"{label}_SCHEMA_INVALID:{location}:{issue.validator}")
    except Exception as exc:
        errors.append(f"{label}_SCHEMA_VALIDATION_FAILED:{type(exc).__name__}")
    return tuple(sorted(set(errors)))

def build_owner_approval_signature_payload(decision: Mapping[str, Any], *, context: str = _OWNER_APPROVAL_CONTEXT) -> bytes:
    """Domain-separate the signed decision; omit only signature.value."""
    if not isinstance(decision, Mapping):
        raise TypeError("approval decision object required")
    if not isinstance(context, str) or not context.strip():
        raise ValueError("signature context required")
    payload_record = json.loads(json.dumps(dict(decision)))
    envelope = payload_record.get("signature")
    if not isinstance(envelope, dict) or set(envelope) != {"algorithm", "key_id", "value"}:
        raise ValueError("signature envelope must contain exactly algorithm, key_id and value")
    envelope.pop("value")
    return context.encode("utf-8") + b"\n" + rfc8785.dumps(payload_record)

def verify_signed_owner_approval_decision(
    decision: Mapping[str, Any], event: Mapping[str, Any], decision_raw: bytes,
    trusted_registry_raw: bytes, trusted_registry_sha256: str,
    decision_schema: Mapping[str, Any], registry_schema: Mapping[str, Any], *,
    contract_author_type: str = "HUMAN", node_executable: str = "node",
) -> tuple[str, ...]:
    """Verify exact decision bytes, owner authority snapshot, signature and event binding."""
    if not isinstance(decision, Mapping):
        return ("APPROVAL_DECISION_OBJECT_REQUIRED",)
    if not isinstance(event, Mapping):
        return ("APPROVAL_EVENT_OBJECT_REQUIRED",)
    if not isinstance(decision_schema, Mapping):
        return ("APPROVAL_DECISION_SCHEMA_REQUIRED",)
    if not isinstance(registry_schema, Mapping):
        return ("OWNER_REGISTRY_SCHEMA_REQUIRED",)
    errors: list[str] = []
    try:
        decoded = _parse_strict(decision_raw, "approval decision")
        if decoded != dict(decision):
            errors.append("APPROVAL_DECISION_BYTES_OBJECT_MISMATCH")
    except (UnicodeDecodeError, ValueError, TypeError, json.JSONDecodeError) as exc:
        errors.append(f"APPROVAL_DECISION_BYTES_INVALID:{type(exc).__name__}")
    try:
        registry = _parse_strict(trusted_registry_raw, "trusted owner registry")
    except (UnicodeDecodeError, ValueError, TypeError, json.JSONDecodeError) as exc:
        return tuple(sorted(set(errors + [f"OWNER_REGISTRY_BYTES_INVALID:{type(exc).__name__}"])))
    errors.extend(_schema_errors(decision, decision_schema, "APPROVAL_DECISION"))
    errors.extend(_schema_errors(registry, registry_schema, "OWNER_REGISTRY"))
    if errors:
        return tuple(sorted(set(errors)))
    try:
        actual_pin = hashlib.sha256(rfc8785.dumps(registry)).hexdigest()
    except Exception as exc:
        return tuple(sorted(set(errors + [f"OWNER_REGISTRY_CANONICALIZATION_FAILED:{type(exc).__name__}"])))
    if not isinstance(trusted_registry_sha256, str) or len(trusted_registry_sha256) != 64:
        errors.append("OWNER_REGISTRY_TRUST_PIN_REQUIRED")
    elif actual_pin != trusted_registry_sha256:
        errors.append("OWNER_REGISTRY_TRUST_PIN_MISMATCH")
    if errors:
        return tuple(sorted(set(errors)))

    owners = registry.get("owners")
    if not isinstance(owners, list):
        return tuple(sorted(set(errors + ["OWNER_REGISTRY_LIST_INVALID"])))
    owner_ids = [item.get("owner_id") for item in owners if isinstance(item, dict)]
    if len(owner_ids) != len(owners) or len(set(owner_ids)) != len(owner_ids):
        return tuple(sorted(set(errors + ["OWNER_REGISTRY_IDENTITIES_NOT_UNIQUE"])))
    owner_id = decision.get("approving_owner_id")
    matches = [item for item in owners if item.get("owner_id") == owner_id]
    if len(matches) != 1:
        return tuple(sorted(set(errors + ["APPROVING_OWNER_NOT_IN_TRUSTED_REGISTRY"])))
    owner = matches[0]
    if owner.get("revoked") is not False:
        errors.append("APPROVING_OWNER_REVOKED_OR_INVALID")
    if owner.get("identity_ref") != decision.get("authenticated_identity_ref"):
        errors.append("APPROVING_OWNER_IDENTITY_MISMATCH")
    authority_refs = owner.get("authority_refs")
    if not isinstance(authority_refs, list) or decision.get("authority_ref") not in authority_refs:
        errors.append("APPROVING_OWNER_AUTHORITY_REF_NOT_AUTHORIZED")
    approved_at = _timestamp(decision.get("approved_at"))
    owner_from, owner_until = _timestamp(owner.get("valid_from")), _timestamp(owner.get("valid_until"))
    if owner_from is None or owner_until is None or owner_from >= owner_until:
        errors.append("APPROVING_OWNER_VALIDITY_INTERVAL_INVALID")
    elif approved_at is not None and not (owner_from <= approved_at < owner_until):
        errors.append("APPROVING_OWNER_OUTSIDE_VALIDITY_INTERVAL")

    scope = decision.get("scope")
    if not isinstance(scope, Mapping):
        errors.append("APPROVAL_SCOPE_INVALID")
    else:
        scope_type = scope.get("scope_type")
        if scope_type not in owner.get("allowed_scope_types", []):
            errors.append("APPROVAL_SCOPE_TYPE_NOT_AUTHORIZED")
        if scope_type == "REQUIREMENT_SET":
            requested, allowed = scope.get("requirement_ids"), owner.get("allowed_requirement_ids")
            if not isinstance(requested, list) or not isinstance(allowed, list) or not set(requested).issubset(set(allowed)):
                errors.append("APPROVAL_REQUIREMENT_SCOPE_NOT_AUTHORIZED")

    keys, key_ids = owner.get("keys"), owner.get("key_ids")
    if not isinstance(keys, list) or not isinstance(key_ids, list):
        return tuple(sorted(set(errors + ["APPROVING_OWNER_KEY_REGISTRY_INVALID"])))
    listed_key_ids = [item.get("key_id") for item in keys if isinstance(item, dict)]
    if len(listed_key_ids) != len(keys) or len(set(listed_key_ids)) != len(listed_key_ids):
        return tuple(sorted(set(errors + ["APPROVING_OWNER_KEY_IDS_NOT_UNIQUE"])))
    if set(listed_key_ids) != set(key_ids):
        return tuple(sorted(set(errors + ["APPROVING_OWNER_KEY_INDEX_MISMATCH"])))
    envelope = decision.get("signature")
    if not isinstance(envelope, Mapping) or set(envelope) != {"algorithm", "key_id", "value"}:
        return tuple(sorted(set(errors + ["OWNER_APPROVAL_SIGNATURE_ENVELOPE_INVALID"])))
    if envelope.get("algorithm") != "Ed25519":
        errors.append("OWNER_APPROVAL_SIGNATURE_ALGORITHM_INVALID")
    key_id = envelope.get("key_id")
    selected = [item for item in keys if item.get("key_id") == key_id]
    if len(selected) != 1 or key_id not in key_ids:
        return tuple(sorted(set(errors + ["OWNER_APPROVAL_SIGNING_KEY_NOT_AUTHORIZED"])))
    key = selected[0]
    if key.get("algorithm") != "Ed25519":
        errors.append("OWNER_APPROVAL_KEY_ALGORITHM_INVALID")
    if key.get("revoked") is not False:
        errors.append("OWNER_APPROVAL_KEY_REVOKED_OR_INVALID")
    key_from, key_until = _timestamp(key.get("valid_from")), _timestamp(key.get("valid_until"))
    if key_from is None or key_until is None or key_from >= key_until:
        errors.append("OWNER_APPROVAL_KEY_VALIDITY_INTERVAL_INVALID")
    elif approved_at is not None and not (key_from <= approved_at < key_until):
        errors.append("OWNER_APPROVAL_KEY_OUTSIDE_VALIDITY_INTERVAL")
    if key_from and key_until and owner_from and owner_until and not (owner_from <= key_from < key_until <= owner_until):
        errors.append("OWNER_APPROVAL_KEY_EXCEEDS_OWNER_AUTHORITY_INTERVAL")
    if errors:
        return tuple(sorted(set(errors)))

    try:
        payload = build_owner_approval_signature_payload(decision)
    except (TypeError, ValueError) as exc:
        return (f"OWNER_APPROVAL_SIGNATURE_PAYLOAD_INVALID:{type(exc).__name__}",)
    signature_errors = verify_ed25519_signature(payload, key.get("public_key_b64"), envelope.get("value"), node_executable=node_executable)
    for error in signature_errors:
        if error == "REVIEW_SIGNATURE_INVALID":
            errors.append("OWNER_APPROVAL_SIGNATURE_INVALID")
        elif error == "REVIEW_PUBLIC_KEY_BYTES_INVALID":
            errors.append("OWNER_APPROVAL_PUBLIC_KEY_BYTES_INVALID")
        elif error == "REVIEW_SIGNATURE_BASE64_INVALID":
            errors.append("OWNER_APPROVAL_SIGNATURE_BASE64_INVALID")
        else:
            errors.append(error)
    if signature_errors:
        return tuple(sorted(set(errors)))
    errors.extend(verify_approval_binding(decision, event, decision_raw, (owner_id,), contract_author_type))
    return tuple(sorted(set(errors)))
