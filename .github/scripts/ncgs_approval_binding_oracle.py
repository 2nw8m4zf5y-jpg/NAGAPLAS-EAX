"""Independent semantic oracle for NCGS approval-decision binding research.

The decision artifact is hashed as exact stored UTF-8 bytes. The event hash
must bind the reference and digest. This is a research verifier, not a
production trust/identity service; cryptographic signature verification and
authority-registry resolution remain external.
"""
import hashlib
import json
from datetime import datetime


class DuplicateDecisionPropertyError(ValueError):
    """Raised when an immutable decision JSON artifact repeats an object key."""


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateDecisionPropertyError(f"duplicate JSON property: {key}")
        result[key] = value
    return result


def _parse_time(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo is not None else None
    except ValueError:
        return None


def verify_approval_binding(decision, event, decision_bytes, authorized_owner_ids,
                            contract_author_type="HUMAN"):
    errors = []
    try:
        decoded = json.loads(decision_bytes.decode("utf-8"), object_pairs_hook=_unique_object)
        if decoded != decision:
            errors.append("DECISION_BYTES_OBJECT_MISMATCH")
    except (UnicodeDecodeError, json.JSONDecodeError, DuplicateDecisionPropertyError):
        errors.append("DECISION_BYTES_INVALID_JSON")

    digest = hashlib.sha256(decision_bytes).hexdigest()
    if decision.get("decision_type") != "APPROVE":
        errors.append("DECISION_TYPE_NOT_APPROVE")
    if event.get("event_type") != "approve":
        errors.append("EVENT_TYPE_NOT_APPROVE")
    if event.get("from_state") != "IN_REVIEW" or event.get("to_state") != "APPROVED":
        errors.append("APPROVAL_EVENT_STATE_PAIR_INVALID")
    if event.get("actor_type") != "HUMAN":
        errors.append("APPROVAL_EVENT_ACTOR_NOT_HUMAN")

    bindings = (
        ("contract_id", "contract_id", "CONTRACT_ID_MISMATCH"),
        ("contract_revision", "contract_revision", "REVISION_MISMATCH"),
        ("spec_hash", "spec_hash", "SPEC_HASH_MISMATCH"),
    )
    for decision_key, event_key, code in bindings:
        if decision.get(decision_key) != event.get(event_key):
            errors.append(code)

    if event.get("owner_decision_ref") != decision.get("decision_id"):
        errors.append("DECISION_REFERENCE_MISMATCH")
    if event.get("owner_decision_sha256") != digest:
        errors.append("DECISION_DIGEST_MISMATCH")
    if event.get("actor_id") != decision.get("approving_owner_id"):
        errors.append("APPROVER_ACTOR_MISMATCH")
    if decision.get("approving_owner_id") not in set(authorized_owner_ids):
        errors.append("APPROVER_NOT_AUTHORIZED")
    decision_time = _parse_time(decision.get("approved_at"))
    event_time = _parse_time(event.get("occurred_at"))
    if decision_time is None or event_time is None:
        errors.append("DECISION_OR_EVENT_TIME_INVALID")
    elif decision_time > event_time:
        errors.append("APPROVAL_EVENT_PRECEDES_DECISION")

    if contract_author_type in ("AI", "MIXED"):
        attestation_ref = decision.get("human_review_attestation_ref")
        if not attestation_ref or event.get("review_attestation_ref") != attestation_ref:
            errors.append("HUMAN_ATTESTATION_BINDING_MISSING_OR_MISMATCHED")

    return sorted(set(errors))


def verify_bootstrap_manifest_binding(manifest, decision, event, decision_bytes):
    errors = []
    bootstrap = manifest.get("bootstrap_approval", {})
    digest = hashlib.sha256(decision_bytes).hexdigest()
    expected = {
        "contract_id": decision.get("contract_id"),
        "contract_revision": decision.get("contract_revision"),
        "spec_hash": decision.get("spec_hash"),
        "approval_decision_ref": decision.get("decision_id"),
        "approval_decision_sha256": digest,
        "approved_event_ref": event.get("event_id"),
        "approved_event_sha256": event.get("event_hash"),
    }
    for key, value in expected.items():
        if bootstrap.get(key) != value:
            errors.append(f"BOOTSTRAP_BINDING_MISMATCH:{key}")

    entries = [
        item for item in manifest.get("contracts", [])
        if item.get("contract_id") == decision.get("contract_id")
        and item.get("revision") == decision.get("contract_revision")
        and item.get("spec_hash") == decision.get("spec_hash")
    ]
    if len(entries) != 1:
        errors.append("BOOTSTRAP_CONTRACT_ENTRY_NOT_UNIQUE")
    else:
        if entries[0].get("lifecycle_state") != "APPROVED":
            errors.append("BOOTSTRAP_CONTRACT_NOT_APPROVED_STATE")
        if entries[0].get("transition_head") != event.get("event_id"):
            errors.append("BOOTSTRAP_TRANSITION_HEAD_MISMATCH")

    if decision.get("contract_id") in manifest.get("active_normative_set", []):
        errors.append("BOOTSTRAP_CONTRACT_PREMATURELY_ACTIVE")
    return sorted(set(errors))
