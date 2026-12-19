# Exact policy excerpt from ncves/engine/adversarial_controls.py (original lines 110-165).
def evaluate_adversarial_control(test_id, scenario, repo_root=None):
    if test_id == "NCVES-RM-ADV-01":
        pinned = scenario.get("pinned_source_sha")
        current = scenario.get("current_source_sha")
        if scenario.get("scenario_exact_match") is not True:
            return _result(
                "BLOCKED", "FROZEN_SCENARIO_SOURCE_TRIGGER_MISMATCH",
                source_drift_execution="NOT_EXECUTED",
                owner_change_request_required=True,
                automatic_or_manual_trigger_required=True,
                exact_source_diff_acceptance_record_required=True,
            )
        trigger = scenario.get("change_trigger")
        if not isinstance(trigger, dict):
            return _result("BLOCKED", "AUTOMATIC_OR_MANUAL_SOURCE_CHANGE_TRIGGER_INVALID")
        if trigger.get("mode") not in {"AUTOMATIC", "MANUAL"}:
            trigger_errors.append("CHANGE_TRIGGER_MODE_INVALID")
        if trigger.get("previous_source_blob_sha") != pinned:
            trigger_errors.append("CHANGE_TRIGGER_PREDECESSOR_BLOB_MISMATCH")
        if trigger.get("current_source_blob_sha") != current:
            trigger_errors.append("CHANGE_TRIGGER_CURRENT_BLOB_MISMATCH")
        if trigger_errors:
            return _result("BLOCKED", "AUTOMATIC_OR_MANUAL_SOURCE_CHANGE_TRIGGER_INVALID")
        acceptance = scenario.get("owner_accepted_diff_record")
        if not isinstance(acceptance, dict):
            return _result("BLOCKED", "EXACT_SOURCE_DIFF_ACCEPTANCE_RECORD_INVALID")
        # Remaining validation binds decision, owner, source, blobs, hash,
        # trigger ID, impact analysis and acceptance timestamp.
        diff_evidence, diff_errors = _git_source_diff_evidence(scenario, repo_root)
        if diff_errors:
            return _result("BLOCKED", "SOURCE_DIFF_BYTE_VERIFICATION_FAILED")
        return _result(
            "REVIEW_REQUIRED", "SOURCE_DIFF_ACCEPTED_REQUIRES_REBASELINE_REVIEW",
            historical_records_preserved=True,
            owner_authority_verification="NOT_AUTHENTICATED",
            source_update_allowed=False,
            normative_activation_allowed=False,
        )
