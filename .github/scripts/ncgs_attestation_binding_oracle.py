"""Independent semantic verifier for NCGS human-attestation bindings.

Research-only. This verifies record-to-record consistency, not signature
cryptography, trust-store membership, reviewer authority, or durable storage.
"""

import re


_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def validate_human_attestation_binding(
    evidence,
    attestation,
    expected_reviewed_diff_sha256,
):
    errors = []
    author_type = evidence.get("author_type")

    if author_type not in {"AI", "MIXED"}:
        return tuple()

    if not isinstance(attestation, dict):
        return ("HUMAN_ATTESTATION_OBJECT_REQUIRED",)

    if not isinstance(expected_reviewed_diff_sha256, str) or not _SHA256.fullmatch(
        expected_reviewed_diff_sha256
    ):
        errors.append("EXPECTED_REVIEWED_DIFF_HASH_REQUIRED")

    if evidence.get("human_review_attestation_ref") != attestation.get("attestation_id"):
        errors.append("ATTESTATION_REFERENCE_ID_MISMATCH")

    for field in ("contract_id", "contract_revision", "spec_hash"):
        if evidence.get(field) != attestation.get(field):
            errors.append(f"ATTESTATION_{field.upper()}_MISMATCH")

    if attestation.get("reviewer_type") != "HUMAN":
        errors.append("REVIEWER_MUST_BE_HUMAN")

    if attestation.get("decision") != "ATTESTED":
        errors.append("ATTESTATION_NOT_ACCEPTED")

    reviewer_id = attestation.get("reviewer_id")
    if not isinstance(reviewer_id, str) or not reviewer_id.strip():
        errors.append("AUTHENTICATED_REVIEWER_ID_REQUIRED")

    identity_ref = attestation.get("authenticated_identity_ref")
    if not isinstance(identity_ref, str) or not identity_ref.strip():
        errors.append("AUTHENTICATED_IDENTITY_REFERENCE_REQUIRED")

    scope = attestation.get("review_scope")
    if not isinstance(scope, str) or not scope.strip():
        errors.append("REVIEW_SCOPE_REQUIRED")

    checklist = attestation.get("checklist_results")
    if not isinstance(checklist, list) or not checklist:
        errors.append("REVIEW_CHECKLIST_REQUIRED")
    elif any(
        not isinstance(item, dict) or item.get("result") == "FAIL"
        for item in checklist
    ):
        errors.append("ATTESTED_CHECKLIST_CONTAINS_FAILURE")

    reviewed_hashes = attestation.get("reviewed_artifact_refs")
    if not isinstance(reviewed_hashes, list) or not reviewed_hashes:
        errors.append("REVIEWED_ARTIFACT_HASHES_REQUIRED")
    else:
        evidence_refs = evidence.get("artifact_refs")
        if not isinstance(evidence_refs, list) or not evidence_refs:
            errors.append("EVIDENCE_ARTIFACT_HASHES_REQUIRED")
        else:
            evidence_hashes = [item.get("sha256") for item in evidence_refs
                               if isinstance(item, dict)]
            if len(evidence_hashes) != len(evidence_refs):
                errors.append("INVALID_EVIDENCE_ARTIFACT_REFERENCE")
            if any(not isinstance(value, str) or not _SHA256.fullmatch(value)
                   for value in evidence_hashes):
                errors.append("INVALID_EVIDENCE_ARTIFACT_HASH")
            if len(set(evidence_hashes)) != len(evidence_hashes):
                errors.append("DUPLICATE_EVIDENCE_ARTIFACT_HASH")
            if any(not isinstance(value, str) or not _SHA256.fullmatch(value)
                   for value in reviewed_hashes):
                errors.append("INVALID_REVIEWED_ARTIFACT_HASH")
            if len(set(reviewed_hashes)) != len(reviewed_hashes):
                errors.append("DUPLICATE_REVIEWED_ARTIFACT_HASH")
            if set(reviewed_hashes) != set(evidence_hashes):
                errors.append("REVIEWED_ARTIFACT_HASH_SET_MISMATCH")

    if attestation.get("reviewed_diff_sha256") != expected_reviewed_diff_sha256:
        errors.append("REVIEWED_DIFF_HASH_MISMATCH")

    signature = attestation.get("signature")
    if not isinstance(signature, dict):
        errors.append("SIGNATURE_OBJECT_REQUIRED")
    else:
        if signature.get("algorithm") != "Ed25519":
            errors.append("SIGNATURE_ALGORITHM_UNSUPPORTED")
        for field in ("key_id", "value"):
            value = signature.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"SIGNATURE_{field.upper()}_REQUIRED")

    return tuple(sorted(set(errors)))
