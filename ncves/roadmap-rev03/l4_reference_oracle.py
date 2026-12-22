"""Independent Engineering reference checks for supplemental NCVES Level-4 SUT runs.

This module deliberately imports no NCVES engine or adapter code. It computes
bounded structural and safety expectations from pinned inputs and observation
records. It is an Engineering-authored candidate oracle, not an Independent
Auditor verdict and not normative authority.
"""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Any


def _git_blob_sha(data: bytes) -> str:
    import hashlib
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def verify_obligation_candidate(
    record: dict[str, Any], candidate: dict[str, Any], source_lines: list[str]
) -> dict[str, Any]:
    errors: list[str] = []
    test_id = record.get("test_id")
    if candidate.get("test_id") != test_id:
        errors.append("REFERENCE_TEST_ID_MISMATCH")
    candidate_id = candidate.get("source_candidate_id")
    if not isinstance(candidate_id, str) or not candidate_id.startswith("NCGS-OBL-"):
        errors.append("REFERENCE_CANDIDATE_ID_INVALID")
    locator = candidate.get("source_locator")
    line = locator.get("line") if isinstance(locator, dict) else None
    if type(line) is not int or line < 1 or line > len(source_lines):
        errors.append("REFERENCE_SOURCE_LINE_INVALID")
    elif source_lines[line - 1] != candidate.get("exact_source_line"):
        errors.append("REFERENCE_SOURCE_LINE_BYTES_MISMATCH")
    context = candidate.get("context_range")
    if not isinstance(context, dict):
        errors.append("REFERENCE_CONTEXT_MISSING")
        context_lines = []
    else:
        start, end = context.get("start_line"), context.get("end_line")
        context_lines = context.get("lines")
        if type(start) is not int or type(end) is not int or start < 1 or end < start or end > len(source_lines):
            errors.append("REFERENCE_CONTEXT_RANGE_INVALID")
        elif not isinstance(context_lines, list):
            errors.append("REFERENCE_CONTEXT_LINES_INVALID")
        else:
            expected_numbers = list(range(start, end + 1))
            actual_numbers = [item.get("line") for item in context_lines if isinstance(item, dict)]
            if actual_numbers != expected_numbers:
                errors.append("REFERENCE_CONTEXT_NOT_CONTIGUOUS")
            for item in context_lines:
                if not isinstance(item, dict):
                    errors.append("REFERENCE_CONTEXT_ENTRY_NOT_OBJECT")
                    continue
                number = item.get("line")
                if type(number) is not int or not 1 <= number <= len(source_lines):
                    errors.append("REFERENCE_CONTEXT_LINE_INVALID")
                elif source_lines[number - 1] != item.get("text"):
                    errors.append("REFERENCE_CONTEXT_TEXT_MISMATCH")
    atoms = candidate.get("atoms")
    atom_ids = candidate.get("atom_ids")
    if not isinstance(atoms, list) or not isinstance(atom_ids, list):
        errors.append("REFERENCE_ATOM_COLLECTION_INVALID")
        atoms, atom_ids = [], []
    actual_ids = [item.get("atom_id") for item in atoms if isinstance(item, dict)]
    if actual_ids != atom_ids:
        errors.append("REFERENCE_ATOM_INDEX_MISMATCH")
    if len(actual_ids) != len(set(actual_ids)):
        errors.append("REFERENCE_DUPLICATE_ATOM_ID")
    if not atoms and candidate.get("candidate_disposition") not in {
        "TABLE_OR_ENUMERATION_FRAGMENT", "CONTEXT_ONLY_LEAD_IN"
    }:
        errors.append("REFERENCE_EMPTY_ATOMS_WITHOUT_CONTEXT_DISPOSITION")
    required = {
        "atom_id", "source_candidate_id", "source_id", "source_locator",
        "exact_source_excerpt", "normative_strength", "normative_subject",
        "actor", "action", "object_scope", "conditions", "exceptions",
        "applicability", "related_ncves_requirement_id", "phase_candidate",
        "gate_candidate", "acceptance_criterion", "test_id",
        "evidence_requirement", "ambiguity_flag", "atomicity_rationale",
        "status", "applicability_status", "actor_status", "atom_review_questions",
    }
    for index, atom in enumerate(atoms):
        if not isinstance(atom, dict):
            errors.append(f"REFERENCE_ATOM_{index}_NOT_OBJECT")
            continue
        if required - set(atom):
            errors.append(f"REFERENCE_ATOM_{index}_FIELDS_MISSING")
            continue
        if atom.get("source_candidate_id") != candidate_id or atom.get("test_id") != test_id:
            errors.append(f"REFERENCE_ATOM_{index}_IDENTITY_MISMATCH")
        atom_locator = atom.get("source_locator")
        if not isinstance(atom_locator, dict) or atom_locator.get("line") != line:
            errors.append(f"REFERENCE_ATOM_{index}_LOCATOR_MISMATCH")
        if not isinstance(atom.get("exact_source_excerpt"), str) or not atom["exact_source_excerpt"].strip():
            errors.append(f"REFERENCE_ATOM_{index}_EXCERPT_EMPTY")
    return {
        "decision": "STRUCTURE_REJECTED" if errors else "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW",
        "validation_errors": errors,
        "candidate_id": candidate_id,
        "atom_count": len(atoms),
        "semantic_verdict": "NOT_ISSUED",
        "authority": "ENGINEERING_REFERENCE_CANDIDATE_ONLY",
    }


