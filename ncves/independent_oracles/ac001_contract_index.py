"""Independent reference oracle for the NCGS-AC-001 contract-index vector.

The oracle intentionally uses sorted grouping and Counter aggregation rather
than the production validator's seen-pair set and per-contract increment loop.
It imports no production code and is used only by differential tests.
"""
from collections import Counter
from itertools import groupby
from typing import Any, Iterable, Mapping


def independent_contract_index_errors(
    records: Iterable[Mapping[str, Any]],
) -> list[str]:
    """Return expected contract-index errors using an independent algorithm."""
    normalized: list[tuple[str, str, bool]] = []
    errors: set[str] = set()

    for record in records:
        contract_id = record.get("contract_id")
        revision = record.get("revision")
        if not contract_id or not revision:
            errors.add("CONTRACT_ID_OR_REVISION_MISSING")
            continue
        normalized.append(
            (
                str(contract_id),
                str(revision),
                record.get("is_current_revision") is True,
            )
        )

    normalized.sort(key=lambda item: (item[0], item[1]))

    for (contract_id, revision), grouped in groupby(
        normalized, key=lambda item: (item[0], item[1])
    ):
        if sum(1 for _ in grouped) > 1:
            errors.add(f"DUPLICATE_CONTRACT_REVISION:{contract_id}:{revision}")

    current_counts = Counter(
        contract_id
        for contract_id, _revision, is_current in normalized
        if is_current
    )
    for contract_id, count in current_counts.items():
        if count > 1:
            errors.add(f"MULTIPLE_CURRENT_REVISIONS:{contract_id}")

    return sorted(errors)
