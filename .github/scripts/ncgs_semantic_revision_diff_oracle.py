"""EAX research candidate for NCGS §§13, 14.1 and 24.6 semantic revision-diff checks.

The oracle proves byte/section coverage and validates declared impact evidence.
It cannot infer normative meaning from prose; impact classifications remain
reviewer/Owner-controlled declarations and must be independently verified.
"""
from __future__ import annotations

import hashlib
import re
from typing import Any

_CONTRACT_ID = re.compile(r"^[A-Z][A-Z0-9-]{2,63}$")
_SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
_SECTION = re.compile(r"^(#{1,6})[ \t]+(?P<id>(?:[0-9]+(?:\.[0-9]+)*|APPENDIX-[A-Z]))(?:[.)]?[ \t]+|$).*$")
_IMPACTS = {"BREAKING", "BACKWARD_COMPATIBLE", "NON_NORMATIVE", "UNKNOWN"}


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _revision(value: Any):
    if not isinstance(value, str):
        return None
    match = _SEMVER.fullmatch(value)
    if not match:
        return None
    try:
        return tuple(int(part) for part in match.groups())
    except ValueError:
        return None


def _extract_sections(source: bytes) -> dict[str, bytes]:
    if type(source) is not bytes:
        raise TypeError("SOURCE_MUST_BE_BYTES")
    text = source.decode("utf-8", errors="strict")
    lines = text.splitlines(keepends=True)
    sections: dict[str, list[str]] = {"__preamble__": []}
    current = "__preamble__"
    fence_char = None
    fence_length = 0

    for line in lines:
        stripped = line.lstrip()
        fence = re.match(r"^(" + chr(96) + r"{3,}|~{3,})", stripped)
        if fence:
            marker = fence.group(1)
            if fence_char is None:
                fence_char, fence_length = marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_length:
                fence_char, fence_length = None, 0
            sections[current].append(line)
            continue

        if fence_char is None:
            match = _SECTION.fullmatch(line.rstrip("\r\n"))
            if match:
                section_id = match.group("id")
                if section_id in sections:
                    raise ValueError(f"DUPLICATE_SECTION_ID:{section_id}")
                current = section_id
                sections[current] = [line]
                continue
        sections[current].append(line)

    if len(sections) == 1 and "__preamble__" in sections:
        return {"__document__": "".join(sections["__preamble__"]).encode("utf-8")}
    return {key: "".join(value).encode("utf-8") for key, value in sections.items()}


