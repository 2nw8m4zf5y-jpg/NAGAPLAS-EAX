"""Research candidate verifier for NCGS §14.1 / §24.6 revision lineage.

It validates predecessor existence, acyclic lineage and declared SemVer
classification. It cannot infer whether a diff is semantically breaking,
backward-compatible or editorial; that classification remains reviewed input.
"""
from __future__ import annotations

import re
from typing import Any, Iterable

_CONTRACT_ID = re.compile(r"^[A-Z][A-Z0-9-]{2,63}$")
_SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
_CLASSIFICATIONS = {"MAJOR", "MINOR", "PATCH"}


class RevisionLineageError(ValueError):
    pass


def _parse_revision(value: Any):
    if not isinstance(value, str):
        return None
    match = _SEMVER.fullmatch(value)
    if not match:
        return None
    try:
        return tuple(int(part) for part in match.groups())
    except ValueError:
        return None


def validate_revision_lineage(
    candidate: dict[str, Any],
    existing_records: Iterable[dict[str, Any]],
) -> tuple[str, ...]:
    errors = []
    if not isinstance(candidate, dict):
        return ("REVISION_CANDIDATE_MUST_BE_OBJECT",)
    contract_id = candidate.get("contract_id")
    revision = candidate.get("revision")
    predecessor = candidate.get("predecessor_revision")
    classification = candidate.get("change_classification")
    if not isinstance(contract_id, str) or not _CONTRACT_ID.fullmatch(contract_id):
        errors.append("CONTRACT_ID_INVALID")
    current_version = _parse_revision(revision)
    if current_version is None:
        errors.append("REVISION_SEMVER_INVALID")

    try:
        records = list(existing_records)
    except TypeError:
        return tuple(sorted(set(errors + ["EXISTING_LINEAGE_MUST_BE_COLLECTION"])))
    by_revision = {}
    records_by_revision = {}
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            errors.append(f"EXISTING_LINEAGE_RECORD_INVALID:{index}")
            continue
        if record.get("contract_id") != contract_id:
            errors.append(f"EXISTING_LINEAGE_CONTRACT_MISMATCH:{index}")
            continue
        existing_revision = record.get("revision")
        if _parse_revision(existing_revision) is None:
            errors.append(f"EXISTING_LINEAGE_REVISION_INVALID:{index}")
            continue
        if existing_revision in by_revision:
            errors.append(f"DUPLICATE_REGISTERED_REVISION:{existing_revision}")
            continue
        existing_predecessor = record.get("predecessor_revision")
        if existing_predecessor is not None and _parse_revision(existing_predecessor) is None:
            errors.append(f"EXISTING_PREDECESSOR_REVISION_INVALID:{existing_revision}")
            continue
        by_revision[existing_revision] = existing_predecessor
        records_by_revision[existing_revision] = record

    roots = [revision for revision, predecessor in by_revision.items() if predecessor is None]
    if by_revision and len(roots) != 1:
        errors.append("EXISTING_LINEAGE_ROOT_COUNT_INVALID")
    for existing_revision, record in records_by_revision.items():
        existing_predecessor = by_revision[existing_revision]
        existing_classification = record.get("change_classification")
        if existing_predecessor is None:
            if existing_classification is not None:
                errors.append(f"EXISTING_ROOT_CLASSIFICATION_INVALID:{existing_revision}")
            continue
        if not isinstance(existing_classification, str) or existing_classification not in _CLASSIFICATIONS:
            errors.append(f"EXISTING_CHANGE_CLASSIFICATION_INVALID:{existing_revision}")
            continue
        previous_version = _parse_revision(existing_predecessor)
        existing_version = _parse_revision(existing_revision)
        if previous_version is not None and existing_version is not None:
            major, minor, patch = previous_version
            new_major, new_minor, new_patch = existing_version
            if existing_classification == "MAJOR":
                valid = new_major > major and new_minor == 0 and new_patch == 0
            elif existing_classification == "MINOR":
                valid = new_major == major and new_minor > minor and new_patch == 0
            else:
                valid = new_major == major and new_minor == minor and new_patch > patch
            if not valid:
                errors.append(f"EXISTING_CHANGE_CLASSIFICATION_VERSION_MISMATCH:{existing_revision}")

    for start in by_revision:
        visited = set()
        current = start
        while current is not None and current in by_revision:
            if current in visited:
                errors.append("EXISTING_REVISION_LINEAGE_CYCLE")
                break
            visited.add(current)
            current = by_revision[current]
        if current is not None and current not in by_revision:
            errors.append(f"EXISTING_PREDECESSOR_NOT_REGISTERED:{current}")

    if isinstance(revision, str) and revision in by_revision:
        errors.append("REVISION_ALREADY_REGISTERED")
    if not records:
        if predecessor is not None:
            errors.append("INITIAL_REVISION_MUST_NOT_HAVE_PREDECESSOR")
        if classification is not None:
            errors.append("INITIAL_REVISION_CLASSIFICATION_MUST_BE_NULL")
        return tuple(sorted(set(errors)))

    if not isinstance(predecessor, str) or predecessor not in by_revision:
        errors.append("PREDECESSOR_REVISION_NOT_REGISTERED")
        previous_version = None
    else:
        previous_version = _parse_revision(predecessor)

    if not isinstance(classification, str) or classification not in _CLASSIFICATIONS:
        errors.append("CHANGE_CLASSIFICATION_INVALID")
    elif current_version is not None and previous_version is not None:
        major, minor, patch = previous_version
        new_major, new_minor, new_patch = current_version
        if classification == "MAJOR":
            valid = new_major > major and new_minor == 0 and new_patch == 0
        elif classification == "MINOR":
            valid = new_major == major and new_minor > minor and new_patch == 0
        else:
            valid = new_major == major and new_minor == minor and new_patch > patch
        if not valid:
            errors.append("CHANGE_CLASSIFICATION_VERSION_INCREMENT_MISMATCH")
    return tuple(sorted(set(errors)))
