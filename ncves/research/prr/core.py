"""PRR validation and duplicate screening; NCVES remains the normative authority."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker, SchemaError
from ncves.uits.core import native_identity_ref

ROOT = Path(__file__).resolve().parent
SCHEMA_PATH = ROOT / "PRR_SCHEMA.json"
REGISTRY_FILES = {
    "master_registry": ("PRR_MASTER_REGISTRY.json", "masterRegistry"),
    "method_catalog": ("PRR_METHOD_CATALOG.json", "methodCatalog"),
    "research_state": ("PRR_RESEARCH_STATE.json", "researchState"),
    "duplicate_index": ("PRR_DUPLICATE_INDEX.json", "duplicateIndex"),
    "evidence_ledger": ("PRR_EVIDENCE_LEDGER.json", "evidenceLedger"),
    "experiment_register": ("PRR_EXPERIMENT_REGISTER.json", "experimentRegister"),
}
UITS_NAMESPACE_CANDIDATE = "ncves-research-record"
UITS_AUTHORITY_CANDIDATE = "AUTH-NCVES-EAX-RESEARCH"
REPOSITORY = "2nw8m4zf5y-jpg/NAGAPLAS-EAX"
SCOPE = "PRR@0.1.0"
UITS_REF = re.compile(r"^native:sha256:[0-9a-f]{64}$")


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalize_text(value: str) -> str:
    return " ".join(re.findall(r"[\w]+", value.casefold(), flags=re.UNICODE))


def token_set(value: str) -> set[str]:
    return {token for token in normalize_text(value).split() if len(token) > 2}


def build_uits_identity(object_type: str, native_id: str) -> dict[str, Any]:
    """Build a deterministic UITS-native identity reference; registration remains gated."""
    key = {
        "source_authority_id": UITS_AUTHORITY_CANDIDATE,
        "repository": REPOSITORY,
        "namespace_id": UITS_NAMESPACE_CANDIDATE,
        "object_type": object_type,
        "scope": SCOPE,
        "native_id": native_id,
    }
    return {
        **key,
        "native_identity_ref": native_identity_ref(key),
        "registration_status": "PENDING_UITS_NAMESPACE_APPROVAL",
    }


def _mechanism_fingerprint(mechanism: str, expected: str) -> str:
    normalized = {
        "mechanism": normalize_text(mechanism),
        "expected": normalize_text(expected),
    }
    return sha256(canonical_bytes(normalized))


def duplicate_fingerprint(candidate: dict[str, Any]) -> str:
    payload = {
        "blocker_id": candidate["blocker_id"],
        "solution_family": normalize_text(candidate["solution_family"]),
        "mechanism": normalize_text(candidate["proposed_mechanism"]),
        "expected": normalize_text(candidate["expected_observable_result"]),
        "falsification": sorted(normalize_text(x) for x in candidate["falsification_criteria"]),
    }
    return sha256(canonical_bytes(payload))


def _jaccard(left: set[str], right: set[str]) -> float:
    if not left and not right:
        return 1.0
    union = left | right
    return len(left & right) / len(union) if union else 1.0


def detect_duplicate(candidate: dict[str, Any], existing: list[dict[str, Any]], *,
                     retest_justification: str | None = None,
                     new_evidence_ids: list[str] | None = None,
                     conditions_changed: bool = False) -> dict[str, Any]:
    """Return a conservative duplicate disposition; similarity is a review signal only."""
    exact = duplicate_fingerprint(candidate)
    mechanism = _mechanism_fingerprint(candidate["proposed_mechanism"], candidate["expected_observable_result"])
    possible: list[dict[str, Any]] = []
    for record in existing:
        if record.get("blocker_id") != candidate.get("blocker_id"):
            continue
        if normalize_text(record.get("solution_family", "")) != normalize_text(candidate.get("solution_family", "")):
            continue
        if record.get("duplicate_fingerprint") == exact:
            possible.append({"hypothesis_id": record["hypothesis_id"], "match": "EXACT"})
            continue
        prior_mechanism = _mechanism_fingerprint(record.get("proposed_mechanism", ""), record.get("expected_observable_result", ""))
        if prior_mechanism == mechanism:
            possible.append({"hypothesis_id": record["hypothesis_id"], "match": "MECHANISM_RESULT"})
            continue
        similarity = _jaccard(
            token_set(candidate["proposed_mechanism"] + " " + candidate["expected_observable_result"]),
            token_set(record.get("proposed_mechanism", "") + " " + record.get("expected_observable_result", "")),
        )
        if similarity >= 0.82:
            possible.append({"hypothesis_id": record["hypothesis_id"], "match": "SIMILARITY_REVIEW", "similarity": round(similarity, 4)})
    if possible:
        justified = bool(retest_justification and new_evidence_ids and conditions_changed)
        if justified:
            return {"status": "JUSTIFIED_RETEST", "matches": possible, "justification": retest_justification}
        if any(x["match"] == "EXACT" for x in possible):
            status = "EXACT_DUPLICATE"
        elif any(x["match"] == "MECHANISM_RESULT" for x in possible):
            status = "SEMANTIC_DUPLICATE"
        else:
            status = "NEEDS_REVIEW"
        return {"status": status, "matches": possible, "justification": None}
    return {"status": "NEW_APPROACH", "matches": [], "justification": None}


def make_hypothesis_identity(native_id: str) -> dict[str, Any]:
    return build_uits_identity("NCVES_RESEARCH_HYPOTHESIS", native_id)


def validate_schema_meta(schema_path: str | Path = SCHEMA_PATH) -> list[str]:
    try:
        schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        return [f"SCHEMA_META_INVALID:{exc.message}"]
    except Exception as exc:
        return [f"SCHEMA_LOAD_ERROR:{type(exc).__name__}:{exc}"]
    return []


def _validate_against_def(schema: dict[str, Any], definition: str, value: Any) -> list[str]:
    root = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$defs": schema["$defs"],
        "$ref": f"#/$defs/{definition}",
    }
    validator = Draft202012Validator(root, format_checker=FormatChecker())
    return [f"{definition}:{'/'.join(map(str, err.absolute_path))}:{err.message}" for err in validator.iter_errors(value)]


def _load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} must contain a JSON object")
    return value


def validate_directory(root: str | Path = ROOT) -> tuple[dict[str, Any], list[str]]:
    base = Path(root).resolve()
    try:
        schema = _load_json(base / "PRR_SCHEMA.json")
    except Exception as exc:
        return {}, [f"SCHEMA_FILE_INVALID:{type(exc).__name__}:{exc}"]
    meta_errors = validate_schema_meta(base / "PRR_SCHEMA.json")
    if meta_errors:
        return {}, meta_errors
    data: dict[str, Any] = {}
    errors: list[str] = []
    for key, (filename, definition) in REGISTRY_FILES.items():
        try:
            item = _load_json(base / filename)
        except Exception as exc:
            errors.append(f"REGISTRY_LOAD_ERROR:{filename}:{type(exc).__name__}:{exc}")
            continue
        errors.extend(_validate_against_def(schema, definition, item))
        data[key] = item
    if errors:
        return data, sorted(set(errors))
    hypotheses = data["master_registry"]["hypotheses"]
    experiments = data["experiment_register"]["experiments"]
    evidence = data["evidence_ledger"]["records"]
    duplicates = data["duplicate_index"]["entries"]
    hypothesis_by_id: dict[str, dict[str, Any]] = {}
    for item in hypotheses:
        if item["hypothesis_id"] in hypothesis_by_id:
            errors.append(f"DUPLICATE_HYPOTHESIS_ID:{item['hypothesis_id']}")
        hypothesis_by_id[item["hypothesis_id"]] = item
        if item["identity"]["native_identity_ref"] != item["hypothesis_id"]:
            errors.append(f"HYPOTHESIS_IDENTITY_REF_MISMATCH:{item['hypothesis_id']}")
        if item["identity"]["native_identity_ref"] != native_identity_ref(item["identity"]):
            errors.append(f"HYPOTHESIS_UITS_NATIVE_REF_MISMATCH:{item['hypothesis_id']}")
        if item["duplicate_fingerprint"] != duplicate_fingerprint(item):
            errors.append(f"HYPOTHESIS_FINGERPRINT_MISMATCH:{item['hypothesis_id']}")
        if item["identity"]["registration_status"] == "REGISTERED_IN_UITS" and item["identity"]["namespace_id"] == UITS_NAMESPACE_CANDIDATE:
            errors.append(f"UNAPPROVED_UITS_NAMESPACE_MARKED_REGISTERED:{item['hypothesis_id']}")
        if item["independent_verdict"]["status"] not in ("PENDING", "NOT_REVIEWED") and not item["independent_verdict"]["auditor_report_id"]:
            errors.append(f"AUDITOR_VERDICT_WITHOUT_REPORT:{item['hypothesis_id']}")
        if item["owner_acceptance"] == "ACCEPTED" and item["status"] != "ACCEPTED":
            errors.append(f"OWNER_ACCEPTANCE_STATUS_CONFLICT:{item['hypothesis_id']}")
    exp_ids: set[str] = set()
    for experiment in experiments:
        if experiment["experiment_id"] in exp_ids:
            errors.append(f"DUPLICATE_EXPERIMENT_ID:{experiment['experiment_id']}")
        exp_ids.add(experiment["experiment_id"])
        if experiment["hypothesis_id"] not in hypothesis_by_id:
            errors.append(f"EXPERIMENT_DANGLING_HYPOTHESIS:{experiment['experiment_id']}")
        if experiment["identity"]["native_identity_ref"] != experiment["experiment_id"]:
            errors.append(f"EXPERIMENT_IDENTITY_REF_MISMATCH:{experiment['experiment_id']}")
        if experiment["identity"]["native_identity_ref"] != native_identity_ref(experiment["identity"]):
            errors.append(f"EXPERIMENT_UITS_NATIVE_REF_MISMATCH:{experiment['experiment_id']}")
    evidence_ids: set[str] = set()
    for item in evidence:
        if item["evidence_id"] in evidence_ids:
            errors.append(f"DUPLICATE_EVIDENCE_ID:{item['evidence_id']}")
        evidence_ids.add(item["evidence_id"])
        if item["identity"]["native_identity_ref"] != item["evidence_id"]:
            errors.append(f"EVIDENCE_IDENTITY_REF_MISMATCH:{item['evidence_id']}")
        if item["identity"]["native_identity_ref"] != native_identity_ref(item["identity"]):
            errors.append(f"EVIDENCE_UITS_NATIVE_REF_MISMATCH:{item['evidence_id']}")
    for item in hypotheses:
        for ref in item["experiment_ids"]:
            if ref not in exp_ids:
                errors.append(f"HYPOTHESIS_DANGLING_EXPERIMENT:{item['hypothesis_id']}:{ref}")
        for ref in item["evidence_ids"]:
            if ref not in evidence_ids:
                errors.append(f"HYPOTHESIS_DANGLING_EVIDENCE:{item['hypothesis_id']}:{ref}")
        for ref in item["previous_attempt_ids"]:
            if ref not in hypothesis_by_id:
                errors.append(f"HYPOTHESIS_DANGLING_PREVIOUS_ATTEMPT:{item['hypothesis_id']}:{ref}")
        for ref in item["dependency_ids"]:
            if ref not in hypothesis_by_id:
                errors.append(f"HYPOTHESIS_DANGLING_DEPENDENCY:{item['hypothesis_id']}:{ref}")
    for item in duplicates:
        if item["hypothesis_id"] not in hypothesis_by_id:
            errors.append(f"DUPLICATE_INDEX_DANGLING_HYPOTHESIS:{item['hypothesis_id']}")
    # Dependency cycles are forbidden; the graph is a research traceability graph, not a workflow engine.
    visiting: set[str] = set()
    visited: set[str] = set()
    def visit(node: str) -> None:
        if node in visiting:
            errors.append(f"HYPOTHESIS_DEPENDENCY_CYCLE:{node}")
            return
        if node in visited:
            return
        visiting.add(node)
        for child in hypothesis_by_id.get(node, {}).get("dependency_ids", []):
            visit(child)
        visiting.remove(node)
        visited.add(node)
    for hypothesis_id in hypothesis_by_id:
        visit(hypothesis_id)
    return data, sorted(set(errors))


def require_authorized_transition(record: dict[str, Any], *, actor_role: str, new_status: str,
                                 auditor_report_id: str | None = None) -> None:
    if new_status == "INDEPENDENTLY_VERIFIED":
        if actor_role != "INDEPENDENT_AUDITOR" or not auditor_report_id:
            raise PermissionError("only an Independent Auditor with a report reference may set INDEPENDENTLY_VERIFIED")
    if new_status == "ACCEPTED" and actor_role != "OWNER":
        raise PermissionError("only the Owner may set ACCEPTED")
    if new_status in ("SUPPORTED", "REFUTED") and actor_role != "INDEPENDENT_AUDITOR":
        raise PermissionError("only the Independent Auditor may issue a supported/refuted verdict")
    if new_status == "ACCEPTED" and record.get("independent_verdict", {}).get("status") != "SUPPORTED":
        raise PermissionError("Owner acceptance requires an independently supported result")


def append_hypothesis(registry: dict[str, Any], candidate: dict[str, Any], *,
                      duplicate_disposition: dict[str, Any]) -> None:
    if duplicate_disposition["status"] not in ("NEW_APPROACH", "JUSTIFIED_RETEST"):
        raise ValueError("duplicate or unresolved candidate cannot be registered for experiment")
    if any(item["hypothesis_id"] == candidate["hypothesis_id"] for item in registry["hypotheses"]):
        raise ValueError("hypothesis ID already exists")
    registry["hypotheses"].append(candidate)


def write_json_atomic(path: str | Path, value: Any) -> None:
    """Atomic local write; Git history remains the durable append-only audit trail."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
    temporary = target.with_name(target.name + ".tmp")
    temporary.write_text(raw, encoding="utf-8")
    if json.loads(temporary.read_text(encoding="utf-8")) != value:
        temporary.unlink(missing_ok=True)
        raise ValueError("atomic write read-back mismatch")
    temporary.replace(target)


def main_validate(root: str | Path = ROOT) -> int:
    data, errors = validate_directory(root)
    print(json.dumps({"status":"PASS" if not errors else "FAIL_CLOSED","errors":errors,
                      "hypotheses":len(data.get("master_registry",{}).get("hypotheses",[])),
                      "experiments":len(data.get("experiment_register",{}).get("experiments",[])),
                      "evidence":len(data.get("evidence_ledger",{}).get("records",[]))},
                     ensure_ascii=False, sort_keys=True, indent=2))
    return 0 if not errors else 1
