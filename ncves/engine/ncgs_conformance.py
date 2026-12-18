from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from typing import Any, Callable, Iterable, Mapping
import re

import rfc8785

RELATION_TYPES = {
    "GOVERNS", "DERIVES_FROM", "REFINES", "CONSTRAINS", "IMPLEMENTS",
    "VERIFIES", "INTERFACES_WITH", "SUPERSEDES", "CONFLICTS_WITH", "INFORMS",
}
DEPENDENCY_CLASSES = {
    "HARD_PREREQUISITE", "API_OR_DATA_CONTRACT", "RUNTIME_DEPENDENCY",
    "INTEGRATION_DEPENDENCY", "VERIFICATION_DEPENDENCY", "OPTIONAL_RELATIONSHIP",
}
LIFECYCLE_STATES = {
    "DRAFT", "PROPOSED", "IN_REVIEW", "APPROVED", "ACTIVE", "REJECTED",
    "DEPRECATED", "SUPERSEDED", "WITHDRAWN",
}
_TRANSITIONS = {
    "submit_for_review": {"DRAFT": "PROPOSED"},
    "start_review": {"PROPOSED": "IN_REVIEW"},
    "approve": {"IN_REVIEW": "APPROVED"},
    "reject": {"IN_REVIEW": "REJECTED"},
    "return_for_revision": {"IN_REVIEW": "DRAFT"},
    "escalate_timeout": {"IN_REVIEW": "IN_REVIEW"},
    "reopen_for_revision": {"REJECTED": "DRAFT"},
    "activate": {"APPROVED": "ACTIVE"},
    "deprecate": {"ACTIVE": "DEPRECATED"},
    "supersede": {"ACTIVE": "SUPERSEDED", "DEPRECATED": "SUPERSEDED"},
    "reinstate": {"DEPRECATED": "ACTIVE"},
    "withdraw": {
        "DRAFT": "WITHDRAWN", "PROPOSED": "WITHDRAWN",
        "IN_REVIEW": "WITHDRAWN", "REJECTED": "WITHDRAWN",
        "APPROVED": "WITHDRAWN", "ACTIVE": "WITHDRAWN",
        "DEPRECATED": "WITHDRAWN",
    },
}
_OWNER_DECISION_EVENTS = {
    "approve", "reject", "withdraw", "reopen_for_revision", "deprecate", "reinstate",
}
_REQUIRED_GUARDS = {
    "submit_for_review": (
        "required_sections_complete", "unresolved_fields_explicitly_marked",
        "spec_hash_computed",
    ),
    "start_review": (
        "reviewers_assigned", "scope_recorded", "contract_specific_sla_recorded",
    ),
    "approve": (
        "authorized_owner_decision", "zero_open_blocking_conflicts",
        "required_reviews_complete", "exact_spec_hash_matches",
        "ai_attestation_satisfied_if_applicable",
    ),
    "reject": ("authorized_owner_decision", "rationale_recorded"),
    "return_for_revision": (
        "review_finding_identifies_required_changes", "review_record_retained",
    ),
    "escalate_timeout": (
        "contract_specific_sla_exceeded", "no_owner_decision",
        "escalation_target_recorded", "next_owner_action_recorded",
        "no_sla_extension",
    ),
    "reopen_for_revision": (
        "authorized_decision", "new_revision", "rejection_history_retained",
    ),
    "activate": (
        "valid_baseline_manifest", "zero_open_blocking_conflicts",
        "hard_prerequisites_active_or_approved_bootstrap",
    ),
    "deprecate": (
        "notice_recorded", "reason_recorded", "successor_or_migration_path",
        "accountable_owner", "sunset_date",
    ),
    "supersede": (
        "compatible_successor_approved", "successor_active_in_controlled_baseline",
        "dependent_migration_recorded",
    ),
    "reinstate": (
        "before_sunset", "authorized_owner_decision",
        "compatibility_check_passed", "graph_check_passed",
    ),
    "withdraw": (
        "authorized_owner_decision", "reason_recorded",
        "impact_recorded", "graph_impact_evaluated",
    ),
}


