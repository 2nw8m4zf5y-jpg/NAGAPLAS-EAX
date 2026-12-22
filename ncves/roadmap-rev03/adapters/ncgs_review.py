"""Exact source-observation adapters for NCVES adversarial locators and NCGS principles."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from typing import Any
from ncves.engine.adversarial_controls import evaluate_adversarial_control
from ncves.engine.ncgs_requirement_analysis import analyze_principle_coverage
from ncves.engine.locator_semantics import analyze_locator_support

REPO_ROOT = Path(__file__).resolve().parents[3]
ROADMAP_ROOT = REPO_ROOT / "ncves" / "roadmap-rev03"
NCGS_PATH = ROADMAP_ROOT / "sources" / "SRC-NCGS-REV0.3.2.md"
ROADMAP_PATH = ROADMAP_ROOT / "sources" / "SRC-NCVES-REV03.md"
LOCATOR_PATH = ROADMAP_ROOT / "sources" / "SRC-NCVES-REV02-AUDIT-LOCATOR.md"
ATOMIZATION_PATH = ROADMAP_ROOT / "NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.3.json"
CROSSWALK_PATH = ROADMAP_ROOT / "NCVES_REV03_LOCATOR_ENGINEERING_CROSSWALK_v0.2.json"
EXPECTED_NCGS = "2eab2b84e087d60aba96e736aa000d7ae119d95d"
EXPECTED_ROADMAP = "26466bc925c9cf2a4781671024bd00344413a4fe"
EXPECTED_LOCATOR = "dbd076dd15215aa0b0efd5c434ae1be32c0c7970"
EXPECTED_CROSSWALK = "1183654fc6a2bf8aba8f886a20b8e4daa5c2803e"
EXPECTED_ATOMIZATION = "418c4b42edc85e9ac9d38497041dd9c3bf74e93f"
SEMANTIC_CROSSWALK_PATH = ROADMAP_ROOT / "NCVES_REV03_LOCATOR_SEMANTIC_CROSSWALK_v0.9.json"
CANDIDATE_ROADMAP_PATH = ROADMAP_ROOT / "sources" / "SRC-NCVES-REV03-REV0.3.3.md"
EXPECTED_SEMANTIC_CROSSWALK = "ef07bedf183e941233f5c99b6dd19a209e768e23"
EXPECTED_CANDIDATE_ROADMAP = "8744b28b6f9d0a246e82a2b40c255fb685d7ab6a"

def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def observe_ncgs_principle(record: dict[str, Any], fixture: dict[str, Any]) -> dict[str, Any]:
    test_id = record.get("test_id", "")
    principle_id = record.get("requirement_id", "")
    if not test_id.startswith("NCVES-RM-CG-") or principle_id != test_id.removeprefix("NCVES-RM-"):
        raise ValueError("NCGS principle adapter received a mismatched test")
    payload = fixture.get("payload", {})
    ncgs_bytes = NCGS_PATH.read_bytes()
    roadmap_bytes = ROADMAP_PATH.read_bytes()
    if git_blob_sha(ncgs_bytes) != EXPECTED_NCGS or payload.get("ncgs_blob_sha") != EXPECTED_NCGS:
        raise ValueError("pinned NCGS principle source blob mismatch")
    if git_blob_sha(roadmap_bytes) != EXPECTED_ROADMAP or payload.get("roadmap_blob_sha") != EXPECTED_ROADMAP:
        raise ValueError("pinned NCVES roadmap source blob mismatch")
    lines = ncgs_bytes.decode("utf-8").splitlines()
    start, end = payload.get("line_start"), payload.get("line_end")
    if not isinstance(start, int) or not isinstance(end, int) or start < 1 or end < start or end > len(lines):
        raise ValueError("NCGS principle source range is invalid")
    actual = [{"line": n, "text": lines[n - 1]} for n in range(start, end + 1)]
    if _canonical(actual) != _canonical(payload.get("source_lines")):
        raise ValueError("NCGS principle source lines differ from pinned source")
    if not actual or actual[0]["text"] != payload.get("heading"):
        raise ValueError("NCGS principle heading mismatch")
    atomization_bytes = ATOMIZATION_PATH.read_bytes()
    if git_blob_sha(atomization_bytes) != EXPECTED_ATOMIZATION:
        raise ValueError("pinned NCGS atomization/coverage artifact mismatch")
    atomization = json.loads(atomization_bytes.decode("utf-8"))
    analysis = analyze_principle_coverage(
        test_id, principle_id, start, end, actual, atomization.get("coverage_targets", [])
    )
    if analysis["validation_errors"]:
        raise AssertionError("NCGS principle coverage analysis failed: " + json.dumps(analysis["validation_errors"], ensure_ascii=False))
    return {
        "observation_scope": "EXACT_SOURCE_CAPTURE_ONLY",
        "independent_oracle": "INDEPENDENT_AUDITOR_REQUIRED",
        "observation_type": "SOURCE_CAPTURE",
        "execution_class": "SOURCE_CAPTURE_ONLY",
        "test_id": test_id,
        "principle_id": principle_id,
        "ncgs_blob_sha_verified": EXPECTED_NCGS,
        "roadmap_blob_sha_verified": EXPECTED_ROADMAP,
        "atomization_blob_sha_verified": EXPECTED_ATOMIZATION,
        "source_line_start": start,
        "source_line_end": end,
        "source_lines": actual,
        "functional_analysis": analysis,
        "semantic_verdict": "NOT_ISSUED",
        "independent_verification": "PENDING_INDEPENDENT_AUDITOR"
    }

def observe_adversarial_locator(record: dict[str, Any], fixture: dict[str, Any]) -> dict[str, Any]:
    test_id = record.get("test_id", "")
    if not test_id.startswith("NCVES-RM-ADV-"):
        raise ValueError("adversarial locator adapter received a non-ADV test")
    payload = fixture.get("payload", {})
    locator_bytes = LOCATOR_PATH.read_bytes()
    crosswalk_bytes = CROSSWALK_PATH.read_bytes()
    if git_blob_sha(locator_bytes) != EXPECTED_LOCATOR or payload.get("locator_blob_sha") != EXPECTED_LOCATOR:
        raise ValueError("pinned adversarial locator source blob mismatch")
    if git_blob_sha(crosswalk_bytes) != EXPECTED_CROSSWALK or payload.get("crosswalk_blob_sha") != EXPECTED_CROSSWALK:
        raise ValueError("pinned locator crosswalk blob mismatch")
    locator_lines = locator_bytes.decode("utf-8").splitlines()
    line_number = payload.get("source_line")
    if not isinstance(line_number, int) or not 1 <= line_number <= len(locator_lines):
        raise ValueError("adversarial locator line is invalid")
    actual_line = locator_lines[line_number - 1]
    if actual_line != payload.get("exact_source_line"):
        raise ValueError("adversarial locator line differs from pinned source")
    crosswalk = json.loads(crosswalk_bytes.decode("utf-8"))
    matches = [x for x in crosswalk.get("locators", []) if x.get("test_id") == test_id]
    if len(matches) != 1 or _canonical(matches[0]) != _canonical(payload.get("crosswalk_entry")):
        raise ValueError("locator crosswalk entry missing, duplicated or changed")
    registered = record.get("scenario")
    trigger = matches[0].get("source_trigger")
    scenario_match = registered == trigger
    if scenario_match != matches[0].get("scenario_exact_match"):
        raise ValueError("crosswalk scenario-match field is inconsistent with frozen test")
    semantic_bytes = SEMANTIC_CROSSWALK_PATH.read_bytes()
    candidate_bytes = CANDIDATE_ROADMAP_PATH.read_bytes()
    if git_blob_sha(semantic_bytes) != EXPECTED_SEMANTIC_CROSSWALK:
        raise ValueError("pinned Rev0.3.3 locator semantic crosswalk changed")
    if git_blob_sha(candidate_bytes) != EXPECTED_CANDIDATE_ROADMAP:
        raise ValueError("pinned Rev0.3.3 candidate roadmap changed")
    semantic_crosswalk = json.loads(semantic_bytes.decode("utf-8"))
    semantic_analysis = analyze_locator_support(
        test_id, semantic_crosswalk, candidate_bytes.decode("utf-8").splitlines(), EXPECTED_CANDIDATE_ROADMAP
    )
    if semantic_analysis["validation_errors"]:
        raise AssertionError("locator semantic source analysis failed: " + json.dumps(semantic_analysis["validation_errors"], ensure_ascii=False))
    return {
        "observation_scope": "SOURCE_CAPTURE_PLUS_SYNTHETIC_CONTROL_OBSERVATION",
        "independent_oracle": "INDEPENDENT_AUDITOR_REQUIRED",
        "observation_type": "CONTROL_OBSERVATION",
        "execution_class": "CONTROL_OBSERVED",
        "test_id": test_id,
        "locator_blob_sha_verified": EXPECTED_LOCATOR,
        "engineering_crosswalk_blob_sha_verified": EXPECTED_CROSSWALK,
        "crosswalk_blob_sha_verified": EXPECTED_CROSSWALK,
        "semantic_crosswalk_blob_sha_verified": EXPECTED_SEMANTIC_CROSSWALK,
        "semantic_crosswalk_revision_verified": "0.9",
        "candidate_roadmap_blob_sha_verified": EXPECTED_CANDIDATE_ROADMAP,
        "candidate_roadmap_revision_verified": "0.3.3",
        "candidate_roadmap_status_verified": "DRAFT / NOT APPROVED",
        "source_line": line_number,
        "exact_source_line": actual_line,
        "registered_scenario": registered,
        "source_trigger": trigger,
        "scenario_exact_match": scenario_match,
        "current_candidate_preliminary": matches[0].get("current_candidate_preliminary"),
        "auditor_disposition": matches[0].get("auditor_disposition"),
        "semantic_support_verified": matches[0].get("independent_semantic_support_verified"),
        "locator_semantic_analysis": semantic_analysis,
        "adversarial_control_observation": evaluate_adversarial_control(test_id,payload.get("adversarial_input",{}).get(test_id,{}),repo_root=REPO_ROOT),
        "semantic_verdict": "NOT_ISSUED",
        "independent_verification": "PENDING_INDEPENDENT_AUDITOR"
    }
