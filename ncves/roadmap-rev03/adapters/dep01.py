"""SUT adapter for the frozen synthetic NCVES DEP-01 scenario."""
from __future__ import annotations
from typing import Any
from ncves.engine.dependency_graph import cyclic_edges, strongly_connected_components


def observe_dep01(record: dict[str, Any], fixture: dict[str, Any]) -> dict[str, Any]:
    if record.get("test_id") != "NCVES-RM-DEP-01":
        raise ValueError("DEP-01 adapter received a different test record")
    payload = fixture["payload"]
    raw_edges = payload["edges"]
    graph_edges = [
        {
            "id": edge["relation_id"],
            "source_node": edge["source"]["node_id"],
            "target_node": edge["target"]["node_id"],
        }
        for edge in raw_edges
    ]
    nodes = {
        node
        for edge in graph_edges
        for node in (edge["source_node"], edge["target_node"])
    }
    components = strongly_connected_components(nodes, graph_edges)
    cyclic = cyclic_edges(graph_edges)
    original_edges = [
        {
            "relation_id": edge["relation_id"],
            "source": edge["source"]["node_id"],
            "target": edge["target"]["node_id"],
            "strict_prerequisite": edge["strict_prerequisite"],
        }
        for edge in raw_edges
    ]
    original_ids = [edge["relation_id"] for edge in raw_edges]
    observed_ids = [edge["id"] for edge in cyclic]
    return {
        "strongly_connected_components": components,
        "cycle_present": bool(components),
        "cyclic_edge_ids": observed_ids,
        "original_edges": original_edges,
        "observed_edge_ids": original_ids,
        "original_edges_preserved": observed_ids == sorted(original_ids),
    }
