"""Deterministic validation for immutable ISSUE and handoff event histories."""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ISSUE_EDGES = {
    ("OPEN", "RESPONSE_PUBLISHED"),
    ("RESPONSE_PUBLISHED", "REVERIFICATION"),
    ("REVERIFICATION", "VERIFIED_CLOSED"),
    ("OPEN", "DISPUTED"),
    ("REVERIFICATION", "DISPUTED"),
    ("DISPUTED", "ESCALATED"),
}
ROLES = {"ENGINEER", "AUDITOR", "OWNER", "ORCHESTRATOR"}


def _load_schema(root: Path, name: str, errors: list[str]):
    path = root / "SCHEMAS" / name
    try:
        schema = json.loads(path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        return Draft202012Validator(schema, format_checker=FormatChecker())
    except (OSError, UnicodeError, json.JSONDecodeError, Exception) as exc:
        errors.append(f"SCHEMAS/{name}: cannot load valid schema: {exc}")
        return None


def _validate_refs(errors: list[str], label: str, docs: list[Any], evs: list[Any],
                   known_documents: set[str], evidence_map: dict[str, dict[str, Any]]) -> None:
    for ref in docs:
        if isinstance(ref, str) and ref not in known_documents:
            errors.append(f"{label}: unresolved document reference {ref}")
    for ref in evs:
        if isinstance(ref, str) and ref not in evidence_map:
            errors.append(f"{label}: unresolved evidence reference {ref}")


def validate_issue_handoff(root: Path, known_documents: set[str],
                           evidence_records: list[tuple[str, dict[str, Any], Path]],
                           issue_records: list[tuple[str, dict[str, Any], Path]]) -> list[str]:
    errors: list[str] = []
    issue_schema = _load_schema(root, "issue-transition.schema.json", errors)
    handoff_schema = _load_schema(root, "handoff-event.schema.json", errors)
    if issue_schema is None or handoff_schema is None:
        return sorted(set(errors))

    issue_map = {record_id: record for record_id, record, _ in issue_records}
    evidence_map = {record_id: record for record_id, record, _ in evidence_records}
    issue_events: dict[str, list[tuple[dict[str, Any], dict[str, Any], Path]]] = defaultdict(list)
    handoff_events: dict[str, list[tuple[dict[str, Any], dict[str, Any], Path]]] = defaultdict(list)
    event_ids: dict[str, Path] = {}

    exchange = root / "EXCHANGE"
    metadata_paths = sorted(exchange.rglob("*.meta.json")) if exchange.exists() else []
    for meta_path in metadata_paths:
        try:
            metadata = json.loads(meta_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            continue
        if not isinstance(metadata, dict):
            continue
        transition = metadata.get("issue_transition")
        handoff = metadata.get("handoff_event")
        if transition is not None and handoff is not None:
            errors.append(f"{meta_path.relative_to(root)}: one event document cannot be both ISSUE transition and handoff")
            continue
        if transition is not None:
            if metadata.get("document_type") != "ISSUE_TRANSITION":
                errors.append(f"{meta_path.relative_to(root)}: issue_transition requires document_type ISSUE_TRANSITION")
            for problem in sorted(issue_schema.iter_errors(transition), key=lambda e: str(list(e.path))):
                errors.append(f"{meta_path.relative_to(root)}: issue_transition {list(problem.path)}: {problem.message}")
            if not isinstance(transition, dict):
                continue
            event_id = transition.get("event_id")
            if isinstance(event_id, str):
                if event_id in event_ids:
                    errors.append(f"{meta_path.relative_to(root)}: duplicate event_id {event_id}")
                else:
                    event_ids[event_id] = meta_path
            if metadata.get("author_role") != transition.get("actor_role"):
                errors.append(f"{meta_path.relative_to(root)}: author_role does not match claimed transition actor_role")
            if metadata.get("author_identity") != transition.get("actor_identity"):
                errors.append(f"{meta_path.relative_to(root)}: author_identity does not match claimed transition actor_identity")
            if not isinstance(metadata.get("source_commit_sha"), str):
                errors.append(f"{meta_path.relative_to(root)}: ISSUE transition requires source_commit_sha")
            issue_id = transition.get("issue_id")
            if isinstance(issue_id, str):
                issue_events[issue_id].append((transition, metadata, meta_path))
            _validate_refs(errors, str(meta_path.relative_to(root)),
                           transition.get("source_document_ids", []),
                           transition.get("evidence_ids", []), known_documents, evidence_map)
            _validate_refs(errors, str(meta_path.relative_to(root)),
                           transition.get("reverification_document_ids", []), [],
                           known_documents, evidence_map)

        if handoff is not None:
            if metadata.get("document_type") != "HANDOFF_EVENT":
                errors.append(f"{meta_path.relative_to(root)}: handoff_event requires document_type HANDOFF_EVENT")
            for problem in sorted(handoff_schema.iter_errors(handoff), key=lambda e: str(list(e.path))):
                errors.append(f"{meta_path.relative_to(root)}: handoff_event {list(problem.path)}: {problem.message}")
            if not isinstance(handoff, dict):
                continue
            event_id = handoff.get("event_id")
            if isinstance(event_id, str):
                if event_id in event_ids:
                    errors.append(f"{meta_path.relative_to(root)}: duplicate event_id {event_id}")
                else:
                    event_ids[event_id] = meta_path
            if metadata.get("author_role") != handoff.get("actor_role"):
                errors.append(f"{meta_path.relative_to(root)}: author_role does not match claimed handoff actor_role")
            if metadata.get("author_identity") != handoff.get("actor_identity"):
                errors.append(f"{meta_path.relative_to(root)}: author_identity does not match claimed handoff actor_identity")
            if not isinstance(metadata.get("source_commit_sha"), str):
                errors.append(f"{meta_path.relative_to(root)}: handoff event requires source_commit_sha")
            handoff_id = handoff.get("handoff_id")
            if isinstance(handoff_id, str):
                handoff_events[handoff_id].append((handoff, metadata, meta_path))
            _validate_refs(errors, str(meta_path.relative_to(root)),
                           handoff.get("source_document_ids", []),
                           handoff.get("evidence_ids", []), known_documents, evidence_map)

    for issue_id, record in issue_map.items():
        if record.get("status") != "OPEN":
            errors.append(f"REGISTRIES/issues/{issue_id}.json: status is the immutable initial state and must remain OPEN")
    for issue_id, events in issue_events.items():
        if issue_id not in issue_map:
            errors.append(f"ISSUE transition history references unknown ISSUE {issue_id}")
            continue
        record = issue_map[issue_id]
        task_id = record.get("task_id")
        ordered = sorted(events, key=lambda item: (
            item[0].get("sequence", 0) if isinstance(item[0].get("sequence"), int) else 0,
            item[0].get("event_id", ""),
        ))
        sequences = [item[0].get("sequence") for item in ordered]
        if sequences != list(range(1, len(ordered) + 1)):
            errors.append(f"ISSUE {issue_id}: transition sequence must be unique and contiguous from 1")
        current = "OPEN"
        previous_reverification_docs: set[str] = set()
        for transition, metadata, meta_path in ordered:
            label = str(meta_path.relative_to(root))
            if metadata.get("task_id") != task_id:
                errors.append(f"{label}: task_id does not match ISSUE registry record")
            edge = (transition.get("from_status"), transition.get("to_status"))
            if transition.get("from_status") != current:
                errors.append(f"{label}: from_status does not match derived ISSUE state {current}")
            if edge not in ISSUE_EDGES:
                errors.append(f"{label}: forbidden ISSUE transition {edge[0]} -> {edge[1]}")
            if edge == ("OPEN", "RESPONSE_PUBLISHED") and not transition.get("source_document_ids"):
                errors.append(f"{label}: RESPONSE_PUBLISHED requires at least one response document")
            if edge == ("RESPONSE_PUBLISHED", "REVERIFICATION"):
                if not transition.get("source_document_ids"):
                    errors.append(f"{label}: REVERIFICATION requires at least one reverification document")
                previous_reverification_docs = set(transition.get("source_document_ids", []))
            if edge == ("REVERIFICATION", "VERIFIED_CLOSED"):
                close_docs = set(transition.get("reverification_document_ids", []))
                if not close_docs:
                    errors.append(f"{label}: VERIFIED_CLOSED requires reverification_document_ids")
                if not close_docs.issubset(previous_reverification_docs):
                    errors.append(f"{label}: VERIFIED_CLOSED must reference documents from the preceding REVERIFICATION")
            if edge in ISSUE_EDGES:
                current = transition.get("to_status", current)
        # Derived state is intentionally not written back to the registry.

    for handoff_id, events in handoff_events.items():
        created = [item for item in events if item[0].get("event_type") == "CREATED"]
        resolutions = [item for item in events if item[0].get("event_type") in {"ACCEPTED", "REJECTED"}]
        if len(created) != 1:
            errors.append(f"HANDOFF {handoff_id}: requires exactly one CREATED event")
            continue
        create_event, create_metadata, create_path = created[0]
        if create_event.get("sequence") != 1:
            errors.append(f"{create_path.relative_to(root)}: CREATED sequence must be 1")
        if create_event.get("actor_role") != create_event.get("source_role"):
            errors.append(f"{create_path.relative_to(root)}: CREATED actor_role must match claimed source_role")
        if create_event.get("source_role") == create_event.get("target_role"):
            errors.append(f"{create_path.relative_to(root)}: source_role and target_role must differ")
        issue_id = create_event.get("issue_id")
        issue_record = issue_map.get(issue_id)
        if issue_record is None:
            errors.append(f"{create_path.relative_to(root)}: handoff references unknown ISSUE {issue_id}")
        else:
            if create_event.get("task_id") != issue_record.get("task_id"):
                errors.append(f"{create_path.relative_to(root)}: handoff task_id does not match ISSUE task_id")
        if create_metadata.get("required_next_actor") != create_event.get("target_role"):
            errors.append(f"{create_path.relative_to(root)}: required_next_actor does not match target_role")
        if create_metadata.get("required_next_action") != create_event.get("next_action"):
            errors.append(f"{create_path.relative_to(root)}: required_next_action does not match handoff next_action")
        if create_metadata.get("source_commit_sha") is None:
            errors.append(f"{create_path.relative_to(root)}: CREATED handoff requires an exact source_commit_sha")
        for ev_id in create_event.get("evidence_ids", []):
            evidence = evidence_map.get(ev_id)
            if evidence is not None and evidence.get("status") not in {"AVAILABLE", "REPRODUCIBLE"}:
                errors.append(f"{create_path.relative_to(root)}: handoff evidence {ev_id} is not AVAILABLE or REPRODUCIBLE")
        if len(resolutions) > 1:
            errors.append(f"HANDOFF {handoff_id}: only one terminal ACCEPTED or REJECTED event is permitted")
        for resolution, resolution_metadata, resolution_path in resolutions:
            label = str(resolution_path.relative_to(root))
            if resolution.get("sequence") != 2:
                errors.append(f"{label}: handoff resolution sequence must be 2")
            if resolution.get("actor_role") != resolution.get("target_role"):
                errors.append(f"{label}: resolution actor_role must match claimed target_role")
            if resolution.get("responds_to_event_id") != create_event.get("event_id"):
                errors.append(f"{label}: resolution must identify the CREATED event")
            if resolution.get("task_id") != create_event.get("task_id") or resolution.get("issue_id") != create_event.get("issue_id"):
                errors.append(f"{label}: resolution task/ISSUE reference differs from CREATED event")
            for field in ("source_role", "target_role", "source_document_ids", "evidence_ids"):
                if resolution.get(field) != create_event.get(field):
                    errors.append(f"{label}: resolution {field} differs from CREATED event")
            if resolution_metadata.get("source_commit_sha") != create_metadata.get("source_commit_sha"):
                errors.append(f"{label}: resolution source_commit_sha differs from CREATED event")
            if create_metadata.get("document_id") and create_metadata.get("document_id") not in resolution_metadata.get("parent_document_ids", []):
                errors.append(f"{label}: resolution must parent-link the CREATED handoff document")
            if resolution.get("event_type") == "REJECTED" and not resolution.get("decision_reason"):
                errors.append(f"{label}: REJECTED handoff requires decision_reason")
    return sorted(set(errors))


def render_handoff_marker(root: Path, handoff_id: str) -> str:
    root = root.resolve()
    exchange = root / "EXCHANGE"
    created = []
    resolutions = []
    for meta_path in sorted(exchange.rglob("*.meta.json")) if exchange.exists() else []:
        try:
            metadata = json.loads(meta_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            continue
        event = metadata.get("handoff_event") if isinstance(metadata, dict) else None
        if not isinstance(event, dict) or event.get("handoff_id") != handoff_id:
            continue
        if event.get("event_type") == "CREATED":
            created.append((metadata, event, meta_path))
        elif event.get("event_type") in {"ACCEPTED", "REJECTED"}:
            resolutions.append(event)
    if len(created) != 1:
        raise ValueError(f"Expected exactly one CREATED event for {handoff_id}")
    if resolutions:
        raise ValueError(f"Handoff {handoff_id} is already resolved")
    metadata, event, meta_path = created[0]
    markdown_path = meta_path.with_name(meta_path.name.removesuffix(".meta.json") + ".md")
    digest = hashlib.sha256(markdown_path.read_bytes()).hexdigest()
    if digest != metadata.get("content_sha256"):
        raise ValueError("Source document SHA-256 mismatch; marker is blocked")
    if not metadata.get("source_commit_sha"):
        raise ValueError("Source commit SHA is missing; marker is blocked")
    def joined(values):
        return ",".join(values) if values else "none"
    return "\n".join([
        "EAX_HANDOFF_END",
        f"TASK_ID: {event['task_id']}",
        f"DOCUMENT_ID: {metadata['document_id']}",
        f"DOCUMENT_SHA256: {digest}",
        f"SOURCE_COMMIT_SHA: {metadata['source_commit_sha']}",
        f"TARGET_ROLE: {event['target_role']}",
        f"REQUIRED_RESPONSE_TYPE: {event['required_response_type']}",
        f"TASK_STATE: {event['task_state']}",
        f"BLOCKED_BY: {joined(event['blocked_by'])}",
        f"UNRESOLVED: {joined(event['unresolved_items'])}",
        f"NEXT_ACTION: {event['next_action']}",
        "END_EAX_HANDOFF",
    ])
