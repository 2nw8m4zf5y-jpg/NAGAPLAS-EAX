"""Candidate Ed25519 verifier for NCGS human-review attestations.

EAX research oracle only. The trusted registry digest must come from an
independently trusted source; this module does not establish that trust root.
"""
from __future__ import annotations
import base64, hashlib, json, re, subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping
import rfc8785
from jsonschema import Draft202012Validator, FormatChecker
from ncgs_review_authority_oracle import validate_reviewer_authority

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_REVIEW_CONTEXT = "NCGS/HUMAN-REVIEW-ATTESTATION/v1"

def _reject_constant(value: str):
    raise ValueError(f"non-finite JSON constant: {value}")

def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON property: {key}")
        result[key] = value
    return result

def _parse_strict(raw: bytes) -> dict[str, Any]:
    if type(raw) is not bytes:
        raise TypeError("record must be exact bytes")
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs, parse_constant=_reject_constant)
    if not isinstance(value, dict):
        raise ValueError("record root must be an object")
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

def _decode_canonical_base64(value: Any, expected_length: int | None):
    if not isinstance(value, str):
        return None
    try:
        decoded = base64.b64decode(value, validate=True)
    except (ValueError, TypeError):
        return None
    if base64.b64encode(decoded).decode("ascii") != value:
        return None
    if expected_length is not None and len(decoded) != expected_length:
        return None
    return decoded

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

def build_human_review_signature_payload(attestation: Mapping[str, Any], *, context: str = _REVIEW_CONTEXT) -> bytes:
    """Candidate payload: domain separator + JCS(record without signature.value)."""
    if not isinstance(attestation, Mapping):
        raise TypeError("attestation object required")
    if not isinstance(context, str) or not context.strip():
        raise ValueError("signature context required")
    payload_record = json.loads(json.dumps(dict(attestation)))
    signature = payload_record.get("signature")
    if not isinstance(signature, dict):
        raise ValueError("signature envelope required")
    signature.pop("value", None)
    return context.encode("utf-8") + b"\n" + rfc8785.dumps(payload_record)

def verify_ed25519_signature(payload: bytes, public_key_b64: str, signature_b64: str, *, node_executable: str = "node") -> tuple[str, ...]:
    if type(payload) is not bytes:
        return ("SIGNATURE_PAYLOAD_BYTES_REQUIRED",)
    if _decode_canonical_base64(public_key_b64, 32) is None:
        return ("REVIEW_PUBLIC_KEY_BYTES_INVALID",)
    if _decode_canonical_base64(signature_b64, 64) is None:
        return ("REVIEW_SIGNATURE_BASE64_INVALID",)
    script = Path(__file__).with_name("ncgs_ed25519_verify.mjs")
    request = json.dumps({
        "payload_b64": base64.b64encode(payload).decode("ascii"),
        "public_key_b64": public_key_b64,
        "signature_b64": signature_b64,
    })
    try:
        completed = subprocess.run([node_executable, str(script)], input=request, text=True, capture_output=True, timeout=10, check=False)
    except FileNotFoundError:
        return ("NODE_CRYPTO_RUNTIME_UNAVAILABLE",)
    except subprocess.TimeoutExpired:
        return ("ED25519_VERIFIER_TIMEOUT",)
    except OSError as exc:
        return (f"ED25519_VERIFIER_EXECUTION_FAILED:{type(exc).__name__}",)
    if completed.returncode != 0:
        return ("ED25519_VERIFIER_EXECUTION_FAILED",)
    try:
        result = json.loads(completed.stdout)
    except (TypeError, ValueError):
        return ("ED25519_VERIFIER_OUTPUT_INVALID",)
    if not isinstance(result, dict) or type(result.get("valid")) is not bool:
        return ("ED25519_VERIFIER_OUTPUT_INVALID",)
    return () if result["valid"] else ("REVIEW_SIGNATURE_INVALID",)

