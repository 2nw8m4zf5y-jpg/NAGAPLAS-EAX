from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

EXPECTED_SOURCE_BLOB = "2eab2b84e087d60aba96e736aa000d7ae119d95d"
EXPECTED_ATOMIZATION_BLOB = "3d906d58ecfb42e1aee48a48d3686554c4047d10"
NORMATIVE = re.compile(r"\b(MUST(?:\s+NOT)?|SHALL(?:\s+NOT)?|SHOULD(?:\s+NOT)?|REQUIRED|MAY|OPTIONAL)\b")


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalized_with_offsets(value: str) -> tuple[str, list[int]]:
    chars: list[str] = []
    offsets: list[int] = []
    for index, char in enumerate(value):
        if char.isalnum():
            folded = char.casefold()
            chars.extend(folded)
            offsets.extend([index] * len(folded))
    return "".join(chars), offsets


def reconstruct_excerpt(old_excerpt: str, source_line: str) -> tuple[str, int]:
    needle, _ = normalized_with_offsets(old_excerpt)
    haystack, offsets = normalized_with_offsets(source_line)
    if not needle:
        raise ValueError("EMPTY_NORMALIZED_EXCERPT")
    positions: list[int] = []
    start = 0
    while True:
        found = haystack.find(needle, start)
        if found < 0:
            break
        positions.append(found)
        start = found + 1
    if len(positions) != 1:
        raise ValueError(f"NORMALIZED_MATCH_COUNT:{len(positions)}")
    position = positions[0]
    raw_start = offsets[position]
    raw_end = offsets[position + len(needle) - 1] + 1

    # Restore paired inline Markdown wrappers when the normalized match sits
    # inside the wrapper. The output remains a contiguous source substring.
    for wrapper in ("**", "__", chr(96), "*", "_"):
        if raw_start >= len(wrapper) and source_line[raw_start-len(wrapper):raw_start] == wrapper and source_line[raw_end:raw_end+len(wrapper)] == wrapper:
            raw_start -= len(wrapper)
            raw_end += len(wrapper)
            break

    first_alnum = next((i for i, char in enumerate(old_excerpt) if char.isalnum()), None)
    last_alnum = next((i for i in range(len(old_excerpt)-1, -1, -1) if old_excerpt[i].isalnum()), None)
    prefix = old_excerpt[:first_alnum] if first_alnum is not None else ""
    suffix = old_excerpt[last_alnum + 1:] if last_alnum is not None else ""
    if prefix and raw_start >= len(prefix) and source_line[raw_start-len(prefix):raw_start] == prefix:
        raw_start -= len(prefix)
    if suffix and source_line[raw_end:raw_end+len(suffix)] == suffix:
        raw_end += len(suffix)

    restored = source_line[raw_start:raw_end]
    if normalized_with_offsets(restored)[0] != needle:
        raise ValueError("RESTORED_EXCERPT_NORMALIZATION_MISMATCH")
    return restored, 1


