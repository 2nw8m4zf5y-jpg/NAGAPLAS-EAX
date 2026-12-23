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
    ordered = [dict(e) for e in events]  # Preserve append order; never normalize reordered history.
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
    ordered = [dict(e) for e in events]  # Projection follows the validated append-only input order.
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
            None,
        )
        if events:
            latest_event = sorted(events, key=lambda e: e.get("sequence", 0))[-1]
            if latest_event.get("revision") != record.get("revision"):
                errors = list(errors) + ["CURRENT_REVISION_EVENT_MISMATCH"]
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
        "index_validation_errors": validate_contract_index(contracts),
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
        "record_type": "BASELINE_MANIFEST",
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
    human_identity_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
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
        "reviewer_id", "reviewer_type", "reviewer_identity_ref", "authentication_ref",
        "contract_id", "revision", "spec_hash", "artifact_hash", "reviewed_diff_hash",
        "review_scope", "checklist_results", "findings", "decision", "timestamp",
    ):
        value = attestation.get(field)
        # An empty findings array is a valid, explicit "no findings" attestation.
        # Presence must not be conflated with truthiness for this collection field.
        missing = ("findings" not in attestation or not isinstance(value, list)) if field == "findings" else not _has(value)
        if missing:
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
    for field in ("reviewed_diff_hash", "review_scope"):
        expected = expected_binding.get(field)
        if not _has(expected):
            errors.append(f"EXPECTED_HUMAN_REVIEW_BINDING_MISSING:{field}")
        elif attestation.get(field) != expected:
            errors.append(f"HUMAN_ATTESTATION_BINDING_MISMATCH:{field}")
    if not _is_sha256(attestation.get("reviewed_diff_hash")):
        errors.append("HUMAN_ATTESTATION_DIFF_HASH_INVALID")
    if attestation.get("decision") not in {"ACCEPT", "REJECT", "DEFER", "REQUEST_CHANGES"}:
        errors.append("HUMAN_ATTESTATION_DECISION_INVALID")
    if human_identity_verifier is None:
        errors.append("HUMAN_IDENTITY_VERIFIER_UNAVAILABLE")
    else:
        try:
            if not human_identity_verifier(attestation):
                errors.append("HUMAN_IDENTITY_UNVERIFIED")
        except Exception:
            errors.append("HUMAN_IDENTITY_UNVERIFIED")
    return sorted(set(errors))


def _parse_iso_datetime(value: Any) -> datetime:
    parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timezone_required")
    return parsed


def validate_contract_index(records: Iterable[Mapping[str, Any]]) -> list[str]:
    """Validate stable contract/revision identity without collapsing revisions."""
    records = [dict(x) for x in records]
    seen_pairs: set[tuple[str, str]] = set()
    current_by_contract: dict[str, int] = defaultdict(int)
    errors: list[str] = []
    for record in records:
        cid, revision = record.get("contract_id"), record.get("revision")
        if not cid or not revision:
            errors.append("CONTRACT_ID_OR_REVISION_MISSING")
            continue
        pair = (str(cid), str(revision))
        if pair in seen_pairs:
            errors.append(f"DUPLICATE_CONTRACT_REVISION:{cid}:{revision}")
        seen_pairs.add(pair)
        if record.get("is_current_revision") is True:
            current_by_contract[str(cid)] += 1
    for cid, count in current_by_contract.items():
        if count > 1:
            errors.append(f"MULTIPLE_CURRENT_REVISIONS:{cid}")
    return sorted(set(errors))


def validate_no_retroactive_approval(
    events: Iterable[Mapping[str, Any]],
    revision: str,
    revision_created_at: str,
) -> list[str]:
    """Reject current-revision lifecycle events dated before that revision existed."""
    errors: list[str] = []
    try:
        created = _parse_iso_datetime(revision_created_at)
    except (ValueError, TypeError):
        return ["REVISION_CREATED_AT_INVALID"]
    selected = sorted(
        [dict(e) for e in events if e.get("revision") == revision],
        key=lambda e: e.get("sequence", 0),
    )
    previous_time: datetime | None = None
    for event in selected:
        try:
            event_time = _parse_iso_datetime(event.get("timestamp"))
        except (ValueError, TypeError):
            errors.append(f"EVENT_TIMESTAMP_INVALID:{event.get('event_id')}")
            continue
        if event_time < created:
            errors.append(f"RETROACTIVE_EVENT_BEFORE_REVISION:{event.get('event_id')}")
        if previous_time is not None and event_time < previous_time:
            errors.append(f"EVENT_TIME_NOT_MONOTONIC:{event.get('event_id')}")
        previous_time = event_time
    return sorted(set(errors))


