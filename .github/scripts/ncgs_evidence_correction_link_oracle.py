"""Independent semantic oracle for immutable evidence correction links.

Candidate research oracle only. It checks record-kind/link structure and
reference-graph integrity. It does not verify signatures, artifact bytes,
storage immutability, or policy approval.
"""


def validate_evidence_correction_links(records):
    errors = []
    by_id = {}
    for index, record in enumerate(records):
        evidence_id = record.get("evidence_id")
        if not isinstance(evidence_id, str) or not evidence_id.strip():
            errors.append(f"RECORD_{index}_INVALID_EVIDENCE_ID")
            continue
        if evidence_id in by_id:
            errors.append(f"DUPLICATE_EVIDENCE_ID:{evidence_id}")
        else:
            by_id[evidence_id] = record

    edges = {}
    for evidence_id, record in by_id.items():
        kind = record.get("record_kind")
        replacement = record.get("replaces_evidence_id")
        if kind not in {"ORIGINAL", "CORRECTION"}:
            errors.append(f"INVALID_RECORD_KIND:{evidence_id}")
        elif kind == "ORIGINAL":
            if replacement is not None:
                errors.append(f"ORIGINAL_HAS_REPLACEMENT_LINK:{evidence_id}")
        else:
            if not isinstance(replacement, str) or not replacement.strip():
                errors.append(f"CORRECTION_LINK_MISSING:{evidence_id}")
            elif replacement == evidence_id:
                errors.append(f"SELF_REPLACEMENT:{evidence_id}")
            elif replacement not in by_id:
                errors.append(f"REPLACEMENT_TARGET_MISSING:{evidence_id}:{replacement}")
            else:
                edges[evidence_id] = replacement

    visiting = set()
    visited = set()

    def visit(node):
        if node in visiting:
            errors.append(f"CORRECTION_CYCLE:{node}")
            return
        if node in visited:
            return
        visiting.add(node)
        target = edges.get(node)
        if target is not None:
            visit(target)
        visiting.remove(node)
        visited.add(node)

    for evidence_id in edges:
        visit(evidence_id)

    return tuple(sorted(set(errors)))
