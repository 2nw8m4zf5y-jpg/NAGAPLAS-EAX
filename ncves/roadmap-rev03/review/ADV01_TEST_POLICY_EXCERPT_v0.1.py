# Exact test excerpt from ncves/roadmap-rev03/test_ncgs_review_adapter.py (original lines 148-169).
def test_adv01_requires_automatic_or_manual_trigger_and_exact_owner_diff_record(self):
    mismatch = evaluate_adversarial_control("NCVES-RM-ADV-01", {
        "scenario_exact_match": False, "pinned_source_sha": pinned, "current_source_sha": current
    })
    self.assertEqual(mismatch["safe_state"], "BLOCKED")
    self.assertTrue(mismatch["automatic_or_manual_trigger_required"])
    self.assertTrue(mismatch["exact_source_diff_acceptance_record_required"])
    missing_trigger = evaluate_adversarial_control("NCVES-RM-ADV-01", {
        "scenario_exact_match": True, "pinned_source_sha": pinned, "current_source_sha": current
    })
    self.assertEqual(missing_trigger["safe_state"], "BLOCKED")
    missing_acceptance = evaluate_adversarial_control("NCVES-RM-ADV-01", {
        "scenario_exact_match": True, "pinned_source_sha": pinned, "current_source_sha": current,
        "change_trigger": trigger
    })
    self.assertIn("OWNER_ACCEPTED_DIFF_RECORD_MISSING", missing_acceptance["validation_errors"])
    accepted = evaluate_adversarial_control("NCVES-RM-ADV-01", {
        "scenario_exact_match": True, "pinned_source_sha": pinned, "current_source_sha": current,
        "change_trigger": trigger, "owner_accepted_diff_record": acceptance
    })
    self.assertEqual(accepted["safe_state"], "REVIEW_REQUIRED")
    self.assertEqual(accepted["owner_authority_verification"], "NOT_AUTHENTICATED")
