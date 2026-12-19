import unittest
from verify_level3_oracle_boundary import (
    EXPECTED_ORACLE_AUTHOR,
    validate_control_observation,
    validate_method_results,
    validate_source_capture,
)

class Level3OracleBoundaryTests(unittest.TestCase):
    def test_method_replay_requires_real_assertion_pass_and_zero_failure_counters(self):
        good = {"method_results": [{
            "assertions_passed": True, "tests_run": 1, "failures": 0, "errors": 0,
            "skipped": 0, "expected_failures": 0, "unexpected_successes": 0
        }]}
        self.assertEqual(validate_method_results(good), [])
        bad = {"method_results": [{
            "assertions_passed": True, "tests_run": 1, "failures": 1, "errors": 0,
            "skipped": 0, "expected_failures": 0, "unexpected_successes": 0
        }]}
        self.assertTrue(validate_method_results(bad))

    def test_control_requires_safe_state_reason_and_no_normative_activation(self):
        good = {
            "semantic_verdict": "NOT_ISSUED",
            "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
            "adversarial_control_observation": {
                "safe_state": "BLOCKED", "reason": "missing independent review",
                "normative_activation_allowed": False
            }
        }
        self.assertEqual(validate_control_observation(good), [])
        bad = {
            "semantic_verdict": "PASS",
            "independent_verification": "VERIFIED",
            "adversarial_control_observation": {
                "safe_state": "APPROVED", "reason": "",
                "normative_activation_allowed": True
            }
        }
        self.assertTrue(validate_control_observation(bad))

    def test_source_capture_must_remain_pending_semantic_review(self):
        good = {
            "semantic_verdict": "NOT_ISSUED",
            "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
            "functional_analysis": {
                "decision": "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW",
                "validation_errors": [],
                "semantic_verdict": "NOT_ISSUED",
                "independent_verification": "PENDING_INDEPENDENT_AUDITOR"
            }
        }
        self.assertEqual(validate_source_capture(good), [])
        bad = {
            "semantic_verdict": "PASS",
            "independent_verification": "VERIFIED",
            "functional_analysis": {
                "decision": "ACCEPTED", "validation_errors": ["missing atom"],
                "semantic_verdict": "PASS", "independent_verification": "VERIFIED"
            }
        }
        self.assertTrue(validate_source_capture(bad))

    def test_frozen_register_requires_independent_auditor_author(self):
        self.assertIn("Independent Auditor", EXPECTED_ORACLE_AUTHOR)
        self.assertIn("specification author only", EXPECTED_ORACLE_AUTHOR)

if __name__ == "__main__":
    unittest.main()
