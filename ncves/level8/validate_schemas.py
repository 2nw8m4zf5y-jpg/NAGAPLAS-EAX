"""Deterministic NCVES Level 8 schema, provenance and synthetic bundle validator."""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import rfc8785
from jsonschema import Draft202012Validator, FormatChecker

from ncves.engine.dependency_graph import cyclic_edges, strongly_connected_components
from ncves.engine.registry import validate_registry

ROOT = Path(__file__).resolve().parent
SCHEMA_DIR = ROOT / "schemas"
SCHEMA_REGISTRY_PATH = ROOT / "L8_SCHEMA_REGISTRY_v0.1.json"
FIXTURE_PATH = ROOT / "fixtures" / "valid_bundle.json"
CANONICAL_REGISTRY_PATH = ROOT.parent / "fixtures" / "valid" / "registry.json"

BUNDLE_SCHEMA_MAP = {
    "sources": "source_document.schema.json",
    "extractions": "requirement_extraction.schema.json",
    "dependency_edges": "dependency_edge.schema.json",
    "contradictions": "contradiction_finding.schema.json",
    "research_results": "research_result.schema.json",
    "work_packages": "work_package.schema.json",
    "lifecycle_events": "lifecycle_event.schema.json",
    "evidence_extensions": "evidence_extension.schema.json",
    "defect_extensions": "defect_extension.schema.json",
    "checkpoints": "checkpoint.schema.json",
    "worker_results": "worker_result.schema.json",
    "extraction_summaries": "extraction_summary.schema.json",
}


def load_json(path: str | Path) -> Any:
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _pointer(parts: Any) -> str:
    return "/" + "/".join(str(part).replace("~", "~0").replace("/", "~1") for part in parts)


def _canonical_sha256(value: Any) -> str:
    return hashlib.sha256(rfc8785.dumps(value)).hexdigest()


def load_schema_registry() -> dict[str, Any]:
    registry = load_json(SCHEMA_REGISTRY_PATH)
    if registry.get("schema_version") != "0.1.0":
        raise ValueError("unsupported Level 8 schema registry version")
    schemas = registry.get("schemas")
    if not isinstance(schemas, list) or not schemas:
        raise ValueError("schema registry must contain a non-empty schemas list")
    files = [item.get("schema_file") for item in schemas]
    ids = [item.get("schema_id") for item in schemas]
    if len(files) != len(set(files)) or len(ids) != len(set(ids)):
        raise ValueError("schema registry contains duplicate schema files or IDs")
    return registry


def load_schemas() -> dict[str, dict[str, Any]]:
    registry = load_schema_registry()
    result: dict[str, dict[str, Any]] = {}
    for item in registry["schemas"]:
        path = SCHEMA_DIR / item["schema_file"]
        schema = load_json(path)
        if schema.get("$id") != item["schema_id"]:
            raise ValueError(f"schema ID mismatch: {path.name}")
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            raise ValueError(f"unsupported JSON Schema dialect: {path.name}")
        Draft202012Validator.check_schema(schema)
        result[path.name] = schema
    if set(result) != set(BUNDLE_SCHEMA_MAP.values()):
        raise ValueError("schema registry does not match the required Level 8 schema set")
    return result


def validate_instance(schema_name: str, instance: Any) -> list[str]:
    schemas = load_schemas()
    if schema_name not in schemas:
        return [f"UNKNOWN_SCHEMA: {schema_name}"]
    validator = Draft202012Validator(schemas[schema_name], format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(instance), key=lambda error: _pointer(error.absolute_path))
    return [f"{_pointer(error.absolute_path)}: {error.message}" for error in errors]


def _check_unique(records: list[dict[str, Any]], field: str, label: str, errors: list[str]) -> None:
    values = [record.get(field) for record in records]
    valid = [value for value in values if isinstance(value, str)]
    if len(valid) != len(set(valid)) or len(values) != len(valid):
        errors.append(f"DUPLICATE_OR_MISSING_ID: {label}.{field}")


def _owner_accepted(decision: dict[str, Any] | None) -> bool:
    return bool(
        decision
        and decision.get("decision_actor") == "OWNER"
        and decision.get("owner_decision_status") == "OWNER_ACCEPTED"
    )


