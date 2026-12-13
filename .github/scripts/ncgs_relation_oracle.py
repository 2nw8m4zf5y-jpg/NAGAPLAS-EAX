"""Independent graph oracle for NCGS relation-edge research.

Input records are one release-baseline snapshot. Source contract identity is
inherited from the containing metadata record; target identity is pinned by
(target_id, target_revision). This module is a research oracle, not production
registry code and not a normative interpretation.
"""
from collections import defaultdict

RELATION_TYPES = {
    "GOVERNS", "DERIVES_FROM", "REFINES", "CONSTRAINS", "IMPLEMENTS",
    "VERIFIES", "INTERFACES_WITH", "SUPERSEDES", "CONFLICTS_WITH", "INFORMS",
}
DEPENDENCY_TYPES = {
    "HARD_PREREQUISITE", "API_OR_DATA_CONTRACT", "RUNTIME_DEPENDENCY",
    "INTEGRATION_DEPENDENCY", "VERIFICATION_DEPENDENCY", "OPTIONAL_RELATIONSHIP",
}


def _node_label(node):
    return f"{node[0]}@{node[1]}"


def _strongly_connected_components(nodes, adjacency):
    """Iterative Kosaraju SCC; avoids recursion-depth failure on large graphs."""
    nodes = set(nodes)
    forward = {node: set(adjacency.get(node, ())) & nodes for node in nodes}
    reverse = {node: set() for node in nodes}
    for source, targets in forward.items():
        for target in targets:
            reverse[target].add(source)

    visited = set()
    finish_order = []
    for root in sorted(nodes, key=_node_label):
        if root in visited:
            continue
        stack = [(root, False)]
        while stack:
            node, expanded = stack.pop()
            if expanded:
                finish_order.append(node)
                continue
            if node in visited:
                continue
            visited.add(node)
            stack.append((node, True))
            for target in sorted(forward[node], key=_node_label, reverse=True):
                if target not in visited:
                    stack.append((target, False))

    assigned = set()
    components = []
    for root in reversed(finish_order):
        if root in assigned:
            continue
        component = []
        stack = [root]
        assigned.add(root)
        while stack:
            node = stack.pop()
            component.append(node)
            for target in sorted(reverse[node], key=_node_label, reverse=True):
                if target not in assigned:
                    assigned.add(target)
                    stack.append(target)
        components.append(tuple(sorted(component, key=_node_label)))
    return components


def validate_relation_graph(records, requirement_ids_by_revision, known_contract_revisions=None):
    """Return stable error codes for relation integrity and hard-prerequisite cycles.

    requirement_ids_by_revision maps (contract_id, revision) to an iterable
    of requirement IDs. If known_contract_revisions is omitted, only records
    in the supplied baseline are considered known.
    """
    records = list(records)
    nodes = {
        (record.get("contract_id"), record.get("revision"))
        for record in records
    }
    known = set(known_contract_revisions) if known_contract_revisions is not None else set(nodes)
    adjacency = defaultdict(set)
    errors = []
    relation_ids = {}

    for record in records:
        source_node = (record.get("contract_id"), record.get("revision"))
        source_requirements = set(requirement_ids_by_revision.get(source_node, ()))
        for edge in record.get("relations", ()):
            relation_id = edge.get("relation_id")
            if relation_id in relation_ids:
                errors.append(f"DUPLICATE_RELATION_ID:{relation_id}")
            else:
                relation_ids[relation_id] = source_node

            relation_type = edge.get("relation_type")
            if relation_type not in RELATION_TYPES:
                errors.append(f"INVALID_RELATION_TYPE:{relation_id}")
            dependency_type = edge.get("dependency_type")
            if dependency_type is not None and dependency_type not in DEPENDENCY_TYPES:
                errors.append(f"INVALID_DEPENDENCY_TYPE:{relation_id}")

            source_requirement_id = edge.get("source_requirement_id")
            if source_requirement_id not in source_requirements:
                errors.append(
                    f"SOURCE_REQUIREMENT_NOT_FOUND:{_node_label(source_node)}:{source_requirement_id}"
                )

            target_node = (edge.get("target_id"), edge.get("target_revision"))
            if target_node not in known:
                errors.append(f"TARGET_CONTRACT_REVISION_NOT_FOUND:{_node_label(target_node)}")
            else:
                target_requirements = set(requirement_ids_by_revision.get(target_node, ()))
                target_requirement_id = edge.get("target_requirement_id")
                if target_requirement_id not in target_requirements:
                    errors.append(
                        f"TARGET_REQUIREMENT_NOT_FOUND:{_node_label(target_node)}:{target_requirement_id}"
                    )

            if dependency_type == "HARD_PREREQUISITE":
                adjacency[source_node].add(target_node)

    graph_nodes = set(nodes)
    for targets in adjacency.values():
        graph_nodes.update(targets)
    for component in _strongly_connected_components(graph_nodes, adjacency):
        self_loop = len(component) == 1 and component[0] in adjacency.get(component[0], set())
        if len(component) > 1 or self_loop:
            labels = ",".join(_node_label(node) for node in component)
            errors.append(f"HARD_PREREQUISITE_CYCLE:{labels}")

    return sorted(set(errors))
