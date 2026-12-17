"""Deterministic NCVES registry checks for the Phase A bootstrap."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from jsonschema import Draft202012Validator, FormatChecker

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "registry.schema.json"
GROUPS = ("sources", "requirements", "dependencies", "findings", "tests", "evidence", "audits", "decisions")


def load_json(path: str | Path) -> Any:
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _pointer(path: Any) -> str:
    return "/" + "/".join(str(p).replace("~", "~0").replace("/", "~1") for p in path)


def _cyclic_edges(edges: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return every edge that belongs to at least one directed cycle."""
    graph: dict[str, list[str]] = {}
    for edge in edges:
        graph.setdefault(edge["source_node"], []).append(edge["target_node"])
    for targets in graph.values():
        targets.sort()

    def reaches(start: str, goal: str) -> bool:
        pending = [start]
        visited: set[str] = set()
        while pending:
            node = pending.pop()
            if node == goal:
                return True
            if node in visited:
                continue
            visited.add(node)
            pending.extend(reversed(graph.get(node, [])))
        return False

    cyclic = []
    for edge in sorted(edges, key=lambda item: item["id"]):
        if edge["source_node"] == edge["target_node"] or reaches(edge["target_node"], edge["source_node"]):
            cyclic.append(edge)
    return cyclic

def _same_identity(left: dict[str, Any], right: dict[str, Any]) -> bool:
    return left.get("kind") == right.get("kind") and left.get("value") == right.get("value")


