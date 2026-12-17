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

    def visit(node: str) -> None:
        nonlocal index
        indices[node] = index
        lowlinks[node] = index
        index += 1
        stack.append(node)
        on_stack.add(node)

        for target in sorted(graph[node]):
            if target not in indices:
                visit(target)
                lowlinks[node] = min(lowlinks[node], lowlinks[target])
            elif target in on_stack:
                lowlinks[node] = min(lowlinks[node], indices[target])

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

    for node in sorted(graph):
        if node not in indices:
            visit(node)

    return sorted(cyclic)


def cyclic_edges(edges: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return every original edge internal to a cyclic strongly connected component."""
    nodes = {
        str(value)
        for edge in edges
        for value in (edge["source_node"], edge["target_node"])
    }
    components = strongly_connected_components(nodes, edges)
    component_by_node = {
        node: component
        for component in components
        for node in component
    }
    return [
        edge
        for edge in sorted(edges, key=lambda item: item["id"])
        if component_by_node.get(str(edge["source_node"])) is not None
        and component_by_node.get(str(edge["source_node"])) is component_by_node.get(str(edge["target_node"]))
    ]