def validate_contract_record(
    record: Mapping[str, Any],
    spec_bytes: bytes | None,
    events: Iterable[Mapping[str, Any]],
    authority_verifier: Callable[[Mapping[str, Any]], bool] | None,
) -> list[str]:
    """Bind the metadata sidecar to exact specification bytes and event projection."""
    record = dict(record)
    events = list(events)
    errors: list[str] = []
    if spec_bytes is None:
        errors.append("SPEC_BYTES_UNAVAILABLE")
    else:
        try:
            actual_spec_hash = compute_spec_hash(spec_bytes)
            if actual_spec_hash != record.get("spec_hash"):
                errors.append("SPEC_HASH_MISMATCH")
        except NCGSValidationError as exc:
            errors.append(str(exc))
    try:
        if compute_meta_hash(record) != record.get("meta_hash"):
            errors.append("META_HASH_MISMATCH")
    except NCGSValidationError as exc:
        errors.append(str(exc))
    state, projection_errors = project_lifecycle_state(
        events,
        authority_verifier,
        record.get("initial_lifecycle_state", "DRAFT"),
        None,
    )
    errors.extend(projection_errors)
    if state != record.get("lifecycle_state"):
        errors.append("LIFECYCLE_STATE_PROJECTION_MISMATCH")
    ordered = sorted(events, key=lambda e: e.get("sequence", 0))
    expected_head = ordered[-1].get("event_hash") if ordered else None
    if record.get("transition_head") != expected_head:
        errors.append("TRANSITION_HEAD_MISMATCH")
    if ordered and ordered[-1].get("revision") != record.get("revision"):
        errors.append("CURRENT_REVISION_EVENT_MISMATCH")
    if record.get("revision_created_at"):
        errors.extend(validate_no_retroactive_approval(
            ordered, str(record.get("revision")), str(record["revision_created_at"])
        ))
    return sorted(set(errors))


def validate_conflict_record(
    conflict: Mapping[str, Any],
    owner_authority_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
) -> list[str]:
    conflict = dict(conflict)
    errors: list[str] = []
    for field in (
        "conflict_id", "conflict_type", "severity", "affected_requirement_refs",
        "affected_contract_ids", "affected_scope", "material_impact", "status",
        "decision_owner", "detected_at", "required_evidence_refs",
    ):
        if field not in conflict or conflict.get(field) is None:
            errors.append(f"CONFLICT_FIELD_MISSING:{field}")
    status = conflict.get("status")
    open_status = status in {"OPEN", "IN_REVIEW"}
    if open_status and conflict.get("material_impact") is True and conflict.get("scope_blocked") is not True:
        errors.append("MATERIAL_CONFLICT_SCOPE_NOT_BLOCKED")
    if open_status and conflict.get("severity") == "BLOCKING" and conflict.get("scope_blocked") is not True:
        errors.append("BLOCKING_CONFLICT_SCOPE_NOT_BLOCKED")
    if conflict.get("scope_blocked") is True and not _has(conflict.get("blocking_scope")):
        errors.append("BLOCKING_SCOPE_NOT_IDENTIFIED")
    if conflict.get("lower_level_unilateral_resolution") is True:
        errors.append("LOWER_LEVEL_UNILATERAL_RESOLUTION_FORBIDDEN")
    if status == "RESOLVED":
        for field in (
            "resolution", "resolution_rationale", "resolution_decision_ref",
            "resolved_by_role", "resolved_at", "affected_revisions",
            "traceability_update_refs",
        ):
            if not _has(conflict.get(field)):
                errors.append(f"CONFLICT_RESOLUTION_FIELD_MISSING:{field}")
        if conflict.get("resolved_by_role") != "OWNER":
            errors.append("OWNER_CONTROLLED_CONFLICT_REQUIRES_OWNER_RESOLUTION")
        if owner_authority_verifier is None:
            errors.append("CONFLICT_OWNER_AUTHORITY_VERIFIER_UNAVAILABLE")
        else:
            try:
                if not owner_authority_verifier(conflict):
                    errors.append("CONFLICT_OWNER_RESOLUTION_UNVERIFIED")
            except Exception:
                errors.append("CONFLICT_OWNER_RESOLUTION_UNVERIFIED")
    elif status == "WAIVED":
        if not _has(conflict.get("deviation_ref")):
            errors.append("WAIVED_CONFLICT_REQUIRES_DEVIATION_REF")
        if conflict.get("resolved_by_role") != "OWNER":
            errors.append("WAIVER_REQUIRES_OWNER_AUTHORITY")
        if owner_authority_verifier is None:
            errors.append("CONFLICT_OWNER_AUTHORITY_VERIFIER_UNAVAILABLE")
        else:
            try:
                if not owner_authority_verifier(conflict):
                    errors.append("CONFLICT_OWNER_RESOLUTION_UNVERIFIED")
            except Exception:
                errors.append("CONFLICT_OWNER_RESOLUTION_UNVERIFIED")
    elif status not in {"OPEN", "IN_REVIEW"}:
        errors.append("UNKNOWN_CONFLICT_STATUS")
    return sorted(set(errors))


