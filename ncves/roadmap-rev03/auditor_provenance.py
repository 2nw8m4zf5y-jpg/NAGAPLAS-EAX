"""Strict validation for externally authenticated Independent Auditor evidence.

Production verification deliberately has no trust verifier until a trust root and
its independently controlled provisioning are established. Engineering-owned JSON
is never an authentication source.
"""
from __future__ import annotations

import hashlib
from typing import Any, Callable

SCHEMA_REVISION = "NCVES-AUDITOR-ORACLE-ATTESTATION-0.1"
LIFECYCLE_FIELDS = ("authored", "executed", "verified", "verdict_issued", "independently_accepted")
COUNTER_KEYS = (
    "independent_oracle_authored_count",
    "independent_oracle_executed_count",
    "independent_oracle_verified_count",
    "independent_verdicts_issued_count",
    "independently_accepted_count",
)

def empty_coverage(assigned: int, trust_status: str, errors: list[str] | None = None) -> dict[str, Any]:
    return {
        "cases_assigned_to_auditor_oracle_authority_count": assigned,
        **{key: 0 for key in COUNTER_KEYS},
        "auditor_trust_model_status": trust_status,
        "auditor_evidence_errors": list(errors or []),
        "auditor_evidence_record_count": 0,
        "owner_acceptance_count": 0,
    }

def validate_auditor_records(
    tests: list[dict[str, Any]],
    records: list[dict[str, Any]],
    *,
    expected_register_blob_sha: str,
    expected_source_commit_sha: str,
    expected_manifest_revision: str,
    expected_manifest_blob_sha: str,
    artifact_bytes_by_locator: dict[str, bytes] | None = None,
    trust_verifier: Callable[[dict[str, Any]], bool] | None = None,
) -> dict[str, Any]:
    """Validate a unique signed Auditor record per frozen case.

    trust_verifier must be supplied by a separately provisioned trust root.
    No boolean or identity field inside a record can substitute for it.
    """
    assigned_ids = {
        row.get("test_id") for row in tests
        if row.get("oracle_author") == "Independent Auditor for independent verification; Engineering Assistant is specification author only."
        and row.get("independent_oracle_required") is True
    }
    result = empty_coverage(len(assigned_ids), "UNAVAILABLE_FAIL_CLOSED" if trust_verifier is None else "CONFIGURED")
    if trust_verifier is None:
        if records:
            result["auditor_evidence_errors"] = ["trust root unavailable; all supplied Auditor records rejected"]
        result["auditor_evidence_record_count"] = len(records)
        return result

    errors: list[str] = []
    seen_cases: set[str] = set()
    seen_record_ids: set[str] = set()
    accepted: list[dict[str, Any]] = []
    artifacts = artifact_bytes_by_locator or {}
    for index, record in enumerate(records):
        prefix = f"records[{index}]"
        if not isinstance(record, dict):
            errors.append(f"{prefix}: record is not an object")
            continue
        required_strings = (
            "record_id", "test_id", "register_blob_sha", "source_commit_sha",
            "manifest_revision", "manifest_blob_sha", "schema_revision",
            "artifact_locator", "artifact_sha256", "signer_key_id", "signature",
        )
        if any(not isinstance(record.get(k), str) or not record[k].strip() for k in required_strings):
            errors.append(f"{prefix}: missing or malformed required provenance field")
            continue
        if record.get("schema_revision") != SCHEMA_REVISION:
            errors.append(f"{prefix}: schema revision mismatch")
        if record.get("test_id") not in assigned_ids:
            errors.append(f"{prefix}: test ID is unknown or not assigned to Independent Auditor")
        if record.get("register_blob_sha") != expected_register_blob_sha:
            errors.append(f"{prefix}: frozen-register blob mismatch")
        if record.get("source_commit_sha") != expected_source_commit_sha:
            errors.append(f"{prefix}: source commit mismatch")
        if record.get("manifest_revision") != expected_manifest_revision or record.get("manifest_blob_sha") != expected_manifest_blob_sha:
            errors.append(f"{prefix}: active manifest identity mismatch")
        if record.get("record_id") in seen_record_ids:
            errors.append(f"{prefix}: duplicate record identity")
        if record.get("test_id") in seen_cases:
            errors.append(f"{prefix}: duplicate or conflicting terminal record for case")
        seen_record_ids.add(record.get("record_id"))
        seen_cases.add(record.get("test_id"))
        payload = record.get("payload")
        if not isinstance(payload, dict) or payload.get("test_id") != record.get("test_id"):
            errors.append(f"{prefix}: payload/envelope case identity mismatch")
            continue
        if "author_role" in payload or "actor" in payload or "source_plugin" in payload:
            errors.append(f"{prefix}: self-asserted actor fields are prohibited")
        if any(k in payload for k in ("accepted", "owner_accepted", "owner_acceptance")):
            errors.append(f"{prefix}: owner acceptance cannot be asserted by Auditor evidence")
        lifecycle = payload.get("lifecycle")
        if not isinstance(lifecycle, dict) or any(type(lifecycle.get(k)) is not bool for k in LIFECYCLE_FIELDS):
            errors.append(f"{prefix}: lifecycle state is incomplete or malformed")
            continue
        stages = [lifecycle[k] for k in LIFECYCLE_FIELDS]
        if any(stages[i] and not stages[i-1] for i in range(1, len(stages))):
            errors.append(f"{prefix}: lifecycle transition is non-monotonic")
        locator = record.get("artifact_locator")
        artifact = artifacts.get(locator)
        if artifact is None:
            errors.append(f"{prefix}: Auditor-origin artifact is missing")
        elif hashlib.sha256(artifact).hexdigest() != record.get("artifact_sha256"):
            errors.append(f"{prefix}: Auditor-origin artifact digest mismatch")
        try:
            authenticated = trust_verifier(record) is True
        except Exception:
            authenticated = False
        if not authenticated:
            errors.append(f"{prefix}: signature or trust-root verification failed")
        if not any(e.startswith(prefix + ":") for e in errors):
            accepted.append(record)

    if errors:
        result["auditor_evidence_errors"] = errors
        result["auditor_evidence_record_count"] = len(records)
        result["auditor_trust_model_status"] = "REJECTED_FAIL_CLOSED"
        return result

    counts = {key: 0 for key in COUNTER_KEYS}
    for record in accepted:
        state = record["payload"]["lifecycle"]
        if state["authored"]:
            counts["independent_oracle_authored_count"] += 1
        if state["authored"] and state["executed"]:
            counts["independent_oracle_executed_count"] += 1
        if state["authored"] and state["executed"] and state["verified"]:
            counts["independent_oracle_verified_count"] += 1
        if state["authored"] and state["executed"] and state["verified"] and state["verdict_issued"]:
            counts["independent_verdicts_issued_count"] += 1
        if all(state[k] for k in LIFECYCLE_FIELDS):
            counts["independently_accepted_count"] += 1
    result.update(counts)
    result["auditor_evidence_record_count"] = len(accepted)
    result["auditor_trust_model_status"] = "VERIFIED_EXTERNAL_ATTESTATION"
    result["auditor_evidence_errors"] = []
    return result
