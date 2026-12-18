"""Engineering-side semantic support checks for the 17 frozen locator claims.

This validates exact candidate control rows and required control concepts. It is
not an independent semantic oracle and never grants owner acceptance.
"""
from __future__ import annotations

from typing import Any

_REQUIRED_CONTROL_CONCEPTS = {
    "ADV-01": ["mismatch blocks execution", "formal change request", "exact source and predecessor identities", "impact analysis", "successor-only correction", "explicit owner acceptance", "historical register and evidence remain immutable"],
    "ADV-02": ["external metadata sidecar", "valid append-only lifecycle event chain", "missing records must not be interpreted as approval"],
    "ADV-03": ["exact mandate revision", "explicit owner decision", "scope", "required authority evidence"],
    "ADV-04": ["open, unknown or unresolved", "cannot enter or close", "exact owner decision id and scope"],
    "ADV-05": ["strongly connected components", "strict cycle blocks", "non-strict alternative", "explicit owner-justified decision", "original edges and provenance"],
    "ADV-06": ["quarantined", "no candidate is auto-promoted", "owner selection", "canonical path", "source identity and blob"],
    "ADV-07": ["rejects missing or duplicate stable ids", "source locator", "rejected requirement"],
    "ADV-08": ["spec_hash differs", "stale for current acceptance", "historical evidence remains preserved", "retesting", "applicability decision"],
    "ADV-09": ["contiguous sequence", "exact contract/revision/spec identity", "rfc 8785 jcs event hashes", "previous-event-hash linkage", "valid state transitions", "actor-authority verification", "timestamp", "decision/evidence references"],
    "ADV-10": ["common-mode risk", "independence must be evidenced"],
    "ADV-11": ["source resolution", "fixture acquisition", "oracle identity", "must be separate", "shared fetch ids", "fixture hashes", "oracle ids block"],
    "ADV-12": ["each repository's write", "commit identity", "read-back separately", "partial/failed", "overall_success=false", "mandatory reconciliation"],
    "ADV-13": ["phase cannot pass", "mandatory test id is missing", "not executed", "blocked", "fail", "required independent review"],
    "ADV-14": ["candidate ncgs revision", "exact approved source blob", "aborts the upgrade", "controlled source-change decision"],
    "ADV-15": ["transitive impact analysis", "dependent requirements, tests and evidence", "marked stale", "retesting is required", "historical records are retained"],
    "ADV-16": ["bootstrap exception cannot be inferred", "explicit owner decision", "exact scope", "source identity", "rationale", "applicable limits"],
    "ADV-17": ["live pr head", "roadmap source blob", "must be reread", "freshness is invalidated", "reviewed again"],
}


def analyze_locator_support(
    test_id: str,
    crosswalk: dict[str, Any],
    roadmap_lines: list[str],
    expected_roadmap_blob_sha: str,
) -> dict[str, Any]:
    """Verify one frozen locator against its exact Rev0.3.3 candidate control row."""
    errors: list[str] = []
    entries = crosswalk.get("locators")
    if not isinstance(entries, list) or len(entries) != 17:
        return {
            "decision": "STRUCTURE_REJECTED",
            "validation_errors": ["LOCATOR_CROSSWALK_MUST_CONTAIN_17_RECORDS"],
            "semantic_verdict": "NOT_ISSUED",
            "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
        }
    matches = [item for item in entries if item.get("test_id") == test_id]
    if len(matches) != 1:
        errors.append("LOCATOR_TEST_ID_MISSING_OR_DUPLICATED")
        item = {}
    else:
        item = matches[0]
    source = crosswalk.get("candidate_roadmap_source", {})
    if source.get("blob_sha") != expected_roadmap_blob_sha:
        errors.append("CANDIDATE_ROADMAP_BLOB_BINDING_MISMATCH")
    if source.get("revision") != "0.3.3" or source.get("status") != "DRAFT / NOT APPROVED":
        errors.append("CANDIDATE_ROADMAP_REVISION_OR_STATUS_MISMATCH")
    locator = item.get("candidate_control_locator", {})
    line = locator.get("line")
    control_id = locator.get("control_id")
    control_text = item.get("candidate_control_text")
    if not isinstance(line, int) or not 1 <= line <= len(roadmap_lines):
        errors.append("CANDIDATE_CONTROL_LINE_INVALID")
    elif roadmap_lines[line - 1] != control_text:
        errors.append("CANDIDATE_CONTROL_TEXT_DOES_NOT_MATCH_PINNED_SOURCE")
    if control_id != test_id.replace("NCVES-RM-", ""):
        errors.append("CANDIDATE_CONTROL_ID_MISMATCH")
    if not isinstance(control_text, str) or not control_text.startswith(f"| {control_id} |"):
        errors.append("CANDIDATE_CONTROL_ROW_ID_MISMATCH")
    required = _REQUIRED_CONTROL_CONCEPTS.get(control_id)
    if required is None:
        errors.append("LOCATOR_CONTROL_CONCEPTS_UNDEFINED")
        required = []
    normalized = (control_text or "").lower()
    missing_concepts = [phrase for phrase in required if phrase not in normalized]
    if missing_concepts:
        errors.append("REQUIRED_CONTROL_CONCEPTS_MISSING:" + "|".join(missing_concepts))
    scenario_match = item.get("scenario_exact_match")
    support = item.get("engineering_semantic_support")
    if scenario_match is False and support != "PARTIAL_PENDING_ROADMAP_ROW_AND_INDEPENDENT_REVIEW":
        errors.append("MISMATCHED_FROZEN_SCENARIO_CANNOT_BE_FULLY_SUPPORTED")
    if scenario_match is True and support != "ENGINEERING_SOURCE_SUPPORT_CONFIRMED_PENDING_INDEPENDENT_AUDITOR":
        errors.append("MATCHED_SCENARIO_SUPPORT_STATUS_INVALID")
    return {
        "decision": "STRUCTURE_REJECTED" if errors else "SOURCE_SUPPORT_CONFIRMED_PENDING_INDEPENDENT_AUDITOR",
        "validation_errors": errors,
        "test_id": test_id,
        "control_id": control_id,
        "candidate_control_line": line,
        "required_control_concept_count": len(required),
        "missing_control_concepts": missing_concepts,
        "engineering_semantic_support": support,
        "semantic_verdict": "NOT_ISSUED",
        "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
        "owner_acceptance": "NOT GRANTED",
    }