def validate_conflict_records(
    conflicts: Iterable[Mapping[str, Any]],
    owner_authority_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
) -> list[str]:
    conflicts = [dict(x) for x in conflicts]
    ids = [str(x.get("conflict_id", "")) for x in conflicts]
    errors: list[str] = []
    if len(ids) != len(set(ids)) or any(not x for x in ids):
        errors.append("CONFLICT_ID_NOT_UNIQUE_OR_MISSING")
    for conflict in conflicts:
        errors.extend(validate_conflict_record(conflict, owner_authority_verifier))
    return sorted(set(errors))


def compute_transitive_impact_set(
    seed_refs: Iterable[str],
    relationships: Iterable[Mapping[str, Any]],
    dependencies: Iterable[Mapping[str, Any]],
) -> list[str]:
    """Conservative undirected closure over declared typed graph edges."""
    adjacency: dict[str, set[str]] = defaultdict(set)
    for edge in list(relationships) + list(dependencies):
        source, target = edge.get("source_ref"), edge.get("target_ref")
        if source and target:
            adjacency[str(source)].add(str(target))
            adjacency[str(target)].add(str(source))
    visited = {str(x) for x in seed_refs if x}
    pending = list(visited)
    while pending:
        current = pending.pop()
        for neighbor in adjacency.get(current, set()):
            if neighbor not in visited:
                visited.add(neighbor)
                pending.append(neighbor)
    return sorted(visited)


