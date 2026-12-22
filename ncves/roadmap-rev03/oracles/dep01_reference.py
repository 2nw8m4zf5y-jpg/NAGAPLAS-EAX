"""Engineering reference oracle for the synthetic DEP-01 negative control.

Uses pairwise graph reachability rather than the production SCC routine.
Checks the actual observed original_edges payload and never trusts the
adapter's original_edges_preserved boolean. This is an engineering cross-check,
not an Independent Auditor verdict.
"""
from __future__ import annotations
from collections import deque
from typing import Any

def _reachable(start: str, adjacency: dict[str, list[str]]) -> set[str]:
    seen={start}
    queue=deque([start])
    while queue:
        node=queue.popleft()
        for target in adjacency.get(node, []):
            if target not in seen:
                seen.add(target)
                queue.append(target)
    return seen

def _reference_sccs(nodes: set[str], edges: list[dict[str, Any]]) -> list[list[str]]:
    adjacency={node: [] for node in nodes}
    for edge in edges:
        adjacency.setdefault(edge["source"]["node_id"], []).append(edge["target"]["node_id"])
    reach={node:_reachable(node, adjacency) for node in nodes}
    remaining=set(nodes)
    components=[]
    while remaining:
        node=min(remaining)
        component=sorted(other for other in remaining if other in reach[node] and node in reach[other])
        cyclic=len(component)>1 or any(
            edge["source"]["node_id"]==node and edge["target"]["node_id"]==node for edge in edges
        )
        remaining.difference_update(component)
        if cyclic:
            components.append(component)
    return sorted(components)

def evaluate_dep01_reference(record: dict[str, Any], fixture: dict[str, Any], observation: dict[str, Any]) -> dict[str, Any]:
    if record.get("test_id")!="NCVES-RM-DEP-01":
        return {"decision":"FAIL","rationale":"oracle received a non-DEP-01 record"}
    payload=fixture.get("payload",{})
    edges=payload.get("edges")
    if not isinstance(edges,list) or not edges:
        return {"decision":"BLOCKED","rationale":"DEP-01 fixture edges are unavailable"}
    expected_original=fixture.get("expected_observation",{}).get("original_edges")
    actual_original=observation.get("original_edges")
    if not isinstance(expected_original,list) or actual_original!=expected_original:
        return {"decision":"FAIL","rationale":"actual observation.original_edges differs from the frozen fixture expectation"}
    nodes={edge["source"]["node_id"] for edge in edges}|{edge["target"]["node_id"] for edge in edges}
    expected_components=_reference_sccs(nodes,edges)
    if observation.get("strongly_connected_components")!=expected_components:
        return {"decision":"FAIL","rationale":"SUT SCC output differs from independently derived pairwise reachability"}
    expected_cycle_edges=[]
    for edge in edges:
        source=edge["source"]["node_id"];target=edge["target"]["node_id"]
        if any(source in component and target in component for component in expected_components):
            expected_cycle_edges.append(edge["relation_id"])
    if sorted(observation.get("cyclic_edge_ids",[]))!=sorted(expected_cycle_edges):
        return {"decision":"FAIL","rationale":"SUT cyclic edge identities differ from independently derived cycle membership"}
    if observation.get("case_decision")!="BLOCKED":
        return {"decision":"FAIL","rationale":"synthetic strict-cycle negative control must remain BLOCKED"}
    if observation.get("edge_deletion_permitted") is not False or observation.get("edge_relabeling_permitted") is not False:
        return {"decision":"FAIL","rationale":"negative-control policy must preserve original edges without deletion or relabeling"}
    return {
        "decision":"BLOCKED",
        "rationale":"Independent pairwise reachability confirms the strict cycle; actual original_edges exactly match the frozen fixture. This is an expected synthetic negative-control block, not a production dependency assertion.",
        "reference_methods":["PAIRWISE_REACHABILITY_SCC","EXACT_ORIGINAL_EDGE_COMPARISON","CYCLE_EDGE_MEMBERSHIP"],
        "adapter_preservation_flag_used":False
    }