class NCGSValidationError(ValueError):
    """Raised when an input cannot be represented under the NCGS hashing rules."""


def _is_sha256(value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _has(value: Any) -> bool:
    return value is not None and value is not False and value != "" and value != []


def jcs_bytes(value: Any) -> bytes:
    """Return RFC 8785 JCS bytes; never substitute ordinary json.dumps sorting."""
    try:
        result = rfc8785.dumps(value)
    except Exception as exc:
        raise NCGSValidationError(f"JCS_CANONICALIZATION_FAILED: {exc}") from exc
    if isinstance(result, str):
        result = result.encode("utf-8")
    if not isinstance(result, (bytes, bytearray)):
        raise NCGSValidationError("JCS_LIBRARY_RETURNED_NON_BYTE_RESULT")
    return bytes(result)


def jcs_sha256(value: Any) -> str:
    return sha256(jcs_bytes(value)).hexdigest()


def compute_spec_hash(markdown: str | bytes) -> str:
    """NCGS §24.4: normalize only line endings; preserve all other code points."""
    if isinstance(markdown, bytes):
        if markdown.startswith(b"\xef\xbb\xbf"):
            raise NCGSValidationError("SPEC_UTF8_BOM_FORBIDDEN")
        try:
            text = markdown.decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            raise NCGSValidationError("SPEC_INVALID_UTF8") from exc
    elif isinstance(markdown, str):
        text = markdown
    else:
        raise NCGSValidationError("SPEC_CONTENT_MUST_BE_UTF8_TEXT_OR_BYTES")
    if text.startswith("\ufeff"):
        raise NCGSValidationError("SPEC_UTF8_BOM_FORBIDDEN")
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    return sha256(normalized.encode("utf-8")).hexdigest()


def compute_meta_hash(metadata: Mapping[str, Any]) -> str:
    payload = dict(metadata)
    payload.pop("meta_hash", None)
    return jcs_sha256(payload)


def compute_event_hash(event: Mapping[str, Any]) -> str:
    payload = dict(event)
    payload.pop("event_hash", None)
    return jcs_sha256(payload)


def check_contract_transition(
    current_state: str,
    event_type: str,
    actor: str,
    authority_verified: bool,
    guards: Mapping[str, Any] | None = None,
    current_revision: str | None = None,
    target_revision: str | None = None,
) -> tuple[bool, str, list[str]]:
    """Evaluate one NCGS §24.3 transition without mutating caller state."""
    guards = guards or {}
    errors: list[str] = []
    if current_state not in LIFECYCLE_STATES:
        return False, "UNKNOWN", ["INVALID_CURRENT_LIFECYCLE_STATE"]
    if event_type not in _TRANSITIONS:
        return False, current_state, ["UNKNOWN_LIFECYCLE_EVENT"]
    target = _TRANSITIONS[event_type].get(current_state)
    if target is None:
        return False, current_state, ["FORBIDDEN_LIFECYCLE_TRANSITION"]
    if not authority_verified:
        errors.append("ACTOR_AUTHORITY_UNVERIFIED")
    if event_type in _OWNER_DECISION_EVENTS and actor != "OWNER":
        errors.append("OWNER_DECISION_REQUIRES_OWNER_ACTOR")
    for guard in _REQUIRED_GUARDS[event_type]:
        if not _has(guards.get(guard)):
            errors.append(f"REQUIRED_GUARD_MISSING:{guard}")
    if event_type == "reopen_for_revision" and (
        not target_revision or target_revision == current_revision
    ):
        errors.append("REOPEN_REQUIRES_NEW_REVISION")
    if event_type == "escalate_timeout" and guards.get("sla_extended") is True:
        errors.append("TIMEOUT_ESCALATION_MUST_NOT_EXTEND_SLA")
    if event_type == "escalate_timeout" and target != current_state:
        errors.append("TIMEOUT_ESCALATION_MUST_NOT_CHANGE_STATE")
    return not errors, target if not errors else current_state, errors


def validate_event_chain(
    events: Iterable[Mapping[str, Any]],
    contract_id: str,
    authority_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
    initial_state: str = "DRAFT",
    initial_revision: str | None = None,
) -> list[str]:
    """Validate immutable event order, JCS hashes, state transitions and authority."""
    ordered = sorted((dict(e) for e in events), key=lambda e: e.get("sequence", 0))
    errors: list[str] = []
    previous_hash = None
    state = initial_state
    revision = initial_revision
    for expected_sequence, event in enumerate(ordered, start=1):
        prefix = f"EVENT[{expected_sequence}]"
        if event.get("sequence") != expected_sequence:
            errors.append(f"{prefix}:SEQUENCE_NOT_CONTIGUOUS")
        if event.get("contract_id") != contract_id:
            errors.append(f"{prefix}:CONTRACT_ID_MISMATCH")
        if event.get("previous_event_hash") != previous_hash:
            errors.append(f"{prefix}:PREVIOUS_EVENT_HASH_MISMATCH")
        claimed_hash = event.get("event_hash")
        try:
            actual_hash = compute_event_hash(event)
        except NCGSValidationError:
            actual_hash = None
        if not _is_sha256(claimed_hash) or actual_hash != claimed_hash:
            errors.append(f"{prefix}:EVENT_HASH_MISMATCH")
        if not _is_sha256(event.get("spec_hash")):
            errors.append(f"{prefix}:INVALID_SPEC_HASH")
        if revision is None:
            revision = event.get("revision")
        prior_revision = revision
        if prior_revision is None:
            prior_revision = event.get("revision")
            revision = prior_revision
        if event.get("event_type") == "reopen_for_revision":
            if event.get("revision") == prior_revision:
                errors.append(f"{prefix}:REOPEN_REVISION_NOT_ADVANCED")
        elif event.get("revision") != prior_revision:
            errors.append(f"{prefix}:UNCONTROLLED_REVISION_CHANGE")
        if authority_verifier is None:
            errors.append(f"{prefix}:AUTHORITY_VERIFIER_UNAVAILABLE")
            authority_ok = False
        else:
            try:
                authority_ok = bool(authority_verifier(event))
            except Exception:
                authority_ok = False
            if not authority_ok:
                errors.append(f"{prefix}:ACTOR_AUTHORITY_UNVERIFIED")
        from_state = event.get("from_state", state)
        to_state = event.get("to_state")
        allowed, expected_state, transition_errors = check_contract_transition(
            from_state,
            event.get("event_type", ""),
            event.get("actor", ""),
            authority_ok,
            event.get("guards", {}),
            prior_revision,
            event.get("revision"),
        )
        if from_state != state:
            errors.append(f"{prefix}:FROM_STATE_DOES_NOT_MATCH_PROJECTION")
        if not allowed:
            errors.extend(f"{prefix}:{item}" for item in transition_errors)
        elif to_state != expected_state:
            errors.append(f"{prefix}:TO_STATE_DOES_NOT_MATCH_TRANSITION_TABLE")
        else:
            state = expected_state
            if event.get("event_type") == "reopen_for_revision":
                revision = event.get("revision")
        previous_hash = claimed_hash
    return errors


def project_lifecycle_state(
    events: Iterable[Mapping[str, Any]],
    authority_verifier: Callable[[Mapping[str, Any]], bool] | None,
    initial_state: str = "DRAFT",
    initial_revision: str | None = None,
) -> tuple[str, list[str]]:
    events = list(events)
    if not events:
        return initial_state, []
    contract_ids = {e.get("contract_id") for e in events}
    if len(contract_ids) != 1:
        return "UNKNOWN", ["EVENT_CHAIN_MIXED_CONTRACT_IDS"]
    contract_id = next(iter(contract_ids))
    errors = validate_event_chain(
        events, str(contract_id), authority_verifier, initial_state, initial_revision
    )
    if errors:
        return "UNKNOWN", errors
    ordered = sorted(events, key=lambda e: e["sequence"])
    return str(ordered[-1]["to_state"]), []


def _strongly_connected_components(
    nodes: Iterable[str], edges: Iterable[tuple[str, str]]
) -> list[list[str]]:
    adjacency: dict[str, list[str]] = defaultdict(list)
    for source, target in edges:
        adjacency[source].append(target)
    index = 0
    stack: list[str] = []
    on_stack: set[str] = set()
    indices: dict[str, int] = {}
    lowlinks: dict[str, int] = {}
    result: list[list[str]] = []

    def visit(node: str) -> None:
        nonlocal index
        indices[node] = lowlinks[node] = index
        index += 1
        stack.append(node)
        on_stack.add(node)
        for target in adjacency.get(node, []):
            if target not in indices:
                visit(target)
                lowlinks[node] = min(lowlinks[node], lowlinks[target])
            elif target in on_stack:
                lowlinks[node] = min(lowlinks[node], indices[target])
        if lowlinks[node] == indices[node]:
            component: list[str] = []
            while True:
                item = stack.pop()
                on_stack.remove(item)
                component.append(item)
                if item == node:
                    break
            result.append(sorted(component))

    for node in sorted(set(nodes)):
        if node not in indices:
            visit(node)
    return result


def _cyclic_components(
    nodes: Iterable[str], edges: Iterable[tuple[str, str]]
) -> list[list[str]]:
    edge_list = list(edges)
    self_loops = {source for source, target in edge_list if source == target}
    return [
        component
        for component in _strongly_connected_components(nodes, edge_list)
        if len(component) > 1 or (len(component) == 1 and component[0] in self_loops)
    ]


def validate_contract_graph(
    contracts: Iterable[Mapping[str, Any]],
    relationships: Iterable[Mapping[str, Any]],
    dependencies: Iterable[Mapping[str, Any]],
    known_requirement_ids: Iterable[str] = (),
) -> list[str]:
    """Apply NCGS §6 semantics: typed relations are separate from dependency classes."""
    contracts = [dict(x) for x in contracts]
    relationships = [dict(x) for x in relationships]
    dependencies = [dict(x) for x in dependencies]
    errors: list[str] = []
    contract_ids = {x.get("contract_id") for x in contracts}
    requirement_ids = set(known_requirement_ids)
    nodes = {str(x) for x in contract_ids | requirement_ids if x}
    relation_ids: set[str] = set()
    dependency_ids: set[str] = set()

    for contract in contracts:
        cid = contract.get("contract_id")
        for parent in contract.get("parent_contract_ids", []):
            if parent not in contract_ids:
                errors.append(f"DANGLING_PARENT:{cid}:{parent}")
            elif cid not in next(
                x.get("child_contract_ids", []) for x in contracts
                if x.get("contract_id") == parent
            ):
                errors.append(f"NON_RECIPROCAL_PARENT_CHILD:{parent}:{cid}")
        for child in contract.get("child_contract_ids", []):
            if child not in contract_ids:
                errors.append(f"DANGLING_CHILD:{cid}:{child}")
            elif cid not in next(
                x.get("parent_contract_ids", []) for x in contracts
                if x.get("contract_id") == child
            ):
                errors.append(f"NON_RECIPROCAL_PARENT_CHILD:{cid}:{child}")

    supersession_edges: list[tuple[str, str]] = []
    for relation in relationships:
        rid = relation.get("relation_id")
        if not rid or rid in relation_ids:
            errors.append(f"DUPLICATE_OR_MISSING_RELATION_ID:{rid}")
        relation_ids.add(str(rid))
        kind = relation.get("relation_type")
        source, target = relation.get("source_ref"), relation.get("target_ref")
        if kind not in RELATION_TYPES:
            errors.append(f"UNTYPED_OR_UNKNOWN_RELATION:{rid}:{kind}")
        if source not in nodes:
            errors.append(f"DANGLING_RELATION_SOURCE:{rid}:{source}")
        if target not in nodes:
            errors.append(f"DANGLING_RELATION_TARGET:{rid}:{target}")
        for field in ("source_revision", "target_revision", "owner", "rationale", "exit_condition"):
            if not _has(relation.get(field)):
                errors.append(f"RELATION_GUARD_MISSING:{rid}:{field}")
        required_by_type = {
            "GOVERNS": ("scope", "applicable_clauses"),
            "DERIVES_FROM": ("source_revision", "rationale"),
            "REFINES": ("parent_requirement_ids", "refinement_proof"),
            "CONSTRAINS": ("constrained_scope", "resolution_rule"),
            "IMPLEMENTS": ("commit_build_identity",),
            "VERIFIES": ("test_id", "oracle", "inputs", "evidence_refs"),
            "INTERFACES_WITH": (
                "source_owner", "target_owner", "schema_version", "compatibility",
            ),
            "SUPERSEDES": ("replacement_scope", "migration_record"),
            "CONFLICTS_WITH": ("conflict_id", "affected_scope"),
            "INFORMS": ("non_normative",),
        }
        for field in required_by_type.get(str(kind), ()):
            if not _has(relation.get(field)):
                errors.append(f"RELATION_GUARD_MISSING:{rid}:{field}")
        if kind == "INFORMS" and (
            relation.get("non_normative") is not True
            or relation.get("authority_claimed") is True
        ):
            errors.append(f"INFORMS_MUST_NOT_CLAIM_AUTHORITY:{rid}")
        if kind == "SUPERSEDES":
            supersession_edges.append((str(source), str(target)))

    if len(relation_ids) != len(relationships):
        errors.append("RELATION_ID_NOT_UNIQUE")
    for component in _cyclic_components(nodes, supersession_edges):
        errors.append("SUPERSESSION_CYCLE:" + ",".join(component))

    hard_edges: list[tuple[str, str]] = []
    for dependency in dependencies:
        did = dependency.get("dependency_id")
        if not did or did in dependency_ids:
            errors.append(f"DUPLICATE_OR_MISSING_DEPENDENCY_ID:{did}")
        dependency_ids.add(str(did))
        source, target = dependency.get("source_ref"), dependency.get("target_ref")
        kind = dependency.get("dependency_class")
        if kind not in DEPENDENCY_CLASSES:
            errors.append(f"UNKNOWN_DEPENDENCY_CLASS:{did}:{kind}")
        if source not in nodes:
            errors.append(f"DANGLING_DEPENDENCY_SOURCE:{did}:{source}")
        if target not in nodes:
            errors.append(f"DANGLING_DEPENDENCY_TARGET:{did}:{target}")
        for field in ("owner", "version", "rationale", "exit_condition"):
            if not _has(dependency.get(field)):
                errors.append(f"DEPENDENCY_GUARD_MISSING:{did}:{field}")
        if kind == "HARD_PREREQUISITE":
            hard_edges.append((str(source), str(target)))
        if dependency.get("normative") is True and dependency.get(
            "resolution_status"
        ) in {"UNRESOLVED", "BLOCKED", "UNKNOWN"}:
            errors.append(f"UNRESOLVED_NORMATIVE_DEPENDENCY:{did}")

    if len(dependency_ids) != len(dependencies):
        errors.append("DEPENDENCY_ID_NOT_UNIQUE")
    for component in _cyclic_components(nodes, hard_edges):
        errors.append("HARD_PREREQUISITE_CYCLE:" + ",".join(component))
    return sorted(set(errors))


def build_contract_index(
    contracts: Iterable[Mapping[str, Any]],
    event_chains: Mapping[str, Iterable[Mapping[str, Any]]],
    authority_verifier: Callable[[Mapping[str, Any]], bool] | None,
) -> dict[str, Any]:
    """Generate an index projection; lifecycle state comes from validated events."""
    entries: list[dict[str, Any]] = []
    for raw in contracts:
        record = dict(raw)
        cid = str(record["contract_id"])
        events = list(event_chains.get(cid, []))
        state, errors = project_lifecycle_state(
            events,
            authority_verifier,
            record.get("initial_lifecycle_state", "DRAFT"),
            record.get("revision"),
        )
        if errors:
            state = "UNKNOWN"
        entries.append({
            "contract_id": cid,
            "title": record.get("title"),
            "subject_family": record.get("subject_family"),
            "refinement_level": record.get("refinement_level"),
            "revision": record.get("revision"),
            "lifecycle_state": state,
            "lifecycle_validation_errors": errors,
            "spec_hash": record.get("spec_hash"),
            "meta_hash": record.get("meta_hash"),
            "owner": record.get("owner"),
            "approver": record.get("approver"),
            "canonical_repository": record.get("canonical_repository"),
            "canonical_path": record.get("canonical_path"),
            "parent_contract_ids": sorted(record.get("parent_contract_ids", [])),
            "child_contract_ids": sorted(record.get("child_contract_ids", [])),
            "implementation_authorization_state": record.get(
                "implementation_authorization_state", "UNKNOWN"
            ),
            "verification_state": record.get("verification_state", "UNKNOWN"),
            "integration_state": record.get("integration_state", "UNKNOWN"),
            "delivery_state": record.get("delivery_state", "UNKNOWN"),
            "owner_acceptance_state": record.get("owner_acceptance_state", "UNKNOWN"),
            "open_conflicts": sorted(record.get("open_conflicts", [])),
            "deviations": sorted(record.get("deviations", [])),
            "blockers": sorted(record.get("blockers", [])),
            "transition_head": events[-1].get("event_hash") if events else None,
        })
    entries.sort(key=lambda x: (x["contract_id"], x["revision"] or ""))
    return {
        "index_id": "NCGS-GENERATED-CONTRACT-INDEX",
        "classification": "GENERATED_NON_NORMATIVE_PROJECTION",
        "generation_method": "ncves.engine.ncgs_conformance.build_contract_index",
        "contracts": entries,
    }


def build_baseline_manifest(
    manifest_id: str,
    contract_index: Mapping[str, Any],
    unresolved_conflicts: Iterable[str],
    dependency_graph_status: str,
    generated_at: str,
) -> dict[str, Any]:
    """Generate the NCGS §24.6 deterministic baseline manifest."""
    contracts = sorted(
        [dict(x) for x in contract_index.get("contracts", [])],
        key=lambda x: (x["contract_id"], x.get("revision") or ""),
    )
    projection = [
        {
            "contract_id": x["contract_id"],
            "revision": x.get("revision"),
            "lifecycle_state": x.get("lifecycle_state"),
            "spec_hash": x.get("spec_hash"),
            "meta_hash": x.get("meta_hash"),
            "transition_head": x.get("transition_head"),
        }
        for x in contracts
    ]
    manifest: dict[str, Any] = {
        "manifest_id": manifest_id,
        "generated_at": generated_at,
        "contracts": contracts,
        "active_normative_set": sorted(
            x["contract_id"] for x in contracts if x.get("lifecycle_state") == "ACTIVE"
        ),
        "unresolved_conflicts": sorted(set(unresolved_conflicts)),
        "dependency_graph_status": dependency_graph_status,
        "registry_snapshot_sha256": jcs_sha256(projection),
    }
    hash_input = dict(manifest)
    hash_input.pop("generated_at", None)
    hash_input.pop("manifest_sha256", None)
    manifest["manifest_sha256"] = jcs_sha256(hash_input)
    return manifest


def validate_evidence_bundle(
    evidence: Mapping[str, Any],
    expected_binding: Mapping[str, str],
    artifact_bytes_by_ref: Mapping[str, bytes] | None = None,
) -> list[str]:
    errors: list[str] = []
    for field in (
        "evidence_id", "contract_id", "contract_revision", "spec_hash",
        "requirement_id", "evidence_type", "method", "result", "actor",
        "created_at", "source_identity", "artifacts",
    ):
        if not _has(evidence.get(field)):
            errors.append(f"EVIDENCE_FIELD_MISSING:{field}")
    for field in ("contract_id", "contract_revision", "spec_hash", "requirement_id"):
        if evidence.get(field) != expected_binding.get(field):
            errors.append(f"EVIDENCE_BINDING_MISMATCH:{field}")
    if evidence.get("evidence_type") == "AUTOMATED_TEST":
        for field in ("command", "environment", "exit_code", "stdout_ref", "stderr_ref"):
            if field not in evidence or evidence.get(field) is None:
                errors.append(f"AUTOMATED_TEST_LOG_FIELD_MISSING:{field}")
        if evidence.get("result") == "PASS" and evidence.get("exit_code") != 0:
            errors.append("PASS_REQUIRES_ZERO_EXIT_CODE")
    for artifact in evidence.get("artifacts", []):
        ref, expected = artifact.get("ref"), artifact.get("sha256")
        if not _is_sha256(expected):
            errors.append(f"INVALID_EVIDENCE_ARTIFACT_HASH:{ref}")
            continue
        actual_bytes = (artifact_bytes_by_ref or {}).get(str(ref))
        if actual_bytes is None:
            errors.append(f"EVIDENCE_ARTIFACT_BYTES_UNAVAILABLE:{ref}")
        elif sha256(actual_bytes).hexdigest() != expected:
            errors.append(f"EVIDENCE_ARTIFACT_HASH_MISMATCH:{ref}")
    return sorted(set(errors))


def apply_evidence_revocations(
    evidence_records: Iterable[Mapping[str, Any]],
    revocations: Iterable[Mapping[str, Any]],
    now: datetime | None = None,
) -> dict[str, Any]:
    """Return a current projection without rewriting immutable evidence records."""
    now = now or datetime.now(timezone.utc)
    records = {str(x["evidence_id"]): dict(x) for x in evidence_records}
    revoked: dict[str, str] = {}
    errors: list[str] = []
    seen: set[str] = set()
    for item in revocations:
        rid = str(item.get("revocation_id", ""))
        target = str(item.get("target_id", ""))
        if not rid or rid in seen:
            errors.append(f"DUPLICATE_OR_MISSING_REVOCATION_ID:{rid}")
        seen.add(rid)
        if target not in records:
            errors.append(f"REVOCATION_TARGET_NOT_FOUND:{target}")
            continue
        for field in ("reason", "issuer", "effective_from", "authority_ref"):
            if not _has(item.get(field)):
                errors.append(f"REVOCATION_FIELD_MISSING:{rid}:{field}")
        if "evidence_refs" not in item or not isinstance(item.get("evidence_refs"), list):
            errors.append(f"REVOCATION_FIELD_MISSING:{rid}:evidence_refs")
        try:
            effective = datetime.fromisoformat(str(item.get("effective_from")).replace("Z", "+00:00"))
        except ValueError:
            errors.append(f"REVOCATION_INVALID_EFFECTIVE_TIME:{rid}")
            continue
        if effective <= now:
            revoked[target] = rid
    projection = []
    for evidence_id, record in records.items():
        projection.append({
            "evidence_id": evidence_id,
            "historical_result": record.get("result"),
            "current_status": "REVOKED" if evidence_id in revoked else record.get("result"),
            "revocation_id": revoked.get(evidence_id),
        })
    return {
        "evidence_projection": sorted(projection, key=lambda x: x["evidence_id"]),
        "revoked_evidence_ids": sorted(revoked),
        "errors": sorted(set(errors)),
    }


def validate_delegation(
    delegation: Mapping[str, Any],
    requested_scope: str,
    requested_capability: str,
    signature_verifier: Callable[[Mapping[str, Any]], bool] | None,
    now: datetime | None = None,
) -> list[str]:
    errors: list[str] = []
    for field in (
        "delegation_id", "principal_id", "delegate_id", "scope",
        "allowed_capabilities", "valid_from", "valid_until",
        "issuer_id", "approval_record_ref", "key_id", "signature",
    ):
        if not _has(delegation.get(field)):
            errors.append(f"DELEGATION_FIELD_MISSING:{field}")
    if "constraints" not in delegation or not isinstance(delegation.get("constraints"), list):
        errors.append("DELEGATION_FIELD_MISSING:constraints")
    if requested_scope not in delegation.get("scope", []):
        errors.append("DELEGATION_SCOPE_MISMATCH")
    if requested_capability not in delegation.get("allowed_capabilities", []):
        errors.append("DELEGATION_CAPABILITY_NOT_GRANTED")
    now = now or datetime.now(timezone.utc)
    try:
        valid_from = datetime.fromisoformat(str(delegation["valid_from"]).replace("Z", "+00:00"))
        valid_until = datetime.fromisoformat(str(delegation["valid_until"]).replace("Z", "+00:00"))
        if not valid_from <= now <= valid_until:
            errors.append("DELEGATION_OUTSIDE_VALIDITY_WINDOW")
    except (KeyError, ValueError):
        errors.append("DELEGATION_INVALID_VALIDITY_WINDOW")
    if delegation.get("revoked") is True:
        errors.append("DELEGATION_REVOKED")
    if signature_verifier is None:
        errors.append("DELEGATION_SIGNATURE_VERIFIER_UNAVAILABLE")
    else:
        try:
            if not signature_verifier(delegation):
                errors.append("DELEGATION_SIGNATURE_INVALID")
        except Exception:
            errors.append("DELEGATION_SIGNATURE_INVALID")
    return sorted(set(errors))


def validate_ai_artifact(
    provenance: Mapping[str, Any],
    attestation: Mapping[str, Any] | None,
    expected_binding: Mapping[str, str],
    require_independent_human_review: bool = True,
) -> list[str]:
    errors: list[str] = []
    for field in (
        "actor_id", "author_type", "provider", "model", "model_version",
        "prompt_hash", "source_identities", "generated_artifact_hash",
    ):
        if not _has(provenance.get(field)):
            errors.append(f"AI_PROVENANCE_FIELD_MISSING:{field}")
    if "tool_calls" not in provenance or not isinstance(provenance.get("tool_calls"), list):
        errors.append("AI_PROVENANCE_FIELD_MISSING:tool_calls")
    if provenance.get("author_type") not in {"AI", "MIXED"}:
        errors.append("AI_AUTHOR_TYPE_INVALID")
    if not _is_sha256(provenance.get("prompt_hash")):
        errors.append("AI_PROMPT_HASH_INVALID")
    if not _is_sha256(provenance.get("generated_artifact_hash")):
        errors.append("AI_ARTIFACT_HASH_INVALID")
    for index, call in enumerate(provenance.get("tool_calls", []), start=1):
        for field in ("tool_name", "call_id", "timestamp", "argument_hash", "result_hash", "outcome"):
            if not _has(call.get(field)):
                errors.append(f"AI_TOOL_CALL_FIELD_MISSING:{index}:{field}")
        for field in ("argument_hash", "result_hash"):
            if not _is_sha256(call.get(field)):
                errors.append(f"AI_TOOL_CALL_HASH_INVALID:{index}:{field}")
    if not require_independent_human_review:
        return sorted(set(errors))
    if attestation is None:
        errors.append("HUMAN_REVIEW_ATTESTATION_MISSING")
        return sorted(set(errors))
    for field in (
        "reviewer_id", "reviewer_type", "contract_id", "revision", "spec_hash",
        "artifact_hash", "reviewed_diff_hash", "review_scope",
        "checklist_results", "findings", "decision", "timestamp",
    ):
        if not _has(attestation.get(field)):
            errors.append(f"HUMAN_ATTESTATION_FIELD_MISSING:{field}")
    if attestation.get("reviewer_type") != "HUMAN":
        errors.append("AI_CANNOT_SELF_ATTEST")
    if attestation.get("reviewer_id") == provenance.get("actor_id"):
        errors.append("SELF_REVIEW_NOT_INDEPENDENT")
    for field in ("contract_id", "revision", "spec_hash"):
        if attestation.get(field) != expected_binding.get(field):
            errors.append(f"HUMAN_ATTESTATION_BINDING_MISMATCH:{field}")
    if attestation.get("artifact_hash") != provenance.get("generated_artifact_hash"):
        errors.append("HUMAN_ATTESTATION_ARTIFACT_HASH_MISMATCH")
    if not _is_sha256(attestation.get("reviewed_diff_hash")):
        errors.append("HUMAN_ATTESTATION_DIFF_HASH_INVALID")
    return sorted(set(errors))
