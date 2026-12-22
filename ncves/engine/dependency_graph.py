"""Deterministic strongly-connected-component analysis for NCVES dependencies."""
from __future__ import annotations
from collections.abc import Iterable, Mapping
from typing import Any


def strongly_connected_components(
    nodes: Iterable[str],
    edges: Iterable[Mapping[str, Any]],
) -> list[list[str]]:
    """Return cyclic SCCs, including singleton components with self-loops.

    Nodes and members are sorted for deterministic evidence. A singleton without
    a self-loop is not returned because it is not a cyclic component.
    """
    graph: dict[str, set[str]] = {str(node): set() for node in nodes}
    for edge in edges:
        source = str(edge["source_node"])
        target = str(edge["target_node"])
        graph.setdefault(source, set()).add(target)
        graph.setdefault(target, set())

    index = 0
    indices: dict[str, int] = {}
    lowlinks: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    cyclic: list[list[str]] = []

    # Iterative Tarjan traversal avoids RecursionError on valid large graphs.
    for root in sorted(graph):
        if root in indices:
            continue
        indices[root] = index
        lowlinks[root] = index
        index += 1
        stack.append(root)
        on_stack.add(root)
        frames: list[tuple[str, Any, str | None]] = [
            (root, iter(sorted(graph[root])), None)
        ]

        while frames:
            node, neighbours, parent = frames[-1]
            try:
                target = next(neighbours)
            except StopIteration:
                frames.pop()
                if parent is not None:
                    lowlinks[parent] = min(lowlinks[parent], lowlinks[node])
                if lowlinks[node] == indices[node]:
                    component: list[str] = []
                    while True:
                        member = stack.pop()
                        on_stack.remove(member)
                        component.append(member)
                        if member == node:
                            break
                    component.sort()
                    if len(component) > 1 or node in graph[node]:
                        cyclic.append(component)
                continue

            if target not in indices:
                indices[target] = index
                lowlinks[target] = index
                index += 1
                stack.append(target)
                on_stack.add(target)
                frames.append((target, iter(sorted(graph[target])), node))
            elif target in on_stack:
                lowlinks[node] = min(lowlinks[node], indices[target])

    return sorted(cyclic)


def _cyclic_edge_view(edge: Mapping[str, Any]) -> tuple[str, str, str]:
    """Project either a registry edge or a full source edge without mutating it."""
    if not isinstance(edge, Mapping):
        raise ValueError("dependency edge must be a mapping")
    if "source_node" in edge or "target_node" in edge:
        edge_id = edge.get("id")
        source = edge.get("source_node")
        target = edge.get("target_node")
    else:
        edge_id = edge.get("relation_id", edge.get("id"))
        source_record = edge.get("source")
        target_record = edge.get("target")
        if not isinstance(source_record, Mapping) or not isinstance(target_record, Mapping):
            raise ValueError("dependency edge must provide normalized endpoints or source/target node records")
        source = source_record.get("node_id")
        target = target_record.get("node_id")
    if not all(isinstance(value, str) and value for value in (edge_id, source, target)):
        raise ValueError("dependency edge ID/source/target must be non-empty strings")
    return edge_id, source, target