def validate_bundle(bundle: dict[str, Any], canonical_registry: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    registry_errors = validate_registry(canonical_registry)
    if registry_errors:
        return [f"CANONICAL_REGISTRY: {item}" for item in registry_errors]
    schemas = load_schemas()
    if set(bundle) != set(BUNDLE_SCHEMA_MAP):
        return ["BUNDLE_KEYS: bundle keys do not match the registered Level 8 record groups"]

    records: dict[str, list[dict[str, Any]]] = {}
    for group, schema_name in BUNDLE_SCHEMA_MAP.items():
        values = bundle.get(group)
        if not isinstance(values, list):
            errors.append(f"BUNDLE_TYPE: {group} must be an array")
            records[group] = []
            continue
        records[group] = values
        validator = Draft202012Validator(schemas[schema_name], format_checker=FormatChecker())
        for index, value in enumerate(values):
            for error in validator.iter_errors(value):
                errors.append(f"{group}[{index}]{_pointer(error.absolute_path)}: {error.message}")
    if errors:
        return sorted(set(errors))

    canonical = canonical_registry["records"]
    source_map = {item["id"]: item for item in canonical["sources"]}
    requirement_map = {item["id"]: item for item in canonical["requirements"]}
    dependency_map = {item["id"]: item for item in canonical["dependencies"]}
    finding_map = {item["id"]: item for item in canonical["findings"]}
    test_map = {item["id"]: item for item in canonical["tests"]}
    evidence_map = {item["id"]: item for item in canonical["evidence"]}
    audit_map = {item["id"]: item for item in canonical["audits"]}
    decision_map = {item["id"]: item for item in canonical["decisions"]}

    for group, field in (
        ("sources", "ingestion_id"), ("extractions", "extraction_id"),
        ("dependency_edges", "edge_id"), ("contradictions", "finding_id"),
        ("research_results", "research_id"), ("work_packages", "work_package_id"),
        ("lifecycle_events", "event_id"), ("evidence_extensions", "evidence_id"),
        ("defect_extensions", "finding_id"), ("checkpoints", "checkpoint_id"),
        ("worker_results", "worker_result_id"),
    ):
        _check_unique(records[group], field, group, errors)

    source_docs: dict[tuple[str, str], dict[str, Any]] = {}
    for document in records["sources"]:
        source_id = document["source_id"]
        source_sha = document["raw_sha256"]
        key = (source_id, source_sha)
        if key in source_docs:
            errors.append(f"DUPLICATE_SOURCE_REVISION: {source_id}:{source_sha}")
        source_docs[key] = document
        canonical_source = source_map.get(source_id)
        if canonical_source is None:
            errors.append(f"DANGLING_SOURCE: {source_id}")
            continue
        if document["source_path"] != canonical_source.get("relative_path"):
            errors.append(f"SOURCE_PATH_MISMATCH: {source_id}")
        if document["source_revision"]["value"] != canonical_source.get("source_revision", {}).get("value"):
            errors.append(f"SOURCE_REVISION_MISMATCH: {source_id}")
        decision_ref = document.get("owner_authorization_ref")
        if document["source_origin"] == "OWNER_APPROVED" and not _owner_accepted(decision_map.get(decision_ref)):
            errors.append(f"SOURCE_OWNER_AUTHORITY: {source_id}")
        elif decision_ref and decision_ref not in decision_map:
            errors.append(f"DANGLING_SOURCE_AUTHORIZATION: {decision_ref}")

    for item in records["extractions"]:
        rid, sid = item["requirement_id"], item["source_id"]
        req = requirement_map.get(rid)
        source = source_docs.get((sid, item["source_sha256"]))
        if req is None:
            errors.append(f"DANGLING_REQUIREMENT: extraction {item['extraction_id']} -> {rid}")
        elif req.get("source_id") != sid:
            errors.append(f"REQUIREMENT_SOURCE_MISMATCH: {rid}")
        if source is None:
            errors.append(f"DANGLING_OR_STALE_SOURCE: extraction {item['extraction_id']}")
        elif item["source_revision"] != source["source_revision"]["value"]:
            errors.append(f"EXTRACTION_SOURCE_REVISION_MISMATCH: {item['extraction_id']}")

    graph_edges: list[dict[str, Any]] = []
    for item in records["dependency_edges"]:
        edge_id = item["edge_id"]
        source_id, target_id = item["source_requirement_id"], item["target_requirement_id"]
        canonical_edge = dependency_map.get(edge_id)
        if canonical_edge is None:
            errors.append(f"DANGLING_CANONICAL_DEPENDENCY: {edge_id}")
        elif canonical_edge.get("source_node") != source_id or canonical_edge.get("target_node") != target_id:
            errors.append(f"DEPENDENCY_ENDPOINT_MISMATCH: {edge_id}")
        if source_id not in requirement_map or target_id not in requirement_map:
            errors.append(f"DANGLING_DEPENDENCY_ENDPOINT: {edge_id}")
        graph_edges.append({
            "id": edge_id, "source_node": source_id, "target_node": target_id,
            "cycle_policy": {"ACYCLIC_REQUIRED":"PROHIBITED","ALLOW":"PERMITTED","JUSTIFICATION_REQUIRED":"JUSTIFICATION_REQUIRED"}[item["cycle_policy"]],
            "cycle_justification": item.get("cycle_justification", ""),
        })
    for edge in cyclic_edges(graph_edges):
        if edge["cycle_policy"] == "PROHIBITED":
            errors.append(f"PROHIBITED_DEPENDENCY_CYCLE: {edge['id']}")
        elif edge["cycle_policy"] == "JUSTIFICATION_REQUIRED" and len(edge["cycle_justification"].strip()) < 12:
            errors.append(f"UNJUSTIFIED_DEPENDENCY_CYCLE: {edge['id']}")

    for item in records["contradictions"]:
        if item["finding_id"] not in finding_map:
            errors.append(f"DANGLING_FINDING: {item['finding_id']}")
        for rid in item["affected_requirement_ids"]:
            if rid not in requirement_map:
                errors.append(f"DANGLING_CONTRADICTION_REQUIREMENT: {rid}")
        decision_ref = item.get("owner_decision_ref")
        if decision_ref and not _owner_accepted(decision_map.get(decision_ref)):
            errors.append(f"UNAUTHORIZED_CONTRADICTION_DECISION: {decision_ref}")

    research_ids = {item["research_id"] for item in records["research_results"]}
    for item in records["research_results"]:
        if item["requirement_id"] not in requirement_map:
            errors.append(f"DANGLING_RESEARCH_REQUIREMENT: {item['research_id']}")
        audit_ref = item.get("independent_verdict_ref")
        if audit_ref and audit_ref not in audit_map:
            errors.append(f"DANGLING_AUDITOR_VERDICT: {audit_ref}")
        decision_ref = item.get("owner_decision_ref")
        if decision_ref and not _owner_accepted(decision_map.get(decision_ref)):
            errors.append(f"UNAUTHORIZED_OWNER_DECISION: {decision_ref}")

    work_map = {item["work_package_id"]: item for item in records["work_packages"]}
    wp_edges = []
    for item in records["work_packages"]:
        for rid in item["requirement_ids"]:
            if rid not in requirement_map:
                errors.append(f"DANGLING_WORK_PACKAGE_REQUIREMENT: {item['work_package_id']} -> {rid}")
        for dependency in item["dependencies"]:
            if dependency not in work_map:
                errors.append(f"DANGLING_WORK_PACKAGE_DEPENDENCY: {item['work_package_id']} -> {dependency}")
            wp_edges.append({"source_node": item["work_package_id"], "target_node": dependency})
        if item["status"] == "INDEPENDENTLY_VERIFIED" and item.get("independent_verdict_ref") not in audit_map:
            errors.append(f"DANGLING_WORK_PACKAGE_AUDIT: {item['work_package_id']}")
        if item["status"] == "OWNER_ACCEPTED" and not _owner_accepted(decision_map.get(item.get("owner_decision_ref"))):
            errors.append(f"UNAUTHORIZED_WORK_PACKAGE_ACCEPTANCE: {item['work_package_id']}")
    for component in strongly_connected_components(set(work_map), wp_edges):
        errors.append("WORK_PACKAGE_DEPENDENCY_CYCLE: " + ",".join(component))

    aggregate_maps = {
        "SOURCE": source_map, "REQUIREMENT": requirement_map, "DEPENDENCY": dependency_map,
        "FINDING": finding_map, "TEST": test_map, "EVIDENCE": evidence_map,
        "AUDIT": audit_map, "DECISION": decision_map, "WORK_PACKAGE": work_map,
        "RESEARCH": {value: True for value in research_ids},
        "CHECKPOINT": {item["checkpoint_id"]: True for item in records["checkpoints"]},
    }
    events_by_aggregate: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for item in records["lifecycle_events"]:
        key = (item["aggregate_type"], item["aggregate_id"])
        if item["aggregate_id"] not in aggregate_maps[item["aggregate_type"]]:
            errors.append(f"DANGLING_EVENT_AGGREGATE: {key[0]}:{key[1]}")
        payload = {name: value for name, value in item.items() if name not in {"previous_event_hash", "event_payload_sha256", "event_hash"}}
        envelope = {name: value for name, value in item.items() if name != "event_hash"}
        if _canonical_sha256(payload) != item["event_payload_sha256"]:
            errors.append(f"EVENT_PAYLOAD_HASH_MISMATCH: {item['event_id']}")
        if _canonical_sha256(envelope) != item["event_hash"]:
            errors.append(f"EVENT_HASH_MISMATCH: {item['event_id']}")
        events_by_aggregate[key].append(item)
    for key, events in events_by_aggregate.items():
        events.sort(key=lambda event: event["sequence"])
        sequences = [event["sequence"] for event in events]
        if len(sequences) != len(set(sequences)):
            errors.append(f"DUPLICATE_EVENT_SEQUENCE: {key}")
        if events and events[0]["sequence"] == 1 and events[0]["previous_event_hash"] is not None:
            errors.append(f"EVENT_GENESIS_HASH_NOT_NULL: {key}")
        for previous, current in zip(events, events[1:]):
            if current["sequence"] != previous["sequence"] + 1:
                errors.append(f"EVENT_SEQUENCE_GAP: {key}")
            if current["previous_event_hash"] != previous["event_hash"]:
                errors.append(f"EVENT_HASH_CHAIN_MISMATCH: {key}")

    for item in records["evidence_extensions"]:
        evidence_id = item["evidence_id"]
        if evidence_id not in evidence_map or item["base_evidence_ref"] not in evidence_map:
            errors.append(f"DANGLING_BASE_EVIDENCE: {evidence_id}")
        for rid in item["related_requirement_ids"]:
            if rid not in requirement_map:
                errors.append(f"DANGLING_EVIDENCE_REQUIREMENT: {rid}")
        for fid in item.get("related_defect_ids", []):
            if fid not in finding_map:
                errors.append(f"DANGLING_EVIDENCE_FINDING: {fid}")

    for item in records["defect_extensions"]:
        if item["finding_id"] not in finding_map:
            errors.append(f"DANGLING_DEFECT_FINDING: {item['finding_id']}")
        for rid in item["affected_requirement_ids"]:
            if rid not in requirement_map:
                errors.append(f"DANGLING_DEFECT_REQUIREMENT: {rid}")
        for tid in item["regression_test_refs"]:
            if tid not in test_map:
                errors.append(f"DANGLING_REGRESSION_TEST: {tid}")
        audit_ref = item.get("independent_verdict_ref")
        if audit_ref and audit_ref not in audit_map:
            errors.append(f"DANGLING_DEFECT_AUDIT: {audit_ref}")

    for item in records["checkpoints"]:
        for fid in item["active_defect_ids"]:
            if fid not in finding_map:
                errors.append(f"DANGLING_CHECKPOINT_DEFECT: {fid}")
        for wid in (item["last_completed_work_package"], item["next_authorized_work_package"]):
            if wid not in work_map:
                errors.append(f"DANGLING_CHECKPOINT_WORK_PACKAGE: {wid}")

    for item in records["worker_results"]:
        work = work_map.get(item["work_package_id"])
        if work is None:
            errors.append(f"DANGLING_WORKER_PACKAGE: {item['worker_result_id']}")
        elif item["accepted_by_coordinator"]:
            lease = work.get("lease") or {}
            if item["fencing_token"] != lease.get("fencing_token") or item["lease_epoch"] != lease.get("lease_epoch"):
                errors.append(f"STALE_WORKER_FENCING_TOKEN: {item['worker_result_id']}")
            if item["baseline_commit_sha"] != work["baseline"]["commit_sha"]:
                errors.append(f"WORKER_BASELINE_SHA_MISMATCH: {item['worker_result_id']}")

    for item in records["extraction_summaries"]:
        if (item["source_id"], item["source_sha256"]) not in source_docs:
            errors.append(f"DANGLING_OR_STALE_EXTRACTION_SUMMARY_SOURCE: {item['source_id']}")

    return sorted(set(errors))


def validate_fixture_bundle() -> list[str]:
    return validate_bundle(load_json(FIXTURE_PATH), load_json(CANONICAL_REGISTRY_PATH))


def validate_all() -> list[str]:
    try:
        load_schemas()
    except Exception as exc:
        return [f"SCHEMA_REGISTRY: {type(exc).__name__}: {exc}"]
    return validate_fixture_bundle()


def main() -> int:
    errors = validate_all()
    if errors:
        print(json.dumps({"status": "FAIL", "errors": errors}, indent=2))
        return 1
    print(json.dumps({"status": "PASS", "schemas": len(load_schemas()), "fixture": "valid_bundle.json"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