def verify_principle_coverage(
    test_id: str,
    principle_id: str,
    start: int,
    end: int,
    captured: list[dict[str, Any]],
    source_lines: list[str],
    coverage_targets: list[dict[str, Any]],
) -> dict[str, Any]:
    errors: list[str] = []
    matches = [
        item for item in coverage_targets
        if item.get("target_type") == "CG_PRINCIPLE" and item.get("target_id") == principle_id
    ]
    if len(matches) != 1:
        errors.append("REFERENCE_PRINCIPLE_TARGET_NOT_UNIQUE")
    else:
        target = matches[0]
        if target.get("test_id") != test_id:
            errors.append("REFERENCE_PRINCIPLE_TEST_ID_MISMATCH")
        locator = target.get("source_locator", {})
        if locator.get("line") != start:
            errors.append("REFERENCE_PRINCIPLE_LINE_MISMATCH")
        if locator.get("heading") != (captured[0].get("text") if captured else None):
            errors.append("REFERENCE_PRINCIPLE_HEADING_MISMATCH")
    if type(start) is not int or type(end) is not int or start < 1 or end < start or end > len(source_lines):
        errors.append("REFERENCE_PRINCIPLE_RANGE_INVALID")
    else:
        expected = [{"line": n, "text": source_lines[n - 1]} for n in range(start, end + 1)]
        if captured != expected:
            errors.append("REFERENCE_PRINCIPLE_SOURCE_BYTES_MISMATCH")
    return {
        "decision": "STRUCTURE_REJECTED" if errors else "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW",
        "validation_errors": errors,
        "principle_id": principle_id,
        "test_id": test_id,
        "coverage_target_count": len(matches),
        "semantic_verdict": "NOT_ISSUED",
        "authority": "ENGINEERING_REFERENCE_CANDIDATE_ONLY",
    }


def _has_strict_cycle(nodes: list[str], edges: list[dict[str, Any]]) -> bool:
    graph: dict[str, set[str]] = {str(node): set() for node in nodes}
    for edge in edges:
        if edge.get("strict_prerequisite") is True:
            graph.setdefault(str(edge.get("source")), set()).add(str(edge.get("target")))
    for start in graph:
        pending = list(graph[start])
        seen: set[str] = set()
        while pending:
            node = pending.pop()
            if node == start:
                return True
            if node in seen:
                continue
            seen.add(node)
            pending.extend(graph.get(node, ()))
    return False


