"""Deterministic NCVES registry checks for the Phase A bootstrap."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Callable
from jsonschema import Draft202012Validator, FormatChecker
from .freshness import compute_evidence_freshness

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
        pending, visited = [start], set()
        while pending:
            node = pending.pop()
            if node == goal: return True
            if node in visited: continue
            visited.add(node)
            pending.extend(reversed(graph.get(node, [])))
        return False
    return [edge for edge in sorted(edges, key=lambda item:item["id"])
            if edge["source_node"] == edge["target_node"] or reaches(edge["target_node"], edge["source_node"])]


def _same_identity(left: dict[str, Any], right: dict[str, Any]) -> bool:
    return left.get("kind") == right.get("kind") and left.get("value") == right.get("value")


def validate_registry(registry: Any, schema: dict[str, Any] | None = None, *,
                      authority_resolver: Callable | None = None,
                      artifact_bytes_resolver: Callable | None = None, archive_resolver: Callable | None = None) -> list[str]:
    """An empty error list means the implemented structural checks passed."""
    if schema is None: schema = load_json(SCHEMA_PATH)
    try:
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        schema_errors = sorted(validator.iter_errors(registry), key=lambda e:_pointer(e.absolute_path))
    except Exception as exc:
        return [f"SCHEMA_DEFINITION: {type(exc).__name__}: {exc}"]
    errors = [f"SCHEMA {_pointer(e.absolute_path)}: {e.message}" for e in schema_errors]
    if errors: return errors

    records = registry["records"]
    by_id: dict[str, dict[str, Any]] = {}
    for group in GROUPS:
        for item in records[group]:
            if item["id"] in by_id: errors.append(f"DUPLICATE_ID: {item['id']} occurs more than once")
            else: by_id[item["id"]] = item

    sources = {x["id"]:x for x in records["sources"]}
    requirements = {x["id"]:x for x in records["requirements"]}
    dependencies = {x["id"]:x for x in records["dependencies"]}
    findings = {x["id"]:x for x in records["findings"]}
    tests = {x["id"]:x for x in records["tests"]}
    evidence = {x["id"]:x for x in records["evidence"]}
    computed_freshness = compute_evidence_freshness(registry)

    def check(owner: str, field: str, target: str, valid: dict[str, Any]) -> None:
        if target not in valid: errors.append(f"DANGLING_REFERENCE: {owner}.{field} -> {target}")

    def resolve_reference(owner: str, field: str, target: str, expected_types=None, *, allow_historical=False) -> None:
        target_record = by_id.get(target)
        if target_record is None:
            errors.append(f"DANGLING_REFERENCE: {owner}.{field} -> {target}")
            return
        actual_type = target_record.get("record_type")
        if expected_types and actual_type not in expected_types:
            errors.append(f"REFERENCE_TYPE_MISMATCH: {owner}.{field} -> {target}; expected={'|'.join(sorted(expected_types))}; actual={actual_type}")
            return
        if not allow_historical:
            if actual_type == "SOURCE" and target_record.get("source_status") == "SUPERSEDED":
                errors.append(f"INVALID_REFERENCE_TARGET: {owner}.{field} -> superseded source {target}")
            if actual_type == "EVIDENCE" and target_record.get("freshness_status") in {"STALE","INVALIDATED"}:
                errors.append(f"INVALID_REFERENCE_TARGET: {owner}.{field} -> stale evidence {target}")

    def resolve_evidence_refs(owner: str, field: str, refs, *, require_current=False, allow_historical=False) -> None:
        for target in refs or []:
            resolve_reference(owner, field, target, {"EVIDENCE"}, allow_historical=allow_historical or require_current)
            if require_current and target in evidence:
                item = evidence[target]
                if (item.get("freshness_status") != "CURRENT" or computed_freshness.get(target) != "CURRENT" or
                    item.get("execution_status") not in {"PASS","EXECUTED"} or
                    item.get("maturity_status") == "REJECTED"):
                    errors.append(f"INVALID_AUTHORITY_EVIDENCE: {owner}.{field} -> {target}")

    # Resolve all schema-declared references, including nested history and revision lineage.
    for source in records["sources"]:
        for target in source.get("supersession_links", []):
            resolve_reference(source["id"], "supersession_links", target, {"SOURCE"}, allow_historical=True)
    for req in records["requirements"]:
        resolve_reference(req["id"], "source_id", req["source_id"], {"SOURCE"})
        for field, expected in (("dependency_refs",{"DEPENDENCY"}),("test_refs",{"TEST_SPEC"}),
                                ("finding_refs",{"FINDING"}),("evidence_refs",{"EVIDENCE"})):
            for target in req.get(field, []): resolve_reference(req["id"],field,target,expected)
        for lineage in req.get("revision_lineage", []):
            for target in lineage.get("predecessor_ids",[]):
                resolve_reference(req["id"],"revision_lineage.predecessor_ids",target,{"REQUIREMENT"},allow_historical=True)
    for edge in records["dependencies"]:
        resolve_reference(edge["id"],"source_node",edge["source_node"],{"REQUIREMENT"})
        resolve_reference(edge["id"],"target_node",edge["target_node"],{"REQUIREMENT"})
        resolve_evidence_refs(edge["id"],"evidence_refs",edge.get("evidence_refs",[]))
    for finding in records["findings"]:
        for target in finding.get("affected_sources",[]): resolve_reference(finding["id"],"affected_sources",target,{"SOURCE"})
        for target in finding.get("affected_requirements",[]): resolve_reference(finding["id"],"affected_requirements",target,{"REQUIREMENT"})
        resolve_evidence_refs(finding["id"],"evidence_refs",finding.get("evidence_refs",[]))
    for test in records["tests"]:
        for target in test.get("requirement_refs",[]): resolve_reference(test["id"],"requirement_refs",target,{"REQUIREMENT"})
        for binding in test.get("source_revision_bindings",[]):
            resolve_reference(test["id"],"source_revision_bindings.source_id",binding["source_id"],{"SOURCE"},allow_historical=True)
        resolve_evidence_refs(test["id"],"evidence_refs",test.get("evidence_refs",[]))
    for item in records["evidence"]:
        for binding in item.get("source_bindings",[]):
            resolve_reference(item["id"],"source_bindings.source_id",binding["source_id"],{"SOURCE"},allow_historical=True)
    for audit in records["audits"]:
        for target in audit.get("reviewed_items",[]): resolve_reference(audit["id"],"reviewed_items",target,allow_historical=True)
        for target in audit.get("finding_refs",[]): resolve_reference(audit["id"],"finding_refs",target,{"FINDING"})
        resolve_evidence_refs(audit["id"],"evidence_refs",audit.get("evidence_refs",[]))
    for decision in records["decisions"]:
        for target in decision.get("subject_refs",[]): resolve_reference(decision["id"],"subject_refs",target,allow_historical=True)

    promotion_roles={"OWNER_ACCEPTED":"OWNER","OWNER_REJECTED":"OWNER","OWNER_APPROVED":"OWNER",
                     "VERIFIED":"VERIFICATION","INDEPENDENTLY_VERIFIED":"AUDITOR"}
    used_authority_runs=set()
    for group in GROUPS:
        for item in records[group]:
            event_groups=list(item.get("history",[]))+list(item.get("lifecycle_history",[]))
            for event in event_groups:
                resolve_evidence_refs(item["id"],"history.evidence_refs",event.get("evidence_refs",[]),allow_historical=True)
                required_actor=promotion_roles.get(event.get("event_type"))
                if required_actor:
                    if event.get("actor") != required_actor:
                        errors.append(f"{required_actor}_AUTHORITY: {item['id']} promotion event has actor={event.get('actor')}")
                    resolve_evidence_refs(item["id"],"promotion.evidence_refs",event.get("evidence_refs",[]),require_current=True)
                    identity=event.get("actor_identity")
                    if identity:
                        run_key=(identity.get("repository"),identity.get("run_id"),identity.get("run_attempt"))
                        if run_key in used_authority_runs:
                            errors.append(f"AUTHORITY_EVENT_REPLAY: {item['id']} reuses workflow run {run_key}")
                        used_authority_runs.add(run_key)
                        bound_sha=identity.get("head_sha")
                        matching_binding=any(
                            ref in evidence and any(
                                binding.get("repository")==identity.get("repository") and binding.get("commit_sha")==bound_sha
                                for binding in evidence[ref].get("commit_bindings",[])
                            ) for ref in event.get("evidence_refs",[])
                        )
                        if not matching_binding:
                            errors.append(f"AUTHORITY_EVIDENCE_SOURCE_MISMATCH: {item['id']} evidence does not bind actor run head SHA")
                    authenticated=False
                    if authority_resolver is not None and identity:
                        try: authenticated=bool(authority_resolver(required_actor,event["actor_identity"],item,event))
                        except Exception: authenticated=False
                    if not authenticated:
                        errors.append(f"{required_actor}_AUTHORITY_UNVERIFIED: {item['id']} {event.get('event_type')} lacks trusted GitHub identity/authority")
            status=item.get("maturity_status")
            expected_event={"OWNER_APPROVED":"OWNER_APPROVED","VERIFIED":"VERIFIED",
                            "INDEPENDENTLY_VERIFIED":"INDEPENDENTLY_VERIFIED"}.get(status)
            if expected_event and not any(ev.get("event_type")==expected_event for ev in event_groups):
                errors.append(f"{promotion_roles[expected_event]}_AUTHORITY: {item['id']} claims {status} without a matching authority event")
            decision_status=item.get("owner_decision_status")
            if decision_status in {"OWNER_ACCEPTED","OWNER_REJECTED"} and not any(ev.get("event_type")==decision_status for ev in event_groups):
                errors.append(f"OWNER_AUTHORITY: {item['id']} claims {decision_status} without an owner event")

    for req in records["requirements"]:
        rid=req["id"]; source=sources.get(req["source_id"])
        check(rid,"source_id",req["source_id"],sources)
        if source and req["exact_source_location"]["path"] != source["relative_path"]:
            errors.append(f"SOURCE_LOCATION_MISMATCH: {rid} location does not match its source path")
        for target in req["dependency_refs"]: check(rid,"dependency_refs",target,dependencies)
        for target in req["test_refs"]: check(rid,"test_refs",target,tests)
        for target in req["finding_refs"]: check(rid,"finding_refs",target,findings)
        for target in req["evidence_refs"]: check(rid,"evidence_refs",target,evidence)
    for edge in records["dependencies"]:
        check(edge["id"],"source_node",edge["source_node"],requirements)
        check(edge["id"],"target_node",edge["target_node"],requirements)
    for finding in records["findings"]:
        for target in finding["affected_sources"]: check(finding["id"],"affected_sources",target,sources)
        for target in finding["affected_requirements"]: check(finding["id"],"affected_requirements",target,requirements)
        for target in finding["evidence_refs"]: check(finding["id"],"evidence_refs",target,evidence)
    for test in records["tests"]:
        for target in test["requirement_refs"]: check(test["id"],"requirement_refs",target,requirements)
        for binding in test["source_revision_bindings"]:
            source=sources.get(binding["source_id"])
            if source is None: errors.append(f"DANGLING_REFERENCE: {test['id']}.source_binding -> {binding['source_id']}")
            elif not _same_identity(binding["revision"],source["source_revision"]):
                errors.append(f"SOURCE_REVISION_MISMATCH: {test['id']} binds a different source revision")
            elif not _same_identity(binding["blob_identity"],source["blob_identity"]):
                errors.append(f"SOURCE_BLOB_MISMATCH: {test['id']} binds a different source blob")
        for target in test["evidence_refs"]: check(test["id"],"evidence_refs",target,evidence)
    for item in records["evidence"]:
        for binding in item["source_bindings"]:
            source=sources.get(binding["source_id"])
            if source is None: errors.append(f"DANGLING_REFERENCE: {item['id']}.source_binding -> {binding['source_id']}")
            elif not _same_identity(binding["revision"],source["source_revision"]):
                errors.append(f"SOURCE_REVISION_MISMATCH: {item['id']} binds a different source revision")
            elif not _same_identity(binding["blob_identity"],source["blob_identity"]):
                errors.append(f"SOURCE_BLOB_MISMATCH: {item['id']} binds a different source blob")
        if item.get("provenance",{}).get("kind") != "SYNTHETIC_FIXTURE" and item.get("freshness_status") != computed_freshness.get(item["id"]):
            errors.append("EVIDENCE_FRESHNESS_MISMATCH: " + item["id"] + " declared=" + str(item.get("freshness_status")) + " computed=" + str(computed_freshness.get(item["id"])))
        for archive_binding in item.get("archive_bindings",[]):
            archive_result=None
            if archive_resolver is not None:
                try: archive_result=archive_resolver(archive_binding)
                except Exception: archive_result=None
            if not isinstance(archive_result,dict) or archive_result.get("status")!="VERIFIED":
                errors.append(f"EAX_ARCHIVE_UNVERIFIED: {item['id']} archive binding was not read back and verified")
        artifact,digest=item["artifact_identity"],item["integrity_digest"]
        if artifact is not None and digest is not None and artifact["sha256"] != digest:
            errors.append(f"ARTIFACT_DIGEST_METADATA_MISMATCH: {item['id']} declared digest fields disagree")
        if artifact is not None and item.get("maturity_status") in {"VERIFIED","INDEPENDENTLY_VERIFIED","OWNER_APPROVED"}:
            verified_bytes=False
            if artifact_bytes_resolver is not None:
                try:
                    result=artifact_bytes_resolver(item)
                    verified_bytes=isinstance(result,dict) and result.get("status")=="VERIFIED"
                except Exception: verified_bytes=False
            if not verified_bytes:
                errors.append(f"ARTIFACT_BYTES_UNVERIFIED: {item['id']} has no successful actual-byte verification")
    for audit in records["audits"]:
        for target in audit["reviewed_items"]: check(audit["id"],"reviewed_items",target,by_id)
        for target in audit["finding_refs"]: check(audit["id"],"finding_refs",target,findings)
        for target in audit["evidence_refs"]: check(audit["id"],"evidence_refs",target,evidence)
    for decision in records["decisions"]:
        for target in decision["subject_refs"]: check(decision["id"],"subject_refs",target,by_id)
        if decision["status"] in {"OWNER_ACCEPTED","OWNER_REJECTED"}:
            expected_event=decision["status"]
            has_owner_event=any(e["actor"]=="OWNER" and e["event_type"]==expected_event and e["evidence_refs"] for e in decision["history"])
            if not has_owner_event: errors.append(f"OWNER_AUTHORITY: {decision['id']} has no evidence-backed owner decision event")

    for edge in _cyclic_edges(records["dependencies"]):
        if edge["cycle_policy"]=="PROHIBITED":
            errors.append(f"PROHIBITED_CYCLE: edge {edge['id']} belongs to a directed cycle")
        elif edge["cycle_policy"]=="JUSTIFICATION_REQUIRED":
            justification=edge.get("cycle_justification")
            if not isinstance(justification,dict):
                errors.append(f"UNJUSTIFIED_CYCLE: edge {edge['id']} requires structured justification; free text is insufficient")
            else:
                required=("rationale","scope","consequence","evidence_refs")
                if any(key not in justification for key in required):
                    errors.append(f"UNJUSTIFIED_CYCLE: edge {edge['id']} justification is incomplete")
                else:
                    for key,minimum in (("rationale",20),("scope",10),("consequence",20)):
                        value=justification.get(key)
                        if not isinstance(value,str) or len(value.strip())<minimum or value.strip().lower() in {"n/a","none","tbd","justified"}:
                            errors.append(f"UNJUSTIFIED_CYCLE: edge {edge['id']} has inadequate {key}")
                    refs=justification.get("evidence_refs",[])
                    if not refs: errors.append(f"UNJUSTIFIED_CYCLE: edge {edge['id']} justification has no evidence binding")
                    resolve_evidence_refs(edge["id"],"cycle_justification.evidence_refs",refs,require_current=True)
    return sorted(set(errors))


def validate_file(path: str | Path, schema_path: str | Path | None = None, *,
                  authority_resolver: Callable | None = None,
                  artifact_bytes_resolver: Callable | None = None, archive_resolver: Callable | None = None) -> list[str]:
    return validate_registry(load_json(path),load_json(schema_path or SCHEMA_PATH),
                             authority_resolver=authority_resolver,artifact_bytes_resolver=artifact_bytes_resolver,archive_resolver=archive_resolver)
