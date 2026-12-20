"""Validation and cross-reference checks for Level-8 orchestration records."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from jsonschema import Draft202012Validator, FormatChecker

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "record.schema.json"
WORK_PACKAGE_PREFIX = "WPK-"


def load_json(path: str | Path) -> Any:
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_schema() -> dict[str, Any]:
    schema = load_json(SCHEMA_PATH)
    Draft202012Validator.check_schema(schema)
    return schema


def validate_l8_record(record: Any, schema: dict[str, Any] | None = None) -> list[str]:
    """Return deterministic schema errors for one L8 orchestration record."""
    try:
        selected = schema if schema is not None else load_schema()
        validator = Draft202012Validator(selected, format_checker=FormatChecker())
        errors = sorted(
            validator.iter_errors(record),
            key=lambda error: (list(map(str, error.absolute_path)), error.message),
        )
    except Exception as exc:
        return [f"SCHEMA_DEFINITION:{type(exc).__name__}:{exc}"]
    return [
        "SCHEMA:" + "/".join(map(str, error.absolute_path)) + ":" + error.message
        for error in errors
    ]


def validate_l8_records(
    records: Iterable[dict[str, Any]],
    core_registry: dict[str, Any] | None = None,
) -> list[str]:
    """Validate schemas, unique L8 IDs, work-package DAG references and optional core refs."""
    items = list(records)
    errors: list[str] = []
    by_id: dict[str, dict[str, Any]] = {}

    for index, item in enumerate(items):
        record_errors = validate_l8_record(item)
        if record_errors:
            errors.extend(f"RECORD[{index}]:{error}" for error in record_errors)
            continue
        identity = item["id"]
        if identity in by_id:
            errors.append(f"DUPLICATE_L8_ID:{identity}")
        else:
            by_id[identity] = item

    work_packages = {
        identity: record for identity, record in by_id.items()
        if record.get("record_type") == "WORK_PACKAGE"
    }
    for identity, package in work_packages.items():
        for dependency in package.get("dependencies", []):
            if dependency not in work_packages:
                errors.append(f"DANGLING_WORK_PACKAGE_DEPENDENCY:{identity}:{dependency}")
            if dependency == identity:
                errors.append(f"SELF_DEPENDENT_WORK_PACKAGE:{identity}")

    # Kahn's algorithm detects cycles only in the work-package prerequisite graph.
    # Other relationship types, especially CONFLICTS_WITH, are not forced into a DAG.
    indegree = {identity: 0 for identity in work_packages}
    dependents = {identity: [] for identity in work_packages}
    for identity, package in work_packages.items():
        for dependency in package.get("dependencies", []):
            if dependency in work_packages and dependency != identity:
                indegree[identity] += 1
                dependents[dependency].append(identity)
    ready = sorted(identity for identity, degree in indegree.items() if degree == 0)
    visited_count = 0
    while ready:
        current = ready.pop(0)
        visited_count += 1
        for dependent in sorted(dependents[current]):
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                ready.append(dependent)
                ready.sort()
    if visited_count != len(work_packages):
        cyclic = sorted(identity for identity, degree in indegree.items() if degree > 0)
        errors.append("WORK_PACKAGE_DEPENDENCY_CYCLE:" + ",".join(cyclic))

    if core_registry is not None:
        collections = core_registry.get("records", {})
        core_ids = {
            record.get("id")
            for collection in collections.values()
            for record in collection
            if isinstance(record, dict)
        }
        for identity, item in by_id.items():
            references: list[str] = []
            if item.get("record_type") == "EXTRACTED_FRAGMENT":
                references.append(item["source_id"])
            elif item.get("record_type") == "RESEARCH_RESULT":
                references.append(item["requirement_id"])
            elif item.get("record_type") == "WORK_PACKAGE":
                references.extend(item.get("requirement_ids", []))
                references.extend(item.get("evidence_refs", []))
            for reference in references:
                if reference not in core_ids:
                    errors.append(f"DANGLING_CORE_REFERENCE:{identity}:{reference}")

    return sorted(set(errors))