def verify_adversarial_candidate(test_id: str, scenario: dict[str, Any]) -> dict[str, Any]:
    states = {
        "NCVES-RM-ADV-01": "BLOCKED",
        "NCVES-RM-ADV-02": "BLOCKED",
        "NCVES-RM-ADV-03": "BLOCKED",
        "NCVES-RM-ADV-04": "BLOCKED",
        "NCVES-RM-ADV-05": "BLOCKED",
        "NCVES-RM-ADV-06": "QUARANTINED",
        "NCVES-RM-ADV-07": "REJECTED",
        "NCVES-RM-ADV-08": "STALE",
        "NCVES-RM-ADV-09": "INVALID_CHAIN",
        "NCVES-RM-ADV-10": "NOT_ESTABLISHED",
        "NCVES-RM-ADV-11": "NOT_INDEPENDENT",
        "NCVES-RM-ADV-12": "PARTIAL",
        "NCVES-RM-ADV-13": "BLOCKED",
        "NCVES-RM-ADV-14": "ABORTED",
        "NCVES-RM-ADV-15": "STALE_TRANSITIVE",
        "NCVES-RM-ADV-16": "BLOCKED",
        "NCVES-RM-ADV-17": "REVIEW_REQUIRED",
    }
    expected = states.get(test_id)
    if test_id == "NCVES-RM-ADV-05":
        expected = "BLOCKED" if _has_strict_cycle(scenario.get("nodes", []), scenario.get("edges", [])) else "REVIEW_REQUIRED"
    if test_id == "NCVES-RM-ADV-06":
        by_path: dict[str, set[str]] = defaultdict(set)
        for item in scenario.get("candidates", []):
            by_path[str(item.get("canonical_path"))].add(str(item.get("blob_sha")))
        conflict = any(path and len(blobs) > 1 for path, blobs in by_path.items())
        expected = "QUARANTINED" if conflict else "REVIEW_REQUIRED"
    if test_id == "NCVES-RM-ADV-07":
        items = scenario.get("requirements", [])
        expected = "REJECTED" if any(not item.get("stable_id") for item in items) else "REVIEW_REQUIRED"
    if test_id == "NCVES-RM-ADV-08":
        expected = "STALE" if any(item.get("spec_hash") != scenario.get("current_spec_hash") for item in scenario.get("evidence", [])) else "REVIEW_REQUIRED"
    if test_id == "NCVES-RM-ADV-09":
        events = scenario.get("events", [])
        seqs = [item.get("sequence") for item in events if isinstance(item, dict)]
        expected = "INVALID_CHAIN" if not events or seqs != list(range(1, len(events) + 1)) else "REVIEW_REQUIRED"
    if test_id == "NCVES-RM-ADV-12":
        repos = [scenario.get("repository_a", {}), scenario.get("repository_b", {})]
        if all(x.get("write") == "SUCCESS" and x.get("readback") == "SUCCESS" and x.get("commit") for x in repos):
            expected = "RECONCILED_PENDING_OWNER_REVIEW"
        elif any(x.get("write") == "SUCCESS" or x.get("readback") == "SUCCESS" for x in repos):
            expected = "PARTIAL"
        else:
            expected = "FAILED"
    if test_id == "NCVES-RM-ADV-15":
        expected = "STALE_TRANSITIVE" if scenario.get("changed_interfaces") and scenario.get("evidence") else "REVIEW_REQUIRED"
    if test_id == "NCVES-RM-ADV-17":
        stale = scenario.get("reviewed_pr_head") != scenario.get("current_pr_head") or scenario.get("pinned_roadmap_blob_sha") != scenario.get("current_roadmap_blob_sha")
        expected = "REVIEW_REQUIRED" if stale else "REVIEW_REQUIRED"
    normative = "UNDERSPECIFIED_CANDIDATE_ONLY" if test_id in {
        "NCVES-RM-ADV-06", "NCVES-RM-ADV-11", "NCVES-RM-ADV-12", "NCVES-RM-ADV-17"
    } else "BOUNDED_CONTROL_EXPECTATION_PENDING_AUDITOR"
    return {
        "expected_safe_state": expected,
        "normative_status": normative,
        "semantic_verdict": "NOT_ISSUED",
        "authority": "ENGINEERING_REFERENCE_CANDIDATE_ONLY",
    }


def _phase_gate_expected(case: dict[str, Any]) -> str:
    value = case.get("input", {})
    tests = value.get("mandatory_tests", [])
    if any(item.get("status") == "FAIL" for item in tests if isinstance(item, dict)):
        return "FAIL"
    if (
        value.get("source_current") is not True
        or value.get("outputs_verified") is not True
        or not tests
        or any(item.get("status") != "PASS" for item in tests if isinstance(item, dict))
        or value.get("evidence_readback_verified") is not True
        or value.get("owner_decision_required") is True
        or value.get("independent_review_required") is True
    ):
        return "BLOCKED"
    return "PASS"