def cyclic_edges(edges: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return original cyclic edge mappings unchanged.

    Supports normalized registry edges (id/source_node/target_node) and full
    source records (relation_id/source.node_id/target.node_id). Only the
    internal SCC projection is normalized; returned values are the original
    input mappings, including all nested metadata.
    """
    edge_views = [
        (*_cyclic_edge_view(edge), edge)
        for edge in edges
    ]
    nodes = {
        node
        for _, source, target, _ in edge_views
        for node in (source, target)
    }
    projection = [
        {"id": edge_id, "source_node": source, "target_node": target}
        for edge_id, source, target, _ in edge_views
    ]
    components = strongly_connected_components(nodes, projection)
    component_by_node = {
        node: component
        for component in components
        for node in component
    }
    return [
        edge
        for _, source, target, edge in sorted(edge_views, key=lambda item: item[0])
        if component_by_node.get(source) is not None
        and component_by_node.get(source) is component_by_node.get(target)
    ]



def _is_git_sha1(value: Any) -> bool:
    import re
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40}", value) is not None


def validate_dependency_edge_metadata(test_id: str, payload: Mapping[str, Any], decision_id: str, decision_blob_sha: str) -> None:
    """Validate one dependency-edge schema for DEP-01/02/03 without remapping semantics."""
    nodes = payload.get("node_bindings")
    edges = payload.get("edges")
    if not isinstance(nodes, dict) or not nodes or not isinstance(edges, list) or not edges:
        raise ValueError("dependency graph nodes/edges are missing")
    if not isinstance(test_id, str) or not test_id.strip() or not isinstance(decision_id, str) or not decision_id.strip():
        raise ValueError("dependency test/decision identity is invalid")
    if not _is_git_sha1(decision_blob_sha):
        raise ValueError("dependency decision-record blob SHA is invalid")
    for node_id, node in nodes.items():
        if not isinstance(node_id, str) or not node_id.strip() or not isinstance(node, dict):
            raise ValueError("dependency node binding must have a non-empty string ID and object value")
        if not isinstance(node.get("source_id"), str) or not node["source_id"].strip() or not _is_git_sha1(node.get("source_blob_sha")):
            raise ValueError("dependency node source identity/revision is invalid")
    required = ("id", "source_node", "target_node", "relation_type", "dependency_class", "strict_prerequisite", "owner", "version", "rationale", "source_locator", "exit_condition", "test_id", "decision_record_ref", "decision_record_blob_sha", "source_revision", "target_revision")
    string_fields = ("id", "source_node", "target_node", "relation_type", "dependency_class", "owner", "version", "rationale", "source_locator", "exit_condition", "test_id", "decision_record_ref")
    relation_types = {"GOVERNS", "DERIVES_FROM", "REFINES", "CONSTRAINS", "IMPLEMENTS", "VERIFIES", "INTERFACES_WITH", "SUPERSEDES", "CONFLICTS_WITH", "INFORMS"}
    dependency_classes = {"HARD_PREREQUISITE", "API_OR_DATA_CONTRACT", "RUNTIME_DEPENDENCY", "INTEGRATION_DEPENDENCY", "VERIFICATION_DEPENDENCY", "OPTIONAL_RELATIONSHIP"}
    ids: set[str] = set()
    errors: list[str] = []
    for edge in edges:
        if not isinstance(edge, dict):
            errors.append("dependency edge must be an object")
            continue
        missing = [field for field in required if field not in edge or edge[field] is None or edge[field] == "" or edge[field] == {}]
        if missing:
            errors.append("dependency edge missing edge-level metadata: " + ", ".join(missing))
            continue
        for field in string_fields:
            if not isinstance(edge[field], str) or not edge[field].strip():
                errors.append("dependency edge " + field + " must be a non-empty string")
        edge_id=edge.get("id")
        if isinstance(edge_id,str) and edge_id:
            if edge_id in ids:
                errors.append("duplicate dependency edge ID")
            ids.add(edge_id)
        if edge["test_id"] != test_id:
            errors.append("dependency edge test_id mismatch")
        if edge["decision_record_ref"] != decision_id or edge["decision_record_blob_sha"] != decision_blob_sha:
            errors.append("dependency edge decision-record binding mismatch")
        if not _is_git_sha1(edge["decision_record_blob_sha"]):
            errors.append("dependency edge decision-record blob SHA is invalid")
        relation_type=edge.get("relation_type")
        dependency_class=edge.get("dependency_class")
        if not isinstance(relation_type,str) or relation_type not in relation_types:
            errors.append("dependency edge relation_type is not a registered NCGS relation: " + str(relation_type))
        if not isinstance(dependency_class,str) or dependency_class not in dependency_classes:
            errors.append("dependency edge dependency_class is not a registered NCGS class: " + str(dependency_class))
        if not isinstance(edge["strict_prerequisite"], bool):
            errors.append("dependency edge strict_prerequisite must be boolean")
        source_node=edge.get("source_node")
        target_node=edge.get("target_node")
        if not isinstance(source_node,str) or not isinstance(target_node,str) or source_node not in nodes or target_node not in nodes:
            errors.append("dependency edge references an unknown endpoint")
            continue
        for endpoint in ("source", "target"):
            node = nodes[edge[endpoint + "_node"]]
            revision = edge[endpoint + "_revision"]
            if not isinstance(revision, dict):
                errors.append("dependency edge " + endpoint + " revision must be an object")
                continue
            expected = {"source_id": node["source_id"], "source_blob_sha": node["source_blob_sha"]}
            if revision != expected:
                errors.append("dependency edge " + endpoint + " revision does not match its node binding")
        if edge["owner"] != "repository-owner:2nw8m4zf5y-jpg":
            errors.append("dependency edge owner identity is not source-authorized")
    if errors:
        raise ValueError("; ".join(sorted(set(errors))))
