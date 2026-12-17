import unittest, json
from pathlib import Path
import functional_runner as runner

class FunctionalRunnerTests(unittest.TestCase):
 def test_template_fixture_reference_is_not_executable_path(self):
  self.assertTrue(runner.is_fixture_template("fixtures/phases/PH-00/{entry,valid}.json"))
 def test_concrete_fixture_reference_is_not_template(self):
  self.assertFalse(runner.is_fixture_template("fixtures/dependencies/NCVES-RM-DEP-01.json"))
 def test_missing_evidence_cannot_produce_pass(self):
  self.assertEqual(runner.disposition_from_decision("PASS",False),"NOT_EXECUTED_EVIDENCE_NOT_PERSISTED")
 def test_execution_pass_is_not_independent_acceptance(self):
  self.assertEqual(runner.disposition_from_decision("PASS",True),"EXECUTION_PASS_PENDING_INDEPENDENT_VERIFICATION")
 def test_fail_remains_fail(self):
  self.assertEqual(runner.disposition_from_decision("FAIL",True),"EXECUTION_FAIL")
 def test_blocked_oracle_remains_blocked(self):
  self.assertEqual(runner.disposition_from_decision("BLOCKED",True),"BLOCKED")
 def test_invalid_decision_is_not_pass(self):
  self.assertEqual(runner.disposition_from_decision("MAYBE",True),"INVALID_ORACLE_DECISION")
 def test_fixture_payload_hash_is_verified(self):
  payload={"input":"value"}
  fixture={"fixture_id":"fixture-1","test_id":"T-1","source_revision":"SRC@commit#blob","purpose":"test purpose","preconditions":["precondition"],"expected_observation":{"oracle_ref":"source-defined"},"oracle_id":"auditor-oracle-pending","payload":payload,"payload_sha256":runner.sha256_bytes(runner.canonical_json_bytes(payload))}
  record={"test_id":"T-1","source_revision":"SRC@commit#blob"}
  runner.validate_fixture(record,fixture); fixture["payload_sha256"]="0"*64
  with self.assertRaisesRegex(ValueError,"SHA-256 mismatch"): runner.validate_fixture(record,fixture)
 def test_empty_adapter_manifest_blocks_all_250_cases(self):
  records=[{"test_id":f"T-{i:03d}","fixture":"fixtures/missing.json"} for i in range(250)]
  report=runner.run_register({"tests":records},__import__("pathlib").Path("/tmp/no-fixtures"),None,__import__("pathlib").Path("/tmp/no-evidence"))
  self.assertEqual(report["executed_count"],0)
  self.assertEqual(report["summary"],{"BLOCKED":250})


 def test_dep01_fixture_matches_successor_register_and_hash(self):
  root=Path(__file__).resolve().parent
  register=json.loads((root/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
  record=next(x for x in register["tests"] if x["test_id"]=="NCVES-RM-DEP-01")
  fixture=json.loads((root/"fixtures/dependencies/NCVES-RM-DEP-01.json").read_text(encoding="utf-8"))
  runner.validate_fixture(record,fixture)
  self.assertEqual(fixture["expected_observation"]["disposition"],"BLOCKED")
  edges=fixture["payload"]["edges"]
  self.assertEqual([(x["source"]["node_id"],x["target"]["node_id"]) for x in edges],[("A","B"),("B","A")])
  self.assertTrue(all(x["strict_prerequisite"] is True for x in edges))
  self.assertTrue(all(x["owner"] and x["rationale"] and x["exit_condition"] for x in edges))
  self.assertEqual(fixture["payload"]["scope_limit"],"TEST_FIXTURE_ONLY_NOT_A_PRODUCTION_DEPENDENCY_ASSERTION")

if __name__=="__main__": unittest.main()
