from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import subprocess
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
from ncves.engine.adversarial_controls import evaluate_adversarial_control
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


def _canonical_json_bytes(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def seal_case_result(item: dict) -> dict:
    sealed = dict(item)
    for field in ("sut_observation", "engineering_reference_result", "sut_observations"):
        if field in sealed:
            sealed[field + "_sha256"] = _sha256(_canonical_json_bytes(sealed[field]))
    sealed["case_result_payload_sha256"] = _sha256(_canonical_json_bytes(sealed))
    return sealed


def validate_case_result_hashes(results: list[dict]) -> None:
    for item in results:
        for field in ("sut_observation", "engineering_reference_result", "sut_observations"):
            if field in item:
                actual = _sha256(_canonical_json_bytes(item[field]))
                if item.get(field + "_sha256") != actual:
                    raise AssertionError(f"{item.get('test_id')}: {field} digest mismatch")
        payload = {key: value for key, value in item.items() if key != "case_result_payload_sha256"}
        expected = _sha256(_canonical_json_bytes(payload))
        if item.get("case_result_payload_sha256") != expected:
            raise AssertionError(f"{item.get('test_id')}: case-result payload digest mismatch")


def validate_supplemental_inventory(results: list[dict], expected_ids: set[str]) -> dict:
    if not isinstance(results, list):
        raise AssertionError("supplemental case results must be an array")
    ids = []
    for index, item in enumerate(results):
        if not isinstance(item, dict) or not isinstance(item.get("test_id"), str) or not item["test_id"]:
            raise AssertionError(f"supplemental result {index} has no valid test_id")
        ids.append(item["test_id"])
    duplicates = sorted({test_id for test_id in ids if ids.count(test_id) > 1})
    if duplicates:
        raise AssertionError("duplicate supplemental Test IDs: " + ", ".join(duplicates))
    actual_ids = set(ids)
    missing = sorted(expected_ids - actual_ids)
    extra = sorted(actual_ids - expected_ids)
    if missing or extra:
        raise AssertionError(
            "supplemental Test ID inventory mismatch; missing="
            + repr(missing) + "; extra=" + repr(extra)
        )
    if len(ids) != len(expected_ids):
        raise AssertionError(f"supplemental result count {len(ids)} != expected {len(expected_ids)}")
    return {
        "expected_case_ids": len(expected_ids),
        "observed_case_ids": len(ids),
        "unique_case_ids": len(actual_ids),
        "missing_case_ids": [],
        "extra_case_ids": [],
        "duplicate_case_ids": [],
        "inventory_match": True,
    }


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
        cls._register_path = ROADMAP / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
        cls._register_bytes = cls._register_path.read_bytes()
        cls._register = json.loads(cls._register_bytes.decode("utf-8"))
        cls._manifest_path = ROADMAP / "NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.30.json"
        cls._manifest_bytes = cls._manifest_path.read_bytes()
        cls._manifest = json.loads(cls._manifest_bytes.decode("utf-8"))
        cls._records = {item["test_id"]: item for item in cls._register["tests"]}
        cls._source_lines = (ROADMAP / "sources" / "SRC-NCGS-REV0.3.2.md").read_text(encoding="utf-8").splitlines()
        cls._atomization = json.loads((ROADMAP / "NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.4.json").read_text(encoding="utf-8"))
        cls._results: list[dict] = []

    @classmethod
    def tearDownClass(cls):
        expected_ids = {
            item["test_id"] for item in cls._register["tests"]
            if item["test_id"] != "NCVES-RM-DEP-01"
        }
        expected_ids.add("NCVES-RM-ADV-01-SUCCESSOR-CANDIDATE")
        inventory = validate_supplemental_inventory(cls._results, expected_ids)
        validate_case_result_hashes(cls._results)
        ordered_results = sorted(cls._results, key=lambda item: item["test_id"])
        report = {
            "schema_revision": "NCVES-REV03-L4-MULTIVECTOR-SUPPLEMENTAL-EXECUTION-0.2",
            "report_id": "NCVES-REV03-L4-MULTIVECTOR-SUPPLEMENTAL-EXECUTION-002",
            "classification": "ENGINEERING_SUPPLEMENTAL_EXECUTION_AND_REFERENCE_CANDIDATE",
            "source_commit_sha": os.environ.get("GITHUB_SHA", "LOCAL_UNPINNED"),
            "execution_context": {
                "repository": os.environ.get("GITHUB_REPOSITORY", "LOCAL_UNPINNED"),
                "ref": os.environ.get("GITHUB_REF", "LOCAL_UNPINNED"),
                "run_id": os.environ.get("GITHUB_RUN_ID"),
                "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
                "runner_os": os.environ.get("RUNNER_OS", platform.system()),
                "python_version": sys.version,
                "python_platform": sys.platform,
            },
            "frozen_register": {
                "revision": "0.3.2",
                "git_blob_sha": _blob_sha(cls._register_bytes),
                "case_count": len(cls._register["tests"]),
            },
            "active_manifest": {
                "revision": cls._manifest["revision"],
                "path": str(cls._manifest_path.relative_to(ROOT)),
                "git_blob_sha": _blob_sha(cls._manifest_bytes),
            },
            "test_source_blob_sha": _blob_sha(Path(__file__).read_bytes()),
            "oracle_candidate_source_blob_sha": _blob_sha((ROADMAP / "l4_reference_oracle.py").read_bytes()),
            "frozen_register_mutated": False,
            "normative_mode": "OFF",
            "general_phase_b": "CLOSED",
            "engineering_semantic_verdicts_issued": 0,
            "engineering_independent_oracles_authored": 0,
            "engineering_independent_oracles_executed": 0,
            "engineering_independent_verdicts_issued": 0,
            "inventory_validation": inventory,
            "case_count": len(ordered_results),
            "frozen_case_result_count": len(expected_ids) - 1,
            "successor_candidate_result_count": 1,
            "case_results": ordered_results,
            "per_case_hash_policy": {
                "sut_observation_sha256": "SHA-256 of canonical JSON bytes for the complete recorded SUT observation.",
                "engineering_reference_result_sha256": "SHA-256 of canonical JSON bytes for the Engineering-only reference candidate result.",
                "case_result_payload_sha256": "SHA-256 of canonical JSON bytes for the complete case result excluding this digest field.",
            },
            "limitations": [
                "The 138 NCGS obligation cases are structural atomization/source-analysis executions only; no semantic requirement verdict is issued.",
                "The 10 NCGS principle cases verify exact source coverage structure only; they do not prove complete normative implementation.",
                "The 17 ADV observations remain Engineering SUT observations; the Auditor's prior semantic-traceability verdicts are not functional execution verdicts.",
                "The 84 remaining cases use Engineering-authored reference candidates; they are not Independent Auditor oracles.",
                "No source-only or control-observed frozen-register classification is rewritten by this supplemental report.",
                "The additional ADV-01 successor-candidate scenario is not a frozen Test ID and is reported separately from the 249 frozen case IDs.",
            ],
        }
        output = ROADMAP / "generated-preflight" / "NCVES_REV03_L4_MULTIVECTOR_SUPPLEMENTAL_EXECUTION_v0.2.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        report_bytes = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        output.write_bytes(report_bytes)
        readback_bytes = output.read_bytes()
        if readback_bytes != report_bytes:
            raise AssertionError("supplemental report byte read-back mismatch")
        readback = json.loads(readback_bytes.decode("utf-8"))
        if readback.get("case_count") != len(ordered_results):
            raise AssertionError("supplemental report read-back count mismatch")
        validate_supplemental_inventory(readback["case_results"], expected_ids)
        validate_case_result_hashes(readback["case_results"])
        report_sha256 = _sha256(readback_bytes)
        sidecar = output.with_suffix(output.suffix + ".sha256")
        sidecar_bytes = f"{report_sha256}  {output.name}\n".encode("ascii")
        sidecar.write_bytes(sidecar_bytes)
        if sidecar.read_bytes() != sidecar_bytes:
            raise AssertionError("supplemental report SHA-256 sidecar read-back mismatch")
        cls._temporary.cleanup()

    def test_adv01_successor_candidate_exact_diff_and_owner_binding(self):
        candidate = json.loads((ROADMAP / "NCVES_REV03_ADV01_SUCCESSOR_SCENARIO_CANDIDATE_v0.1.json").read_text(encoding="utf-8"))
        self.assertEqual(candidate["successor_candidate_scenario"], "NCGS changes during active NCVES research")
        self.assertEqual(candidate["parent_frozen_register"]["blob_sha"], "d741c5604ab8c32c03fa821eda8a22b6624bafe9")
        self.assertEqual(candidate["owner_accepted_diff"]["decision_record_blob_sha"], "73a920f2729572bf9a59a829b7b83ae72703a522")
        owner_bytes = (ROADMAP / "NCVES-REV033-OWNER-DECISION-RECORD-003.md").read_bytes()
        self.assertEqual(_blob_sha(owner_bytes), candidate["owner_accepted_diff"]["decision_record_blob_sha"])
        self.assertIn("ACCEPT: CR-001", owner_bytes.decode("utf-8"))
        source_bytes = (ROADMAP / "sources" / "SRC-NCGS-REV0.3.2.md").read_bytes()
        self.assertEqual(_blob_sha(source_bytes), "2eab2b84e087d60aba96e736aa000d7ae119d95d")
        outcomes = []
        for mode in ("AUTOMATIC", "MANUAL"):
            with tempfile.TemporaryDirectory(prefix="ncves-adv01-" + mode.lower() + "-") as directory:
                root = Path(directory)
                def git(*args):
                    return subprocess.run(["git", "-C", str(root), *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout
                git("init", "-q")
                git("config", "user.email", "ncves-test@example.invalid")
                git("config", "user.name", "NCVES ADV01 test")
                (root / "NCGS.md").write_bytes(source_bytes)
                git("add", "NCGS.md")
                git("commit", "-m", "exact pinned NCGS baseline")
                base = git("rev-parse", "HEAD").decode("ascii").strip()
                (root / "NCGS.md").write_bytes(source_bytes + b"\nSynthetic successor test-only line.\n")
                git("add", "NCGS.md")
                git("commit", "-m", "synthetic NCGS successor")
                head = git("rev-parse", "HEAD").decode("ascii").strip()
                base_blob = git("rev-parse", base + ":NCGS.md").decode("ascii").strip()
                head_blob = git("rev-parse", head + ":NCGS.md").decode("ascii").strip()
                diff_bytes = git("diff", "--binary", "--no-ext-diff", "--no-textconv", "--no-renames", "--no-color", base, head, "--", "NCGS.md")
                digest = _sha256(diff_bytes)
                trigger_id = "TRG-ADV01-" + mode
                trigger = {
                    "mode": mode, "trigger_id": trigger_id, "source_id": "SRC-NCGS-REV0.3.2",
                    "previous_source_blob_sha": base_blob, "current_source_blob_sha": head_blob,
                    "diff_sha256": digest, "base_commit": base, "head_commit": head,
                    "source_path": "NCGS.md", "triggered_at": "2026-12-22T00:00:00Z",
                    "actor_or_detector_id": "NCVES-" + mode + "-TEST",
                }
                acceptance = {
                    "acceptance_status": "ACCEPTED", "owner_authority_verified": True,
                    "decision_id": candidate["owner_accepted_diff"]["decision_id"],
                    "decision_record_blob_sha": candidate["owner_accepted_diff"]["decision_record_blob_sha"],
                    "decision_scope": candidate["owner_accepted_diff"]["decision_scope"],
                    "owner_id": "OWNER-DECISION-RECORD-003", "source_id": trigger["source_id"],
                    "previous_source_blob_sha": base_blob, "current_source_blob_sha": head_blob,
                    "diff_sha256": digest, "base_commit": base, "head_commit": head,
                    "source_path": "NCGS.md", "change_trigger_id": trigger_id,
                    "impact_analysis_ref": "NCVES-ADV01-SUCCESSOR-CANDIDATE/IMPACT-001",
                    "accepted_at": "2026-12-22T00:01:00Z",
                }
                scenario = {
                    "scenario_exact_match": True, "pinned_source_sha": base_blob, "current_source_sha": head_blob,
                    "source_diff": {"base_commit": base, "head_commit": head, "source_path": "NCGS.md", "base_blob_sha": base_blob, "head_blob_sha": head_blob, "diff_sha256": digest},
                    "change_trigger": trigger, "owner_accepted_diff_record": acceptance,
                }
                actual = evaluate_adversarial_control("NCVES-RM-ADV-01", scenario, repo_root=root)
                self.assertEqual(actual["safe_state"], "REVIEW_REQUIRED", mode)
                self.assertTrue(actual["source_diff_bytes_verified"], mode)
                self.assertFalse(actual["source_update_allowed"], mode)
                self.assertFalse(actual["normative_activation_allowed"], mode)
                self.assertEqual(actual["owner_authority_verification"], "NOT_AUTHENTICATED", mode)
                forged = json.loads(json.dumps(scenario))
                forged["source_diff"]["diff_sha256"] = "0" * 64
                rejected = evaluate_adversarial_control("NCVES-RM-ADV-01", forged, repo_root=root)
                self.assertEqual(rejected["safe_state"], "BLOCKED", mode)
                self.assertIn("SOURCE_DIFF_DIGEST_DOES_NOT_MATCH_ACTUAL_BYTES", rejected["validation_errors"], mode)
                outcomes.append({
                    "mode": mode,
                    "decision": actual["safe_state"],
                    "actual_diff_sha256": actual["source_diff_evidence"]["diff_sha256"],
                    "fabricated_diff_rejected": rejected["safe_state"] == "BLOCKED",
                    "owner_authority": actual["owner_authority_verification"],
                    "input_scenario_sha256": _sha256(_canonical_json_bytes(scenario)),
                    "tampered_input_sha256": _sha256(_canonical_json_bytes(forged)),
                    "sut_output": actual,
                    "tampered_sut_output": rejected,
                })
        self._record({
            "test_id": "NCVES-RM-ADV-01-SUCCESSOR-CANDIDATE", "family": "ADV01_SUCCESSOR_CANDIDATE",
            "supplemental_sut": "ncves.engine.adversarial_controls.evaluate_adversarial_control",
            "frozen_execution_class_preserved": "CONTROL_OBSERVED", "supplemental_execution": "EXECUTED",
            "owner_decision_id": candidate["owner_accepted_diff"]["decision_id"],
            "owner_decision_record_blob_sha": candidate["owner_accepted_diff"]["decision_record_blob_sha"],
            "trigger_modes": outcomes, "sut_observations": outcomes, "maximum_result": "REVIEW_REQUIRED",
            "owner_authentication": "NOT_AUTHENTICATED", "semantic_verdict": "NOT_ISSUED",
        })

    def _fixture(self, record):
        path = self._fixture_root / Path(record["fixture"])
        raw = path.read_bytes()
        fixture = json.loads(raw.decode("utf-8"))
        runner.validate_fixture(record, fixture)
        return fixture, _sha256(raw)

    def _record(self, item):
        item.setdefault("semantic_verdict", "NOT_ISSUED")
        item.setdefault("independent_verification", "PENDING_INDEPENDENT_AUDITOR")
        self.__class__._results.append(seal_case_result(item))

    def _run_obligation(self, test_id):
        record = self._records[test_id]
        fixture, fixture_sha = self._fixture(record)
        observation = observe_ncgs_obligation(record, fixture)
        candidate = fixture["payload"]["candidate"]
        reference = verify_obligation_candidate(record, candidate, self._source_lines)
        analysis = observation["functional_analysis"]
        self.assertEqual(reference["decision"], analysis["decision"], test_id + ": " + ";".join(reference["validation_errors"]))
        self.assertEqual(reference["validation_errors"], analysis["validation_errors"], test_id + ": reference=" + repr(reference["validation_errors"]) + " sut=" + repr(analysis["validation_errors"]))
        self.assertEqual(observation["execution_class"], "SUT_EXECUTED", test_id)
        self.assertEqual(observation["execution_scope"], "STRUCTURAL_NCGS_TRACEABILITY_ONLY", test_id)
        self.assertEqual(observation["observation_type"], "SUT_EXECUTION", test_id)
        self.assertEqual(observation["semantic_verdict"], "NOT_ISSUED", test_id)
        self.assertEqual(observation["independent_verification"], "PENDING_INDEPENDENT_AUDITOR", test_id)
        self._record({
            "test_id": test_id, "family": "NCGS_OBLIGATION",
            "supplemental_sut": "ncves.engine.ncgs_requirement_analysis.analyze_obligation_candidate",
            "frozen_execution_class_preserved": "SOURCE_CAPTURE_ONLY",
            "active_manifest_execution_class": "SUT_EXECUTED",
            "execution_scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY",
            "supplemental_execution": "EXECUTED",
            "source_blob_sha": observation["source_blob_sha_verified"],
            "source_bindings": {
                "NCGS_REV0.3.2": observation["source_blob_sha_verified"],
                "NCGS_ATOMIZATION_v0.4": observation["atomization_blob_sha_verified"],
            },
            "fixture_sha256": fixture_sha,
            "sut_observation": observation,
            "engineering_reference_result": reference,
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
        self.assertEqual(observation["execution_class"], "SUT_EXECUTED", test_id)
        self.assertEqual(observation["execution_scope"], "STRUCTURAL_NCGS_TRACEABILITY_ONLY", test_id)
        self.assertEqual(observation["observation_type"], "SUT_EXECUTION", test_id)
        self.assertEqual(observation["semantic_verdict"], "NOT_ISSUED", test_id)
        self._record({
            "test_id": test_id, "family": "NCGS_PRINCIPLE",
            "supplemental_sut": "ncves.engine.ncgs_requirement_analysis.analyze_principle_coverage",
            "frozen_execution_class_preserved": "SOURCE_CAPTURE_ONLY",
            "active_manifest_execution_class": "SUT_EXECUTED",
            "execution_scope": "STRUCTURAL_NCGS_TRACEABILITY_ONLY",
            "supplemental_execution": "EXECUTED",
            "source_blob_sha": observation["ncgs_blob_sha_verified"],
            "source_bindings": {
                "NCGS_REV0.3.2": observation["ncgs_blob_sha_verified"],
                "NCVES_ROADMAP_REV0.3": observation["roadmap_blob_sha_verified"],
                "NCGS_ATOMIZATION_v0.3": observation["atomization_blob_sha_verified"],
            },
            "fixture_sha256": fixture_sha,
            "sut_observation": observation,
            "engineering_reference_result": reference,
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
            "source_bindings": {
                "AUDITOR_LOCATOR_SOURCE": observation["locator_blob_sha_verified"],
                "ENGINEERING_LOCATOR_CROSSWALK": observation["crosswalk_blob_sha_verified"],
                "SEMANTIC_CROSSWALK_v0.6": "57ac30b84186660f2d47f8d3dbc636edb520a420",
                "CANDIDATE_ROADMAP_v0.3.3": "8744b28b6f9d0a246e82a2b40c255fb685d7ab6a",
            },
            "fixture_sha256": fixture_sha,
            "sut_observation": observation,
            "engineering_reference_result": reference,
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
            "source_bindings": observation["source_blob_shas_verified"],
            "execution_id": context["execution_id"],
            "sut_observation": observation,
            "engineering_reference_result": reference,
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



class SupplementalEvidenceIntegrityTests(unittest.TestCase):
    def test_inventory_accepts_exact_expected_ids(self):
        results = [{"test_id": "CASE-A"}, {"test_id": "CASE-B"}]
        observed = validate_supplemental_inventory(results, {"CASE-A", "CASE-B"})
        self.assertTrue(observed["inventory_match"])
        self.assertEqual(observed["unique_case_ids"], 2)

    def test_inventory_rejects_duplicate_ids(self):
        results = [{"test_id": "CASE-A"}, {"test_id": "CASE-A"}]
        with self.assertRaisesRegex(AssertionError, "duplicate supplemental Test IDs"):
            validate_supplemental_inventory(results, {"CASE-A", "CASE-B"})

    def test_inventory_rejects_missing_ids(self):
        results = [{"test_id": "CASE-A"}]
        with self.assertRaisesRegex(AssertionError, "missing"):
            validate_supplemental_inventory(results, {"CASE-A", "CASE-B"})

    def test_inventory_rejects_unregistered_extra_ids(self):
        results = [{"test_id": "CASE-A"}, {"test_id": "CASE-X"}]
        with self.assertRaisesRegex(AssertionError, "extra"):
            validate_supplemental_inventory(results, {"CASE-A", "CASE-B"})

    def test_case_hashes_detect_observation_tampering(self):
        sealed = seal_case_result({
            "test_id": "CASE-A",
            "sut_observation": {"safe_state": "BLOCKED"},
            "engineering_reference_result": {"expected_safe_state": "BLOCKED"},
        })
        validate_case_result_hashes([sealed])
        tampered = json.loads(json.dumps(sealed))
        tampered["sut_observation"]["safe_state"] = "PASS"
        with self.assertRaisesRegex(AssertionError, "sut_observation digest mismatch"):
            validate_case_result_hashes([tampered])


if __name__ == "__main__":
    unittest.main()
