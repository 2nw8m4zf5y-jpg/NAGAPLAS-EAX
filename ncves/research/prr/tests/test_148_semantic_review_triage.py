from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class SemanticReviewTriageTests(unittest.TestCase):
    def test_148_case_triage_is_complete_source_bound_and_not_misclassified_as_sut(self):
        schema = json.loads((ROOT / "PRR_148_SEMANTIC_REVIEW_TRIAGE_SCHEMA.json").read_text(encoding="utf-8"))
        artifact = json.loads((ROOT / "PRR_148_SEMANTIC_REVIEW_TRIAGE_v0.1.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER).validate(artifact)

        records = artifact["records"]
        test_ids = [record["test_id"] for record in records]
        self.assertEqual(len(test_ids), 148)
        self.assertEqual(len(set(test_ids)), 148)
        self.assertEqual(sum(r["case_type"] == "NCGS_OBLIGATION_SEMANTIC_REVIEW" for r in records), 138)
        self.assertEqual(sum(r["case_type"] == "NCGS_CORE_PRINCIPLE_SEMANTIC_REVIEW" for r in records), 10)
        self.assertTrue(all(r["execution_interpretation"] == "SEMANTIC_SOURCE_REVIEW_TASK_NOT_A_SOFTWARE_SUT_FUNCTIONAL_TEST" for r in records))
        self.assertTrue(all(r["triage_status"] == "PRELIMINARY_ENGINEERING_TRIAGE_ONLY" for r in records))
        self.assertTrue(all(r["independent_verdict"] == "PENDING_INDEPENDENT_AUDITOR" for r in records))

        summary = artifact["summary"]
        self.assertEqual(summary["candidate_ambiguity_flags"], 60)
        self.assertEqual(summary["atom_ambiguity_flags"], 64)
        self.assertEqual(summary["atoms_unspecified_normative_strength"], 101)
        self.assertEqual(summary["atoms_actor_not_explicit"], 259)
        self.assertEqual(summary["applicability_pending_atoms"], 281)
        self.assertEqual(summary["independent_verdicts"], 0)

        sources = artifact["source_bindings"]
        self.assertEqual(len(sources), 3)
        self.assertTrue(all(len(source["commit_sha"]) == 40 and len(source["blob_sha"]) == 40 for source in sources))


if __name__ == "__main__":
    unittest.main()