def _nonempty_ref(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_semantic_revision_diff(before_source: bytes, after_source: bytes, manifest: dict[str, Any]) -> tuple[str, ...]:
    errors: list[str] = []
    if not isinstance(manifest, dict):
        return ("REVISION_DIFF_MANIFEST_MUST_BE_OBJECT",)
    if type(before_source) is not bytes or type(after_source) is not bytes:
        return ("SOURCE_SNAPSHOTS_MUST_BE_BYTES",)

    contract_id = manifest.get("contract_id")
    if not isinstance(contract_id, str) or not _CONTRACT_ID.fullmatch(contract_id):
        errors.append("CONTRACT_ID_INVALID")

    from_revision = manifest.get("from_revision")
    to_revision = manifest.get("to_revision")
    from_version = _revision(from_revision)
    to_version = _revision(to_revision)
    if from_version is None:
        errors.append("FROM_REVISION_INVALID")
    if to_version is None:
        errors.append("TO_REVISION_INVALID")
    if manifest.get("predecessor_revision") != from_revision:
        errors.append("PREDECESSOR_REVISION_MISMATCH")

    if manifest.get("before_source_sha256") != _digest(before_source):
        errors.append("BEFORE_SOURCE_SHA256_MISMATCH")
    if manifest.get("after_source_sha256") != _digest(after_source):
        errors.append("AFTER_SOURCE_SHA256_MISMATCH")

    try:
        before_sections = _extract_sections(before_source)
        after_sections = _extract_sections(after_source)
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        return tuple(sorted(set(errors + [f"SOURCE_SECTION_PARSE_FAILED:{type(exc).__name__}"])))

    actual_ids = {sid for sid in set(before_sections) | set(after_sections)
                  if before_sections.get(sid) != after_sections.get(sid)}
    raw_changes = manifest.get("changed_sections")
    if not isinstance(raw_changes, list) or not raw_changes:
        errors.append("CHANGED_SECTIONS_REQUIRED")
        raw_changes = []

    declared: dict[str, dict[str, Any]] = {}
    for index, item in enumerate(raw_changes):
        if not isinstance(item, dict):
            errors.append(f"CHANGE_ITEM_INVALID:{index}")
            continue
        sid = item.get("section_id")
        if not isinstance(sid, str) or not sid.strip():
            errors.append(f"CHANGE_SECTION_ID_INVALID:{index}")
            continue
        if sid in declared:
            errors.append(f"DUPLICATE_CHANGE_SECTION:{sid}")
            continue
        declared[sid] = item

    for sid in sorted(actual_ids - set(declared)):
        errors.append(f"UNDECLARED_CHANGED_SECTION:{sid}")
    for sid in sorted(set(declared) - actual_ids):
        errors.append(f"DECLARED_SECTION_UNCHANGED_OR_UNKNOWN:{sid}")

    impacts = []
    for sid, item in declared.items():
        before_hash = _digest(before_sections[sid]) if sid in before_sections else None
        after_hash = _digest(after_sections[sid]) if sid in after_sections else None
        if item.get("before_section_sha256") != before_hash:
            errors.append(f"BEFORE_SECTION_SHA256_MISMATCH:{sid}")
        if item.get("after_section_sha256") != after_hash:
            errors.append(f"AFTER_SECTION_SHA256_MISMATCH:{sid}")
        impact = item.get("semantic_impact")
        if not isinstance(impact, str) or impact not in _IMPACTS:
            errors.append(f"SEMANTIC_IMPACT_INVALID:{sid}")
        elif impact == "UNKNOWN":
            errors.append(f"SEMANTIC_IMPACT_UNRESOLVED:{sid}")
        else:
            impacts.append(impact)
        if not _nonempty_ref(item.get("impact_rationale_ref")):
            errors.append(f"IMPACT_RATIONALE_REF_REQUIRED:{sid}")
        affected = item.get("affected_requirement_ids")
        if not isinstance(affected, list) or any(not _nonempty_ref(x) for x in affected):
            errors.append(f"AFFECTED_REQUIREMENT_IDS_INVALID:{sid}")
        if isinstance(impact, str) and impact in {"BREAKING", "BACKWARD_COMPATIBLE"} and not affected:
            errors.append(f"NORMATIVE_CHANGE_REQUIREMENT_IDS_REQUIRED:{sid}")

    if "BREAKING" in impacts:
        derived_class = "MAJOR"
    elif "BACKWARD_COMPATIBLE" in impacts:
        derived_class = "MINOR"
    elif impacts and all(x == "NON_NORMATIVE" for x in impacts):
        derived_class = "PATCH"
    else:
        derived_class = None

    declared_class = manifest.get("declared_change_classification")
    if not isinstance(declared_class, str) or declared_class not in {"MAJOR", "MINOR", "PATCH"}:
        errors.append("DECLARED_CHANGE_CLASSIFICATION_INVALID")
    elif derived_class is not None and declared_class != derived_class:
        errors.append("DECLARED_CHANGE_CLASSIFICATION_DOES_NOT_MATCH_IMPACT")

    if not _nonempty_ref(manifest.get("change_record_ref")):
        errors.append("CHANGE_RECORD_REF_REQUIRED")
    if not _nonempty_ref(manifest.get("approval_decision_ref")):
        errors.append("APPROVAL_DECISION_REF_REQUIRED")
    reviewers = manifest.get("reviewer_refs")
    if not isinstance(reviewers, list) or not reviewers or any(not _nonempty_ref(x) for x in reviewers):
        errors.append("REVIEWER_REFS_REQUIRED")
    transitive_status = manifest.get("transitive_impact_status")
    if not isinstance(transitive_status, str) or transitive_status not in {"INSPECTED", "AT_RISK", "BLOCKED"}:
        errors.append("TRANSITIVE_IMPACT_STATUS_INVALID")
    impact_refs = manifest.get("transitive_impact_refs")
    if not isinstance(impact_refs, list) or not impact_refs or any(not _nonempty_ref(x) for x in impact_refs):
        errors.append("TRANSITIVE_IMPACT_REFS_REQUIRED")

    if derived_class == "MAJOR":
        for field, error in (
            ("migration_strategy_ref", "MIGRATION_STRATEGY_REF_REQUIRED"),
            ("consumer_inventory_ref", "CONSUMER_INVENTORY_REF_REQUIRED"),
            ("owner_approval_ref", "OWNER_APPROVAL_REF_REQUIRED"),
        ):
            if not _nonempty_ref(manifest.get(field)):
                errors.append(error)
        for field, error in (
            ("regression_test_refs", "REGRESSION_TEST_REFS_REQUIRED"),
            ("compatibility_test_refs", "COMPATIBILITY_TEST_REFS_REQUIRED"),
        ):
            values = manifest.get(field)
            if not isinstance(values, list) or not values or any(not _nonempty_ref(x) for x in values):
                errors.append(error)
    elif derived_class == "MINOR":
        if not _nonempty_ref(manifest.get("compatibility_impact_ref")):
            errors.append("COMPATIBILITY_IMPACT_REF_REQUIRED")
        values = manifest.get("compatibility_test_refs")
        if not isinstance(values, list) or not values or any(not _nonempty_ref(x) for x in values):
            errors.append("COMPATIBILITY_TEST_REFS_REQUIRED")
    elif derived_class == "PATCH":
        if not _nonempty_ref(manifest.get("editorial_no_semantic_change_ref")):
            errors.append("EDITORIAL_NO_SEMANTIC_CHANGE_REVIEW_REQUIRED")

    if from_version is not None and to_version is not None and derived_class is not None:
        major, minor, patch = from_version
        new_major, new_minor, new_patch = to_version
        if derived_class == "MAJOR":
            valid = new_major > major and new_minor == 0 and new_patch == 0
        elif derived_class == "MINOR":
            valid = new_major == major and new_minor > minor and new_patch == 0
        else:
            valid = new_major == major and new_minor == minor and new_patch > patch
        if not valid:
            errors.append("VERSION_INCREMENT_DOES_NOT_MATCH_SEMANTIC_IMPACT")

    return tuple(sorted(set(errors)))