def validate_change_record(
    change: Mapping[str, Any],
    relationships: Iterable[Mapping[str, Any]],
    dependencies: Iterable[Mapping[str, Any]],
    owner_authority_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
) -> list[str]:
    change = dict(change)
    errors: list[str] = []
    required_fields = (
        "change_id", "requester", "affected_contract_ids", "affected_requirement_ids",
        "reason", "source_evidence_refs", "before_semantics", "after_semantics",
        "compatibility_impact", "migration_impact", "parent_child_impact",
        "interface_impact", "implementation_impact", "test_impact", "proof_impact",
        "dataset_impact", "release_impact", "required_reviewers",
        "approval_decision", "approval_revision", "decision_owner", "decision_ref",
        "verification_rollout_requirements", "transitive_impact_set", "impact_dispositions",
        "status",
    )
    for field in required_fields:
        if field not in change or change.get(field) is None:
            errors.append(f"CHANGE_FIELD_MISSING:{field}")
    seeds = list(change.get("affected_contract_ids", [])) + list(change.get("affected_requirement_ids", []))
    expected_impact = set(compute_transitive_impact_set(seeds, relationships, dependencies))
    declared_impact = set(str(x) for x in change.get("transitive_impact_set", []))
    for missing in sorted(expected_impact - declared_impact):
        errors.append(f"CHANGE_TRANSITIVE_IMPACT_MISSING:{missing}")
    dispositions = {
        str(x.get("target_ref")): x for x in change.get("impact_dispositions", [])
        if x.get("target_ref")
    }
    for target in sorted(expected_impact):
        item = dispositions.get(target)
        if item is None:
            errors.append(f"CHANGE_IMPACT_DISPOSITION_MISSING:{target}")
            continue
        if item.get("status") not in {"UPDATED", "AT_RISK", "BLOCKED", "NOT_AFFECTED"}:
            errors.append(f"CHANGE_IMPACT_STATUS_INVALID:{target}")
        if item.get("status") == "NOT_AFFECTED" and not _has(item.get("rationale")):
            errors.append(f"CHANGE_NOT_AFFECTED_REQUIRES_RATIONALE:{target}")
    if change.get("status") == "COMPLETED":
        if any(x.get("status") in {"AT_RISK", "BLOCKED"} for x in dispositions.values()):
            errors.append("CHANGE_COMPLETED_WITH_AT_RISK_OR_BLOCKED_IMPACT")
    if change.get("approval_decision") == "APPROVED":
        if change.get("decision_owner_role") != "OWNER":
            errors.append("APPROVED_CHANGE_REQUIRES_OWNER_DECISION")
        if owner_authority_verifier is None:
            errors.append("CHANGE_OWNER_AUTHORITY_VERIFIER_UNAVAILABLE")
        else:
            try:
                if not owner_authority_verifier(change):
                    errors.append("CHANGE_OWNER_DECISION_UNVERIFIED")
            except Exception:
                errors.append("CHANGE_OWNER_DECISION_UNVERIFIED")
    if change.get("breaking_change") is True:
        for field in ("new_major_revision", "migration_strategy", "consumer_inventory"):
            if not _has(change.get(field)):
                errors.append(f"BREAKING_CHANGE_FIELD_MISSING:{field}")
    return sorted(set(errors))


_NON_WAIVABLE_CONSTRAINTS = {
    "IP_INFRINGEMENT", "PROVENANCE_CONCEALMENT", "CREDENTIAL_EXPOSURE",
    "APPLICABLE_LAW_VIOLATION",
}
_EMERGENCY_RISK_TYPES = {
    "IMMEDIATE_SAFETY_RISK", "IMMEDIATE_SECURITY_RISK",
    "IMMEDIATE_DATA_INTEGRITY_RISK", "RELEASE_BLOCKING_RISK",
}


def validate_deviation_record(
    deviation: Mapping[str, Any],
    owner_authority_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
    now: datetime | None = None,
) -> list[str]:
    deviation = dict(deviation)
    errors: list[str] = []
    required_fields = (
        "deviation_id", "requirement_refs", "scope", "reason",
        "supporting_evidence_refs", "risk_impact", "compensating_controls",
        "owner", "approver", "start_date", "expires_at", "review_date",
        "affected_implementation_refs", "affected_test_refs",
        "affected_release_refs", "closure_condition", "status",
    )
    for field in required_fields:
        if field not in deviation or deviation.get(field) is None:
            errors.append(f"DEVIATION_FIELD_MISSING:{field}")
    prohibited = set(deviation.get("waived_constraints", [])) & _NON_WAIVABLE_CONSTRAINTS
    for item in sorted(prohibited):
        errors.append(f"NON_WAIVABLE_CONSTRAINT:{item}")
    try:
        start = _parse_iso_datetime(deviation.get("start_date"))
        expiry = _parse_iso_datetime(deviation.get("expires_at"))
        review = _parse_iso_datetime(deviation.get("review_date"))
        if expiry <= start:
            errors.append("DEVIATION_EXPIRY_MUST_FOLLOW_START")
        if review > expiry:
            errors.append("DEVIATION_REVIEW_AFTER_EXPIRY")
    except (ValueError, TypeError):
        errors.append("DEVIATION_INVALID_TIME_WINDOW")
        start = expiry = None
    now = now or datetime.now(timezone.utc)
    if expiry is not None and deviation.get("status") in {"ACTIVE", "APPROVED"} and expiry <= now:
        errors.append("EXPIRED_DEVIATION_STILL_ACTIVE")
    if deviation.get("status") in {"ACTIVE", "APPROVED"}:
        if not _has(deviation.get("owner_decision_ref")):
            errors.append("APPROVED_DEVIATION_REQUIRES_OWNER_DECISION_REF")
        if owner_authority_verifier is None:
            errors.append("DEVIATION_OWNER_AUTHORITY_VERIFIER_UNAVAILABLE")
        else:
            try:
                if not owner_authority_verifier(deviation):
                    errors.append("DEVIATION_OWNER_APPROVAL_UNVERIFIED")
            except Exception:
                errors.append("DEVIATION_OWNER_APPROVAL_UNVERIFIED")
    if deviation.get("emergency") is True:
        if deviation.get("immediate_risk_type") not in _EMERGENCY_RISK_TYPES:
            errors.append("EMERGENCY_DEVIATION_RISK_TYPE_INVALID")
        if not _has(deviation.get("retrospective_review_due")):
            errors.append("EMERGENCY_DEVIATION_REQUIRES_RETROSPECTIVE_REVIEW")
    return sorted(set(errors))