def validate_registry(registry: Any, schema: dict[str, Any] | None = None) -> list[str]:
    """An empty error list means the implemented structural checks passed."""
    if schema is None:
        schema = load_json(SCHEMA_PATH)
    try:
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        schema_errors = sorted(validator.iter_errors(registry), key=lambda e: _pointer(e.absolute_path))
    except Exception as exc:
        return [f"SCHEMA_DEFINITION: {type(exc).__name__}: {exc}"]
    errors = [f"SCHEMA {_pointer(e.absolute_path)}: {e.message}" for e in schema_errors]
    if errors:
        return errors

    records = registry["records"]
    by_id: dict[str, dict[str, Any]] = {}
    for group in GROUPS:
        for item in records[group]:
            if item["id"] in by_id:
                errors.append(f"DUPLICATE_ID: {item['id']} occurs more than once")
            else:
                by_id[item["id"]] = item

    sources = {x["id"]: x for x in records["sources"]}
    requirements = {x["id"]: x for x in records["requirements"]}
    dependencies = {x["id"]: x for x in records["dependencies"]}
    findings = {x["id"]: x for x in records["findings"]}
    tests = {x["id"]: x for x in records["tests"]}
    evidence = {x["id"]: x for x in records["evidence"]}

    def check(owner: str, field: str, target: str, valid: dict[str, Any]) -> None:
        if target not in valid:
            errors.append(f"DANGLING_REFERENCE: {owner}.{field} -> {target}")

    def check_source_binding(owner: str, binding: dict[str, Any]) -> None:
        source = sources.get(binding["source_id"])
        if source is None:
            errors.append(f"DANGLING_REFERENCE: {owner}.source_binding -> {binding['source_id']}")
            return
        if not _same_identity(binding["revision"], source["source_revision"]):
            errors.append(f"SOURCE_REVISION_MISMATCH: {owner} binds a different source revision")
        if not _same_identity(binding["blob_identity"], source["blob_identity"]):
            errors.append(f"SOURCE_BLOB_MISMATCH: {owner} binds a different source blob")

    for req in records["requirements"]:
        rid = req["id"]
        source = sources.get(req["source_id"])
        check(rid, "source_id", req["source_id"], sources)
        if source and req["exact_source_location"]["path"] != source["relative_path"]:
            errors.append(f"SOURCE_LOCATION_MISMATCH: {rid} location does not match its source path")
        for target in req["dependency_refs"]: check(rid, "dependency_refs", target, dependencies)
        for target in req["test_refs"]: check(rid, "test_refs", target, tests)
        for target in req["finding_refs"]: check(rid, "finding_refs", target, findings)
        for target in req["evidence_refs"]: check(rid, "evidence_refs", target, evidence)

    for edge in records["dependencies"]:
        check(edge["id"], "source_node", edge["source_node"], requirements)
        check(edge["id"], "target_node", edge["target_node"], requirements)

    for finding in records["findings"]:
        for target in finding["affected_sources"]: check(finding["id"], "affected_sources", target, sources)
        for target in finding["affected_requirements"]: check(finding["id"], "affected_requirements", target, requirements)
        for target in finding["evidence_refs"]: check(finding["id"], "evidence_refs", target, evidence)

    for test in records["tests"]:
        for target in test["requirement_refs"]: check(test["id"], "requirement_refs", target, requirements)
        for binding in test["source_revision_bindings"]: check_source_binding(test["id"], binding)
        for target in test["evidence_refs"]: check(test["id"], "evidence_refs", target, evidence)

    for item in records["evidence"]:
        for binding in item["source_bindings"]: check_source_binding(item["id"], binding)
        artifact = item["artifact_identity"]
        digest = item["integrity_digest"]
        if artifact is not None and digest is not None and artifact["sha256"] != digest:
            errors.append(f"ARTIFACT_DIGEST_MISMATCH: {item['id']} artifact digest differs from integrity_digest")

    for audit in records["audits"]:
        for target in audit["reviewed_items"]: check(audit["id"], "reviewed_items", target, by_id)
        for target in audit["finding_refs"]: check(audit["id"], "finding_refs", target, findings)
        for target in audit["evidence_refs"]: check(audit["id"], "evidence_refs", target, evidence)

    for decision in records["decisions"]:
        for target in decision["subject_refs"]: check(decision["id"], "subject_refs", target, by_id)
        if decision["status"] in {"OWNER_ACCEPTED", "OWNER_REJECTED"}:
            expected_event = decision["status"]
            has_owner_event = any(e["actor"] == "OWNER" and e["event_type"] == expected_event and e["evidence_refs"] for e in decision["history"])
            if not has_owner_event:
                errors.append(f"OWNER_AUTHORITY: {decision['id']} has no evidence-backed owner decision event")

    for item in by_id.values():
        if item["owner_decision_status"] in {"OWNER_ACCEPTED", "OWNER_REJECTED"}:
            event_type = item["owner_decision_status"]
            has_owner_event = any(e["actor"] == "OWNER" and e["event_type"] == event_type and e["evidence_refs"] for e in item["history"])
            if not has_owner_event:
                errors.append(f"OWNER_AUTHORITY: {item['id']} has an owner decision state without an evidence-backed owner event")
        if item["maturity_status"] == "OWNER_APPROVED":
            authorized = any(e["actor"] == "OWNER" and e["event_type"] in {"OWNER_ACCEPTED", "OWNER_APPROVED"} and e["evidence_refs"] for e in item["history"])
            if not authorized:
                errors.append(f"OWNER_AUTHORITY: {item['id']} claims OWNER_APPROVED without an evidence-backed owner event")
        if item["maturity_status"] == "VERIFIED":
            verified = any(e["actor"] == "VERIFICATION" and e["event_type"] == "VERIFIED" and e["evidence_refs"] for e in item["history"])
            if not verified:
                errors.append(f"VERIFICATION_AUTHORITY: {item['id']} claims VERIFIED without a verification evidence event")
        if item["maturity_status"] == "INDEPENDENTLY_VERIFIED":
            audited = any(e["actor"] == "AUDITOR" and e["event_type"] == "INDEPENDENTLY_VERIFIED" and e["evidence_refs"] for e in item["history"])
            if not audited:
                errors.append(f"AUDITOR_AUTHORITY: {item['id']} claims INDEPENDENTLY_VERIFIED without an evidence-backed Auditor event")

    for edge in _cyclic_edges(records["dependencies"]):
        if edge["cycle_policy"] == "PROHIBITED":
            errors.append(f"PROHIBITED_CYCLE: edge {edge['id']} belongs to a directed cycle")
        elif edge["cycle_policy"] == "JUSTIFICATION_REQUIRED" and len(edge.get("cycle_justification", "").strip()) < 12:
            errors.append(f"UNJUSTIFIED_CYCLE: edge {edge['id']} belongs to a cycle without sufficient justification")
    return sorted(set(errors))


def validate_file(path: str | Path, schema_path: str | Path | None = None) -> list[str]:
    return validate_registry(load_json(path), load_json(schema_path or SCHEMA_PATH))

