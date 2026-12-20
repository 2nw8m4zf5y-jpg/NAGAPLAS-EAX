"""Independent DEP-01 reference oracle using pairwise reachability, not the production SCC algorithm."""
from __future__ import annotations
import hashlib
from pathlib import Path
from typing import Any

EXPECTED_EDGES={
 ("NCVES-DEP-01-EDGE-A-TO-B","A","B"),
 ("NCVES-DEP-01-EDGE-B-TO-A","B","A"),
}
OWNER_DECISION_BLOB_SHA="73a920f2729572bf9a59a829b7b83ae72703a522"


def _reachable(start: str, adjacency: dict[str, set[str]]) -> set[str]:
    seen: set[str] = set()
    stack = list(adjacency.get(start, set()))
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(adjacency.get(node, set()) - seen)
    return seen


def evaluate_dep01_graph(payload: dict[str, Any]) -> dict[str, Any]:
    """Compute SCC equivalence classes by pairwise reachability."""
    errors: list[str] = []
    edges = payload.get("edges")
    if not isinstance(edges, list):
        return {"verdict":"FAIL","algorithm":"PAIRWISE_REACHABILITY_EQUIVALENCE_CLASSES","errors":["EDGES_NOT_A_LIST"],"actual_scc":[],"expected_scc":[["A","B"]],"actual_decision":"NOT_BLOCKED"}
    strict_edges: list[tuple[str,str,str]] = []
    all_ids: list[str] = []
    adjacency: dict[str,set[str]] = {}
    for index, edge in enumerate(edges):
        if not isinstance(edge, dict):
            errors.append(f"EDGE_{index}_NOT_OBJECT")
            continue
        relation_id=edge.get("relation_id")
        source=edge.get("source",{}).get("node_id") if isinstance(edge.get("source"),dict) else None
        target=edge.get("target",{}).get("node_id") if isinstance(edge.get("target"),dict) else None
        relation_type=edge.get("relation_type")
        dependency_class=edge.get("dependency_class")
        strict=edge.get("strict_prerequisite")
        if not all(isinstance(x,str) and x for x in (relation_id,source,target)):
            errors.append(f"EDGE_{index}_IDENTITY_INVALID")
            continue
        all_ids.append(relation_id)
        if strict is True:
            if relation_type!="CONSTRAINS" or dependency_class!="HARD_PREREQUISITE":
                errors.append(f"EDGE_{relation_id}_STRICT_SEMANTICS_MISMATCH")
                continue
            strict_edges.append((relation_id,source,target))
            adjacency.setdefault(source,set()).add(target)
            adjacency.setdefault(target,set())
        elif strict is False and relation_type=="INFORMS" and dependency_class=="OPTIONAL_RELATIONSHIP":
            continue
        else:
            errors.append(f"EDGE_{relation_id}_CLASSIFICATION_INVALID")
    if len(all_ids)!=len(set(all_ids)):
        errors.append("DUPLICATE_EDGE_ID")
    if set(strict_edges)!=EXPECTED_EDGES:
        errors.append("FROZEN_STRICT_EDGE_SET_MISMATCH")
    reach={node:_reachable(node,adjacency) for node in adjacency}
    unassigned=set(adjacency)
    components=[]
    while unassigned:
        node=min(unassigned)
        component=sorted(other for other in unassigned if other==node or (other in reach.get(node,set()) and node in reach.get(other,set())))
        components.append(component)
        unassigned.difference_update(component)
    actual_scc=sorted((component for component in components if len(component)>1),key=lambda x:x[0])
    expected_scc=[["A","B"]]
    actual_decision="BLOCKED" if actual_scc else "NOT_BLOCKED"
    verdict="PASS" if not errors and actual_scc==expected_scc and actual_decision=="BLOCKED" else "FAIL"
    return {
        "verdict":verdict,
        "algorithm":"PAIRWISE_REACHABILITY_EQUIVALENCE_CLASSES",
        "production_algorithm_imported":False,
        "actual_scc":actual_scc,
        "expected_scc":expected_scc,
        "actual_decision":actual_decision,
        "actual_strict_edges":[{"relation_id":x[0],"source":x[1],"target":x[2]} for x in sorted(strict_edges)],
        "errors":errors,
    }


