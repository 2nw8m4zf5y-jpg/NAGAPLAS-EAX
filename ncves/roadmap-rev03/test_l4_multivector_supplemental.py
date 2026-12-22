from __future__ import annotations

import hashlib
import json
import os
import re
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
from adapters.ncgs_review import observe_adversarial_locator, observe_ncgs_principle
from adapters.remaining import observe_remaining
from l4_reference_oracle import (
    verify_adversarial_candidate,
    verify_obligation_candidate,
    verify_principle_coverage,
    verify_remaining_candidate,
)
from materialize_ncgs_obligation_fixtures import build_fixtures as build_obligation_fixtures
from materialize_ncgs_review_fixtures import build_fixtures as build_review_fixtures
from materialize_remaining_fixtures import build_fixtures as build_remaining_fixtures


def _blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class L4MultiVectorSupplementalExecutionTests(unittest.TestCase):
    """One separately discoverable test per source/locator/remaining case.

    These tests supplement the frozen register. They do not rewrite its
    execution classes, semantic verdicts, normative authority or acceptance.
    """

    @classmethod
    def setUpClass(cls):
        cls._temporary = tempfile.TemporaryDirectory(prefix="ncves-l4-multivector-")
        cls._root = Path(cls._temporary.name)
        cls._fixture_root = cls._root / "fixtures"
        cls._evidence_root = cls._root / "evidence"
        cls._evidence_root.mkdir(parents=True, exist_ok=True)
        build_obligation_fixtures(ROOT, cls._fixture_root)
        build_review_fixtures(ROOT, cls._fixture_root)
        build_remaining_fixtures(ROOT, cls._fixture_root)
        cls._register = json.loads((ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
        cls._records = {item["test_id"]: item for item in cls._register["tests"]}
        cls._source_lines = (ROADMAP / "sources" / "SRC-NCGS-REV0.3.2.md").read_text(encoding="utf-8").splitlines()
        cls._atomization = json.loads((ROADMAP / "NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.3.json").read_text(encoding="utf-8"))
        cls._results: list[dict] = []

    @classmethod
    def tearDownClass(cls):
        if len(cls._results) != 249:
            raise AssertionError(f"expected 249 supplemental case results, got {len(cls._results)}")
        report = {
            "report_id": "NCVES-REV03-L4-MULTIVECTOR-SUPPLEMENTAL-EXECUTION-001",
            "classification": "ENGINEERING_SUPPLEMENTAL_EXECUTION_AND_REFERENCE_CANDIDATE",
            "source_commit_sha": os.environ.get("GITHUB_SHA", "LOCAL_UNPINNED"),
            "test_source_blob_sha": _blob_sha(Path(__file__).read_bytes()),
            "oracle_source_blob_sha": _blob_sha((ROADMAP / "l4_reference_oracle.py").read_bytes()),
            "frozen_register_mutated": False,
            "normative_mode": "OFF",
            "general_phase_b": "CLOSED",
            "semantic_verdicts_issued": 0,
            "independent_acceptances_issued": 0,
            "case_count": len(cls._results),
            "case_results": sorted(cls._results, key=lambda item: item["test_id"]),
            "limitations": [
                "The 138 NCGS obligation cases are structural atomization/source-analysis executions only; no semantic requirement verdict is issued.",
                "The 10 NCGS principle cases verify exact source coverage structure only; they do not prove complete normative implementation.",
                "The 17 ADV observations remain engineering SUT observations; normative ambiguity and independent semantic verdicts remain with the Independent Auditor.",
                "The 84 remaining cases use Engineering-authored reference candidates; they are not Independent Auditor oracles.",
                "No source-only or control-observed frozen-register classification is rewritten by this supplemental report.",
            ],
        }
        output = ROADMAP / "generated-preflight" / "NCVES_REV03_L4_MULTIVECTOR_SUPPLEMENTAL_EXECUTION_v0.1.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        readback = json.loads(output.read_text(encoding="utf-8"))
        if readback.get("case_count") != len(cls._results):
            raise AssertionError("supplemental report read-back count mismatch")
        cls._temporary.cleanup()

    def _fixture(self, record):
        path = self._fixture_root / Path(record["fixture"])
        raw = path.read_bytes()
        fixture = json.loads(raw.decode("utf-8"))
        runner.validate_fixture(record, fixture)
        return fixture, _sha256(raw)

    def _record(self, item):
        self.__class__._results.append(item)

    def _run_obligation(self, test_id):
        record = self._records[test_id]
        fixture, fixture_sha = self._fixture(record)
        observation = observe_ncgs_obligation(record, fixture)
        candidate = fixture["payload"]["candidate"]
        reference = verify_obligation_candidate(record, candidate, self._source_lines)
        analysis = observation["functional_analysis"]
        self.assertEqual(reference["decision"], analysis["decision"], test_id)
        self.assertEqual(reference["validation_errors"], analysis["validation_errors"], test_id)
        self.assertEqual(observation["execution_class"], "SOURCE_CAPTURE_ONLY", test_id)
        self.assertEqual(observation["semantic_verdict"], "NOT_ISSUED", test_id)
        self.assertEqual(observation["independent_verification"], "PENDING_INDEPENDENT_AUDITOR", test_id)
        self._record({
            "test_id": test_id, "family": "NCGS_OBLIGATION",
            "supplemental_sut": "ncves.engine.ncgs_requirement_analysis.analyze_obligation_candidate",
            "frozen_execution_class_preserved": "SOURCE_CAPTURE_ONLY",
            "supplemental_execution": "EXECUTED",
            "source_blob_sha": observation["source_blob_sha_verified"],
            "fixture_sha256": fixture_sha,
            "candidate_id": reference["candidate_id"],
            "atom_count": reference["atom_count"],
            "reference_status": "ENGINEERING_CANDIDATE_MATCH",
            "semantic_verdict": "NOT_ISSUED",
        })

    def _run_principle(self, test_id):
        record = self._records[test_id]
        fixture, fixture_sha = self._fixture(record)
        observation = observe_ncgs_principle(record, fixture)
        payload = fixture["payload"]
        reference = verify_principle_coverage(
            test_id, payload["principle_id"], payload["line_start"], payload["line_end"],
            payload["source_lines"], self._source_lines, self._atomization.get("coverage_targets", [])
        )
        analysis = observation["functional_analysis"]
        self.assertEqual(reference["decision"], analysis["decision"], test_id)
        self.assertEqual(reference["validation_errors"], analysis["validation_errors"], test_id)
        self.assertEqual(observation["execution_class"], "SOURCE_CAPTURE_ONLY", test_id)
        self.assertEqual(observation["semantic_verdict"], "NOT_ISSUED", test_id)
        self._record({
            "test_id": test_id, "family": "NCGS_PRINCIPLE",
            "supplemental_sut": "ncves.engine.ncgs_requirement_analysis.analyze_principle_coverage",
            "frozen_execution_class_preserved": "SOURCE_CAPTURE_ONLY",
            "supplemental_execution": "EXECUTED",
            "source_blob_sha": observation["ncgs_blob_sha_verified"],
            "fixture_sha256": fixture_sha,
            "reference_status": "ENGINEERING_CANDIDATE_MATCH",
            "semantic_verdict": "NOT_ISSUED",
        })

    def _run_adversarial(self, test_id):
        record = self._records[test_id]
        fixture, fixture_sha = self._fixture(record)
        observation = observe_adversarial_locator(record, fixture)
        scenario = fixture["payload"]["adversarial_input"][test_id]
        reference = verify_adversarial_candidate(test_id, scenario)
        actual = observation["adversarial_control_observation"]
        self.assertEqual(reference["expected_safe_state"], actual["safe_state"], test_id)
        self.assertEqual(actual.get("normative_activation_allowed"), False, test_id)
        self.assertEqual(observation["semantic_verdict"], "NOT_ISSUED", test_id)
        self.assertEqual(observation["independent_verification"], "PENDING_INDEPENDENT_AUDITOR", test_id)
        self._record({
            "test_id": test_id, "family": "ADVERSARIAL_CONTROL",
            "supplemental_sut": "ncves.engine.adversarial_controls.evaluate_adversarial_control",
            "frozen_execution_class_preserved": "CONTROL_OBSERVED",
            "supplemental_execution": "EXECUTED",
            "source_blob_sha": observation["locator_blob_sha_verified"],
            "fixture_sha256": fixture_sha,
            "candidate_expected_safe_state": reference["expected_safe_state"],
            "normative_status": reference["normative_status"],
            "reference_status": "ENGINEERING_CANDIDATE_MATCH",
            "semantic_verdict": "NOT_ISSUED",
        })

    def _run_remaining(self, test_id):
        record = self._records[test_id]
        path = self._fixture_root / "fixtures" / "concrete" / f"{test_id}.json"
        raw = path.read_bytes()
        fixture = json.loads(raw.decode("utf-8"))
        context = {
            "evidence_root": str(self._evidence_root),
            "execution_id": "NCVES-L4-MULTIVECTOR-" + re.sub(r"[^A-Za-z0-9_.-]", "_", test_id),
        }
        observation = observe_remaining(record, fixture, execution_context=context)
        reference = verify_remaining_candidate(record, fixture, observation)
        self.assertTrue(reference["matched"], test_id + ": " + ";".join(reference["validation_errors"]))
        self.assertEqual(observation["execution_class"], "SUT_EXECUTED", test_id)
        self.assertEqual(observation["semantic_verdict"], "NOT_ISSUED", test_id)
        self._record({
            "test_id": test_id, "family": fixture["payload"]["family"],
            "supplemental_sut": "adapters.remaining.observe_remaining",
            "frozen_execution_class_preserved": "SUT_EXECUTED",
            "supplemental_execution": "EXECUTED",
            "fixture_sha256": _sha256(raw),
            "reference_scope": reference["reference_scope"],
            "reference_status": reference["reference_status"],
            "semantic_verdict": "NOT_ISSUED",
            "independent_verification": "PENDING_INDEPENDENT_AUDITOR",
        })


def _install_case_test(method_name, runner):
    def test(self):
        runner(self, method_name)
    return test


for _record in json.loads((ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))["tests"]:
    _test_id = _record["test_id"]
    if _test_id.startswith("NCVES-RM-NCGS-OBL-"):
        _name = "test_obligation_" + _test_id.rsplit("-", 1)[-1]
        setattr(L4MultiVectorSupplementalExecutionTests, _name, _install_case_test(_test_id, L4MultiVectorSupplementalExecutionTests._run_obligation))
    elif _test_id.startswith("NCVES-RM-CG-"):
        _name = "test_principle_" + _test_id.rsplit("-", 1)[-1]
        setattr(L4MultiVectorSupplementalExecutionTests, _name, _install_case_test(_test_id, L4MultiVectorSupplementalExecutionTests._run_principle))
    elif _test_id.startswith("NCVES-RM-ADV-"):
        _name = "test_adversarial_" + _test_id.rsplit("-", 1)[-1]
        setattr(L4MultiVectorSupplementalExecutionTests, _name, _install_case_test(_test_id, L4MultiVectorSupplementalExecutionTests._run_adversarial))
    elif _test_id != "NCVES-RM-DEP-01" and _test_id.startswith(("NCVES-RM-PHASE-", "NCVES-RM-GATE-", "NCVES-RM-AC-", "NCVES-RM-FINDING-", "NCVES-RM-COMP-", "NCVES-RM-GOV-", "NCVES-RM-DEP-")) and _record.get("fixture", "").startswith("fixtures/"):
        _name = "test_remaining_" + re.sub(r"[^A-Za-z0-9_]", "_", _test_id)
        setattr(L4MultiVectorSupplementalExecutionTests, _name, _install_case_test(_test_id, L4MultiVectorSupplementalExecutionTests._run_remaining))


if __name__ == "__main__":
    unittest.main()
