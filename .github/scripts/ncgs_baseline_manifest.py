"""Deterministic NCGS §24.6 baseline-manifest candidate generator.

Research-only implementation. It consumes an already validated registry
projection and does not discover contracts, infer lifecycle state, validate
signatures, or approve/activate any contract.
"""
from __future__ import annotations

import hashlib
from typing import Any, Iterable

import rfc8785
from jsonschema import Draft202012Validator, FormatChecker


_REGISTRY_FIELDS = (
    "contract_id",
    "revision",
    "lifecycle_state",
    "spec_hash",
    "meta_hash",
    "transition_head",
)


class BaselineManifestError(ValueError):
    """Raised when baseline inputs or the resulting manifest are invalid."""


def _sha256_jcs(value: Any) -> str:
    try:
        canonical = rfc8785.dumps(value)
    except Exception as exc:
        raise BaselineManifestError(f"JCS_CANONICALIZATION_FAILED:{type(exc).__name__}") from exc
    return hashlib.sha256(canonical).hexdigest()


def _sorted_unique_strings(values: Iterable[str], field: str) -> list[str]:
    if isinstance(values, (str, bytes)):
        raise BaselineManifestError(f"{field}_MUST_BE_A_STRING_COLLECTION")
    try:
        items = list(values)
    except TypeError as exc:
        raise BaselineManifestError(f"{field}_MUST_BE_A_STRING_COLLECTION") from exc
    if any(not isinstance(item, str) or not item for item in items):
        raise BaselineManifestError(f"{field}_CONTAINS_INVALID_STRING")
    if len(set(items)) != len(items):
        raise BaselineManifestError(f"{field}_CONTAINS_DUPLICATES")
    return sorted(items)


def _registry_projection(contracts: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    if isinstance(contracts, (str, bytes)):
        raise BaselineManifestError("CONTRACTS_MUST_BE_A_COLLECTION")
    try:
        source = list(contracts)
    except TypeError as exc:
        raise BaselineManifestError("CONTRACTS_MUST_BE_A_COLLECTION") from exc

    projection = []
    seen_pairs = set()
    active_by_id = {}
    for index, record in enumerate(source):
        if not isinstance(record, dict):
            raise BaselineManifestError(f"CONTRACT_RECORD_NOT_OBJECT:{index}")
        missing = [field for field in _REGISTRY_FIELDS if field not in record]
        if missing:
            raise BaselineManifestError(
                f"CONTRACT_RECORD_FIELDS_MISSING:{index}:{','.join(missing)}"
            )
        item = {field: record[field] for field in _REGISTRY_FIELDS}
        if not isinstance(item["contract_id"], str) or not item["contract_id"]:
            raise BaselineManifestError(f"CONTRACT_ID_INVALID:{index}")
        if not isinstance(item["revision"], str) or not item["revision"]:
            raise BaselineManifestError(f"CONTRACT_REVISION_INVALID:{index}")
        pair = (item["contract_id"], item["revision"])
        if pair in seen_pairs:
            raise BaselineManifestError(
                f"DUPLICATE_CONTRACT_REVISION:{item['contract_id']}@{item['revision']}"
            )
        seen_pairs.add(pair)
        if item["lifecycle_state"] == "ACTIVE":
            if item["contract_id"] in active_by_id:
                raise BaselineManifestError(
                    f"MULTIPLE_ACTIVE_REVISIONS:{item['contract_id']}"
                )
            active_by_id[item["contract_id"]] = item["revision"]
        projection.append(item)

    projection.sort(key=lambda item: (item["contract_id"], item["revision"]))
    return projection


def build_baseline_manifest(
    *,
    manifest_id: str,
    generated_at: str,
    generator_version: str,
    contracts: Iterable[dict[str, Any]],
    active_normative_set: Iterable[str],
    graph_status: str,
    unresolved_conflicts: Iterable[str],
    schema: dict[str, Any],
    bootstrap_approval: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build and schema-validate one baseline manifest.

    The registry digest covers the sorted six-field projection required by
    §24.6. The manifest digest omits only generated_at and manifest_sha256;
    manifest_id remains in the digest input.
    """
    if not isinstance(manifest_id, str) or not manifest_id:
        raise BaselineManifestError("MANIFEST_ID_REQUIRED")
    if not isinstance(generated_at, str) or not generated_at:
        raise BaselineManifestError("GENERATED_AT_REQUIRED")
    if not isinstance(generator_version, str) or not generator_version:
        raise BaselineManifestError("GENERATOR_VERSION_REQUIRED")
    if not isinstance(schema, dict):
        raise BaselineManifestError("MANIFEST_SCHEMA_REQUIRED")

    projection = _registry_projection(contracts)
    active = _sorted_unique_strings(active_normative_set, "ACTIVE_NORMATIVE_SET")
    conflicts = _sorted_unique_strings(unresolved_conflicts, "UNRESOLVED_CONFLICTS")
    actual_active = sorted(
        item["contract_id"] for item in projection
        if item["lifecycle_state"] == "ACTIVE"
    )
    if active != actual_active:
        raise BaselineManifestError("ACTIVE_NORMATIVE_SET_MISMATCH")
    
    manifest = {
        "manifest_id": manifest_id,
        "generated_at": generated_at,
        "generator_version": generator_version,
        "registry_snapshot_sha256": _sha256_jcs(projection),
        "contracts": projection,
        "active_normative_set": active,
        "graph_status": graph_status,
        "unresolved_conflicts": conflicts,
    }
    if bootstrap_approval is not None:
        if not isinstance(bootstrap_approval, dict):
            raise BaselineManifestError("BOOTSTRAP_APPROVAL_MUST_BE_OBJECT")
        manifest["bootstrap_approval"] = dict(bootstrap_approval)

    hash_input = {
        key: value for key, value in manifest.items()
        if key != "generated_at"
    }
    manifest["manifest_sha256"] = _sha256_jcs(hash_input)

    try:
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        issues = sorted(
            validator.iter_errors(manifest),
            key=lambda issue: (
                tuple(str(part) for part in issue.absolute_path),
                issue.validator or "",
                issue.message,
            ),
        )
    except Exception as exc:
        raise BaselineManifestError(
            f"MANIFEST_SCHEMA_VALIDATION_FAILED:{type(exc).__name__}"
        ) from exc
    if issues:
        issue = issues[0]
        location = "/".join(str(part) for part in issue.absolute_path)
        raise BaselineManifestError(
            f"MANIFEST_SCHEMA_INVALID:{location}:{issue.validator}:{issue.message}"
        )
    return manifest