def build_traceability_chain(
    requirements: Iterable[Mapping[str, Any]],
    implementations: Iterable[Mapping[str, Any]],
    tests: Iterable[Mapping[str, Any]],
    evidence: Iterable[Mapping[str, Any]],
    deliveries: Iterable[Mapping[str, Any]],
    owner_acceptances: Iterable[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """Build explicit source-to-owner-acceptance chains; never infer missing links."""
    requirements = [dict(x) for x in requirements]
    implementations = [dict(x) for x in implementations]
    tests = [dict(x) for x in tests]
    evidence = [dict(x) for x in evidence]
    deliveries = [dict(x) for x in deliveries]
    owner_acceptances = [dict(x) for x in owner_acceptances]
    chains: list[dict[str, Any]] = []
    for requirement in requirements:
        rid = str(requirement.get("requirement_id", ""))
        impl = [x for x in implementations if rid in x.get("requirement_ids", [])]
        test_items = [x for x in tests if rid in x.get("requirement_ids", [])]
        evidence_items = [x for x in evidence if x.get("requirement_id") == rid]
        delivery_items = [x for x in deliveries if rid in x.get("requirement_ids", [])]
        acceptance_items = [x for x in owner_acceptances if rid in x.get("requirement_ids", [])]
        missing: list[str] = []
        if not _has(requirement.get("source_ref")):
            missing.append("SOURCE")
        if not _has(requirement.get("owning_contract_id")):
            missing.append("OWNING_CONTRACT")
        if requirement.get("requirement_status") in {"APPROVED", "ACTIVE"} and not _has(
            requirement.get("owner_decision_ref")
        ):
            missing.append("OWNER_DECISION")
        method = requirement.get("verification_method")
        if requirement.get("verifiable", True) and not test_items and method != "NOT_APPLICABLE":
            missing.append("TEST")
        if test_items and not evidence_items:
            missing.append("EVIDENCE")
        if delivery_items and not acceptance_items:
            missing.append("OWNER_ACCEPTANCE")
        chains.append({
            "record_type": "TRACEABILITY_CHAIN",
            "requirement_id": rid,
            "source_ref": requirement.get("source_ref"),
            "source_revision": requirement.get("source_revision"),
            "owning_contract_id": requirement.get("owning_contract_id"),
            "owner_decision_ref": requirement.get("owner_decision_ref"),
            "implementation_refs": sorted(str(x.get("implementation_id")) for x in impl),
            "test_refs": sorted(str(x.get("test_id")) for x in test_items),
            "evidence_refs": sorted(str(x.get("evidence_id")) for x in evidence_items),
            "delivery_refs": sorted(str(x.get("delivery_id")) for x in delivery_items),
            "owner_acceptance_refs": sorted(str(x.get("acceptance_id")) for x in acceptance_items),
            "missing_links": missing,
            "status": "COMPLETE" if not missing else "INCOMPLETE",
        })
    return sorted(chains, key=lambda x: x["requirement_id"])


def validate_traceability_chain(
    requirements: Iterable[Mapping[str, Any]],
    implementations: Iterable[Mapping[str, Any]],
    tests: Iterable[Mapping[str, Any]],
    evidence: Iterable[Mapping[str, Any]],
    deliveries: Iterable[Mapping[str, Any]],
    owner_acceptances: Iterable[Mapping[str, Any]],
    owner_authority_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
) -> tuple[list[dict[str, Any]], list[str]]:
    requirements = [dict(x) for x in requirements]
    tests = [dict(x) for x in tests]
    evidence = [dict(x) for x in evidence]
    owner_acceptances = [dict(x) for x in owner_acceptances]
    ids = [str(x.get("requirement_id", "")) for x in requirements]
    errors: list[str] = []
    if len(ids) != len(set(ids)) or any(not x for x in ids):
        errors.append("REQUIREMENT_ID_NOT_UNIQUE_OR_MISSING")
    known = set(ids)
    chains = build_traceability_chain(
        requirements, implementations, tests, evidence, deliveries, owner_acceptances
    )
    for chain in chains:
        for missing in chain["missing_links"]:
            errors.append(f"TRACEABILITY_LINK_MISSING:{chain['requirement_id']}:{missing}")
    for test in tests:
        linked = set(test.get("requirement_ids", []))
        if not linked or not linked <= known:
            errors.append(f"ORPHAN_OR_UNMAPPED_TEST:{test.get('test_id')}")
    for item in evidence:
        if item.get("requirement_id") not in known:
            errors.append(f"ORPHAN_EVIDENCE:{item.get('evidence_id')}")
    for acceptance in owner_acceptances:
        if acceptance.get("actor") != "OWNER":
            errors.append(f"OWNER_ACCEPTANCE_ACTOR_INVALID:{acceptance.get('acceptance_id')}")
        if not _has(acceptance.get("decision_ref")):
            errors.append(f"OWNER_ACCEPTANCE_DECISION_REF_MISSING:{acceptance.get('acceptance_id')}")
        if owner_authority_verifier is None:
            errors.append(f"OWNER_ACCEPTANCE_AUTHORITY_UNVERIFIED:{acceptance.get('acceptance_id')}")
        else:
            try:
                if not owner_authority_verifier(acceptance):
                    errors.append(f"OWNER_ACCEPTANCE_AUTHORITY_UNVERIFIED:{acceptance.get('acceptance_id')}")
            except Exception:
                errors.append(f"OWNER_ACCEPTANCE_AUTHORITY_UNVERIFIED:{acceptance.get('acceptance_id')}")
    return chains, sorted(set(errors))


def validate_baseline_manifest(
    manifest: Mapping[str, Any],
    contract_index: Mapping[str, Any],
) -> list[str]:
    manifest = dict(manifest)
    try:
        expected = build_baseline_manifest(
            str(manifest["manifest_id"]),
            contract_index,
            manifest.get("unresolved_conflicts", []),
            str(manifest["dependency_graph_status"]),
            str(manifest["generated_at"]),
        )
    except (KeyError, NCGSValidationError) as exc:
        return [f"BASELINE_MANIFEST_INVALID:{exc}"]
    errors: list[str] = []
    for field in (
        "registry_snapshot_sha256", "manifest_sha256",
        "active_normative_set", "unresolved_conflicts",
    ):
        if manifest.get(field) != expected.get(field):
            errors.append(f"BASELINE_MANIFEST_MISMATCH:{field}")
    return sorted(set(errors))


def validate_ncgs_package(
    package: Mapping[str, Any],
    schema: Mapping[str, Any],
    spec_bytes_by_contract: Mapping[str, bytes] | None = None,
    artifact_bytes_by_ref: Mapping[str, bytes] | None = None,
    authority_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
    signature_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
    human_identity_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
    owner_authority_verifier: Callable[[Mapping[str, Any]], bool] | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Run the derived NCGS controls over one package; absent trust roots fail closed."""
    from jsonschema import Draft202012Validator, FormatChecker

    package = dict(package)
    spec_bytes_by_contract = spec_bytes_by_contract or {}
    artifact_bytes_by_ref = artifact_bytes_by_ref or {}
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    failures: list[str] = []
    blockers: list[str] = []

    collections = {
        "contracts": "CONTRACT",
        "requirements": "REQUIREMENT",
        "lifecycle_events": "LIFECYCLE_EVENT",
        "relationships": "RELATIONSHIP",
        "dependencies": "DEPENDENCY",
        "conflicts": "CONFLICT",
        "changes": "CHANGE",
        "deviations": "DEVIATION",
        "evidence_bundles": "EVIDENCE_BUNDLE",
        "revocations": "REVOCATION",
        "delegations": "DELEGATION",
        "human_review_attestations": "HUMAN_REVIEW_ATTESTATION",
        "ai_artifacts": "AI_ARTIFACT",
        "traceability_records": "TRACEABILITY_CHAIN",
    }
    for collection, record_type in collections.items():
        for index, record in enumerate(package.get(collection, [])):
            for error in validator.iter_errors(record):
                failures.append(
                    f"SCHEMA:{collection}[{index}]:{record_type}:{error.message}"
                )
    if package.get("baseline_manifest") is not None:
        for error in validator.iter_errors(package["baseline_manifest"]):
            failures.append(f"SCHEMA:baseline_manifest:{error.message}")

    contracts = [dict(x) for x in package.get("contracts", [])]
    requirements = [dict(x) for x in package.get("requirements", [])]
    events = [dict(x) for x in package.get("lifecycle_events", [])]
    relationships = [dict(x) for x in package.get("relationships", [])]
    dependencies = [dict(x) for x in package.get("dependencies", [])]
    event_chains: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for event in events:
        event_chains[str(event.get("contract_id"))].append(event)

    failures.extend(validate_contract_index(contracts))
    failures.extend(validate_contract_graph(
        contracts, relationships, dependencies,
        [str(x.get("requirement_id")) for x in requirements],
    ))
    for contract in contracts:
        cid = str(contract.get("contract_id"))
        revision = str(contract.get("revision"))
        spec_bytes = spec_bytes_by_contract.get(f"{cid}@{revision}")
        if spec_bytes is None:
            spec_bytes = spec_bytes_by_contract.get(cid)
        contract_errors = validate_contract_record(
            contract, spec_bytes, event_chains.get(cid, []), authority_verifier
        )
        for item in contract_errors:
            authority_projection_block = (
                item == "LIFECYCLE_STATE_PROJECTION_MISMATCH"
                and authority_verifier is None
                and bool(event_chains.get(cid))
            )
            if "UNAVAILABLE" in item or "UNVERIFIED" in item or "BYTES_UNAVAILABLE" in item or authority_projection_block:
                blockers.append(f"CONTRACT:{cid}:{item}")
            else:
                failures.append(f"CONTRACT:{cid}:{item}")

    conflict_errors = validate_conflict_records(
        package.get("conflicts", []), owner_authority_verifier
    )
    for item in conflict_errors:
        if "VERIFIER_UNAVAILABLE" in item or "UNVERIFIED" in item:
            blockers.append("CONFLICT:" + item)
        else:
            failures.append("CONFLICT:" + item)

    for change in package.get("changes", []):
        change_errors = validate_change_record(
            change, relationships, dependencies, owner_authority_verifier
        )
        for item in change_errors:
            if "VERIFIER_UNAVAILABLE" in item or "UNVERIFIED" in item:
                blockers.append("CHANGE:" + item)
            else:
                failures.append("CHANGE:" + item)

    for deviation in package.get("deviations", []):
        deviation_errors = validate_deviation_record(
            deviation, owner_authority_verifier, now
        )
        for item in deviation_errors:
            if "VERIFIER_UNAVAILABLE" in item or "UNVERIFIED" in item:
                blockers.append("DEVIATION:" + item)
            else:
                failures.append("DEVIATION:" + item)

    requirement_by_id = {str(x.get("requirement_id")): x for x in requirements}
    contract_by_id_revision = {
        (str(x.get("contract_id")), str(x.get("revision"))): x for x in contracts
    }
    evidence_records = [dict(x) for x in package.get("evidence_bundles", [])]
    for evidence in evidence_records:
        rid = str(evidence.get("requirement_id"))
        requirement = requirement_by_id.get(rid)
        cid = str(evidence.get("contract_id"))
        revision = str(evidence.get("contract_revision"))
        contract = contract_by_id_revision.get((cid, revision))
        if requirement is None:
            failures.append(f"EVIDENCE_REQUIREMENT_NOT_FOUND:{evidence.get('evidence_id')}")
            continue
        if contract is None:
            failures.append(f"EVIDENCE_CONTRACT_REVISION_NOT_FOUND:{evidence.get('evidence_id')}")
            continue
        if requirement.get("owning_contract_id") != cid:
            failures.append(f"EVIDENCE_OWNING_CONTRACT_MISMATCH:{evidence.get('evidence_id')}")
        binding = {
            "contract_id": cid,
            "contract_revision": revision,
            "spec_hash": contract.get("spec_hash"),
            "requirement_id": rid,
        }
        for item in validate_evidence_bundle(evidence, binding, artifact_bytes_by_ref):
            if "BYTES_UNAVAILABLE" in item:
                blockers.append("EVIDENCE:" + item)
            else:
                failures.append("EVIDENCE:" + item)

    revocation_projection = apply_evidence_revocations(
        evidence_records, package.get("revocations", []), now
    )
    for item in revocation_projection["errors"]:
        failures.append("REVOCATION:" + item)

    for delegation in package.get("delegations", []):
        scopes = delegation.get("scope", [])
        capabilities = delegation.get("allowed_capabilities", [])
        if not scopes or not capabilities:
            failures.append(f"DELEGATION_SCOPE_OR_CAPABILITY_EMPTY:{delegation.get('delegation_id')}")
            continue
        delegation_errors = validate_delegation(
            delegation, scopes[0], capabilities[0], signature_verifier, now
        )
        for item in delegation_errors:
            if "VERIFIER_UNAVAILABLE" in item or "UNVERIFIED" in item:
                blockers.append("DELEGATION:" + item)
            else:
                failures.append("DELEGATION:" + item)

    attestations = {
        str(x.get("attestation_id", x.get("reviewer_id", index))): dict(x)
        for index, x in enumerate(package.get("human_review_attestations", []))
    }
    for ai in package.get("ai_artifacts", []):
        attestation = attestations.get(str(ai.get("human_review_attestation_ref")))
        binding = {
            "contract_id": ai.get("contract_id"),
            "revision": ai.get("revision"),
            "spec_hash": ai.get("spec_hash"),
        }
        ai_errors = validate_ai_artifact(
            ai.get("provenance", {}), attestation, binding, True, human_identity_verifier
        )
        for item in ai_errors:
            if "VERIFIER_UNAVAILABLE" in item or "UNVERIFIED" in item or "MISSING" in item:
                blockers.append("AI_ARTIFACT:" + item)
            else:
                failures.append("AI_ARTIFACT:" + item)

    chains, traceability_errors = validate_traceability_chain(
        requirements,
        package.get("implementations", []),
        package.get("tests", []),
        evidence_records,
        package.get("deliveries", []),
        package.get("owner_acceptances", []),
        owner_authority_verifier,
    )
    for item in traceability_errors:
        if "AUTHORITY_UNVERIFIED" in item or "VERIFIER_UNAVAILABLE" in item:
            blockers.append("TRACEABILITY:" + item)
        else:
            failures.append("TRACEABILITY:" + item)

    contract_index = build_contract_index(contracts, event_chains, authority_verifier)
    if package.get("baseline_manifest") is not None:
        for item in validate_baseline_manifest(package["baseline_manifest"], contract_index):
            failures.append("BASELINE:" + item)

    failures = sorted(set(failures))
    blockers = sorted(set(blockers))
    status = "FAIL" if failures else "BLOCKED" if blockers else "PASS"
    return {
        "status": status,
        "failures": failures,
        "blockers": blockers,
        "contract_index": contract_index,
        "traceability_chains": chains,
        "evidence_revocation_projection": revocation_projection,
        "authority_verification_available": authority_verifier is not None,
        "signature_verification_available": signature_verifier is not None,
        "human_identity_verification_available": human_identity_verifier is not None,
        "owner_authority_verification_available": owner_authority_verifier is not None,
    }
