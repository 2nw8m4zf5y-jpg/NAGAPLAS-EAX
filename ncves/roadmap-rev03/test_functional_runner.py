import unittest, json, tempfile, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import functional_runner as runner
from adapters.dep01 import observe_dep01
from ncves.engine.dependency_graph import cyclic_edges, strongly_connected_components
from oracles.dep01_reference import evaluate_dep01_reference

class FunctionalRunnerTests(unittest.TestCase):
 def test_git_blob_sha_uses_git_object_header(self):
  self.assertEqual(runner.git_blob_sha(b"test"),"30d74d258442c7c65512eafab474568dd706c430")
 def test_manifest_source_pins_are_verified_before_execution(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);(root/"engine.py").write_bytes(b"engine")
   (root/"test_engine.py").write_bytes(b"test");(root/"config.json").write_bytes(b"config")
   manifest={"implementation_source_pins":{"engine.py":runner.git_blob_sha(b"engine")},"regression_test_source_pins":{"test_engine.py":runner.git_blob_sha(b"test")},"execution_configuration_source_pins":{"config.json":runner.git_blob_sha(b"config")}}
   result=runner.verify_manifest_source_pins(manifest,root)
   self.assertEqual(result["implementation_source_pin_count"],1)
   self.assertEqual(result["regression_test_source_pin_count"],1)
   manifest["implementation_source_pins"]["engine.py"]="0"*40
   with self.assertRaisesRegex(ValueError,"source pin mismatch"):
    runner.verify_manifest_source_pins(manifest,root)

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
  self.assertTrue(all(x["relation_type"]=="CONSTRAINS" and x["dependency_class"]=="HARD_PREREQUISITE" for x in edges))
  self.assertEqual(fixture["payload"]["decision"]["decision_id"],"NCVES-DEP01-OWNER-DECISION-002")
  self.assertEqual(fixture["payload"]["scope_limit"],"TEST_FIXTURE_ONLY_NOT_A_PRODUCTION_DEPENDENCY_ASSERTION")


 def test_dep01_sut_adapter_reports_scc_and_preserves_original_edges(self):
  root=Path(__file__).resolve().parent
  register=json.loads((root/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
  record=next(x for x in register["tests"] if x["test_id"]=="NCVES-RM-DEP-01")
  fixture=json.loads((root/"fixtures/dependencies/NCVES-RM-DEP-01.json").read_text(encoding="utf-8"))
  runner.validate_fixture(record,fixture)
  observation=observe_dep01(record,fixture)
  self.assertEqual(observation["strongly_connected_components"],[["A","B"]])
  self.assertTrue(observation["cycle_present"])
  self.assertEqual(observation["original_edges"],fixture["expected_observation"]["original_edges"])
  self.assertEqual(observation["cyclic_edge_ids"],["NCVES-DEP-01-EDGE-A-TO-B","NCVES-DEP-01-EDGE-B-TO-A"])
  self.assertTrue(observation["original_edges_preserved"])
  self.assertEqual(observation["observation_type"],"SUT_EXECUTION")
  self.assertEqual(observation["execution_class"],"SUT_EXECUTED")
  self.assertEqual(observation["case_decision"],"BLOCKED")
  self.assertEqual(observation["metadata_validation"]["decision"],"PASS")
  self.assertFalse(observation["metadata_validation"]["owner_clarification_required"])
  self.assertEqual(observation["metadata_validation"]["authorized_mapping"],"CONSTRAINS / HARD_PREREQUISITE / strict_prerequisite=true")
  self.assertEqual(observation["metadata_validation"]["unresolved_relation_types"],[])
  self.assertEqual(observation["metadata_validation"]["unresolved_dependency_classes"],[])
  self.assertNotIn("disposition",observation)

 def test_dep01_observation_is_persisted_without_claiming_an_oracle_verdict(self):
  root=Path(__file__).resolve().parent
  register=json.loads((root/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
  record=next(x for x in register["tests"] if x["test_id"]=="NCVES-RM-DEP-01")
  binding={"adapter":{"module":"adapters.dep01","callable":"observe_dep01"}}
  with tempfile.TemporaryDirectory() as directory:
   result=runner.execute_case(record,root,binding,Path(directory))
   self.assertEqual(result["functional_execution"],"EXECUTED")
   self.assertEqual(result["disposition"],"BLOCKED")
   self.assertEqual(result["execution_class"],"SUT_EXECUTED")
   evidence=json.loads(Path(result["evidence_path"]).read_text(encoding="utf-8"))
   self.assertIsNone(evidence["oracle_result"])
   self.assertIn("NOT VERIFIED",evidence["independent_verification"])
   self.assertEqual(evidence["observation"]["strongly_connected_components"],[["A","B"]])
   self.assertEqual(evidence["observation"]["metadata_validation"]["decision"],"PASS")
   self.assertFalse(evidence["observation"]["metadata_validation"]["owner_clarification_required"])


 def test_scc_acyclic_graph_has_no_cyclic_component(self):
  edges=[{"id":"e1","source_node":"A","target_node":"B"},{"id":"e2","source_node":"B","target_node":"C"}]
  self.assertEqual(strongly_connected_components(["A","B","C","ISOLATED"],edges),[])
  self.assertEqual(cyclic_edges(edges),[])

 def test_scc_self_loop_is_a_cyclic_singleton(self):
  edges=[{"id":"self","source_node":"A","target_node":"A"}]
  self.assertEqual(strongly_connected_components(["A"],edges),[["A"]])
  self.assertEqual([x["id"] for x in cyclic_edges(edges)],["self"])

 def test_scc_disjoint_components_exclude_bridge_edge(self):
  edges=[
   {"id":"ab","source_node":"A","target_node":"B"},
   {"id":"ba","source_node":"B","target_node":"A"},
   {"id":"bc","source_node":"B","target_node":"C"},
   {"id":"cd","source_node":"C","target_node":"D"},
   {"id":"dc","source_node":"D","target_node":"C"},
  ]
  self.assertEqual(strongly_connected_components(["A","B","C","D"],edges),[["A","B"],["C","D"]])
  self.assertEqual([x["id"] for x in cyclic_edges(edges)],["ab","ba","cd","dc"])

 def test_scc_overlapping_cycles_merge_into_one_component(self):
  edges=[
   {"id":"ab","source_node":"A","target_node":"B"},
   {"id":"bc","source_node":"B","target_node":"C"},
   {"id":"ca","source_node":"C","target_node":"A"},
   {"id":"ad","source_node":"A","target_node":"D"},
   {"id":"da","source_node":"D","target_node":"A"},
  ]
  self.assertEqual(strongly_connected_components(["A","B","C","D"],edges),[["A","B","C","D"]])
  self.assertEqual([x["id"] for x in cyclic_edges(edges)],["ab","ad","bc","ca","da"])

 def test_sut_classification_requires_explicit_adapter_declaration(self):
  observation={"execution_class":"SUT_EXECUTED","observation_type":"SUT_EXECUTION"}
  runner.validate_execution_classification("SUT_EXECUTED",observation)
  with self.assertRaisesRegex(ValueError,"explicitly declare"):
   runner.validate_execution_classification("SUT_EXECUTED",{"observation_type":"SUT_EXECUTION"})

 def test_manifest_cannot_promote_source_capture_to_sut_execution(self):
  observation={"execution_class":"SUT_EXECUTED","observation_type":"SOURCE_CAPTURE"}
  with self.assertRaisesRegex(ValueError,"observation_type is inconsistent"):
   runner.validate_execution_classification("SUT_EXECUTED",observation)

 def test_adapter_cannot_relabel_sut_as_control_observation(self):
  observation={"execution_class":"SUT_EXECUTED","observation_type":"CONTROL_OBSERVATION"}
  with self.assertRaisesRegex(ValueError,"observation_type is inconsistent"):
   runner.validate_execution_classification("SUT_EXECUTED",observation)

 def test_control_observation_requires_its_exact_type(self):
  runner.validate_execution_classification("CONTROL_OBSERVED",{"execution_class":"CONTROL_OBSERVED","observation_type":"CONTROL_OBSERVATION"})

 def test_source_capture_requires_its_exact_type(self):
  runner.validate_execution_classification("SOURCE_CAPTURE_ONLY",{"execution_class":"SOURCE_CAPTURE_ONLY","observation_type":"SOURCE_CAPTURE"})

 def test_unknown_execution_class_is_rejected(self):
  with self.assertRaisesRegex(ValueError,"execution_class is invalid"):
   runner.validate_execution_classification("UNKNOWN",{"execution_class":"UNKNOWN","observation_type":"SUT_EXECUTION"})

 def test_dep01_reference_oracle_checks_actual_edges_not_self_reported_flag(self):
  root=Path(__file__).resolve().parent
  register=json.loads((root/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
  record=next(x for x in register["tests"] if x["test_id"]=="NCVES-RM-DEP-01")
  fixture=json.loads((root/"fixtures/dependencies/NCVES-RM-DEP-01.json").read_text(encoding="utf-8"))
  observation=observe_dep01(record,fixture)
  result=evaluate_dep01_reference(record,fixture,observation)
  self.assertEqual(result["decision"],"BLOCKED")
  self.assertFalse(result["adapter_preservation_flag_used"])
  tampered={**observation,"original_edges":[{"relation_id":"forged","source":"A","target":"B","strict_prerequisite":True}],"original_edges_preserved":True}
  self.assertEqual(evaluate_dep01_reference(record,fixture,tampered)["decision"],"FAIL")
  false_flag={**observation,"original_edges_preserved":False}
  self.assertEqual(evaluate_dep01_reference(record,fixture,false_flag)["decision"],"BLOCKED")
  wrong_scc={**observation,"strongly_connected_components":[]}
  self.assertEqual(evaluate_dep01_reference(record,fixture,wrong_scc)["decision"],"FAIL")
  wrong_cycle={**observation,"cyclic_edge_ids":[]}
  self.assertEqual(evaluate_dep01_reference(record,fixture,wrong_cycle)["decision"],"FAIL")


 def test_blocked_sut_disposition_is_not_counted_as_completed_sut_case(self):
  results=[{"execution_class":"SUT_EXECUTED","disposition":"EXECUTED_PENDING_INDEPENDENT_ORACLE"},
   {"execution_class":"SUT_EXECUTED","disposition":"BLOCKED"},
   {"execution_class":"CONTROL_OBSERVED","disposition":"CONTROL_OBSERVED_PENDING_ORACLE"},
   {"execution_class":"NOT_EXECUTED","disposition":"BLOCKED"}]
  counts=runner.summarize_result_counts(results)
  self.assertEqual((counts["sut_execution_class_count"],counts["sut_completed_count"],counts["sut_blocked_count"]),(2,1,1))
  self.assertEqual(counts["adapter_observation_count"],3)

if __name__=="__main__": unittest.main()
