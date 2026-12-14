"""Deterministic NCGS §24.6 baseline-manifest candidate generator.

Research-only implementation. It consumes an already validated registry
projection and does not discover contracts, infer lifecycle state, validate
signatures, or approve/activate any contract.
"""
from __future__ import annotations

import hashlib
import json
import re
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
_CONTRACT_ID_RE = re.compile(r"^[A-Z][A-Z0-9-]{2,63}$")
_SEMVER_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
_HASH_RE = re.compile(r"^[a-f0-9]{64}$")
_STATES = {"DRAFT", "PROPOSED", "IN_REVIEW", "APPROVED", "ACTIVE", "DEPRECATED", "SUPERSEDED", "WITHDRAWN", "REJECTED"}


class BaselineManifestError(ValueError):
    """Raised when baseline inputs or the resulting manifest are invalid."""


def _unique_json_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise BaselineManifestError(f"DUPLICATE_JSON_PROPERTY:{key}")
        value[key] = item
    return value


def _reject_json_constant(value):
    raise BaselineManifestError(f"NON_FINITE_JSON_NUMBER:{value}")


def parse_baseline_manifest_bytes(raw: bytes) -> dict[str, Any]:
    """Strictly parse manifest bytes before schema and semantic verification."""
    if type(raw) is not bytes:
        raise TypeError("MANIFEST_INPUT_MUST_BE_BYTES")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise BaselineManifestError("MANIFEST_INVALID_UTF8") from exc
    try:
        value = json.loads(
            text,
            object_pairs_hook=_unique_json_object,
            parse_constant=_reject_json_constant,
        )
    except json.JSONDecodeError as exc:
        raise BaselineManifestError("MANIFEST_INVALID_JSON") from exc
    if not isinstance(value, dict):
        raise BaselineManifestError("MANIFEST_ROOT_MUST_BE_OBJECT")
    return value


def verify_baseline_manifest_bytes(raw: bytes, schema: dict[str, Any]) -> tuple[str, ...]:
    try:
        manifest = parse_baseline_manifest_bytes(raw)
    except (BaselineManifestError, TypeError) as exc:
        return (str(exc),)
    return verify_baseline_manifest(manifest, schema)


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
    if any(not isinstance(item, str) or not item.strip() for item in items):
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
        if not isinstance(item["contract_id"], str) or not _CONTRACT_ID_RE.fullmatch(item["contract_id"]):
            raise BaselineManifestError(f"CONTRACT_ID_INVALID:{index}")
        if not isinstance(item["revision"], str) or not _SEMVER_RE.fullmatch(item["revision"]):
            raise BaselineManifestError(f"CONTRACT_REVISION_INVALID:{index}")
        if not isinstance(item["lifecycle_state"], str) or item["lifecycle_state"] not in _STATES:
            raise BaselineManifestError(f"CONTRACT_LIFECYCLE_STATE_INVALID:{index}")
        if not isinstance(item["spec_hash"], str) or not _HASH_RE.fullmatch(item["spec_hash"]):
            raise BaselineManifestError(f"CONTRACT_SPEC_HASH_INVALID:{index}")
        if not isinstance(item["meta_hash"], str) or not _HASH_RE.fullmatch(item["meta_hash"]):
            raise BaselineManifestError(f"CONTRACT_META_HASH_INVALID:{index}")
        if item["transition_head"] is not None and (
            not isinstance(item["transition_head"], str) or not _HASH_RE.fullmatch(item["transition_head"])
        ):
            raise BaselineManifestError(f"CONTRACT_TRANSITION_HEAD_INVALID:{index}")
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