def verify_human_review_attestation_signature(
    attestation_raw: bytes,
    trusted_registry_raw: bytes,
    expected_identity: Mapping[str, str],
    trusted_registry_sha256: str,
    attestation_schema: Mapping[str, Any],
    registry_schema: Mapping[str, Any],
    *,
    required_scope: str,
    artifact_author_ids: tuple[str, ...] | list[str],
    independent_review_required: bool,
    at_time: str,
    node_executable: str = "node",
) -> tuple[str, ...]:
    """Fail-closed candidate verifier for a pinned human-review key registry."""
    try:
        attestation = _parse_strict(attestation_raw)
    except (UnicodeDecodeError, ValueError, TypeError, json.JSONDecodeError) as exc:
        return (f"ATTESTATION_RECORD_INVALID:{type(exc).__name__}",)
    try:
        registry = _parse_strict(trusted_registry_raw)
    except (UnicodeDecodeError, ValueError, TypeError, json.JSONDecodeError) as exc:
        return (f"TRUSTED_KEY_REGISTRY_INVALID:{type(exc).__name__}",)
    if not isinstance(expected_identity, Mapping):
        return ("EXPECTED_ATTESTATION_IDENTITY_REQUIRED",)

    errors: list[str] = []
    for field in ("contract_id", "contract_revision", "spec_hash", "reviewed_diff_sha256"):
        expected = expected_identity.get(field)
        if not isinstance(expected, str) or not expected.strip():
            errors.append(f"EXPECTED_IDENTITY_{field.upper()}_REQUIRED")
        if attestation.get(field) != expected:
            errors.append(f"ATTESTATION_{field.upper()}_MISMATCH")
    if not isinstance(trusted_registry_sha256, str) or not _SHA256.fullmatch(trusted_registry_sha256):
        errors.append("TRUSTED_KEY_REGISTRY_HASH_REQUIRED")
    if not isinstance(required_scope, str) or not required_scope.strip():
        errors.append("REQUIRED_REVIEW_SCOPE_REQUIRED")
    if not isinstance(artifact_author_ids, (tuple, list)) or any(not isinstance(x, str) or not x.strip() for x in artifact_author_ids):
        errors.append("ARTIFACT_AUTHOR_IDENTITIES_INVALID")
        artifact_author_ids = ()
    if type(independent_review_required) is not bool:
        errors.append("INDEPENDENCE_POLICY_MUST_BE_BOOLEAN")
    instant = _timestamp(at_time)
    if instant is None:
        errors.append("AUTHORITY_CHECK_TIME_INVALID")
    errors.extend(_schema_errors(attestation, attestation_schema, "ATTESTATION"))
    errors.extend(_schema_errors(registry, registry_schema, "TRUSTED_KEY_REGISTRY"))
    try:
        registry_digest = hashlib.sha256(rfc8785.dumps(registry)).hexdigest()
        if isinstance(trusted_registry_sha256, str) and registry_digest != trusted_registry_sha256:
            errors.append("TRUSTED_KEY_REGISTRY_PIN_MISMATCH")
    except Exception as exc:
        errors.append(f"TRUSTED_KEY_REGISTRY_JCS_FAILED:{type(exc).__name__}")
    if errors:
        return tuple(sorted(set(errors)))

    reviewers = registry.get("reviewers")
    if not isinstance(reviewers, list):
        return ("TRUSTED_REVIEWER_LIST_INVALID",)
    reviewer_ids = [item.get("reviewer_id") for item in reviewers if isinstance(item, dict)]
    if len(reviewer_ids) != len(reviewers) or len(set(reviewer_ids)) != len(reviewer_ids):
        return ("TRUSTED_REVIEWER_IDS_NOT_UNIQUE",)
    reviewer_id = attestation.get("reviewer_id")
    matches = [item for item in reviewers if item.get("reviewer_id") == reviewer_id]
    if len(matches) != 1:
        return ("REVIEWER_NOT_IN_TRUSTED_REGISTRY",)
    reviewer = matches[0]
    keys = reviewer.get("keys")
    if not isinstance(keys, list):
        return ("REVIEWER_KEY_LIST_INVALID",)
    key_ids = [item.get("key_id") for item in keys if isinstance(item, dict)]
    if len(key_ids) != len(keys) or len(set(key_ids)) != len(key_ids):
        return ("REVIEWER_KEY_IDS_NOT_UNIQUE",)
    if set(key_ids) != set(reviewer.get("key_ids", [])):
        return ("REVIEWER_KEY_INDEX_MISMATCH",)

    envelope = attestation.get("signature")
    if not isinstance(envelope, dict) or set(envelope) != {"algorithm", "key_id", "value"}:
        return ("REVIEW_SIGNATURE_ENVELOPE_INVALID",)
    if envelope.get("algorithm") != "Ed25519":
        return ("REVIEW_SIGNATURE_ALGORITHM_INVALID",)
    key_id = envelope.get("key_id")
    selected = [item for item in keys if item.get("key_id") == key_id]
    if len(selected) != 1 or key_id not in reviewer.get("key_ids", []):
        return ("REVIEW_SIGNING_KEY_NOT_AUTHORIZED",)
    key = selected[0]

    errors.extend(validate_reviewer_authority(
        attestation,
        {reviewer_id: {k: v for k, v in reviewer.items() if k != "keys"}},
        required_scope=required_scope,
        artifact_author_ids=artifact_author_ids,
        independent_review_required=independent_review_required,
        at_time=at_time,
    ))
    if key.get("algorithm") != "Ed25519":
        errors.append("REVIEW_KEY_ALGORITHM_INVALID")
    if key.get("revoked") is not False:
        errors.append("REVIEW_KEY_REVOKED_OR_INVALID")
    key_from, key_until = _timestamp(key.get("valid_from")), _timestamp(key.get("valid_until"))
    reviewer_from, reviewer_until = _timestamp(reviewer.get("valid_from")), _timestamp(reviewer.get("valid_until"))
    if key_from is None or key_until is None or key_from >= key_until:
        errors.append("REVIEW_KEY_VALIDITY_INTERVAL_INVALID")
    elif instant is not None and not (key_from <= instant < key_until):
        errors.append("REVIEW_KEY_OUTSIDE_VALIDITY_INTERVAL")
    if key_from and key_until and reviewer_from and reviewer_until and not (reviewer_from <= key_from < key_until <= reviewer_until):
        errors.append("REVIEW_KEY_EXCEEDS_REVIEWER_AUTHORITY_INTERVAL")
    public_key_b64 = key.get("public_key_b64")
    if _decode_canonical_base64(public_key_b64, 32) is None:
        errors.append("REVIEW_PUBLIC_KEY_BYTES_INVALID")
    signature_b64 = envelope.get("value")
    if _decode_canonical_base64(signature_b64, 64) is None:
        errors.append("REVIEW_SIGNATURE_BASE64_INVALID")
    if errors:
        return tuple(sorted(set(errors)))
    try:
        payload = build_human_review_signature_payload(attestation)
    except (TypeError, ValueError) as exc:
        return (f"REVIEW_SIGNATURE_PAYLOAD_INVALID:{type(exc).__name__}",)
    errors.extend(verify_ed25519_signature(payload, public_key_b64, signature_b64, node_executable=node_executable))
    return tuple(sorted(set(errors)))