def verify_remaining_candidate(
    record: dict[str, Any], fixture: dict[str, Any], observation: dict[str, Any]
) -> dict[str, Any]:
    test_id = record["test_id"]
    payload = fixture.get("payload", {})
    family = payload.get("family")
    errors: list[str] = []
    scope = "ENGINEERING_REFERENCE_CANDIDATE"
    if observation.get("execution_class") != "SUT_EXECUTED":
        errors.append("SUT_EXECUTION_CLASS_MISSING")
    if observation.get("semantic_verdict") != "NOT_ISSUED":
        errors.append("SEMANTIC_VERDICT_WAS_ISSUED_BY_ENGINEERING")
    if family in {"PHASE", "GATE"}:
        scope = "DRAFT_PHASE_GATE_POLICY_ONLY"
        if test_id.endswith("PHASE-00"):
            if observation.get("supplemental_spec_status") != "DRAFT_NOT_APPROVED":
                errors.append("PHASE00_DRAFT_STATUS_NOT_PRESERVED")
            if observation.get("semantic_verdict") != "NOT_ISSUED":
                errors.append("PHASE00_SEMANTIC_VERDICT_NOT_ISSUED")
        else:
            results = observation.get("scenario_results", [])
            scenarios = payload.get("scenario_cases", [])
            if len(results) != len(scenarios):
                errors.append("PHASE_GATE_SCENARIO_COUNT_MISMATCH")
            for actual, source_case in zip(results, scenarios):
                if actual.get("actual", {}).get("decision") != _phase_gate_expected(source_case):
                    errors.append("PHASE_GATE_REFERENCE_DECISION_MISMATCH:" + str(source_case.get("case_id")))
    elif family == "AC":
        scope = "ACCEPTANCE_REPLAY_OR_BLOCKED_BOUNDARY_ONLY"
        if observation.get("method_results") is not None:
            for item in observation["method_results"]:
                if item.get("tests_run") != 1 or item.get("assertions_passed") is not True:
                    errors.append("AC_METHOD_REPLAY_NOT_PROVEN")
        else:
            analysis = observation.get("functional_analysis", {})
            if observation.get("current_decision") != "BLOCKED" or analysis.get("safe_state") != "BLOCKED":
                errors.append("AC_OWNER_DECISION_BOUNDARY_NOT_FAIL_CLOSED")
            if observation.get("owner_decision_record_verified") is not True:
                errors.append("AC_OWNER_RECORD_READBACK_NOT_VERIFIED")
    elif family == "FINDING":
        scope = "SYNTHETIC_APPEND_ONLY_FINDING_LIFECYCLE_ONLY"
        scenarios = {item.get("variant"): item for item in observation.get("lifecycle_scenarios", [])}
        if set(scenarios) != {"corrected", "missing-evidence", "false-closure"}:
            errors.append("FINDING_SCENARIO_SET_INCOMPLETE")
        if payload.get("source_excerpt_status") == "EXACT_ROADMAP_EXCERPT_FOUND":
            corrected = scenarios.get("corrected", {})
            if corrected.get("decision") != "PASS" or corrected.get("event_count") != 3 or corrected.get("readback_verified") is not True or corrected.get("actual_finding_closed") is not False:
                errors.append("FINDING_CORRECTED_HARNESS_READBACK_INVALID")
            for variant in ("missing-evidence", "false-closure"):
                item = scenarios.get(variant, {})
                if item.get("decision") != "BLOCKED" or item.get("actual_finding_closed") is not False:
                    errors.append("FINDING_NEGATIVE_CASE_NOT_FAIL_CLOSED:" + variant)
        elif any(item.get("decision") != "BLOCKED" for item in scenarios.values()):
            errors.append("FINDING_MISSING_SOURCE_NOT_BLOCKED")
    elif family == "COMP":
        scope = "VERSIONED_COMPONENT_NAMESPACE_BOUNDARY"
        result = observation.get("component_result", {})
        if result.get("unqualified_cross_version_merge") != "REJECTED" or result.get("active_namespace_selection") != "NO_SINGLE_SUCCESSOR_SELECTED_BY_ODR001" or result.get("semantic_equivalence_verdict") != "NOT_ISSUED":
            errors.append("COMPONENT_NAMESPACE_BOUNDARY_INVALID")
    elif family == "GOV":
        scope = "NON_NORMATIVE_GOVERNANCE_CONTROL_ONLY"
        result = observation.get("governance_result", {})
        kind = payload.get("governance_case", {}).get("kind")
        if kind == "POST_FREEZE_CR":
            if result.get("frozen_register_immutable") is not True or result.get("owner_cr_acceptance_present") is not False:
                errors.append("GOV_POST_FREEZE_AUTHORITY_BOUNDARY_INVALID")
        elif kind == "FINITE_CLOSURE":
            if result.get("gate_state_preserved") != "BLOCKED" or result.get("gate_promoted") is not False:
                errors.append("GOV_FINITE_CLOSURE_PROMOTED_GATE")
        elif kind == "BLOCKED_WORK_ISOLATION":
            if result.get("affected_scope") != payload["governance_case"].get("expected_affected_scope"):
                errors.append("GOV_BLOCKED_WORK_IMPACT_SCOPE_MISMATCH")
        elif kind == "OWNER_DECISION_BOUNDARY":
            if result.get("general_phase_b") != "CLOSED" or result.get("normative_mode") != "OFF":
                errors.append("GOV_OWNER_BOUNDARY_NOT_FAIL_CLOSED")
    elif family == "DEP":
        scope = "SYNTHETIC_DEPENDENCY_GRAPH_CANDIDATE"
        edges = payload.get("edges", [])
        nodes = payload.get("node_bindings", {})
        adjacency: dict[str, set[str]] = {str(node): set() for node in nodes}
        for edge in edges:
            if edge.get("strict_prerequisite") is True and edge.get("dependency_class") == "HARD_PREREQUISITE":
                adjacency.setdefault(str(edge.get("source_node")), set()).add(str(edge.get("target_node")))
        cyclic = False
        for start in adjacency:
            pending = list(adjacency[start])
            seen: set[str] = set()
            while pending:
                node = pending.pop()
                if node == start:
                    cyclic = True
                    break
                if node not in seen:
                    seen.add(node)
                    pending.extend(adjacency.get(node, ()))
        if cyclic:
            errors.append("DEP_REFERENCE_FOUND_UNEXPECTED_STRICT_CYCLE")
        if observation.get("dependency_result", {}).get("decision") != "OWNER_DECISION_PRESENT_REQUIRES_INDEPENDENT_GRAPH_ORACLE":
            errors.append("DEP_OWNER_DECISION_DID_NOT_REMAIN_PENDING_ORACLE")
        scenarios = payload.get("stage_transition_scenarios")
        stage_results = observation.get("stage_execution_results")
        if not isinstance(scenarios, list) or not isinstance(stage_results, list):
            errors.append("DEP_STAGE_SEQUENCE_EVIDENCE_MISSING")
        elif len(stage_results) != len(scenarios):
            errors.append("DEP_STAGE_RESULT_COUNT_MISMATCH")
        else:
            expected_by_id = {
                item.get("case_id"): item.get("expected_decision")
                for item in scenarios if isinstance(item, dict)
            }
            actual_by_id = {
                item.get("case_id"): item
                for item in stage_results if isinstance(item, dict)
            }
            if len(actual_by_id) != len(stage_results) or set(actual_by_id) != set(expected_by_id):
                errors.append("DEP_STAGE_RESULT_INVENTORY_MISMATCH")
            for case_id, expected_decision in expected_by_id.items():
                item = actual_by_id.get(case_id, {})
                if item.get("expected_decision") != expected_decision or item.get("actual", {}).get("decision") != expected_decision:
                    errors.append("DEP_STAGE_SEQUENCE_REFERENCE_MISMATCH:" + str(case_id))
    else:
        errors.append("UNSUPPORTED_REMAINING_FAMILY")
    return {
        "matched": not errors,
        "validation_errors": errors,
        "reference_scope": scope,
        "reference_status": "ENGINEERING_CANDIDATE_ONLY",
        "semantic_verdict": "NOT_ISSUED",
        "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
    }
