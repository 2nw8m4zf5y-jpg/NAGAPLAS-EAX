import unittest
from verify_level3_oracle_boundary import (
    EXPECTED_ORACLE_AUTHOR, validate_control_observation,
    validate_method_results, validate_source_capture, summarize_oracle_coverage,
)

class Level3OracleBoundaryTests(unittest.TestCase):
    def test_assignment_alone_does_not_increment_lifecycle(self):
        summary = summarize_oracle_coverage(
            [{"test_id":"CASE-001","oracle_author":EXPECTED_ORACLE_AUTHOR,"independent_oracle_required":True}], []
        )
        self.assertEqual(summary["cases_assigned_to_auditor_oracle_authority_count"],1)
        for key in ("independent_oracle_authored_count","independent_oracle_executed_count",
                    "independent_oracle_verified_count","independent_verdicts_issued_count",
                    "independently_accepted_count"):
            self.assertEqual(summary[key],0)

    def test_engineering_json_cannot_authenticate_auditor_lifecycle(self):
        summary=summarize_oracle_coverage(
            [{"test_id":"CASE-001","oracle_author":EXPECTED_ORACLE_AUTHOR,"independent_oracle_required":True}],
            [{"test_id":"CASE-001","author_role":"Independent Auditor","authored":True,
              "executed":True,"verified":True,"verdict_issued":True,"accepted":True}],
        )
        for key in ("independent_oracle_authored_count","independent_oracle_executed_count",
                    "independent_oracle_verified_count","independent_verdicts_issued_count",
                    "independently_accepted_count"):
            self.assertEqual(summary[key],0)
        self.assertEqual(summary["auditor_trust_model_status"],"UNAVAILABLE_FAIL_CLOSED")

    def test_method_replay_requires_real_assertion_pass_and_zero_failure_counters(self):
        good={"method_results":[{"assertions_passed":True,"tests_run":1,"failures":0,"errors":0,
            "skipped":0,"expected_failures":0,"unexpected_successes":0}]}
        self.assertEqual(validate_method_results(good),[])
        bad={"method_results":[{"assertions_passed":True,"tests_run":1,"failures":1,"errors":0,
            "skipped":0,"expected_failures":0,"unexpected_successes":0}]}
        self.assertTrue(validate_method_results(bad))

    def test_control_requires_safe_state_reason_and_no_normative_activation(self):
        good={"semantic_verdict":"NOT_ISSUED","independent_verification":"PENDING_INDEPENDENT_AUDITOR",
            "adversarial_control_observation":{"safe_state":"BLOCKED","reason":"pending independent review",
            "normative_activation_allowed":False}}
        self.assertEqual(validate_control_observation(good),[])
        bad={"semantic_verdict":"PASS","independent_verification":"VERIFIED",
            "adversarial_control_observation":{"safe_state":"APPROVED","reason":"",
            "normative_activation_allowed":True}}
        self.assertTrue(validate_control_observation(bad))

    def test_source_capture_must_remain_pending_semantic_review(self):
        good={"semantic_verdict":"NOT_ISSUED","independent_verification":"PENDING_INDEPENDENT_AUDITOR",
            "functional_analysis":{"decision":"STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW",
            "validation_errors":[],"semantic_verdict":"NOT_ISSUED",
            "independent_verification":"PENDING_INDEPENDENT_AUDITOR"}}
        self.assertEqual(validate_source_capture(good),[])
        bad={"semantic_verdict":"PASS","independent_verification":"VERIFIED",
            "functional_analysis":{"decision":"ACCEPTED","validation_errors":["missing atom"],
            "semantic_verdict":"PASS","independent_verification":"VERIFIED"}}
        self.assertTrue(validate_source_capture(bad))

    def test_register_assignment_is_not_identity_authentication(self):
        self.assertIn("Independent Auditor",EXPECTED_ORACLE_AUTHOR)
        self.assertIn("specification author only",EXPECTED_ORACLE_AUTHOR)

if __name__=="__main__":
    unittest.main()
