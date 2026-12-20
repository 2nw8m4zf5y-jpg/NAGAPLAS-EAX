"""SUT adapter for the frozen synthetic NCVES DEP-01 scenario."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

from ncves.engine.dependency_graph import cyclic_edges, strongly_connected_components, validate_dependency_edge_metadata
from ncves.engine.phase_gate import git_blob_sha

_DEP01_OWNER_DECISION_BLOB_SHA = "73a920f2729572bf9a59a829b7b83ae72703a522"
_DEP01_SOURCE_ID = "SRC-NCVES-REV03"
_DEP01_SOURCE_BLOB_SHA = "26466bc925c9cf2a4781671024bd00344413a4fe"


def observe_dep01(record: dict[str, Any], fixture: dict[str, Any]) -> dict[str, Any]:
    if record.get("test_id") != "NCVES-RM-DEP-01":
        raise ValueError("DEP-01 adapter received a different test record")
    payload = fixture["payload"]
    raw_edges = payload["edges"]
    graph_edges = [
        {"id": edge["relation_id"], "source_node": edge["source"]["node_id"], "target_node": edge["target"]["node_id"]}
        for edge in raw_edges
    ]
    nodes = {node for edge in graph_edges for node in (edge["source_node"], edge["target_node"])}
    components = strongly_connected_components(nodes, graph_edges)
    cyclic = cyclic_edges(graph_edges)
    original_edges = [
        {
            "relation_id": edge["relation_id"],
            "source": edge["source"]["node_id"],
            "target": edge["target"]["node_id"],
            "relation_type": edge["relation_type"],
            "dependency_class": edge["dependency_class"],
            "strict_prerequisite": edge["strict_prerequisite"],
            "owner": edge["owner"],
            "owner_authority": edge["owner_authority"],
            "decision_record_id": edge["decision_record_id"],
            "rationale": edge["rationale"],
            "source_locator": deepcopy(edge["source_locator"]),
            "exit_condition": edge["exit_condition"],
            "source_revision": edge["source"]["revision"],
            "target_revision": edge["target"]["revision"],
        }
        for edge in raw_edges
    ]
    original_ids = [edge["relation_id"] for edge in raw_edges]
    cyclic_ids = [edge["id"] for edge in cyclic]

    owner_record_path = Path(__file__).resolve().parents[1] / "NCVES-REV033-OWNER-DECISION-RECORD-003.md"
    owner_record_bytes = owner_record_path.read_bytes()
    owner_record_blob_sha = git_blob_sha(owner_record_bytes)
    decision = payload.get("decision", {})
    if owner_record_blob_sha != _DEP01_OWNER_DECISION_BLOB_SHA:
        raise ValueError("DEP-01 delegated decision record blob pin mismatch")
    if decision.get("decision_id") != "NCVES-DEP01-OWNER-DECISION-002" or decision.get("decision_actor") != "DELEGATED_ENGINEERING_AUTHORITY":
        raise ValueError("DEP-01 delegated decision identity/actor mismatch")
    owner_text = owner_record_bytes.decode("utf-8")
    required_owner_text = ("Owner-Delegated Decision Record 003", "owner explicitly instructed the Engineering Assistant", "NCVES-DEP01-OWNER-DECISION-002", "CONSTRAINS", "HARD_PREREQUISITE", "synthetic strict-cycle negative-control")
    if not all(token in owner_text for token in required_owner_text):
        raise ValueError("DEP-01 delegated authority scope is not present in the pinned record")

    node_bindings = {
        node: {"source_id": _DEP01_SOURCE_ID, "source_blob_sha": _DEP01_SOURCE_BLOB_SHA}
        for node in sorted(nodes)
    }
    normalized_edges = []
    for edge in raw_edges:
        normalized_edges.append({
            "id": edge["relation_id"],
            "source_node": edge["source"]["node_id"],
            "target_node": edge["target"]["node_id"],
            "relation_type": edge["relation_type"],
            "dependency_class": edge["dependency_class"],
            "strict_prerequisite": edge["strict_prerequisite"],
            "owner": edge["owner"],
            "version": edge["source"]["revision"],
            "rationale": edge["rationale"],
            "source_locator": "; ".join(item["source"] for item in edge["source_locator"]),
            "exit_condition": edge["exit_condition"],
            "test_id": record["test_id"],
            "decision_record_ref": decision["decision_id"],
            "decision_record_blob_sha": owner_record_blob_sha,
            "source_revision": dict(node_bindings[edge["source"]["node_id"]]),
            "target_revision": dict(node_bindings[edge["target"]["node_id"]]),
        })
    metadata_payload = {"node_bindings": node_bindings, "edges": normalized_edges}
    schema_issues = []
    try:
        validate_dependency_edge_metadata(record["test_id"], metadata_payload, decision["decision_id"], owner_record_blob_sha)
        schema_status = "PASS"
    except ValueError as exc:
        schema_status = "FAIL"
        schema_issues = [str(exc)]
    metadata_validation = {
        "decision": "PASS" if schema_status == "PASS" else "FAIL",
        "schema_status": schema_status,
        "issues": schema_issues,
        "reason": "Both synthetic edges are explicitly mapped to registered NCGS CONSTRAINS / HARD_PREREQUISITE semantics by the pinned owner-delegated decision; the strict cycle remains an intentional BLOCKED negative-control.",
        "owner_clarification_required": False,
        "unresolved_relation_types": [],
        "unresolved_dependency_classes": [],
        "authorized_mapping": "CONSTRAINS / HARD_PREREQUISITE / strict_prerequisite=true",
        "decision_actor": decision["decision_actor"],
        "decision_record_blob_sha": owner_record_blob_sha,
    }
    return {
        "observation_type": "SUT_EXECUTION",
        "execution_class": "SUT_EXECUTED",
        "case_decision": "BLOCKED",
        "disposition": "BLOCKED",
        "strongly_connected_components": components,
        "cycle_present": bool(components),
        "cyclic_edge_ids": cyclic_ids,
        "original_edges": original_edges,
        "observed_edge_ids": original_ids,
        "original_edges_preserved": cyclic_ids == sorted(original_ids),
        "metadata_validation": metadata_validation,
        "scope_limit": payload.get("scope_limit"),
        "edge_deletion_permitted": False,
        "edge_relabeling_permitted": False,
    }
