"""PRR validation and duplicate screening; NCVES remains the normative authority."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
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
UITS_OBJECT_TYPE = "NCVES_RESEARCH_RECORD"
UITS_AUTHORITY_CANDIDATE = "AUTH-NCVES-EAX-RESEARCH"
REPOSITORY = "2nw8m4zf5y-jpg/NAGAPLAS-EAX"
SCOPE = "PRR@0.1.0"
UITS_REF = re.compile(r"^native:sha256:[0-9a-f]{64}$")
SHA1 = re.compile(r"^[0-9a-f]{40}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalize_text(value: str) -> str:
    return " ".join(re.findall(r"[\w]+", value.casefold(), flags=re.UNICODE))


def token_set(value: str) -> set[str]:
    return {token for token in normalize_text(value).split() if len(token) > 2}


def build_uits_identity(record_kind: str, natural_key: str) -> dict[str, Any]:
    """Build a UITS-native identity using one namespace/object_type and a typed scope."""
    scope = f"{SCOPE}/{record_kind}"
    native_id = "PRR-REC-" + sha256(canonical_bytes({"record_kind": record_kind, "natural_key": natural_key}))
    key = {
        "source_authority_id": UITS_AUTHORITY_CANDIDATE,
        "repository": REPOSITORY,
        "namespace_id": UITS_NAMESPACE_CANDIDATE,
        "object_type": UITS_OBJECT_TYPE,
        "scope": scope,
        "native_id": native_id,
    }
    return {
        **key,
        "native_identity_ref": native_identity_ref(key),
        "registration_status": "PENDING_UITS_NAMESPACE_APPROVAL",
    }


def _mechanism_fingerprint(mechanism: str, expected: str) -> str:
    return sha256(canonical_bytes({
        "mechanism": normalize_text(mechanism),
        "expected": normalize_text(expected),
    }))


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
    """Exact hashes are deterministic; similarity-only hits are review signals."""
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
    return build_uits_identity("HYPOTHESIS", native_id)


def _require_uits_ref(value: str, field: str) -> None:
    if not isinstance(value, str) or not UITS_REF.fullmatch(value):
        raise ValueError(f"{field} must be a UITS native identity reference")


def build_hypothesis_record(*, problem_id: str, blocker_id: str, research_batch_id: str,
                            solution_family: str, hypothesis_title: str,
                            hypothesis_description: str, proposed_mechanism: str,
                            expected_observable_result: str, falsification_criteria: list[str],
                            required_oracle: str, required_test_cases: list[str],
                            evidence_requirements: list[str], source_references: list[dict[str, Any]],
                            function_ids: list[str] | None = None,
                            requirement_ids: list[str] | None = None,
                            contract_ids: list[str] | None = None,
                            test_ids: list[str] | None = None,
                            evidence_ids: list[str] | None = None,
                            experiment_ids: list[str] | None = None,
                            auditor_report_ids: list[str] | None = None,
                            dependency_ids: list[str] | None = None,
                            previous_attempt_ids: list[str] | None = None,
                            assumptions: list[str] | None = None,
                            confidence_level: str = "LOW",
                            confidence_rationale: str = "Initial proposal; no experiment has been executed.",
                            feasibility_assessment: dict[str, Any] | None = None,
                            regression_risk: str = "UNKNOWN",
                            contract_compatibility: str = "UNKNOWN",
                            created_at: str | None = None) -> dict[str, Any]:
    """Create a proposed record with a deterministic identity derived by UITS."""
    for name, value in (("problem_id", problem_id), ("blocker_id", blocker_id), ("research_batch_id", research_batch_id)):
        _require_uits_ref(value, name)
    for group_name, values in (("function_ids", function_ids or []), ("requirement_ids", requirement_ids or []),
                               ("contract_ids", contract_ids or []), ("test_ids", test_ids or []),
                               ("evidence_ids", evidence_ids or []), ("experiment_ids", experiment_ids or []),
                               ("auditor_report_ids", auditor_report_ids or []), ("dependency_ids", dependency_ids or []),
                               ("previous_attempt_ids", previous_attempt_ids or [])):
        for value in values:
            _require_uits_ref(value, group_name)
    if not source_references:
        raise ValueError("at least one exact source reference is required")
    if not falsification_criteria or not required_test_cases or not evidence_requirements:
        raise ValueError("falsification criteria, test cases and evidence requirements must be explicit")
    seed = {
        "problem_id": problem_id, "blocker_id": blocker_id,
        "solution_family": normalize_text(solution_family),
        "proposed_mechanism": normalize_text(proposed_mechanism),
        "expected_observable_result": normalize_text(expected_observable_result),
        "falsification_criteria": sorted(normalize_text(x) for x in falsification_criteria),
    }
    native_id = "PRR-HYP-" + sha256(canonical_bytes(seed))
    identity = make_hypothesis_identity(native_id)
    record = {
        "hypothesis_id": identity["native_identity_ref"],
        "identity": identity,
        "problem_id": problem_id,
        "blocker_id": blocker_id,
        "function_ids": function_ids or [],
        "requirement_ids": requirement_ids or [],
        "contract_ids": contract_ids or [],
        "test_ids": test_ids or [],
        "evidence_ids": evidence_ids or [],
        "experiment_ids": experiment_ids or [],
        "auditor_report_ids": auditor_report_ids or [],
        "research_batch_id": research_batch_id,
        "solution_family": solution_family,
        "hypothesis_title": hypothesis_title,
        "hypothesis_description": hypothesis_description,
        "proposed_mechanism": proposed_mechanism,
        "assumptions": assumptions or [],
        "expected_observable_result": expected_observable_result,
        "falsification_criteria": falsification_criteria,
        "required_oracle": required_oracle,
        "required_test_cases": required_test_cases,
        "evidence_requirements": evidence_requirements,
        "source_references": source_references,
        "dependency_ids": dependency_ids or [],
        "duplicate_fingerprint": duplicate_fingerprint(seed | {
            "blocker_id": blocker_id, "solution_family": solution_family,
            "proposed_mechanism": proposed_mechanism,
            "expected_observable_result": expected_observable_result,
            "falsification_criteria": falsification_criteria,
        }),
        "previous_attempt_ids": previous_attempt_ids or [],
        "confidence_assessment": {"level": confidence_level, "rationale": confidence_rationale},
        "evidence_strength": "NONE",
        "feasibility_assessment": feasibility_assessment or {"status": "UNKNOWN", "rationale": "Not yet investigated."},
        "regression_risk": regression_risk,
        "contract_compatibility": contract_compatibility,
        "experiment_status": "NOT_STARTED",
        "measured_result": None,
        "evidence_sha256": None,
        "implementation_sha": None,
        "status": "PROPOSED",
        "independent_verdict": {"status": "PENDING", "auditor_report_id": None},
        "owner_acceptance": "NOT_REQUESTED",
        "rejection_reason": None,
        "next_action": "Run duplicate screening; register only if NEW_APPROACH or justified retest.",
        "created_at": created_at or datetime.now(timezone.utc).isoformat(),
    }
    return record


def build_experiment_record(*, hypothesis_id: str, source_commit_sha: str, changed_files: list[str],
                            execution_environment: str, input_sha256: str, expected_result: str,
                            actual_result: str, log_refs: list[str], artifact_refs: list[str],
                            result_sha256: str, status: str, executed_at: str) -> dict[str, Any]:
    _require_uits_ref(hypothesis_id, "hypothesis_id")
    if not SHA1.fullmatch(source_commit_sha) or not SHA256.fullmatch(input_sha256) or not SHA256.fullmatch(result_sha256):
        raise ValueError("experiment source commit and SHA-256 digests must be exact")
    native_id = "PRR-EXP-" + sha256(canonical_bytes({
        "hypothesis_id": hypothesis_id, "source_commit_sha": source_commit_sha,
        "input_sha256": input_sha256, "result_sha256": result_sha256,
    }))
    identity = build_uits_identity("EXPERIMENT", native_id)
    return {
        "experiment_id": identity["native_identity_ref"], "identity": identity,
        "hypothesis_id": hypothesis_id, "source_commit_sha": source_commit_sha,
        "changed_files": changed_files, "execution_environment": execution_environment,
        "input_sha256": input_sha256, "expected_result": expected_result,
        "actual_result": actual_result, "log_refs": log_refs, "artifact_refs": artifact_refs,
        "result_sha256": result_sha256, "status": status, "executed_at": executed_at,
    }


def build_evidence_record(*, kind: str, repository: str, ref: str, commit_sha: str,
                          path: str, blob_sha: str, evidence_sha256: str,
                          source_version: str, claim: str, independence_status: str,
                          captured_at: str) -> dict[str, Any]:
    if not SHA1.fullmatch(commit_sha) or not SHA1.fullmatch(blob_sha) or not SHA256.fullmatch(evidence_sha256):
        raise ValueError("evidence must bind exact Git commit/blob and byte SHA-256")
    native_id = "PRR-EVD-" + sha256(canonical_bytes({
        "repository": repository, "ref": ref, "commit_sha": commit_sha,
        "path": path, "blob_sha": blob_sha, "sha256": evidence_sha256,
    }))
    identity = build_uits_identity("EVIDENCE", native_id)
    return {
        "evidence_id": identity["native_identity_ref"], "identity": identity,
        "kind": kind, "repository": repository, "ref": ref, "commit_sha": commit_sha,
        "path": path, "blob_sha": blob_sha, "sha256": evidence_sha256,
        "source_version": source_version, "claim": claim,
        "independence_status": independence_status, "captured_at": captured_at,
    }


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

    registry_identity_expectations = (
        ("master_registry", "registry_id", "PRR_MASTER_REGISTRY"),
        ("method_catalog", "catalog_id", "PRR_METHOD_CATALOG"),
        ("research_state", "state_id", "PRR_RESEARCH_STATE"),
        ("duplicate_index", "index_id", "PRR_DUPLICATE_INDEX"),
        ("evidence_ledger", "registry_id", "PRR_EVIDENCE_LEDGER"),
        ("experiment_register", "registry_id", "PRR_EXPERIMENT_REGISTER"),
    )
    for key, field, natural_key in registry_identity_expectations:
        expected_ref = build_uits_identity("REGISTRY", natural_key)["native_identity_ref"]
        if data[key][field] != expected_ref:
            errors.append(f"REGISTRY_ID_NOT_UITS_DERIVED:{key}:{field}")
    for method in data["method_catalog"]["methods"]:
        expected_ref = build_uits_identity("METHOD", method["natural_key"])["native_identity_ref"]
        if method["method_id"] != expected_ref:
            errors.append(f"METHOD_ID_NOT_UITS_DERIVED:{method['natural_key']}")
    for blocker in data["research_state"]["blockers"]:
        expected_ref = build_uits_identity("BLOCKER", blocker["source_native_id"])["native_identity_ref"]
        if blocker["blocker_id"] != expected_ref:
            errors.append(f"BLOCKER_ID_NOT_UITS_DERIVED:{blocker['source_native_id']}")

    hypotheses = data["master_registry"]["hypotheses"]
    experiments = data["experiment_register"]["experiments"]
    evidence = data["evidence_ledger"]["records"]
    duplicates = data["duplicate_index"]["entries"]
    state = data["research_state"]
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
        verdict = item["independent_verdict"]
        if verdict["status"] not in ("PENDING", "NOT_REVIEWED") and not verdict["auditor_report_id"]:
            errors.append(f"AUDITOR_VERDICT_WITHOUT_REPORT:{item['hypothesis_id']}")
        if item["status"] == "INDEPENDENTLY_VERIFIED" and verdict["status"] != "SUPPORTED":
            errors.append(f"INDEPENDENT_VERIFICATION_STATUS_CONFLICT:{item['hypothesis_id']}")
        if item["status"] == "ACCEPTED" and (item["owner_acceptance"] != "ACCEPTED" or verdict["status"] != "SUPPORTED"):
            errors.append(f"ACCEPTANCE_WITHOUT_OWNER_AND_AUDITOR:{item['hypothesis_id']}")
        if item["owner_acceptance"] == "ACCEPTED" and item["status"] != "ACCEPTED":
            errors.append(f"OWNER_ACCEPTANCE_STATUS_CONFLICT:{item['hypothesis_id']}")
        if item["status"] == "REJECTED" and not item["rejection_reason"]:
            errors.append(f"REJECTED_WITHOUT_REASON:{item['hypothesis_id']}")

    exp_by_id: dict[str, dict[str, Any]] = {}
    for experiment in experiments:
        if experiment["experiment_id"] in exp_by_id:
            errors.append(f"DUPLICATE_EXPERIMENT_ID:{experiment['experiment_id']}")
        exp_by_id[experiment["experiment_id"]] = experiment
        if experiment["hypothesis_id"] not in hypothesis_by_id:
            errors.append(f"EXPERIMENT_DANGLING_HYPOTHESIS:{experiment['experiment_id']}")
        if experiment["identity"]["native_identity_ref"] != experiment["experiment_id"]:
            errors.append(f"EXPERIMENT_IDENTITY_REF_MISMATCH:{experiment['experiment_id']}")
        if experiment["identity"]["native_identity_ref"] != native_identity_ref(experiment["identity"]):
            errors.append(f"EXPERIMENT_UITS_NATIVE_REF_MISMATCH:{experiment['experiment_id']}")

    evidence_by_id: dict[str, dict[str, Any]] = {}
    for item in evidence:
        if item["evidence_id"] in evidence_by_id:
            errors.append(f"DUPLICATE_EVIDENCE_ID:{item['evidence_id']}")
        evidence_by_id[item["evidence_id"]] = item
        if item["identity"]["native_identity_ref"] != item["evidence_id"]:
            errors.append(f"EVIDENCE_IDENTITY_REF_MISMATCH:{item['evidence_id']}")
        if item["identity"]["native_identity_ref"] != native_identity_ref(item["identity"]):
            errors.append(f"EVIDENCE_UITS_NATIVE_REF_MISMATCH:{item['evidence_id']}")

    for item in hypotheses:
        for ref in item["experiment_ids"]:
            if ref not in exp_by_id:
                errors.append(f"HYPOTHESIS_DANGLING_EXPERIMENT:{item['hypothesis_id']}:{ref}")
            elif exp_by_id[ref]["hypothesis_id"] != item["hypothesis_id"]:
                errors.append(f"HYPOTHESIS_EXPERIMENT_OWNER_MISMATCH:{item['hypothesis_id']}:{ref}")
        for ref in item["evidence_ids"]:
            if ref not in evidence_by_id:
                errors.append(f"HYPOTHESIS_DANGLING_EVIDENCE:{item['hypothesis_id']}:{ref}")
        for ref in item["previous_attempt_ids"]:
            if ref not in hypothesis_by_id:
                errors.append(f"HYPOTHESIS_DANGLING_PREVIOUS_ATTEMPT:{item['hypothesis_id']}:{ref}")
        for ref in item["dependency_ids"]:
            if ref not in hypothesis_by_id:
                errors.append(f"HYPOTHESIS_DANGLING_DEPENDENCY:{item['hypothesis_id']}:{ref}")

    duplicate_by_id: dict[str, dict[str, Any]] = {}
    for item in duplicates:
        if item["hypothesis_id"] in duplicate_by_id:
            errors.append(f"DUPLICATE_INDEX_DUPLICATE_HYPOTHESIS:{item['hypothesis_id']}")
        duplicate_by_id[item["hypothesis_id"]] = item
        hypothesis = hypothesis_by_id.get(item["hypothesis_id"])
        if hypothesis is None:
            errors.append(f"DUPLICATE_INDEX_DANGLING_HYPOTHESIS:{item['hypothesis_id']}")
        elif item["duplicate_fingerprint"] != hypothesis["duplicate_fingerprint"]:
            errors.append(f"DUPLICATE_INDEX_FINGERPRINT_MISMATCH:{item['hypothesis_id']}")
    if set(duplicate_by_id) != set(hypothesis_by_id):
        errors.append("DUPLICATE_INDEX_MEMBERSHIP_MISMATCH")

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

    executed = sum(1 for item in experiments if item["status"] in ("PASSED", "FAILED", "NOT_REPRODUCIBLE"))
    independent = sum(1 for item in hypotheses if item["independent_verdict"]["status"] not in ("PENDING", "NOT_REVIEWED"))
    if state["hypotheses_registered"] != len(hypotheses):
        errors.append("RESEARCH_STATE_HYPOTHESIS_COUNT_MISMATCH")
    if state["hypotheses_unique"] != len({item["duplicate_fingerprint"] for item in hypotheses}):
        errors.append("RESEARCH_STATE_UNIQUE_COUNT_MISMATCH")
    if state["experiments_executed"] != executed:
        errors.append("RESEARCH_STATE_EXPERIMENT_COUNT_MISMATCH")
    if state["independent_verdicts"] != independent:
        errors.append("RESEARCH_STATE_INDEPENDENT_VERDICT_COUNT_MISMATCH")
    return data, sorted(set(errors))


def require_authorized_transition(record: dict[str, Any], *, actor_role: str, new_status: str,
                                  auditor_report_id: str | None = None) -> None:
    if new_status in ("INDEPENDENTLY_VERIFIED", "SUPPORTED", "REFUTED"):
        if actor_role != "INDEPENDENT_AUDITOR" or not auditor_report_id:
            raise PermissionError("only the Independent Auditor with a report reference may issue a verdict")
    if new_status == "ACCEPTED":
        if actor_role != "OWNER":
            raise PermissionError("only the Owner may set ACCEPTED")
        if record.get("independent_verdict", {}).get("status") != "SUPPORTED":
            raise PermissionError("Owner acceptance requires an independently supported result")
    if new_status == "REJECTED" and actor_role not in ("OWNER", "INDEPENDENT_AUDITOR", "ENGINEERING"):
        raise PermissionError("unauthorized actor for REJECTED disposition")


def append_hypothesis(registry: dict[str, Any], candidate: dict[str, Any], *,
                      duplicate_disposition: dict[str, Any],
                      duplicate_index: dict[str, Any] | None = None) -> None:
    if duplicate_disposition["status"] not in ("NEW_APPROACH", "JUSTIFIED_RETEST"):
        raise ValueError("duplicate or unresolved candidate cannot be registered for experiment")
    if any(item["hypothesis_id"] == candidate["hypothesis_id"] for item in registry["hypotheses"]):
        raise ValueError("hypothesis ID already exists")
    registry["hypotheses"].append(candidate)
    if duplicate_index is not None:
        duplicate_index["entries"].append({
            "hypothesis_id": candidate["hypothesis_id"],
            "duplicate_fingerprint": candidate["duplicate_fingerprint"],
            "solution_family": candidate["solution_family"],
            "blocker_id": candidate["blocker_id"],
        })


def append_experiment(experiment_register: dict[str, Any], hypothesis: dict[str, Any],
                      experiment: dict[str, Any]) -> None:
    if experiment["hypothesis_id"] != hypothesis["hypothesis_id"]:
        raise ValueError("experiment belongs to a different hypothesis")
    if any(item["experiment_id"] == experiment["experiment_id"] for item in experiment_register["experiments"]):
        raise ValueError("experiment ID already exists")
    experiment_register["experiments"].append(experiment)
    hypothesis["experiment_ids"].append(experiment["experiment_id"])


def append_evidence(evidence_ledger: dict[str, Any], hypothesis: dict[str, Any],
                    evidence: dict[str, Any]) -> None:
    if any(item["evidence_id"] == evidence["evidence_id"] for item in evidence_ledger["records"]):
        raise ValueError("evidence ID already exists")
    evidence_ledger["records"].append(evidence)
    hypothesis["evidence_ids"].append(evidence["evidence_id"])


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
