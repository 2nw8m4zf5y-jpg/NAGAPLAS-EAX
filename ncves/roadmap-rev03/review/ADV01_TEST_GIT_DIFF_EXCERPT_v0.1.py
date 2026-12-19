# Exact test excerpt from ncves/roadmap-rev03/test_ncgs_review_adapter.py (original lines 214-237).
def test_adv01_hashes_exact_git_diff_bytes_and_rejects_fabrication(self):
    valid = evaluate_adversarial_control("NCVES-RM-ADV-01", scenario, repo_root=root)
    self.assertEqual(valid["safe_state"], "REVIEW_REQUIRED")
    self.assertTrue(valid["source_diff_bytes_verified"])
    self.assertEqual(valid["source_diff_evidence"]["diff_sha256"], digest)
    forged = json.loads(json.dumps(scenario))
    forged["source_diff"]["diff_sha256"] = "c" * 64
    forged["change_trigger"]["diff_sha256"] = "c" * 64
    forged["owner_accepted_diff_record"]["diff_sha256"] = "c" * 64
    rejected = evaluate_adversarial_control("NCVES-RM-ADV-01", forged, repo_root=root)
    self.assertEqual(rejected["safe_state"], "BLOCKED")
    self.assertIn("SOURCE_DIFF_DIGEST_DOES_NOT_MATCH_ACTUAL_BYTES", rejected["validation_errors"])
    wrong_base = json.loads(json.dumps(scenario))
    wrong_base["source_diff"]["base_blob_sha"] = "0" * 40
    self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-01", wrong_base, repo_root=root)["safe_state"], "BLOCKED")
    missing_diff = json.loads(json.dumps(scenario))
    missing_diff["source_diff"] = None
    self.assertIn("SOURCE_DIFF_BYTES_OR_REVISIONS_MISSING", evaluate_adversarial_control("NCVES-RM-ADV-01", missing_diff, repo_root=root)["validation_errors"])
