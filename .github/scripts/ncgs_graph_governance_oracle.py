"""Research oracle for NCGS §24.2 graph and lifecycle-impact requirements.

This module evaluates a supplied finite baseline snapshot. Reciprocity policy,
lifecycle-state snapshots, approved bootstrap edges and approved migration
records are explicit inputs; no missing policy is silently inferred.
"""
from collections import defaultdict, deque
from datetime import date


def _node(record):
    return (record.get("contract_id"), record.get("revision"))


def _label(node):
    return f"{node[0]}@{node[1]}"


def _supersession_cycle_components(records):
    adjacency = defaultdict(set)
    nodes = set()
    for record in records:
        source = _node(record)
        nodes.add(source)
        for edge in record.get("relations", ()):
            if edge.get("relation_type") == "SUPERSEDES":
                target = (edge.get("target_id"), edge.get("target_revision"))
                adjacency[source].add(target)
                nodes.add(target)
    forward = {node: set(adjacency.get(node, ())) & nodes for node in nodes}
    reverse = {node: set() for node in nodes}
    for source, targets in forward.items():
        for target in targets:
            reverse[target].add(source)
    visited = set()
    finish = []
    for root in sorted(nodes, key=_label):
        if root in visited:
            continue
        stack = [(root, False)]
        while stack:
            node, expanded = stack.pop()
            if expanded:
                finish.append(node)
                continue
            if node in visited:
                continue
            visited.add(node)
            stack.append((node, True))
            for target in sorted(forward[node], key=_label, reverse=True):
                if target not in visited:
                    stack.append((target, False))
    assigned = set()
    cycles = []
    for root in reversed(finish):
        if root in assigned:
            continue
        component = []
        stack = [root]
        assigned.add(root)
        while stack:
            node = stack.pop()
            component.append(node)
            for target in sorted(reverse[node], key=_label, reverse=True):
                if target not in assigned:
                    assigned.add(target)
                    stack.append(target)
        component = tuple(sorted(component, key=_label))
        self_loop = len(component) == 1 and component[0] in forward[component[0]]
        if len(component) > 1 or self_loop:
            cycles.append(component)
    return cycles


def validate_graph_governance(
    records,
    requirement_ids_by_revision,
    known_contract_revisions=None,
    lifecycle_states=None,
    reciprocal_relation_types=(),
    approved_bootstrap_edges=(),
):
    """Extend base relation validation with supersession, reciprocity and readiness.

    approved_bootstrap_edges contains exact tuples:
      (source_node, target_node, relation_id)
    and must come from an owner-approved bootstrap decision.
    """
    from ncgs_relation_oracle import validate_relation_graph

    records = list(records)
    errors = list(validate_relation_graph(
        records, requirement_ids_by_revision, known_contract_revisions
    ))
    states = dict(lifecycle_states or {})
    if not states:
        states = {_node(r): r.get("lifecycle_state") for r in records}
    reciprocal_types = set(reciprocal_relation_types)
    bootstrap = set(approved_bootstrap_edges)

    edge_keys = set()
    edges = []
    for record in records:
        source = _node(record)
        for edge in record.get("relations", ()):
            target = (edge.get("target_id"), edge.get("target_revision"))
            relation_type = edge.get("relation_type")
            source_req = edge.get("source_requirement_id")
            target_req = edge.get("target_requirement_id")
            key = (source, relation_type, target, source_req, target_req)
            edge_keys.add(key)
            edges.append((source, target, edge))

            if edge.get("dependency_type") == "HARD_PREREQUISITE":
                target_state = states.get(target)
                approved = (source, target, edge.get("relation_id")) in bootstrap
                if target_state != "ACTIVE" and not approved:
                    errors.append(
                        f"UNRESOLVED_HARD_PREREQUISITE:{_label(source)}:{_label(target)}:{edge.get('relation_id')}"
                    )

    for source, target, edge in edges:
        relation_type = edge.get("relation_type")
        if relation_type in reciprocal_types:
            reverse = (
                target, relation_type, source,
                edge.get("target_requirement_id"), edge.get("source_requirement_id")
            )
            if reverse not in edge_keys:
                errors.append(f"NON_RECIPROCAL_RELATION:{edge.get('relation_id')}")

    for component in _supersession_cycle_components(records):
        errors.append("SUPERSESSION_CYCLE:" + ",".join(_label(n) for n in component))
    return sorted(set(errors))


