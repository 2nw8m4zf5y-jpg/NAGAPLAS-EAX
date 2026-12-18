"""Deterministic NCVES execution helpers for NCGS source analysis.

These functions validate provenance and atomization structure. They deliberately
leave semantic interpretation, applicability, and independent verdicts to the
Independent Auditor.
"""
from __future__ import annotations

from typing import Any

_ALLOWED_DISPOSITIONS = {
    "ATOMIC_REQUIREMENT",
    "COMPOUND_REQUIREMENT_SPLIT",
    "TABLE_OR_ENUMERATION_FRAGMENT",
    "CONTEXT_ONLY_LEAD_IN",
    "AMBIGUOUS_REVIEW_REQUIRED",
}
_ALLOWED_CANDIDATE_STATUSES = {
    "ENGINEERING_ATOMIZED_PENDING_INDEPENDENT_AUDIT",
    "CONTEXT_DISPOSITION_PENDING_AUDITOR_REVIEW",
    "AMBIGUOUS_REVIEW_REQUIRED_PENDING_AUDITOR",
}
_REQUIRED_ATOM_FIELDS = {
    "atom_id", "source_candidate_id", "source_id", "source_locator",
    "exact_source_excerpt", "normative_strength", "normative_subject",
    "actor", "action", "object_scope", "conditions", "exceptions",
    "applicability", "related_ncves_requirement_id", "phase_candidate",
    "gate_candidate", "acceptance_criterion", "test_id",
    "evidence_requirement", "ambiguity_flag", "atomicity_rationale",
    "status", "applicability_status", "actor_status", "atom_review_questions",
}


