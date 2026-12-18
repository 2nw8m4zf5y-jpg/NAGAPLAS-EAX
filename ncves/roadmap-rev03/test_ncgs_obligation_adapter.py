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
from materialize_ncgs_obligation_fixtures import build_fixtures


class NCGSObligationObservationTests(unittest.TestCase):
    def test_materializes_138_exact_source_bound_fixtures_and_observes_one(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture_root = Path(directory) / "fixtures"
            paths = build_fixtures(ROOT, fixture_root)
            self.assertEqual(len(paths), 138)
            register = json.loads((ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
            binding = {"adapter": {"module": "adapters.ncgs_obligation", "callable": "observe_ncgs_obligation"}, "oracle": None}
            for test_id in ("NCVES-RM-NCGS-OBL-0001", "NCVES-RM-NCGS-OBL-0138"):
                record = next(item for item in register["tests"] if item["test_id"] == test_id)
                fixture = json.loads((fixture_root / Path(record["fixture"])).read_text(encoding="utf-8"))
                runner.validate_fixture(record, fixture)
                observation = observe_ncgs_obligation(record, fixture)
                self.assertTrue(observation["source_line_exact_match"])
                self.assertEqual(observation["semantic_verdict"], "NOT_ISSUED")
                self.assertEqual(observation["independent_verification"], "PENDING_INDEPENDENT_AUDITOR")
                result = runner.execute_case(record, fixture_root, binding, Path(directory) / "evidence")
                self.assertEqual(result["functional_execution"], "SOURCE_CAPTURED")
                self.assertEqual(result["execution_class"], "SOURCE_CAPTURE_ONLY")
                self.assertEqual(result["disposition"], "SOURCE_CAPTURE_ONLY")
                evidence = json.loads(Path(result["evidence_path"]).read_text(encoding="utf-8"))
                self.assertEqual(evidence["observation"]["semantic_verdict"], "NOT_ISSUED")
                self.assertIsNone(evidence["oracle_result"])
                if test_id.endswith("0138"):
                    self.assertEqual(fixture["payload"]["context_range"]["lines"][-1]["line"], 1068)
                    self.assertEqual(fixture["payload"]["context_range"]["lines"][-1]["text"], "")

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


if __name__ == "__main__":
    unittest.main()
