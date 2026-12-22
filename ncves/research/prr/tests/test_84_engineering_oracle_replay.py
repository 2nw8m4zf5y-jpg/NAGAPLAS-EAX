from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class EngineeringOracleReplayTests(unittest.TestCase):
    def test_84_case_reference_replay_is_complete_but_not_independent_acceptance(self):
        schema = json.loads((ROOT / "PRR_84_ENGINEERING_ORACLE_REPLAY_SCHEMA.json").read_text(encoding="utf-8"))
        artifact = json.loads((ROOT / "PRR_84_ENGINEERING_ORACLE_REPLAY_v0.1.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER).validate(artifact)

        results = artifact["results"]
        test_ids = [item["test_id"] for item in results]
        self.assertEqual(len(results), 84)
        self.assertEqual(len(set(test_ids)), 84)
        self.assertTrue(all(item["matched"] is True for item in results))
        self.assertTrue(all(not item["validation_errors"] for item in results))
        self.assertTrue(all(item["reference_status"] == "ENGINEERING_CANDIDATE_ONLY" for item in results))
        self.assertTrue(all(item["semantic_verdict"] == "NOT_ISSUED" for item in results))
        self.assertTrue(all(item["independent_verification"] == "PENDING_INDEPENDENT_AUDITOR" for item in results))

        summary = artifact["summary"]
        self.assertEqual(summary["sut_cases_selected"], 84)
        self.assertEqual(summary["engineering_reference_matches"], 84)
        self.assertEqual(summary["engineering_reference_mismatches"], 0)
        self.assertEqual(summary["validation_errors"], 0)
        self.assertEqual(summary["family_counts"], {
            "PHASE": 14, "GATE": 12, "AC": 22, "DEP": 2,
            "FINDING": 10, "COMP": 20, "GOV": 4,
        })

        self.assertEqual(artifact["independent_verdicts"], 0)
        self.assertEqual(artifact["independent_verification"], "PENDING_INDEPENDENT_AUDITOR")
        self.assertEqual(artifact["owner_acceptance"], "NOT_REQUESTED")
        self.assertFalse(artifact["oracle_source"]["imports_production_engine"])
        self.assertFalse(artifact["oracle_source"]["imports_functional_adapter"])
        self.assertGreaterEqual(len(artifact["common_mode_risks"]), 4)


if __name__ == "__main__":
    unittest.main()