def analyze_lifecycle_impact(
    changed_node,
    new_state,
    records,
    lifecycle_states,
    approved_migrations=(),
    successor_node=None,
    sunset_date=None,
    as_of=None,
):
    """Return conflict records without mutating records or lifecycle projections.

    approved_migrations is a set of (dependent_node, old_target_node, successor_node)
    tuples representing externally verified, owner-approved migration records.
    """
    if new_state not in {"WITHDRAWN", "SUPERSEDED", "DEPRECATED"}:
        raise ValueError(f"Unsupported lifecycle impact state: {new_state}")
    migrations = set(approved_migrations)
    states = dict(lifecycle_states)
    conflicts = []
    as_of_date = date.fromisoformat(as_of) if as_of else None
    sunset = date.fromisoformat(sunset_date) if sunset_date else None

    for record in records:
        dependent = _node(record)
        if states.get(dependent) != "ACTIVE":
            continue
        for edge in record.get("relations", ()):
            target = (edge.get("target_id"), edge.get("target_revision"))
            if target != changed_node or edge.get("relation_type") == "INFORMS":
                continue
            migration_successors = {
                successor for dep, old, successor in migrations
                if dep == dependent and old == changed_node
                and (successor_node is None or successor == successor_node)
            }
            migration = bool(migration_successors)
            severity = None
            reason = None
            if new_state == "WITHDRAWN":
                severity = "BLOCKING"
                reason = "ACTIVE_DEPENDENT_REFERENCES_WITHDRAWN_TARGET"
            elif new_state == "SUPERSEDED":
                chosen_successor = successor_node
                if chosen_successor is None and len(migration_successors) == 1:
                    chosen_successor = next(iter(migration_successors))
                if not migration:
                    severity = "BLOCKING"
                    reason = "ACTIVE_DEPENDENT_NOT_MIGRATED_TO_COMPATIBLE_SUCCESSOR"
                elif states.get(chosen_successor) != "ACTIVE":
                    severity = "BLOCKING"
                    reason = "SUPERSEDED_SUCCESSOR_NOT_ACTIVE"
            elif new_state == "DEPRECATED":
                if not migration:
                    severity = "BLOCKING"
                    reason = "NO_APPROVED_MIGRATION_PATH"
                elif sunset is None or as_of_date is None:
                    severity = "BLOCKING"
                    reason = "SUNSET_OR_AS_OF_DATE_UNDEFINED"
                elif as_of_date >= sunset:
                    severity = "BLOCKING"
                    reason = "DEPRECATION_SUNSET_REACHED"
                else:
                    severity = "MIGRATION_REQUIRED"
                    reason = "APPROVED_MIGRATION_REQUIRED_BEFORE_SUNSET"
            if severity:
                relation_id = edge.get("relation_id")
                conflicts.append({
                    "conflict_id": f"graph-impact:{new_state}:{_label(dependent)}:{relation_id}",
                    "changed_node": _label(changed_node),
                    "dependent_node": _label(dependent),
                    "relation_id": relation_id,
                    "affected_requirement_id": edge.get("source_requirement_id"),
                    "severity": severity,
                    "status": "OPEN",
                    "reason": reason,
                })
    return sorted(conflicts, key=lambda x: x["conflict_id"])


def activation_or_release_blocked(conflicts):
    return any(c.get("severity") == "BLOCKING" and c.get("status") == "OPEN" for c in conflicts)
