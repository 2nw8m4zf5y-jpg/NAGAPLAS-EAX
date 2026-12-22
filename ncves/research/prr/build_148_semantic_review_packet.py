from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

EXPECTED_SOURCE_BLOB = "2eab2b84e087d60aba96e736aa000d7ae119d95d"
EXPECTED_ATOMIZATION_BLOB = "3d906d58ecfb42e1aee48a48d3686554c4047d10"
EXPECTED_TRIAGE_BLOB = "f0166832a24d41573dc43ca9b11bb9354cd2de32"
EXPECTED_RECONSTRUCTION_SHA256 = "ae737d38ca17634bbe929af35fc9433c91e3d3d27f5bada703414e713f70912a"


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def line_records(lines: list[str], start: int, end: int) -> list[dict[str, Any]]:
    if start < 1 or end < start or end > len(lines):
        raise ValueError(f"INVALID_SOURCE_CONTEXT_RANGE:{start}:{end}")
    return [{"line": number, "text": lines[number - 1]} for number in range(start, end + 1)]


def build_packet(source_bytes: bytes, atomization_bytes: bytes, triage_bytes: bytes, reconstruction_bytes: bytes) -> dict[str, Any]:
    source_blob = git_blob_sha(source_bytes)
    atomization_blob = git_blob_sha(atomization_bytes)
    triage_blob = git_blob_sha(triage_bytes)
    reconstruction_sha = sha256(reconstruction_bytes)
    if source_blob != EXPECTED_SOURCE_BLOB:
        raise ValueError(f"NCGS_SOURCE_BLOB_MISMATCH:{source_blob}")
    if atomization_blob != EXPECTED_ATOMIZATION_BLOB:
        raise ValueError(f"ATOMIZATION_BLOB_MISMATCH:{atomization_blob}")
    if triage_blob != EXPECTED_TRIAGE_BLOB:
        raise ValueError(f"TRIAGE_BLOB_MISMATCH:{triage_blob}")
    if reconstruction_sha != EXPECTED_RECONSTRUCTION_SHA256:
        raise ValueError(f"RECONSTRUCTION_SHA256_MISMATCH:{reconstruction_sha}")

    source_lines = source_bytes.decode("utf-8").splitlines()
    atomization = json.loads(atomization_bytes)
    triage = json.loads(triage_bytes)
    reconstruction = json.loads(reconstruction_bytes)

    atom_by_id: dict[str, dict[str, Any]] = {}
    candidate_by_id: dict[str, dict[str, Any]] = {}
    for candidate in atomization["candidates"]:
        candidate_by_id[candidate["source_candidate_id"]] = candidate
        for atom in candidate.get("atoms", []):
            if atom["atom_id"] in atom_by_id:
                raise ValueError(f"DUPLICATE_ATOM_ID:{atom['atom_id']}")
            atom_by_id[atom["atom_id"]] = atom

    correction_by_id = {item["atom_id"]: item for item in reconstruction["records"]}
    if len(atom_by_id) != 281 or len(correction_by_id) != 281:
        raise ValueError("ATOM_OR_RECONSTRUCTION_COUNT_MISMATCH")
    if set(atom_by_id) != set(correction_by_id):
        raise ValueError("ATOM_RECONSTRUCTION_ID_SET_MISMATCH")

    records: list[dict[str, Any]] = []
    seen_test_ids: set[str] = set()
    seen_atom_ids: list[str] = []
    for triage_record in triage["records"]:
        test_id = triage_record["test_id"]
        if test_id in seen_test_ids:
            raise ValueError(f"DUPLICATE_TEST_ID:{test_id}")
        seen_test_ids.add(test_id)
        case_type = triage_record["case_type"]

        if case_type == "NCGS_OBLIGATION_SEMANTIC_REVIEW":
            candidate_id = triage_record["source_candidate_id"]
            candidate = candidate_by_id.get(candidate_id)
            if candidate is None:
                raise ValueError(f"MISSING_CANDIDATE:{candidate_id}")
            start = triage_record["context_range"]["start_line"]
            end = triage_record["context_range"]["end_line"]
            atom_records: list[dict[str, Any]] = []
            for atom_id in triage_record["atom_ids"]:
                atom = atom_by_id.get(atom_id)
                correction = correction_by_id.get(atom_id)
                if atom is None or correction is None:
                    raise ValueError(f"MISSING_ATOM_OR_CORRECTION:{atom_id}")
                line_no = correction["source_line"]
                source_line = source_lines[line_no - 1]
                exact_excerpt = correction["exact_source_excerpt"]
                if exact_excerpt not in source_line:
                    raise ValueError(f"CORRECTED_EXCERPT_NOT_IN_SOURCE_LINE:{atom_id}")
                atom_records.append({
                    "atom_id": atom_id,
                    "source_line": line_no,
                    "previous_excerpt": correction["previous_excerpt"],
                    "engineering_reconstructed_exact_source_excerpt": exact_excerpt,
                    "previous_excerpt_sha256": correction["previous_excerpt_sha256"],
                    "exact_source_excerpt_sha256": correction["exact_source_excerpt_sha256"],
                    "normative_strength": atom.get("normative_strength"),
                    "actor": atom.get("actor"),
                    "actor_status": atom.get("actor_status"),
                    "action": atom.get("action"),
                    "object": atom.get("object"),
                    "conditions": atom.get("conditions"),
                    "exceptions": atom.get("exceptions"),
                    "applicability": atom.get("applicability"),
                    "applicability_status": atom.get("applicability_status"),
                    "ambiguity_flags": atom.get("ambiguity_flags", []),
                })
                seen_atom_ids.append(atom_id)
            context = line_records(source_lines, start, end)
            record = {
                "test_id": test_id,
                "requirement_id": triage_record["requirement_id"],
                "case_type": case_type,
                "source_candidate_id": candidate_id,
                "source_locator": candidate["source_locator"],
                "candidate_source_line": candidate["exact_source_line"],
                "candidate_disposition": triage_record["candidate_disposition"],
                "candidate_ambiguity_flag": triage_record["candidate_ambiguity_flag"],
                "context_range": triage_record["context_range"],
                "source_context_lines": context,
                "atom_ids": triage_record["atom_ids"],
                "atom_count": len(atom_records),
                "atom_records": atom_records,
                "review_questions": triage_record["review_questions"],
                "test_oracle": triage_record["test_oracle"],
                "execution_interpretation": triage_record["execution_interpretation"],
                "engineering_structural_result": "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW",
                "independent_verdict": "PENDING_INDEPENDENT_AUDITOR",
                "next_action": triage_record["next_action"],
            }
        elif case_type == "NCGS_CORE_PRINCIPLE_SEMANTIC_REVIEW":
            start = triage_record["source_locator"]["line"]
            end = triage_record["source_section_end_line"]
            record = {
                "test_id": test_id,
                "requirement_id": triage_record["requirement_id"],
                "case_type": case_type,
                "principle_id": triage_record["principle_id"],
                "source_locator": triage_record["source_locator"],
                "source_section_end_line": end,
                "source_section_line_count": triage_record["source_section_line_count"],
                "source_section_excerpt": triage_record["source_section_excerpt"],
                "source_context_lines": line_records(source_lines, start, end),
                "coverage_target_status": triage_record["coverage_target_status"],
                "test_oracle": triage_record["test_oracle"],
                "execution_interpretation": triage_record["execution_interpretation"],
                "engineering_structural_result": "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW",
                "independent_verdict": "PENDING_INDEPENDENT_AUDITOR",
                "next_action": triage_record["next_action"],
            }
        else:
            raise ValueError(f"UNSUPPORTED_SEMANTIC_CASE_TYPE:{case_type}")
        records.append(record)

    obligation_count = sum(1 for item in records if item["case_type"] == "NCGS_OBLIGATION_SEMANTIC_REVIEW")
    principle_count = sum(1 for item in records if item["case_type"] == "NCGS_CORE_PRINCIPLE_SEMANTIC_REVIEW")
    actor_unspecified = sum(1 for atom in atom_by_id.values() if atom.get("actor") == "UNSPECIFIED_IN_SOURCE")
    applicability_pending = sum(1 for atom in atom_by_id.values() if atom.get("applicability_status") == "PENDING_INDEPENDENT_CONTEXT_REVIEW")
    if len(records) != 148 or len(seen_test_ids) != 148 or obligation_count != 138 or principle_count != 10:
        raise ValueError("SEMANTIC_PACKET_CASE_COUNTS_MISMATCH")
    if len(seen_atom_ids) != 281 or len(set(seen_atom_ids)) != 281 or set(seen_atom_ids) != set(atom_by_id):
        raise ValueError("SEMANTIC_PACKET_ATOM_COVERAGE_MISMATCH")

    return {
        "schema_version": "0.1.0",
        "artifact_id": "NCVES-PRR-148-INDEPENDENT-SEMANTIC-REVIEW-PACKET-002",
        "classification": "NON_NORMATIVE_ENGINEERING_AUDITOR_WORK_PACKET",
        "status": "READY_FOR_INDEPENDENT_REVIEW_PENDING",
        "authority": "No normative change and no semantic verdict issued.",
        "source_baseline": {
            "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
            "source_path": "ncves/roadmap-rev03/sources/SRC-NCGS-REV0.3.2.md",
            "source_git_blob_sha": source_blob,
            "atomization_path": "ncves/roadmap-rev03/NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.4.json",
            "atomization_git_blob_sha": atomization_blob,
            "triage_path": "ncves/research/prr/PRR_148_SEMANTIC_REVIEW_TRIAGE_v0.1.json",
            "triage_git_blob_sha": triage_blob,
            "reconstruction_sha256": reconstruction_sha,
        },
        "method": {
            "description": "Join frozen 148-case triage with exact source context and the separately generated 281-atom excerpt correction overlay. Preserve previous excerpts and show reconstructed exact source substrings alongside them.",
            "semantic_interpretation_performed": False,
            "independent_source_retrieval_performed": False,
            "independent_verdicts_issued": False,
        },
        "summary": {
            "total_cases": len(records),
            "obligation_cases": obligation_count,
            "principle_cases": principle_count,
            "atoms_included": len(seen_atom_ids),
            "corrected_excerpt_records": reconstruction["summary"]["changed_excerpt_count"],
            "unresolved_excerpt_records": reconstruction["summary"]["unresolved_excerpt_count"],
            "actor_unspecified_atoms": actor_unspecified,
            "applicability_pending_atoms": applicability_pending,
            "independent_semantic_verdicts": 0,
        },
        "review_policy": {
            "allowed_independent_verdicts": ["PASS", "FAIL", "PARTIAL", "INDETERMINATE", "BLOCKED"],
            "required_per_case": ["authoritative_source_sha", "independent_oracle_sha", "expected_result", "observed_result", "verdict", "rationale"],
            "prohibited": ["Engineering self-approval", "promoting structural checks to semantic PASS", "treating source capture as software SUT execution"],
        },
        "records": records,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--atomization", required=True)
    parser.add_argument("--triage", required=True)
    parser.add_argument("--reconstruction", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = build_packet(
        Path(args.source).read_bytes(),
        Path(args.atomization).read_bytes(),
        Path(args.triage).read_bytes(),
        Path(args.reconstruction).read_bytes(),
    )
    schema_path = Path(__file__).with_name("PRR_148_SEMANTIC_REVIEW_PACKET_SCHEMA.json")
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        f"{'/'.join(map(str, error.absolute_path))}:{error.message}"
        for error in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(result)
    )
    if errors:
        raise ValueError("SEMANTIC_PACKET_SCHEMA_ERRORS:" + ";".join(errors[:20]))
    output = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_bytes(output)
    print(json.dumps({"summary": result["summary"], "sha256": sha256(output)}, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