def analyze_obligation_candidate(
    record: dict[str, Any],
    candidate: dict[str, Any],
    source_lines: list[str],
) -> dict[str, Any]:
    """Execute deterministic integrity checks without issuing a semantic verdict."""
    errors: list[str] = []
    test_id = record.get("test_id")
    locator = candidate.get("source_locator")
    if not isinstance(test_id, str) or candidate.get("test_id") != test_id:
        errors.append("TEST_ID_BINDING_MISMATCH")
    candidate_id = candidate.get("source_candidate_id")
    if not isinstance(candidate_id, str) or not candidate_id.startswith("NCGS-OBL-"):
        errors.append("SOURCE_CANDIDATE_ID_INVALID")
    if candidate.get("candidate_disposition") not in _ALLOWED_DISPOSITIONS:
        errors.append("CANDIDATE_DISPOSITION_INVALID")
    if candidate.get("status") not in _ALLOWED_CANDIDATE_STATUSES:
        errors.append("CANDIDATE_STATUS_INVALID")
    if not isinstance(locator, dict):
        errors.append("SOURCE_LOCATOR_MISSING")
        line_number = None
    else:
        line_number = locator.get("line")
        if not isinstance(line_number, int) or not 1 <= line_number <= len(source_lines):
            errors.append("SOURCE_LOCATOR_LINE_INVALID")
        elif source_lines[line_number - 1] != candidate.get("exact_source_line"):
            errors.append("SOURCE_LOCATOR_LINE_CONTENT_MISMATCH")

    context = candidate.get("context_range")
    if not isinstance(context, dict):
        errors.append("CONTEXT_RANGE_MISSING")
        context_lines: list[Any] = []
    else:
        start, end = context.get("start_line"), context.get("end_line")
        context_lines = context.get("lines", [])
        if (
            not isinstance(start, int) or not isinstance(end, int)
            or start < 1 or end < start or end > len(source_lines)
            or not isinstance(context_lines, list)
        ):
            errors.append("CONTEXT_RANGE_INVALID")
        else:
            expected_numbers = list(range(start, end + 1))
            actual_numbers = [item.get("line") for item in context_lines if isinstance(item, dict)]
            if actual_numbers != expected_numbers:
                errors.append("CONTEXT_RANGE_NOT_CONTIGUOUS")
            for item in context_lines:
                if not isinstance(item, dict):
                    errors.append("CONTEXT_LINE_NOT_OBJECT")
                    continue
                number = item.get("line")
                if not isinstance(number, int) or not 1 <= number <= len(source_lines):
                    errors.append("CONTEXT_LINE_NUMBER_INVALID")
                elif source_lines[number - 1] != item.get("text"):
                    errors.append("CONTEXT_LINE_CONTENT_MISMATCH")

    atoms = candidate.get("atoms")
    atom_ids = candidate.get("atom_ids")
    if not isinstance(atoms, list) or not isinstance(atom_ids, list):
        errors.append("ATOM_COLLECTION_INVALID")
        atoms, atom_ids = [], []
    actual_ids = [atom.get("atom_id") for atom in atoms if isinstance(atom, dict)]
    if actual_ids != atom_ids:
        errors.append("ATOM_ID_INDEX_MISMATCH")
    if len(actual_ids) != len(set(actual_ids)):
        errors.append("DUPLICATE_ATOM_ID")
    if not atoms and candidate.get("candidate_disposition") not in {
        "TABLE_OR_ENUMERATION_FRAGMENT", "CONTEXT_ONLY_LEAD_IN"
    }:
        errors.append("EMPTY_ATOMS_WITHOUT_CONTEXT_DISPOSITION")

    unresolved_questions = 0
    for index, atom in enumerate(atoms):
        if not isinstance(atom, dict):
            errors.append(f"ATOM_{index}_NOT_OBJECT")
            continue
        missing = sorted(_REQUIRED_ATOM_FIELDS - set(atom))
        if missing:
            errors.append(f"ATOM_{index}_MISSING_FIELDS:{','.join(missing)}")
            continue
        if atom.get("source_candidate_id") != candidate_id:
            errors.append(f"ATOM_{index}_CANDIDATE_BINDING_MISMATCH")
        if atom.get("test_id") != test_id:
            errors.append(f"ATOM_{index}_TEST_BINDING_MISMATCH")
        atom_locator = atom.get("source_locator")
        if not isinstance(atom_locator, dict) or atom_locator.get("line") != line_number:
            errors.append(f"ATOM_{index}_SOURCE_LOCATOR_MISMATCH")
        if not isinstance(atom.get("exact_source_excerpt"), str) or not atom["exact_source_excerpt"].strip():
            errors.append(f"ATOM_{index}_SOURCE_EXCERPT_EMPTY")
        for field in ("normative_subject", "actor", "action", "object_scope", "applicability", "acceptance_criterion"):
            if not isinstance(atom.get(field), str) or not atom[field].strip():
                errors.append(f"ATOM_{index}_{field.upper()}_EMPTY")
        for field in ("conditions", "exceptions", "evidence_requirement", "atom_review_questions"):
            if not isinstance(atom.get(field), list):
                errors.append(f"ATOM_{index}_{field.upper()}_NOT_LIST")
        if atom.get("applicability_status") == "PENDING_INDEPENDENT_CONTEXT_REVIEW":
            unresolved_questions += len(atom.get("atom_review_questions", []))
        if atom.get("actor_status") == "ACTOR_NOT_EXPLICIT_IN_CANDIDATE" and atom.get("actor") != "UNSPECIFIED_IN_SOURCE":
            errors.append(f"ATOM_{index}_ACTOR_STATUS_CONTRADICTION")

    if candidate.get("ambiguity_flag") is True:
        unresolved_questions += 1
    return {
        "analysis_id": "NCVES-NCGS-OBLIGATION-STRUCTURAL-ANALYSIS",
        "decision": "STRUCTURE_REJECTED" if errors else "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW",
        "validation_errors": errors,
        "candidate_id": candidate_id,
        "atom_count": len(atoms),
        "context_line_count": len(context_lines),
        "unresolved_review_question_count": unresolved_questions,
        "semantic_verdict": "NOT_ISSUED",
        "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
    }