_BLOB_SHA_RE = re.compile(r"^(?:[a-f0-9]{40}|[a-f0-9]{64})$")
_GIT_SHA_RE = re.compile(r"^[a-f0-9]{40}$")
_GITHUB_REPOSITORY_RE = re.compile(r"^https://github\\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_REF_FIELDS = {"ref", "sha256"}


def _normalize_ref_entries(values: Any, field: str, *, minimum: int = 0) -> list[dict[str, str]]:
    if not isinstance(values, list) or len(values) < minimum:
        raise BaselineManifestError(f"{field}_COLLECTION_INVALID")
    normalized = []
    seen = set()
    for index, item in enumerate(values):
        if not isinstance(item, dict) or set(item) != _REF_FIELDS:
            raise BaselineManifestError(f"{field}_ENTRY_SHAPE_INVALID:{index}")
        ref, digest = item.get("ref"), item.get("sha256")
        if not isinstance(ref, str) or not ref.strip():
            raise BaselineManifestError(f"{field}_REFERENCE_INVALID:{index}")
        if ref in seen:
            raise BaselineManifestError(f"{field}_DUPLICATE_REFERENCE:{ref}")
        if not isinstance(digest, str) or not _HASH_RE.fullmatch(digest):
            raise BaselineManifestError(f"{field}_SHA256_INVALID:{index}")
        seen.add(ref)
        normalized.append({"ref": ref, "sha256": digest})
    return sorted(normalized, key=lambda item: item["ref"])


def _normalize_provenance(value: Any, unresolved_conflicts: list[str]) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise BaselineManifestError("IMMUTABLE_PROVENANCE_REQUIRED")
    allowed = {
        "repository", "branch", "tag", "commit_sha",
        "source_artifact_identities", "approved_exceptions",
        "conflicts", "test_evidence_baseline",
    }
    required = {
        "repository", "commit_sha", "source_artifact_identities",
        "approved_exceptions", "conflicts", "test_evidence_baseline",
    }
    if set(value) - allowed or not required.issubset(value):
        raise BaselineManifestError("IMMUTABLE_PROVENANCE_FIELDS_INVALID")
    repository = value.get("repository")
    if not isinstance(repository, str) or not _GITHUB_REPOSITORY_RE.fullmatch(repository):
        raise BaselineManifestError("PROVENANCE_REPOSITORY_INVALID")
    commit_sha = value.get("commit_sha")
    if not isinstance(commit_sha, str) or not _GIT_SHA_RE.fullmatch(commit_sha):
        raise BaselineManifestError("PROVENANCE_COMMIT_SHA_INVALID")
    result = {"repository": repository, "commit_sha": commit_sha}
    for optional in ("branch", "tag"):
        if optional in value:
            item = value[optional]
            if not isinstance(item, str) or not item.strip():
                raise BaselineManifestError(f"PROVENANCE_{optional.upper()}_INVALID")
            result[optional] = item

    artifacts = value.get("source_artifact_identities")
    if not isinstance(artifacts, list) or not artifacts:
        raise BaselineManifestError("PROVENANCE_SOURCE_ARTIFACTS_REQUIRED")
    normalized_artifacts = []
    seen_paths = set()
    for index, item in enumerate(artifacts):
        if not isinstance(item, dict) or set(item) != {"repository", "commit_sha", "path", "blob_sha"}:
            raise BaselineManifestError(f"PROVENANCE_SOURCE_ARTIFACT_SHAPE_INVALID:{index}")
        artifact_repository, artifact_commit = item.get("repository"), item.get("commit_sha")
        path, blob_sha = item.get("path"), item.get("blob_sha")
        if not isinstance(artifact_repository, str) or not _GITHUB_REPOSITORY_RE.fullmatch(artifact_repository):
            raise BaselineManifestError(f"PROVENANCE_SOURCE_REPOSITORY_INVALID:{index}")
        if not isinstance(artifact_commit, str) or not _GIT_SHA_RE.fullmatch(artifact_commit):
            raise BaselineManifestError(f"PROVENANCE_SOURCE_COMMIT_INVALID:{index}")
        if (not isinstance(path, str) or not path.strip() or path.startswith("/")
                or "\\" in path or any(part in {"", ".", ".."} for part in path.split("/"))):
            raise BaselineManifestError(f"PROVENANCE_SOURCE_PATH_INVALID:{index}")
        identity = (artifact_repository, artifact_commit, path)
        if identity in seen_paths:
            raise BaselineManifestError(f"PROVENANCE_SOURCE_PATH_DUPLICATE:{path}")
        if not isinstance(blob_sha, str) or not _GIT_SHA_RE.fullmatch(blob_sha):
            raise BaselineManifestError(f"PROVENANCE_SOURCE_BLOB_SHA_INVALID:{index}")
        seen_paths.add(identity)
        normalized_artifacts.append({
            "repository": artifact_repository, "commit_sha": artifact_commit,
            "path": path, "blob_sha": blob_sha,
        })
    result["source_artifact_identities"] = sorted(
        normalized_artifacts,
        key=lambda item: (item["repository"], item["commit_sha"], item["path"]),
    )
    result["approved_exceptions"] = _normalize_ref_entries(
        value.get("approved_exceptions"), "APPROVED_EXCEPTIONS"
    )
    result["conflicts"] = _normalize_ref_entries(value.get("conflicts"), "PROVENANCE_CONFLICTS")

    evidence = value.get("test_evidence_baseline")
    if not isinstance(evidence, list) or not evidence:
        raise BaselineManifestError("TEST_EVIDENCE_BASELINE_COLLECTION_INVALID")
    normalized_evidence = []
    seen_evidence_refs = set()
    for index, item in enumerate(evidence):
        if not isinstance(item, dict) or set(item) != {"ref", "repository", "commit_sha", "path", "sha256"}:
            raise BaselineManifestError(f"TEST_EVIDENCE_BASELINE_ENTRY_SHAPE_INVALID:{index}")
        ref, evidence_repository = item.get("ref"), item.get("repository")
        evidence_commit, evidence_path, digest = (
            item.get("commit_sha"), item.get("path"), item.get("sha256")
        )
        if not isinstance(ref, str) or not ref.strip() or ref in seen_evidence_refs:
            raise BaselineManifestError(f"TEST_EVIDENCE_BASELINE_REFERENCE_INVALID:{index}")
        if not isinstance(evidence_repository, str) or not _GITHUB_REPOSITORY_RE.fullmatch(evidence_repository):
            raise BaselineManifestError(f"TEST_EVIDENCE_BASELINE_REPOSITORY_INVALID:{index}")
        if not isinstance(evidence_commit, str) or not _GIT_SHA_RE.fullmatch(evidence_commit):
            raise BaselineManifestError(f"TEST_EVIDENCE_BASELINE_COMMIT_INVALID:{index}")
        if (not isinstance(evidence_path, str) or not evidence_path.strip()
                or evidence_path.startswith("/") or "\\" in evidence_path
                or any(part in {"", ".", ".."} for part in evidence_path.split("/"))):
            raise BaselineManifestError(f"TEST_EVIDENCE_BASELINE_PATH_INVALID:{index}")
        if not isinstance(digest, str) or not _HASH_RE.fullmatch(digest):
            raise BaselineManifestError(f"TEST_EVIDENCE_BASELINE_SHA256_INVALID:{index}")
        seen_evidence_refs.add(ref)
        normalized_evidence.append({
            "ref": ref, "repository": evidence_repository,
            "commit_sha": evidence_commit, "path": evidence_path, "sha256": digest,
        })
    result["test_evidence_baseline"] = sorted(normalized_evidence, key=lambda item: item["ref"])
    if [item["ref"] for item in result["conflicts"]] != unresolved_conflicts:
        raise BaselineManifestError("PROVENANCE_CONFLICTS_MISMATCH")
    return result


def verify_baseline_provenance_artifacts(provenance: dict[str, Any], blob_resolver) -> tuple[str, ...]:
    """Resolve candidate source/evidence files at exact repository commit pins.

    blob_resolver(repository_url, full_commit_sha, path) returns exact file
    bytes from that commit, or None if the path does not exist. Branch/tag
    labels are never used to resolve content.
    """
    if not callable(blob_resolver):
        return ("PROVENANCE_BLOB_RESOLVER_REQUIRED",)
    if not isinstance(provenance, dict):
        return ("IMMUTABLE_PROVENANCE_REQUIRED",)
    conflicts = provenance.get("conflicts")
    if not isinstance(conflicts, list) or any(
        not isinstance(item, dict) or not isinstance(item.get("ref"), str)
        for item in conflicts
    ):
        return ("PROVENANCE_CONFLICTS_COLLECTION_INVALID",)
    try:
        normalized = _normalize_provenance(
            provenance, sorted(item["ref"] for item in conflicts)
        )
    except BaselineManifestError as exc:
        return (str(exc),)
    if normalized != provenance:
        return ("IMMUTABLE_PROVENANCE_NOT_CANONICALLY_SORTED",)

    errors = []
    def resolve(repository, commit_sha, path, label):
        try:
            raw = blob_resolver(repository, commit_sha, path)
        except Exception:
            errors.append(f"{label}_RESOLUTION_FAILED:{path}")
            return None
        if raw is None:
            errors.append(f"{label}_NOT_FOUND:{path}")
            return None
        if type(raw) is not bytes:
            errors.append(f"{label}_BYTES_INVALID:{path}")
            return None
        return raw

    for item in provenance["source_artifact_identities"]:
        raw = resolve(item["repository"], item["commit_sha"], item["path"], "SOURCE_ARTIFACT")
        if raw is None:
            continue
        header = b"blob " + str(len(raw)).encode("ascii") + b"\\x00"
        actual = hashlib.sha1(header + raw).hexdigest()
        if actual != item["blob_sha"]:
            errors.append(f"SOURCE_ARTIFACT_BLOB_SHA_MISMATCH:{item['path']}")

    for item in provenance["test_evidence_baseline"]:
        raw = resolve(item["repository"], item["commit_sha"], item["path"], "TEST_EVIDENCE")
        if raw is None:
            continue
        actual = hashlib.sha256(raw).hexdigest()
        if actual != item["sha256"]:
            errors.append(f"TEST_EVIDENCE_SHA256_MISMATCH:{item['ref']}")

    return tuple(sorted(set(errors)))


def _verify_provenance(value: Any, unresolved_conflicts: Any) -> tuple[str, ...]:
    try:
        if not isinstance(unresolved_conflicts, list):
            raise BaselineManifestError("UNRESOLVED_CONFLICTS_COLLECTION_INVALID")
        normalized = _normalize_provenance(value, unresolved_conflicts)
        if normalized != value:
            return ("IMMUTABLE_PROVENANCE_NOT_CANONICALLY_SORTED",)
        return ()
    except BaselineManifestError as exc:
        return (str(exc),)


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
    provenance: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build and schema-validate one baseline manifest.

    The registry digest covers the sorted six-field projection required by
    §24.6. The manifest digest omits only generated_at and manifest_sha256;
    manifest_id remains in the digest input.
    """
    if not isinstance(manifest_id, str) or not manifest_id.strip():
        raise BaselineManifestError("MANIFEST_ID_REQUIRED")
    if not isinstance(generated_at, str) or not generated_at:
        raise BaselineManifestError("GENERATED_AT_REQUIRED")
    if not isinstance(generator_version, str) or not generator_version.strip():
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
    if provenance is not None:
        manifest["provenance"] = _normalize_provenance(provenance, conflicts)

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
    errors = verify_baseline_manifest(manifest, schema)
    if errors:
        raise BaselineManifestError("MANIFEST_SEMANTIC_INVALID:" + "|".join(errors))
    return manifest


def _manifest_hash_input(manifest: dict[str, Any]) -> dict[str, Any]:
    return {
        key: value for key, value in manifest.items()
        if key not in {"generated_at", "manifest_sha256"}
    }


def _verify_bootstrap_approval(manifest: dict[str, Any]) -> tuple[str, ...]:
    """Bind the one-time Rev0.2.0 approval to its exact registry projection row."""
    approval = manifest.get("bootstrap_approval")
    if not isinstance(approval, dict):
        return ("BOOTSTRAP_APPROVAL_OBJECT_REQUIRED",)
    errors = []
    if approval.get("contract_id") != "NAGAPLAS-CGF-001":
        errors.append("BOOTSTRAP_CONTRACT_ID_NOT_ALLOWED")
    if approval.get("contract_revision") != "0.2.0":
        errors.append("BOOTSTRAP_REVISION_NOT_ALLOWED")
    contracts = manifest.get("contracts")
    if not isinstance(contracts, list):
        return tuple(sorted(set(errors + ["BOOTSTRAP_REGISTRY_CONTRACTS_REQUIRED"])))
    matches = [
        item for item in contracts
        if isinstance(item, dict)
        and item.get("contract_id") == "NAGAPLAS-CGF-001"
        and item.get("revision") == "0.2.0"
    ]
    if len(matches) != 1:
        errors.append("BOOTSTRAP_CONTRACT_REVISION_NOT_UNIQUE_IN_REGISTRY")
    else:
        record = matches[0]
        if record.get("lifecycle_state") != "APPROVED":
            errors.append("BOOTSTRAP_CONTRACT_NOT_APPROVED")
        if record.get("spec_hash") != approval.get("spec_hash"):
            errors.append("BOOTSTRAP_SPEC_HASH_MISMATCH")
        if not isinstance(record.get("transition_head"), str) or not _HASH_RE.fullmatch(record["transition_head"]):
            errors.append("BOOTSTRAP_APPROVED_EVENT_CHAIN_HEAD_REQUIRED")
    return tuple(sorted(set(errors)))


def verify_baseline_manifest(manifest: dict[str, Any], schema: dict[str, Any]) -> tuple[str, ...]:
    """Independently verify schema, ordering, uniqueness and §24.6 hashes."""
    if not isinstance(manifest, dict):
        return ("MANIFEST_ROOT_MUST_BE_OBJECT",)
    errors = []
    if not isinstance(manifest.get("manifest_id"), str) or not manifest["manifest_id"].strip():
        errors.append("MANIFEST_ID_REQUIRED")
    if not isinstance(manifest.get("generator_version"), str) or not manifest["generator_version"].strip():
        errors.append("GENERATOR_VERSION_REQUIRED")
    try:
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        for issue in validator.iter_errors(manifest):
            location = "/".join(str(part) for part in issue.absolute_path)
            errors.append(f"SCHEMA:{location}:{issue.validator}")
    except Exception as exc:
        return (f"SCHEMA_VALIDATION_FAILED:{type(exc).__name__}",)

    contracts = manifest.get("contracts")
    if isinstance(contracts, list):
        if any(not isinstance(item, dict) or set(item) != set(_REGISTRY_FIELDS) for item in contracts):
            errors.append("CONTRACT_ITEM_FIELDS_INVALID")
        else:
            try:
                projection = _registry_projection(contracts)
                if contracts != projection:
                    errors.append("CONTRACTS_NOT_SORTED")
                if manifest.get("registry_snapshot_sha256") != _sha256_jcs(projection):
                    errors.append("REGISTRY_SNAPSHOT_HASH_MISMATCH")
                active = sorted(item["contract_id"] for item in projection if item["lifecycle_state"] == "ACTIVE")
                if manifest.get("active_normative_set") != active:
                    errors.append("ACTIVE_NORMATIVE_SET_MISMATCH")
            except BaselineManifestError as exc:
                errors.append(str(exc))

    if "bootstrap_approval" in manifest:
        errors.extend(_verify_bootstrap_approval(manifest))

    if "provenance" in manifest:
        errors.extend(_verify_provenance(manifest.get("provenance"), manifest.get("unresolved_conflicts")))

    for field in ("active_normative_set", "unresolved_conflicts"):
        values = manifest.get(field)
        if isinstance(values, list):
            try:
                normalized = _sorted_unique_strings(values, field.upper())
                if values != normalized:
                    errors.append(f"{field.upper()}_NOT_SORTED")
            except BaselineManifestError as exc:
                errors.append(str(exc))

    declared_hash = manifest.get("manifest_sha256")
    if not isinstance(declared_hash, str) or not _HASH_RE.fullmatch(declared_hash):
        errors.append("MANIFEST_HASH_INVALID")
    else:
        try:
            if declared_hash != _sha256_jcs(_manifest_hash_input(manifest)):
                errors.append("MANIFEST_HASH_MISMATCH")
        except BaselineManifestError as exc:
            errors.append(str(exc))
    return tuple(sorted(set(errors)))


def canonical_baseline_manifest_bytes(manifest: dict[str, Any], schema: dict[str, Any]) -> bytes:
    errors = verify_baseline_manifest(manifest, schema)
    if errors:
        raise BaselineManifestError("MANIFEST_INVALID:" + "|".join(errors))
    try:
        return rfc8785.dumps(manifest)
    except Exception as exc:
        raise BaselineManifestError(f"JCS_CANONICALIZATION_FAILED:{type(exc).__name__}") from exc