def verify_dep01(record: dict[str, Any], fixture: dict[str, Any], observation: dict[str, Any]) -> dict[str, Any]:
    """Compare the SUT observation to independently derived graph and authority expectations."""
    errors=[]
    if record.get("test_id")!="NCVES-RM-DEP-01":
        errors.append("FROZEN_TEST_ID_MISMATCH")
    payload=fixture.get("payload",{})
    graph=evaluate_dep01_graph(payload)
    errors.extend(graph["errors"])
    if graph["verdict"]!="PASS":
        errors.append("INDEPENDENT_GRAPH_EXPECTATION_FAILED")
    if observation.get("strongly_connected_components")!=graph["expected_scc"]:
        errors.append("SUT_SCC_DIFFERS_FROM_INDEPENDENT_ORACLE")
    if observation.get("case_decision")!="BLOCKED" or graph["actual_decision"]!="BLOCKED":
        errors.append("SUT_BLOCKED_DECISION_MISMATCH")
    if observation.get("original_edges_preserved") is not True:
        errors.append("SUT_DID_NOT_PRESERVE_ORIGINAL_EDGES")
    metadata=observation.get("metadata_validation",{})
    if metadata.get("decision")!="PASS":
        errors.append("SUT_EDGE_METADATA_VALIDATION_FAILED")
    owner_path=Path(__file__).resolve().parent/"NCVES-REV033-OWNER-DECISION-RECORD-003.md"
    owner_bytes=owner_path.read_bytes()
    owner_sha=hashlib.sha1(b"blob "+str(len(owner_bytes)).encode("ascii")+b"\0"+owner_bytes).hexdigest()
    owner_text=owner_bytes.decode("utf-8")
    decision=payload.get("decision",{})
    if owner_sha!=OWNER_DECISION_BLOB_SHA or metadata.get("decision_record_blob_sha")!=OWNER_DECISION_BLOB_SHA:
        errors.append("OWNER_DECISION_RECORD_BLOB_MISMATCH")
    if decision.get("decision_id")!="NCVES-DEP01-OWNER-DECISION-002" or decision.get("decision_actor")!="DELEGATED_ENGINEERING_AUTHORITY":
        errors.append("OWNER_DECISION_IDENTITY_MISMATCH")
    if not all(token in owner_text for token in ("NCVES-DEP01-OWNER-DECISION-002","CONSTRAINS","HARD_PREREQUISITE","synthetic strict-cycle negative-control")):
        errors.append("OWNER_DECISION_SCOPE_TEXT_MISMATCH")
    if payload.get("scope_limit")!="TEST_FIXTURE_ONLY_NOT_A_PRODUCTION_DEPENDENCY_ASSERTION":
        errors.append("PRODUCTION_SCOPE_BOUNDARY_MISSING")
    # A Git blob SHA pins the decision-record bytes; it does not authenticate the actor.
    # No external signature or trust-root attestation is available to this reference oracle.
    owner_authority_authenticated=False
    authority_gaps=[] if owner_authority_authenticated else ["OWNER_AUTHORITY_NOT_AUTHENTICATED"]
    owner_decision_content_verified=not any(
        item in errors for item in (
            "OWNER_DECISION_RECORD_BLOB_MISMATCH",
            "OWNER_DECISION_IDENTITY_MISMATCH",
            "OWNER_DECISION_SCOPE_TEXT_MISMATCH",
        )
    )
    decision_result="FAIL" if errors else ("BLOCKED" if authority_gaps else "PASS")
    if decision_result=="BLOCKED":
        rationale="Graph and pinned owner-decision content checks match, but owner identity/authority is not authenticated by an external trust source. Overall decision is BLOCKED; this engineering reference cannot issue acceptance."
    elif decision_result=="PASS":
        rationale="Graph and externally authenticated owner-authority checks passed."
    else:
        rationale="Graph or pinned owner-decision content comparison failed: "+", ".join(errors)
    return {
        "oracle_id":"NCVES-DEP-01-INDEPENDENT-GRAPH-AND-AUTHORITY-ORACLE-001",
        "graph_verdict":graph["verdict"],
        "decision":decision_result,
        "rationale":rationale,
        "algorithm":graph["algorithm"],
        "independent_scc":graph["actual_scc"],
        "expected_scc":graph["expected_scc"],
        "owner_decision_blob_sha":owner_sha,
        "oracle_type":"ENGINEERING_REFERENCE_ORACLE",
        "independence_scope":"ALGORITHMIC_ONLY; NOT ROLE-INDEPENDENT OR OWNER-AUTHORITY-AUTHENTICATED",
        "owner_decision_content_verified":owner_decision_content_verified,
        "owner_authority_authenticated":owner_authority_authenticated,
        "authority_gaps":authority_gaps,
        "errors":errors,
        "common_mode_risks":["Shares the frozen fixture and owner-decision content with the SUT.","Owner decision content is Git-blob-pinned but not cryptographically authenticated.","Uses graph-theoretic reachability but not the production Tarjan SCC implementation."],
    }
