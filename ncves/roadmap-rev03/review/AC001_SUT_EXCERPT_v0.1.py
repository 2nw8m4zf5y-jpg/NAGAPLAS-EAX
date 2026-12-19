# Exact SUT excerpt from ncves/engine/ncgs_conformance.py (original lines 764-784).
def validate_contract_index(records: Iterable[Mapping[str, Any]]) -> list[str]:
    records = [dict(x) for x in records]
    seen_pairs: set[tuple[str, str]] = set()
    current_by_contract: dict[str, int] = defaultdict(int)
    errors: list[str] = []
    for record in records:
        cid, revision = record.get("contract_id"), record.get("revision")
        if not cid or not revision:
            errors.append("CONTRACT_ID_OR_REVISION_MISSING")
            continue
        pair = (str(cid), str(revision))
        if pair in seen_pairs:
            errors.append(f"DUPLICATE_CONTRACT_REVISION:{cid}:{revision}")
        seen_pairs.add(pair)
        if record.get("is_current_revision") is True:
            current_by_contract[str(cid)] += 1
    for cid, count in current_by_contract.items():
        if count > 1:
            errors.append(f"MULTIPLE_CURRENT_REVISIONS:{cid}")
    return sorted(set(errors))

# Original regression test excerpt from ncves/tests/test_ncgs_conformance.py (original lines 539-547).
records = [
    {"contract_id": "C-1", "revision": "1.0", "is_current_revision": True},
    {"contract_id": "C-1", "revision": "1.0", "is_current_revision": True},
    {"contract_id": "C-1", "revision": "2.0", "is_current_revision": True},
]
errors = validate_contract_index(records)
assert "DUPLICATE_CONTRACT_REVISION:C-1:1.0" in errors
assert "MULTIPLE_CURRENT_REVISIONS:C-1" in errors
