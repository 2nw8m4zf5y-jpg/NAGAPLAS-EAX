"""Independent semantic checks for NCGS revocation impact-scope completeness.

Candidate research oracle only. It does not authenticate the issuer, verify
signatures, apply revocations, or recompute downstream requirement states.
"""

IMPACT_FIELDS = (
    "affected_contract_ids",
    "affected_requirement_ids",
    "affected_decision_ids",
    "affected_baseline_ids",
)


def validate_revocation_impact_scope(record):
    errors = []
    for field in IMPACT_FIELDS:
        if field not in record:
            errors.append(f"MISSING_{field.upper()}")
            continue
        values = record[field]
        if not isinstance(values, list):
            errors.append(f"INVALID_{field.upper()}_TYPE")
            continue
        if any(not isinstance(value, str) or not value.strip() for value in values):
            errors.append(f"INVALID_{field.upper()}_VALUE")
        if len(values) != len(set(values)):
            errors.append(f"DUPLICATE_{field.upper()}")
    return tuple(sorted(set(errors)))
