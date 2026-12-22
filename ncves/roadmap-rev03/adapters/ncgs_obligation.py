"""Source-grounded observation adapter for NCGS obligation traceability.

Captures and verifies pinned source bytes and the corresponding engineering
atomization candidate. It deliberately does not decide semantic correctness.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from typing import Any
from ncves.engine.ncgs_requirement_analysis import analyze_obligation_candidate

REPO_ROOT = Path(__file__).resolve().parents[3]
ROADMAP_ROOT = REPO_ROOT / "ncves" / "roadmap-rev03"
SOURCE_PATH = ROADMAP_ROOT / "sources" / "SRC-NCGS-REV0.3.2.md"
ATOMIZATION_PATH = ROADMAP_ROOT / "NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.4.json"
EXPECTED_SOURCE_BLOB = "2eab2b84e087d60aba96e736aa000d7ae119d95d"
EXPECTED_ATOMIZATION_BLOB = "3d906d58ecfb42e1aee48a48d3686554c4047d10"

def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def observe_ncgs_obligation(record: dict[str, Any], fixture: dict[str, Any]) -> dict[str, Any]:
    test_id = record.get("test_id", "")
    if not test_id.startswith("NCVES-RM-NCGS-OBL-"):
        raise ValueError("NCGS obligation adapter received a non-obligation test")
    payload = fixture.get("payload")
    if not isinstance(payload, dict):
        raise ValueError("fixture payload must be an object")
    source_bytes = SOURCE_PATH.read_bytes()
    source_blob = git_blob_sha(source_bytes)
    if source_blob != EXPECTED_SOURCE_BLOB or payload.get("source_blob_sha") != source_blob:
        raise ValueError("pinned NCGS source Git blob SHA mismatch")
    atom_bytes = ATOMIZATION_PATH.read_bytes()
    atom_blob = git_blob_sha(atom_bytes)
    if atom_blob != EXPECTED_ATOMIZATION_BLOB or payload.get("atomization_blob_sha") != atom_blob:
        raise ValueError("engineering atomization Git blob SHA mismatch")
    source_lines = source_bytes.decode("utf-8").splitlines()
    line_number = payload.get("source_line")
    if not isinstance(line_number, int) or not 1 <= line_number <= len(source_lines):
        raise ValueError("source line is outside the pinned document")
    actual_line = source_lines[line_number - 1]
    if actual_line != payload.get("exact_source_line"):
        raise ValueError("source line differs from pinned NCGS source")
    atomization = json.loads(atom_bytes.decode("utf-8"))
    matches = [item for item in atomization.get("candidates", []) if item.get("test_id") == test_id]
    if len(matches) != 1:
        raise ValueError("atomization candidate is missing or duplicated for test")
    candidate = matches[0]
    if _canonical(candidate) != _canonical(payload.get("candidate")):
        raise ValueError("fixture candidate differs from pinned atomization artifact")
    if candidate.get("source_locator", {}).get("line") != line_number:
        raise ValueError("candidate locator line does not match fixture source line")
    context = candidate.get("context_range", {})
    for item in context.get("lines", []):
        n = item.get("line")
        if not isinstance(n, int) or not 1 <= n <= len(source_lines) or source_lines[n - 1] != item.get("text"):
            raise ValueError(f"source context mismatch at line {n}")
    analysis = analyze_obligation_candidate(record, candidate, source_lines)
    if analysis["validation_errors"]:
        raise AssertionError("NCGS obligation structural analysis failed: " + json.dumps(analysis["validation_errors"], ensure_ascii=False))
    return {
        "observation_scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY",
        "independent_oracle": "INDEPENDENT_AUDITOR_REQUIRED",
        "observation_type": "SUT_EXECUTION",
        "execution_class": "SUT_EXECUTED",
        "execution_scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY",
        "test_id": test_id,
        "source_blob_sha_verified": source_blob,
        "atomization_blob_sha_verified": atom_blob,
        "source_line": line_number,
        "source_line_exact_match": True,
        "exact_source_line": actual_line,
        "context_range": context,
        "candidate_disposition_observed": candidate.get("candidate_disposition"),
        "atom_ids_observed": candidate.get("atom_ids", []),
        "atomization_status_observed": candidate.get("status"),
        "ambiguity_flag_observed": candidate.get("ambiguity_flag"),
        "actor_status_observed": [item.get("actor_status") for item in candidate.get("atoms", [])],
        "applicability_status_observed": [item.get("applicability_status") for item in candidate.get("atoms", [])],
        "review_questions_observed": [q for item in candidate.get("atoms", []) for q in item.get("atom_review_questions", [])],
        "functional_analysis": analysis,
        "semantic_verdict": "NOT_ISSUED",
        "independent_verification": "PENDING_INDEPENDENT_AUDITOR"
    }