def reconstruct(source_bytes: bytes, atomization_bytes: bytes) -> dict[str, Any]:
    source_blob = git_blob_sha(source_bytes)
    atomization_blob = git_blob_sha(atomization_bytes)
    if source_blob != EXPECTED_SOURCE_BLOB:
        raise ValueError(f"NCGS_SOURCE_BLOB_MISMATCH:{source_blob}")
    if atomization_blob != EXPECTED_ATOMIZATION_BLOB:
        raise ValueError(f"ATOMIZATION_V0_4_BLOB_MISMATCH:{atomization_blob}")

    source_text = source_bytes.decode("utf-8")
    source_lines = source_text.splitlines()
    atomization = json.loads(atomization_bytes)
    if atomization.get("revision") != "0.4":
        raise ValueError("ATOMIZATION_REVISION_MISMATCH")

    candidates = atomization.get("candidates")
    if not isinstance(candidates, list) or len(candidates) != 138:
        raise ValueError("CANDIDATE_COUNT_MISMATCH")
    candidate_line_set: set[int] = set()
    candidate_mismatches: list[str] = []
    for candidate in candidates:
        locator = candidate.get("source_locator") or {}
        line_no = locator.get("line")
        if not isinstance(line_no, int) or not 1 <= line_no <= len(source_lines):
            candidate_mismatches.append(str(candidate.get("source_candidate_id")) + ":INVALID_LINE")
            continue
        candidate_line_set.add(line_no)
        if source_lines[line_no - 1] != candidate.get("exact_source_line"):
            candidate_mismatches.append(str(candidate.get("source_candidate_id")) + ":SOURCE_LINE_MISMATCH")
    if candidate_mismatches:
        raise ValueError("CANDIDATE_SOURCE_LINE_MISMATCH:" + ",".join(candidate_mismatches[:10]))

    normative_lines = [
        {"line": index, "text": line}
        for index, line in enumerate(source_lines, 1)
        if NORMATIVE.search(line)
    ]
    uncovered = [item for item in normative_lines if item["line"] not in candidate_line_set]

    records: list[dict[str, Any]] = []
    atom_ids: list[str] = []
    for candidate in candidates:
        line_no = candidate["source_locator"]["line"]
        source_line = source_lines[line_no - 1]
        for atom in candidate.get("atoms", []):
            atom_id = atom.get("atom_id")
            if not isinstance(atom_id, str) or not atom_id:
                raise ValueError("ATOM_ID_MISSING")
            atom_ids.append(atom_id)
            old_excerpt = atom.get("exact_source_excerpt")
            if not isinstance(old_excerpt, str) or not old_excerpt.strip():
                raise ValueError(f"ATOM_EXCERPT_EMPTY:{atom_id}")
            restored, match_count = reconstruct_excerpt(old_excerpt, source_line)
            records.append({
                "atom_id": atom_id,
                "source_candidate_id": candidate["source_candidate_id"],
                "source_line": line_no,
                "previous_excerpt": old_excerpt,
                "exact_source_excerpt": restored,
                "previous_excerpt_sha256": sha256(old_excerpt.encode("utf-8")),
                "exact_source_excerpt_sha256": sha256(restored.encode("utf-8")),
                "normalized_match_count": match_count,
                "changed": old_excerpt != restored,
            })

    if len(records) != 281 or len(set(atom_ids)) != 281:
        raise ValueError(f"ATOM_COUNT_OR_IDENTITY_MISMATCH:{len(records)}:{len(set(atom_ids))}")
    if uncovered:
        raise ValueError(f"UNCOVERED_NORMATIVE_SOURCE_LINES:{[x['line'] for x in uncovered]}")

    changed = sum(1 for item in records if item["changed"])
    return {
        "schema_version": "0.1.0",
        "artifact_id": "NCVES-PRR-NCGS-EXACT-EXCERPT-RECONSTRUCTION-001",
        "classification": "NON_NORMATIVE_ENGINEERING_SOURCE_FIDELITY_CORRECTION_CANDIDATE",
        "status": "RECONSTRUCTED_PENDING_INDEPENDENT_AUDITOR",
        "authority": "No normative change; v0.4 is preserved unchanged.",
        "source_baseline": {
            "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
            "path": "ncves/roadmap-rev03/sources/SRC-NCGS-REV0.3.2.md",
            "revision": "0.3.2",
            "git_blob_sha": source_blob,
        },
        "predecessor": {
            "path": "ncves/roadmap-rev03/NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.4.json",
            "revision": "0.4",
            "git_blob_sha": atomization_blob,
        },
        "method": {
            "description": "Use case-folded alphanumeric normalization only to locate each existing excerpt uniquely within its exact pinned source line; restore the original contiguous substring from the source line without applying normalization to output.",
            "normalization_is_alignment_only": True,
            "output_is_source_substring": True,
            "guessing_or_semantic_rewrite": False,
        },
        "summary": {
            "candidate_count": len(candidates),
            "candidate_source_lines_exact": len(candidate_line_set),
            "normative_keyword_source_lines": len(normative_lines),
            "uncovered_normative_keyword_source_lines": len(uncovered),
            "atom_count": len(records),
            "unique_atom_ids": len(set(atom_ids)),
            "unique_normalized_matches": len(records),
            "changed_excerpt_count": changed,
            "unresolved_excerpt_count": 0,
        },
        "independence": {
            "status": "ENGINEERING_RECONSTRUCTION_ONLY",
            "independent_semantic_verdicts": 0,
            "independent_auditor_review": "PENDING",
        },
        "records": records,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--atomization", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = reconstruct(Path(args.source).read_bytes(), Path(args.atomization).read_bytes())
    schema_path = Path(__file__).with_name("PRR_NCGS_EXACT_EXCERPT_RECONSTRUCTION_SCHEMA.json")
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        f"{'/'.join(map(str, error.absolute_path))}:{error.message}"
        for error in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(result)
    )
    if errors:
        raise ValueError("RECONSTRUCTION_SCHEMA_VALIDATION_FAILED:" + ";".join(errors[:20]))
    output = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_bytes(output)
    print(json.dumps({"summary": result["summary"], "sha256": sha256(output)}, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