def analyze_principle_coverage(
    test_id: str,
    principle_id: str,
    line_start: int,
    line_end: int,
    source_lines: list[dict[str, Any]],
    coverage_targets: list[dict[str, Any]],
) -> dict[str, Any]:
    """Check exact CG-principle identity and source coverage mapping."""
    errors: list[str] = []
    matches = [
        item for item in coverage_targets
        if item.get("target_type") == "CG_PRINCIPLE"
        and item.get("target_id") == principle_id
    ]
    if len(matches) != 1:
        errors.append("PRINCIPLE_COVERAGE_TARGET_MISSING_OR_DUPLICATED")
    else:
        target = matches[0]
        if target.get("test_id") != test_id:
            errors.append("PRINCIPLE_TEST_ID_BINDING_MISMATCH")
        locator = target.get("source_locator", {})
        if locator.get("line") != line_start:
            errors.append("PRINCIPLE_SOURCE_LINE_BINDING_MISMATCH")
        if locator.get("heading") != (source_lines[0].get("text") if source_lines else None):
            errors.append("PRINCIPLE_HEADING_BINDING_MISMATCH")
    if not isinstance(line_start, int) or not isinstance(line_end, int) or line_start < 1 or line_end < line_start:
        errors.append("PRINCIPLE_LINE_RANGE_INVALID")
    if len(source_lines) != line_end - line_start + 1:
        errors.append("PRINCIPLE_SOURCE_RANGE_LENGTH_MISMATCH")
    return {
        "analysis_id": "NCVES-NCGS-PRINCIPLE-COVERAGE-ANALYSIS",
        "decision": "STRUCTURE_REJECTED" if errors else "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW",
        "validation_errors": errors,
        "principle_id": principle_id,
        "test_id": test_id,
        "source_line_start": line_start,
        "source_line_end": line_end,
        "coverage_target_count": len(matches),
        "semantic_verdict": "NOT_ISSUED",
        "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
    }


def evaluate_blocked_acceptance_boundary(
    test_id: str,
    requirement_id: str,
    blocker: dict[str, Any],
    owner_decision_text: str,
    owner_decision_blob_sha: str,
) -> dict[str, Any]:
    """Bind ODR003 decisions to AC-018/022 while keeping technical gates fail-closed."""
    expected = {
        "NCVES-RM-AC-018": (
            "NCGS-AC-018",
            "NCVES-AC018-OWNER-INTERPRETATION-001",
            "initial-approved-set baseline manifest is generated",
        ),
        "NCVES-RM-AC-022": (
            "NCGS-AC-022",
            "NCVES-AC022-OWNER-PILOT-SELECTION-001",
            "two representative pilot contract revisions selected for AC-022 research validation are",
        ),
    }
    errors: list[str] = []
    binding = expected.get(test_id)
    if binding is None:
        errors.append("ACCEPTANCE_BOUNDARY_TEST_ID_UNSUPPORTED")
    else:
        expected_requirement, expected_decision, anchor = binding
        if requirement_id != expected_requirement:
            errors.append("ACCEPTANCE_REQUIREMENT_BINDING_MISMATCH")
        if blocker.get("owner_decision_id") != expected_decision:
            errors.append("ACCEPTANCE_OWNER_DECISION_BINDING_MISMATCH")
        if anchor.lower() not in owner_decision_text.lower():
            errors.append("ACCEPTANCE_OWNER_DECISION_SOURCE_ANCHOR_MISSING")
        if blocker.get("owner_decision_status") != "ACCEPTED":
            errors.append("ACCEPTANCE_OWNER_DECISION_NOT_ACCEPTED")
        if blocker.get("technical_gate_status") != "BLOCKED":
            errors.append("ACCEPTANCE_TECHNICAL_GATE_NOT_FAIL_CLOSED")
    if not isinstance(owner_decision_blob_sha, str) or len(owner_decision_blob_sha) != 40 or any(char not in "0123456789abcdef" for char in owner_decision_blob_sha):
        errors.append("ACCEPTANCE_OWNER_DECISION_BLOB_SHA_INVALID")
    if blocker.get("owner_decision_record_blob_sha") != owner_decision_blob_sha:
        errors.append("ACCEPTANCE_OWNER_DECISION_BLOB_BINDING_MISMATCH")
    if not isinstance(blocker.get("reason"), str) or not blocker["reason"].strip():
        errors.append("ACCEPTANCE_BLOCKED_REASON_MISSING")
    if not isinstance(blocker.get("authority_required"), str) or not blocker["authority_required"].strip():
        errors.append("ACCEPTANCE_AUTHORITY_REFERENCE_MISSING")
    return {
        "analysis_id": "NCVES-ACCEPTANCE-AUTHORITY-BOUNDARY",
        "decision": "STRUCTURE_REJECTED" if errors else "OWNER_DECISION_ACCEPTED_TECHNICAL_VALIDATION_PENDING",
        "safe_state": "BLOCKED",
        "validation_errors": errors,
        "owner_decision_id": blocker.get("owner_decision_id"),
        "owner_decision_record_blob_sha": owner_decision_blob_sha,
        "technical_gate_status": "BLOCKED",
        "semantic_verdict": "NOT_ISSUED",
        "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
    }
