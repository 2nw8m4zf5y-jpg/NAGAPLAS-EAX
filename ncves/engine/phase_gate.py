"""Fail-closed NCVES phase/gate closure evaluation with byte-bound evidence."""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

_GIT_SHA1 = re.compile(r"^[0-9a-f]{40}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
TRUST_ROOT_REGISTRY_PATH = Path(__file__).resolve().parents[1] / "roadmap-rev03" / "NCVES_TRUST_ROOT_REGISTRY_v0.1.json"
EXPECTED_TRUST_ROOT_REGISTRY_BLOB_SHA = "e919bebe7434562bb55f1dd5435307e33a94ccef"


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _safe_relative_path(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    path = Path(value)
    return not path.is_absolute() and ".." not in path.parts


def _read_bytes(reader: Callable[[str], bytes] | None, path: Any, label: str, blockers: list[str]) -> bytes | None:
    if reader is None:
        blockers.append("EVIDENCE_READER_UNAVAILABLE:" + label)
        return None
    if not _safe_relative_path(path):
        blockers.append("EVIDENCE_PATH_INVALID:" + label)
        return None
    try:
        data = reader(path)
    except (OSError, KeyError, ValueError, TypeError):
        blockers.append("EVIDENCE_READBACK_FAILED:" + label)
        return None
    if not isinstance(data, bytes):
        blockers.append("EVIDENCE_READBACK_NOT_BYTES:" + label)
        return None
    return data


def _json_object(data: bytes | None, label: str, blockers: list[str]) -> dict[str, Any] | None:
    if data is None:
        return None
    try:
        value = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        blockers.append("EVIDENCE_JSON_INVALID:" + label)
        return None
    if not isinstance(value, dict):
        blockers.append("EVIDENCE_JSON_NOT_OBJECT:" + label)
        return None
    return value


def _verify_source(scenario: Mapping[str, Any], reader: Callable[[str], bytes] | None, blockers: list[str]) -> dict[str, Any] | None:
    source = scenario.get("source_binding")
    if not isinstance(source, Mapping):
        blockers.append("SOURCE_BINDING_MISSING")
        return None
    required = ("source_id", "repository", "path", "commit_sha", "blob_sha", "scope")
    missing = [field for field in required if not source.get(field)]
    if missing:
        blockers.append("SOURCE_BINDING_FIELDS_MISSING:" + ",".join(missing))
        return None
    if not _GIT_SHA1.fullmatch(str(source["commit_sha"])) or not _GIT_SHA1.fullmatch(str(source["blob_sha"])):
        blockers.append("SOURCE_BINDING_SHA_INVALID")
        return None
    if source.get("scope") != scenario.get("scope"):
        blockers.append("SOURCE_SCOPE_MISMATCH")
        return None
    raw = _read_bytes(reader, source.get("path"), "source", blockers)
    if raw is None:
        return None
    actual = git_blob_sha(raw)
    if actual != source["blob_sha"]:
        blockers.append("SOURCE_BLOB_SHA_MISMATCH")
        return None
    if scenario.get("source_current") is not True:
        blockers.append("SOURCE_NOT_CURRENT")
        return None
    return {"source_id": source["source_id"], "repository": source["repository"], "path": source["path"], "commit_sha": source["commit_sha"], "blob_sha": actual, "scope": source["scope"]}


def _verify_outputs(scenario: Mapping[str, Any], reader: Callable[[str], bytes] | None, blockers: list[str]) -> dict[str, str]:
    outputs = scenario.get("outputs")
    if not isinstance(outputs, list) or not outputs:
        blockers.append("OUTPUT_EVIDENCE_MISSING")
        return {}
    verified: dict[str, str] = {}
    for item in outputs:
        if not isinstance(item, Mapping):
            blockers.append("OUTPUT_EVIDENCE_INVALID")
            continue
        path, expected = item.get("path"), item.get("sha256")
        if not _safe_relative_path(path) or not isinstance(expected, str) or not _SHA256.fullmatch(expected):
            blockers.append("OUTPUT_EVIDENCE_BINDING_INVALID")
            continue
        if path in verified:
            blockers.append("OUTPUT_EVIDENCE_PATH_DUPLICATED:" + path)
            continue
        raw = _read_bytes(reader, path, "output:" + path, blockers)
        if raw is None:
            continue
        actual = sha256_bytes(raw)
        if actual != expected:
            blockers.append("OUTPUT_SHA256_MISMATCH:" + path)
            continue
        verified[path] = actual
    return verified


def _verify_mandatory_tests(scenario: Mapping[str, Any], outputs: Mapping[str, str], blockers: list[str], failures: list[str]) -> None:
    tests = scenario.get("mandatory_tests")
    if not isinstance(tests, list) or not tests:
        blockers.append("MANDATORY_TEST_EVIDENCE_MISSING")
        return
    seen: set[str] = set()
    for item in tests:
        if not isinstance(item, Mapping):
            blockers.append("MANDATORY_TEST_RECORD_INVALID")
            continue
        test_id = item.get("test_id")
        if not isinstance(test_id, str) or not test_id.strip() or test_id in seen:
            blockers.append("MANDATORY_TEST_ID_MISSING_OR_DUPLICATED")
            continue
        seen.add(test_id)
        status = item.get("status")
        if status == "FAIL":
            failures.append("MANDATORY_TEST_FAILED:" + test_id)
            continue
        if status != "PASS":
            blockers.append("MANDATORY_TEST_NOT_PASSED:" + test_id)
            continue
        path, digest = item.get("evidence_path"), item.get("evidence_sha256")
        if not _safe_relative_path(path) or not isinstance(digest, str) or outputs.get(path) != digest:
            blockers.append("MANDATORY_TEST_EVIDENCE_NOT_BOUND_TO_OUTPUT:" + test_id)


def _verify_owner_decision(scenario: Mapping[str, Any], source: Mapping[str, Any] | None, reader: Callable[[str], bytes] | None, blockers: list[str]) -> str | None:
    if scenario.get("owner_decision_required") is not True:
        return None
    item = scenario.get("owner_decision_evidence")
    if not isinstance(item, Mapping):
        blockers.append("OWNER_DECISION_EVIDENCE_MISSING")
        return None
    required = ("record_path", "record_blob_sha", "decision_id", "actor", "decision", "scope", "source_blob_sha", "test_ids", "test_id")
    missing = [field for field in required if not item.get(field)]
    if missing:
        blockers.append("OWNER_DECISION_FIELDS_MISSING:" + ",".join(missing))
        return None
    if not _GIT_SHA1.fullmatch(str(item["record_blob_sha"])) or not _GIT_SHA1.fullmatch(str(item["source_blob_sha"])):
        blockers.append("OWNER_DECISION_SHA_INVALID")
        return None
    allowed = scenario.get("allowed_owner_actors", ["OWNER"])
    if item["actor"] not in allowed:
        blockers.append("OWNER_DECISION_ACTOR_NOT_AUTHORIZED")
        return None
    if item["decision"] != scenario.get("expected_owner_decision", "ACCEPT"):
        blockers.append("OWNER_DECISION_VALUE_MISMATCH")
        return None
    if item["scope"] != scenario.get("scope") or source is None or item["source_blob_sha"] != source.get("blob_sha"):
        blockers.append("OWNER_DECISION_SCOPE_OR_SOURCE_MISMATCH")
        return None
    if item["test_id"] != scenario.get("test_id") or scenario.get("test_id") not in item["test_ids"]:
        blockers.append("OWNER_DECISION_TEST_BINDING_MISMATCH")
        return None
    raw = _read_bytes(reader, item["record_path"], "owner-decision", blockers)
    if raw is None:
        return None
    actual = git_blob_sha(raw)
    if actual != item["record_blob_sha"]:
        blockers.append("OWNER_DECISION_RECORD_BLOB_SHA_MISMATCH")
        return None
    record = _json_object(raw, "owner-decision", blockers)
    if record is None:
        return None
    for field in ("test_id", "decision_id", "actor", "decision", "scope", "source_blob_sha", "test_ids"):
        if record.get(field) != item.get(field):
            blockers.append("OWNER_DECISION_RECORD_CONTENT_MISMATCH:" + field)
    if blockers:
        return None
    return actual


def _verify_independent_review(scenario: Mapping[str, Any], source: Mapping[str, Any] | None, owner_blob_sha: str | None, reader: Callable[[str], bytes] | None, blockers: list[str]) -> str | None:
    if scenario.get("independent_review_required", True) is not True:
        return None
    item = scenario.get("independent_review_evidence")
    if not isinstance(item, Mapping):
        blockers.append("INDEPENDENT_REVIEW_EVIDENCE_MISSING")
        return None
    required = ("evidence_path", "evidence_sha256", "review_id", "actor", "decision", "reviewed_sha", "scope", "source_blob_sha", "test_id")
    missing = [field for field in required if not item.get(field)]
    if missing:
        blockers.append("INDEPENDENT_REVIEW_FIELDS_MISSING:" + ",".join(missing))
        return None
    if item["actor"] != "AUDITOR" or item["decision"] != "PASS":
        blockers.append("INDEPENDENT_REVIEW_ACTOR_OR_DECISION_INVALID")
        return None
    implementation_sha = scenario.get("implementation_sha")
    if not isinstance(implementation_sha, str) or not _GIT_SHA1.fullmatch(implementation_sha) or item["reviewed_sha"] != implementation_sha:
        blockers.append("INDEPENDENT_REVIEW_IMPLEMENTATION_SHA_MISMATCH")
        return None
    if item["scope"] != scenario.get("scope") or source is None or item["source_blob_sha"] != source.get("blob_sha"):
        blockers.append("INDEPENDENT_REVIEW_SCOPE_OR_SOURCE_MISMATCH")
        return None
    if item["test_id"] != scenario.get("test_id"):
        blockers.append("INDEPENDENT_REVIEW_TEST_BINDING_MISMATCH")
        return None
    if owner_blob_sha is not None and item.get("owner_decision_blob_sha") != owner_blob_sha:
        blockers.append("INDEPENDENT_REVIEW_OWNER_DECISION_BINDING_MISMATCH")
        return None
    expected_hash = item["evidence_sha256"]
    if not isinstance(expected_hash, str) or not _SHA256.fullmatch(expected_hash):
        blockers.append("INDEPENDENT_REVIEW_EVIDENCE_SHA_INVALID")
        return None
    raw = _read_bytes(reader, item["evidence_path"], "independent-review", blockers)
    if raw is None:
        return None
    actual_hash = sha256_bytes(raw)
    if actual_hash != expected_hash:
        blockers.append("INDEPENDENT_REVIEW_EVIDENCE_SHA256_MISMATCH")
        return None
    record = _json_object(raw, "independent-review", blockers)
    if record is None:
        return None
    for field in ("test_id", "review_id", "actor", "decision", "reviewed_sha", "scope", "source_blob_sha"):
        if record.get(field) != item.get(field):
            blockers.append("INDEPENDENT_REVIEW_RECORD_CONTENT_MISMATCH:" + field)
    if owner_blob_sha is not None and record.get("owner_decision_blob_sha") != owner_blob_sha:
        blockers.append("INDEPENDENT_REVIEW_RECORD_CONTENT_MISMATCH:owner_decision_blob_sha")
    if blockers:
        return None
    return actual_hash


def _verify_trust_root_registry(blockers: list[str]) -> dict[str, Any]:
    try:
        raw = TRUST_ROOT_REGISTRY_PATH.read_bytes()
    except OSError:
        blockers.append("TRUST_ROOT_REGISTRY_UNAVAILABLE")
        return {"status": "UNAVAILABLE", "blob_sha": None, "key_count": 0}
    actual = git_blob_sha(raw)
    if actual != EXPECTED_TRUST_ROOT_REGISTRY_BLOB_SHA:
        blockers.append("TRUST_ROOT_REGISTRY_BLOB_SHA_MISMATCH")
    registry = _json_object(raw, "trust-root-registry", blockers)
    if registry is None:
        return {"status": "INVALID", "blob_sha": actual, "key_count": 0}
    status = registry.get("status")
    keys = registry.get("keys")
    key_count = len(keys) if isinstance(keys, list) else 0
    if status != "ACTIVE":
        blockers.append("TRUST_ROOT_NOT_ACTIVE")
    if registry.get("activation_allowed") is not True:
        blockers.append("TRUST_ROOT_ACTIVATION_NOT_AUTHORIZED")
    if key_count == 0:
        blockers.append("TRUST_ROOT_KEYS_MISSING")
    if registry.get("signature_verification_status") != "VERIFIED":
        blockers.append("TRUST_ROOT_SIGNATURE_VERIFIER_UNAVAILABLE")
    return {"status": status, "blob_sha": actual, "key_count": key_count}

def evaluate_closure(scenario: dict[str, Any], evidence_reader: Callable[[str], bytes] | None = None) -> dict[str, Any]:
    """Evaluate closure only when exact evidence and an active verifiable trust root exist."""
    blockers: list[str] = []
    failures: list[str] = []
    trust_root = _verify_trust_root_registry(blockers)
    source = _verify_source(scenario, evidence_reader, blockers)
    outputs = _verify_outputs(scenario, evidence_reader, blockers)
    _verify_mandatory_tests(scenario, outputs, blockers, failures)
    owner_blob = _verify_owner_decision(scenario, source, evidence_reader, blockers)
    review_hash = _verify_independent_review(scenario, source, owner_blob, evidence_reader, blockers)
    if failures:
        return {"decision": "FAIL", "failures": sorted(set(failures)), "blockers": sorted(set(blockers)), "gate_state": "FAIL", "trust_root": trust_root}
    if blockers:
        decision = "FAIL" if scenario.get("closure_recorded") is True else "BLOCKED"
        return {"decision": decision, "blockers": sorted(set(blockers)), "gate_state": decision, "trust_root": trust_root}
    return {"decision": "PASS", "gate_state": "PASS", "verified_source_blob_sha": source["blob_sha"] if source else None, "verified_output_sha256": outputs, "verified_owner_decision_blob_sha": owner_blob, "verified_independent_review_sha256": review_hash, "closure_recorded": scenario.get("closure_recorded") is True, "trust_root": trust_root}


def evaluate_mission_closure(gate_state: str, blockers: list[str], test_states_preserved: bool) -> dict[str, Any]:
    """Allow finite mission closure without promoting a still-blocked Phase/Gate."""
    if gate_state != "BLOCKED" or not blockers or not test_states_preserved:
        return {"decision": "FAIL", "mission_closed": False, "gate_state_preserved": gate_state, "gate_promoted": False}
    return {"decision": "PASS", "mission_closed": True, "gate_state_preserved": "BLOCKED", "gate_promoted": False, "blockers_preserved": list(blockers)}
