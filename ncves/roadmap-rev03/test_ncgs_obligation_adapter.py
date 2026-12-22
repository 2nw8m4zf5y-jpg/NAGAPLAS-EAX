import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROADMAP = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROADMAP) not in sys.path:
    sys.path.insert(0, str(ROADMAP))

import functional_runner as runner
from adapters.ncgs_obligation import observe_ncgs_obligation
from ncves.engine.ncgs_requirement_analysis import analyze_obligation_candidate
from materialize_ncgs_obligation_fixtures import build_fixtures


class NCGSObligationObservationTests(unittest.TestCase):
    def test_materializes_138_exact_source_bound_fixtures_and_observes_one(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture_root = Path(directory) / "fixtures"
            paths = build_fixtures(ROOT, fixture_root)
            self.assertEqual(len(paths), 138)
            register = json.loads((ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
            binding = {"adapter": {"module": "adapters.ncgs_obligation", "callable": "observe_ncgs_obligation"}, "execution_class": "SUT_EXECUTED", "oracle": None}
            records = [item for item in register["tests"] if item["test_id"].startswith("NCVES-RM-NCGS-OBL-")]
            self.assertEqual(len(records), 138)
            for record in records:
                test_id = record["test_id"]
                fixture = json.loads((fixture_root / Path(record["fixture"])).read_text(encoding="utf-8"))
                runner.validate_fixture(record, fixture)
                observation = observe_ncgs_obligation(record, fixture)
                self.assertTrue(observation["source_line_exact_match"], test_id)
                self.assertEqual(observation["execution_class"], "SUT_EXECUTED", test_id)
                self.assertEqual(observation["observation_type"], "SUT_EXECUTION", test_id)
                self.assertEqual(observation["observation_scope"], "NCGS_OBLIGATION_STRUCTURAL_ANALYSIS_ONLY", test_id)
                self.assertEqual(observation["functional_analysis"]["decision"], "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW", test_id)
                self.assertEqual(observation["functional_analysis"]["validation_errors"], [], test_id)
                self.assertEqual(observation["semantic_verdict"], "NOT_ISSUED")
                self.assertEqual(observation["independent_verification"], "PENDING_INDEPENDENT_AUDITOR")
                result = runner.execute_case(record, fixture_root, binding, Path(directory) / "evidence")
                self.assertEqual(result["functional_execution"], "EXECUTED", test_id)
                self.assertEqual(result["execution_class"], "SUT_EXECUTED", test_id)
                self.assertEqual(result["disposition"], "EXECUTED_PENDING_INDEPENDENT_ORACLE", test_id)
                evidence = json.loads(Path(result["evidence_path"]).read_text(encoding="utf-8"))
                self.assertEqual(evidence["observation"]["semantic_verdict"], "NOT_ISSUED")
                self.assertEqual(evidence["observation"]["functional_analysis"]["decision"], "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW")
                self.assertIsNone(evidence["oracle_result"])
                if test_id.endswith("0138"):
                    self.assertEqual(fixture["payload"]["context_range"]["end_line"], 1067)
                    self.assertEqual(fixture["payload"]["context_range"]["lines"][-1]["line"], 1067)
                    self.assertEqual(fixture["payload"]["context_range"]["lines"][-1]["text"], "Rev0.3.2 is a corrective clarification of Rev0.3.1. Its predecessor bytes remain preserved in Git history under blob `3d11af10bd26cc26ca5cd3a1fe55aee54f1a9c7c`. This amendment resolves the conflict between the generic document-control checklist in §9 and the immutable normative identity rules in §24.4 and §28.2. It does not establish an approval decision, activate NCGS or authorize implementation.")


    def test_terminal_newline_sentinel_is_not_a_source_line(self):
        source = (ROADMAP / "sources" / "SRC-NCGS-REV0.3.2.md").read_text(encoding="utf-8")
        source_lines = source.splitlines()
        self.assertTrue(source.endswith("\n"))
        self.assertEqual(len(source_lines), 1067)
        atomization = json.loads((ROADMAP / "NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.4.json").read_text(encoding="utf-8"))
        candidate = next(item for item in atomization["candidates"] if item["test_id"] == "NCVES-RM-NCGS-OBL-0138")
        self.assertEqual(candidate["context_range"]["end_line"], 1067)
        self.assertEqual(candidate["context_range"]["lines"][-1]["line"], 1067)
        self.assertNotIn(1068, [item["line"] for item in candidate["context_range"]["lines"]])
        record = json.loads((ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
        record = next(item for item in record["tests"] if item["test_id"] == "NCVES-RM-NCGS-OBL-0138")
        corrupted = json.loads(json.dumps(candidate))
        corrupted["context_range"]["end_line"] = 1068
        corrupted["context_range"]["lines"].append({"line": 1068, "text": ""})
        result = analyze_obligation_candidate(record, corrupted, source_lines)
        self.assertEqual(result["decision"], "STRUCTURE_REJECTED")
        self.assertIn("CONTEXT_RANGE_INVALID", result["validation_errors"])

    def test_obligation_analyzer_rejects_atom_index_mismatch(self):
        register = json.loads((ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
        record = next(item for item in register["tests"] if item["test_id"] == "NCVES-RM-NCGS-OBL-0001")
        atomization = json.loads((ROADMAP / "NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.4.json").read_text(encoding="utf-8"))
        candidate = next(item for item in atomization["candidates"] if item["test_id"] == record["test_id"])
        source_lines = (ROADMAP / "sources" / "SRC-NCGS-REV0.3.2.md").read_text(encoding="utf-8").split("\n")
        corrupted = json.loads(json.dumps(candidate))
        corrupted["atom_ids"] = []
        result = analyze_obligation_candidate(record, corrupted, source_lines)
        self.assertEqual(result["decision"], "STRUCTURE_REJECTED")
        self.assertIn("ATOM_ID_INDEX_MISMATCH", result["validation_errors"])

    def test_adapter_rejects_source_line_tampering_even_with_recomputed_fixture_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture_root = Path(directory) / "fixtures"
            build_fixtures(ROOT, fixture_root)
            register = json.loads((ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
            record = next(item for item in register["tests"] if item["test_id"] == "NCVES-RM-NCGS-OBL-0001")
            fixture = json.loads((fixture_root / Path(record["fixture"])).read_text(encoding="utf-8"))
            fixture["payload"]["exact_source_line"] = "tampered"
            fixture["payload_sha256"] = runner.sha256_bytes(runner.canonical_json_bytes(fixture["payload"]))
            with self.assertRaisesRegex(ValueError, "source line differs"):
                observe_ncgs_obligation(record, fixture)


    def test_obligation_0021_numbered_hierarchy_member_is_not_an_active_requirement(self):
        atomization = json.loads((ROADMAP / "NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.4.json").read_text(encoding="utf-8"))
        candidate = next(item for item in atomization["candidates"] if item["test_id"] == "NCVES-RM-NCGS-OBL-0021")
        self.assertEqual(candidate["candidate_disposition"], "TABLE_OR_ENUMERATION_FRAGMENT")
        self.assertEqual(candidate["status"], "CONTEXT_DISPOSITION_PENDING_AUDITOR_REVIEW")
        self.assertEqual(candidate["atom_ids"], [])
        self.assertEqual(candidate["atoms"], [])
        self.assertEqual(candidate["enumerated_items"], [{"line": 186, "text": candidate["exact_source_line"]}])
        retired = {item["atom_id"]: item for item in atomization["retired_atoms"]}
        self.assertIn("NCGS-REQ-0039", retired)
        self.assertIn("NCGS-REQ-0040", retired)
        self.assertIn("list marker", retired["NCGS-REQ-0039"]["retirement_reason"])
        self.assertIn("descriptive taxonomy", retired["NCGS-REQ-0040"]["retirement_reason"])
        self.assertEqual(atomization["summary"]["requirement_atoms"], 281)
        self.assertEqual(atomization["summary"]["unique_atom_ids"], 281)


if __name__ == "__main__":
    unittest.main()
