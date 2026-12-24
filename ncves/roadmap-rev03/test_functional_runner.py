import unittest, json, tempfile, sys, fnmatch, re, threading
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import functional_runner as runner
from adapters.dep01 import observe_dep01
from ncves.engine.dependency_graph import cyclic_edges, strongly_connected_components

class FunctionalRunnerTests(unittest.TestCase):
 def test_oracle_can_confirm_expected_blocked_negative_control(self):
  with tempfile.TemporaryDirectory() as directory:
   fixture_root=Path(directory)/"fixtures";fixture_root.mkdir()
   record={"test_id":"NCVES-RM-DEP-01","source_revision":"SRC-DEP01","fixture":"dep01.json","oracle_author":"ENGINEERING_REFERENCE"}
   payload={"synthetic":True,"edges":[{"relation_id":"edge-1","source":{"node_id":"A"},"target":{"node_id":"B"}}]}
   fixture={"fixture_id":"FIXTURE-DEP01","test_id":record["test_id"],"source_revision":record["source_revision"],"purpose":"runner regression","preconditions":["fixture precondition"],"expected_observation":{"disposition":"BLOCKED","strongly_connected_components":[["A","B"]],"cyclic_edge_ids":["edge-1"]},"oracle_id":"TEST-DEP01-REFERENCE","payload":payload,"payload_sha256":runner.sha256_bytes(runner.canonical_json_bytes(payload))}
   (fixture_root/"dep01.json").write_text(json.dumps(fixture),encoding="utf-8")
   adapter=lambda rec,fix:{"observation_type":"SUT_EXECUTION","execution_class":"SUT_EXECUTED","execution_scope":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS","sut_outputs":{"strongly_connected_components":[["A","B"]],"original_edge_records":payload["edges"]},"adapter_assessment":{"decision_origin":"NOT_EXPOSED_BY_PRODUCTION_SUT","adapter_derived":{"derivation_origin":"ENGINEERING_ADAPTER_DERIVED_FROM_SUT_RETURNS_AND_FROZEN_FIXTURE"}}}
   oracle=lambda rec,fix,obs:{"decision":"PASS","rationale":"The independent reference oracle confirms the expected blocked negative-control."}
   binding={"adapter":{"module":"adapters.dep01","callable":"observe_dep01"},"execution_class":"SUT_EXECUTED","execution_scope":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS","oracle":{"module":"dep01_independent_oracle","callable":"verify_dep01"}}
   with patch.object(runner,"load_callable",side_effect=[adapter,oracle]):
    result=runner.execute_case(record,fixture_root,binding,Path(directory)/"evidence")
   self.assertIsNone(result["case_decision"])
   self.assertEqual(result["oracle_decision"],"PASS")
   self.assertEqual(result["disposition"],"EXECUTION_PASS_PENDING_INDEPENDENT_VERIFICATION")

 def test_expected_observation_is_enforced_as_a_recursive_subset(self):
  expected={"status":"PASS","nested":{"source_sha":"a"*40},"items":["A","B"]}
  actual={"status":"PASS","nested":{"source_sha":"a"*40,"extra":True},"items":["A","B"],"extra_field":"allowed"}
  runner.validate_expected_observation(expected,actual)
  expected_array_subset={"items":[{"id":"A","nested":{"status":"PASS"}}]}
  actual_array_subset={"items":[{"id":"A","nested":{"status":"PASS","extra":True},"extra_field":"allowed"}]}
  runner.validate_expected_observation(expected_array_subset,actual_array_subset)
  with self.assertRaisesRegex(ValueError,"expected observation list mismatch"):
   runner.validate_expected_observation({"items":[{"id":"A"},{"id":"B"}]},{"items":[{"id":"B"},{"id":"A"}]})
  with self.assertRaisesRegex(ValueError,"expected observation field missing"):
   runner.validate_expected_observation(expected,{"status":"PASS","nested":{"source_sha":"a"*40}})
  with self.assertRaisesRegex(ValueError,"expected observation value mismatch"):
   runner.validate_expected_observation(expected,{"status":"FAIL","nested":{"source_sha":"a"*40},"items":["A","B"]})
  with self.assertRaisesRegex(ValueError,"expected observation list mismatch"):
   runner.validate_expected_observation(expected,{"status":"PASS","nested":{"source_sha":"a"*40},"items":["B","A"]})

 def test_expected_observation_rejects_boolean_numeric_type_confusion(self):
  mismatches=[
   ({"enabled":1},{"enabled":True}),
   ({"enabled":0},{"enabled":False}),
   ({"enabled":True},{"enabled":1}),
   ({"enabled":False},{"enabled":0}),
   ({"nested":{"value":1}},{"nested":{"value":True}}),
   ({"nested":{"value":0}},{"nested":{"value":False}}),
   ({"items":[1]},{"items":[True]}),
   ({"items":[0]},{"items":[False]}),
  ]
  for expected,actual in mismatches:
   with self.subTest(expected=expected,actual=actual):
    with self.assertRaisesRegex(ValueError,"expected observation value mismatch"):
     runner.validate_expected_observation(expected,actual)
  runner.validate_expected_observation({"enabled":True},{"enabled":True})
  runner.validate_expected_observation({"enabled":1},{"enabled":1.0})
  runner.validate_expected_observation({"items":[0,1]},{"items":[0.0,1.0]})

 def test_execution_class_is_derived_from_test_family_not_manifest_label(self):
  self.assertEqual(runner.required_execution_class("NCVES-RM-NCGS-OBL-0001"),"SUT_EXECUTED")
  self.assertEqual(runner.required_execution_scope("NCVES-RM-NCGS-OBL-0001"),"STRUCTURAL_NCGS_TRACEABILITY_ONLY")
  self.assertEqual(runner.required_execution_class("NCVES-RM-CG-01"),"SUT_EXECUTED")
  self.assertEqual(runner.required_execution_scope("NCVES-RM-CG-01"),"STRUCTURAL_NCGS_TRACEABILITY_ONLY")
  self.assertEqual(runner.required_execution_class("NCVES-RM-ADV-01"),"CONTROL_OBSERVED")
  self.assertEqual(runner.required_execution_class("NCVES-RM-DEP-01"),"SUT_EXECUTED")
  self.assertEqual(runner.required_execution_scope("NCVES-RM-DEP-01"),"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
  self.assertEqual(runner.required_execution_scope("NCVES-RM-DEP-02"),"OWNER_ACCEPTED_SYNTHETIC_DEPENDENCY_SCENARIO_PENDING_INDEPENDENT_AUDITOR")
  self.assertEqual(runner.required_adapter_binding("NCVES-RM-ADV-01"),{"module":"adapters.ncgs_review","callable":"observe_adversarial_locator"})
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   classification=runner.execute_case({"test_id":"NCVES-RM-ADV-01","fixture":"missing.json"},root,{"execution_class":"SUT_EXECUTED","execution_scope":"SOURCE_CAPTURE_PLUS_SYNTHETIC_CONTROL_OBSERVATION","adapter":{"module":"adapters.ncgs_review","callable":"observe_adversarial_locator"}},root/"classification-evidence")
   self.assertEqual(classification["functional_execution"],"NOT EXECUTED")
   self.assertEqual(classification["disposition"],"BLOCKED")
   self.assertEqual(classification["error_code"],"ADAPTER_EXECUTION_ERROR")
   self.assertIn("classification mismatch",classification["reason"])
   adapter=runner.execute_case({"test_id":"NCVES-RM-ADV-01","fixture":"missing.json"},root,{"execution_class":"CONTROL_OBSERVED","execution_scope":"SOURCE_CAPTURE_PLUS_SYNTHETIC_CONTROL_OBSERVATION","adapter":{"module":"adapters.remaining","callable":"observe_remaining"}},root/"adapter-evidence")
   self.assertEqual(adapter["functional_execution"],"NOT EXECUTED")
   self.assertEqual(adapter["disposition"],"BLOCKED")
   self.assertEqual(adapter["error_code"],"ADAPTER_EXECUTION_ERROR")
   self.assertIn("adapter binding does not match",adapter["reason"])
 def test_unknown_case_family_and_unknown_case_id_are_rejected(self):
  with self.assertRaisesRegex(ValueError,"unknown or unsupported CASE family"):
   runner.required_adapter_binding("NCVES-RM-UNKNOWN-01")
  with self.assertRaisesRegex(ValueError,"unknown or unsupported CASE family"):
   runner.required_execution_class("NCVES-RM-PHASE-99")
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   result=runner.execute_case({"test_id":"NCVES-RM-UNKNOWN-01","fixture":"missing.json"},root,
    {"adapter":{"module":"adapters.remaining","callable":"observe_remaining"},"execution_class":"SUT_EXECUTED"},
    root/"evidence")
   self.assertEqual(result["functional_execution"],"NOT EXECUTED")
   self.assertEqual(result["disposition"],"BLOCKED")
   self.assertIn("unknown or unsupported CASE family",result["reason"])

 def test_exact_case_registry_matches_all_250_frozen_manifest_bindings(self):
  root=Path(__file__).resolve().parent
  register=json.loads((root/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
  manifest=json.loads((root/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json").read_text(encoding="utf-8"))
  self.assertEqual(len(register["tests"]),250)
  self.assertEqual(len(manifest["bindings"]),250)
  by_id={x["test_id"]:x for x in manifest["bindings"]}
  self.assertEqual(set(by_id),{x["test_id"] for x in register["tests"]})
  for test_id,item in by_id.items():
   self.assertEqual(runner.required_adapter_binding(test_id),item["adapter"],test_id)
   self.assertEqual(runner.required_execution_class(test_id),item["execution_class"],test_id)
   self.assertEqual(runner.required_execution_scope(test_id),item.get("execution_scope"),test_id)

 def test_missing_manifest_execution_class_cannot_be_inferred_from_adapter(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   result=runner.execute_case({"test_id":"NCVES-RM-DEP-01","fixture":"missing.json"},root,
    {"adapter":{"module":"adapters.dep01","callable":"observe_dep01"}},
    root/"evidence")
   self.assertEqual(result["functional_execution"],"NOT EXECUTED")
   self.assertEqual(result["disposition"],"BLOCKED")
   self.assertIn("self-classification is not trusted",result["reason"])

 def test_repeated_case_runs_create_distinct_immutable_evidence(self):
  root=Path(__file__).resolve().parent
  register=json.loads((root/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
  record=next(x for x in register["tests"] if x["test_id"]=="NCVES-RM-DEP-01")
  binding={"adapter":{"module":"adapters.dep01","callable":"observe_dep01"},"execution_class":"SUT_EXECUTED","execution_scope":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"}
  with tempfile.TemporaryDirectory() as directory:
   evidence_root=Path(directory)
   first=runner.execute_case(record,root,binding,evidence_root)
   first_bytes=Path(first["evidence_path"]).read_bytes()
   second=runner.execute_case(record,root,binding,evidence_root)
   self.assertNotEqual(first["run_id"],second["run_id"])
   self.assertNotEqual(first["evidence_path"],second["evidence_path"])
   self.assertEqual(Path(first["evidence_path"]).read_bytes(),first_bytes)
   self.assertEqual(json.loads(first_bytes)["run_id"],first["run_id"])
   self.assertEqual(json.loads(Path(second["evidence_path"]).read_text())["case_id"],record["test_id"])

 def test_existing_evidence_is_never_overwritten(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   original={"run_id":"fixed-run-0001","value":"original"}
   path,digest=runner.persist_evidence(root,"CASE-001",original)
   original_bytes=Path(path).read_bytes()
   with self.assertRaises(FileExistsError):
    runner.persist_evidence(root,"CASE-001",{"run_id":"fixed-run-0001","value":"replacement"})
   self.assertEqual(Path(path).read_bytes(),original_bytes)
   self.assertEqual(runner.sha256_bytes(original_bytes),digest)

 def test_parallel_duplicate_run_case_publication_has_one_winner(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory); barrier=threading.Barrier(2)
   def publish(value):
    barrier.wait()
    try:
     return runner.persist_evidence(root,"CASE-001",{"run_id":"parallel-run-0001","value":value})
    except FileExistsError:
     return "COLLISION"
   with ThreadPoolExecutor(max_workers=2) as pool:
    results=list(pool.map(publish,("A","B")))
   self.assertEqual(sum(x=="COLLISION" for x in results),1)
   self.assertEqual(sum(isinstance(x,tuple) for x in results),1)

 def test_evidence_corruption_and_digest_mismatch_are_detected(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   path,digest=runner.persist_evidence(root,"CASE-001",{"run_id":"integrity-run-0001","value":"original"})
   self.assertTrue(runner.verify_evidence_integrity(Path(path),digest))
   Path(path).write_bytes(b'{"truncated":')
   self.assertFalse(runner.verify_evidence_integrity(Path(path),digest))
   self.assertFalse(runner.verify_evidence_integrity(Path(path),"0"*64))

 def test_interrupted_publication_can_be_retried_without_accepting_partial_temp(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory); run_id="interrupted-run-0001"; run_root=root/run_id
   run_root.mkdir(parents=True)
   orphan=run_root/".CASE-001.crash.tmp"; orphan.write_bytes(b'{"partial":')
   with patch.object(runner.os,"link",side_effect=OSError("simulated interrupted publication")):
    with self.assertRaisesRegex(OSError,"simulated interrupted publication"):
     runner.persist_evidence(root,"CASE-001",{"run_id":run_id,"value":"complete"},run_id)
   final=run_root/"CASE-001.json"
   self.assertFalse(final.exists())
   path,digest=runner.persist_evidence(root,"CASE-001",{"run_id":run_id,"value":"complete"},run_id)
   self.assertTrue(Path(path).is_file())
   self.assertTrue(runner.verify_evidence_integrity(Path(path),digest))
   self.assertEqual(json.loads(Path(path).read_text()),{"run_id":run_id,"value":"complete"})
   self.assertEqual(orphan.read_bytes(),b'{"partial":')

 def test_all_active_manifest_source_pins_are_covered_by_workflow_path_filters(self):
  root=Path(__file__).resolve().parents[2]
  manifest=json.loads((Path(__file__).resolve().parent/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json").read_text(encoding="utf-8"))
  predecessor_path="ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.30.json"
  immediate_predecessor_path="ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.32.json"
  self.assertEqual(manifest["execution_configuration_source_pins"][immediate_predecessor_path],runner.git_blob_sha((Path(__file__).resolve().parent/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.32.json").read_bytes()))
  self.assertEqual(
   manifest["execution_configuration_source_pins"][predecessor_path],
   runner.git_blob_sha((root/predecessor_path).read_bytes()),
  )
  workflow_path=root/".github/workflows/ncves-rev03-preflight.yml"
  workflow=workflow_path.read_text(encoding="utf-8")
  lines=workflow.splitlines()
  start=next(i for i,line in enumerate(lines) if line=="    paths:")+1
  patterns=[]
  for line in lines[start:]:
   if not line.startswith("      - "): break
   patterns.append(line[8:].strip().strip(chr(34)).strip(chr(39)))
  pinned=[]
  for group in ("implementation_source_pins","regression_test_source_pins","execution_configuration_source_pins"): pinned.extend(manifest[group].keys())
  self.assertEqual(len(pinned),100)
  self.assertEqual(manifest["execution_configuration_source_pins"][".github/workflows/ncves-rev03-preflight.yml"],runner.git_blob_sha(workflow_path.read_bytes()))
  self.assertIn("runs-on: ubuntu-latest",workflow)
  self.assertIn("Validate NCVES Python syntax",workflow)
  self.assertIn("ncves-rev03-preflight-${{ github.ref }}-${{ github.sha }}",workflow)
  uncovered=sorted(path for path in pinned if not any(fnmatch.fnmatchcase(path,pattern) for pattern in patterns))
  self.assertEqual(uncovered,[])
  self.assertIn("ncves/roadmap-rev03/fixture_authority.py",patterns)
  self.assertIn("ncves/roadmap-rev03/materialize_remaining_fixtures.py",patterns)
  self.assertIn("ncves/roadmap-rev03/test_fixture_authority.py",patterns)
  self.assertIn("ncves/roadmap-rev03/auditor_provenance.py",patterns)
  self.assertIn("ncves/roadmap-rev03/test_auditor_provenance.py",patterns)
  self.assertIn("ncves/roadmap-rev03/NCVES_REV03_AUDITOR_LIFECYCLE_SCHEMA_v0.1.json",patterns)
  self.assertIn("ncves/roadmap-rev03/NCVES_REV03_AUDITOR_LIFECYCLE_SCHEMA_v0.2.json",patterns)
  self.assertIn("ncves/roadmap-rev03/NCVES_REV03_LEVEL4_AUDITOR_TRUST_PROVISIONING_v0.1.md",patterns)
  self.assertIn(predecessor_path,patterns)
  self.assertIn(immediate_predecessor_path,patterns)
  self.assertIn("ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.32.json",patterns)
  self.assertIn("ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json",patterns)
  self.assertIn("ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.30.json",patterns)
  self.assertIn("--adapter-manifest ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json",workflow)
  self.assertEqual(workflow.count("--manifest ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json"),5)
  self.assertIn("run_f022_adversarial_tests.py --manifest ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json",workflow)

 def test_f022_evidence_runner_loads_revision_and_blob_sha_from_active_manifest(self):
  import run_f022_adversarial_tests as f022_runner
  manifest_path=Path(__file__).resolve().parent/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json"
  manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
  revision,manifest_id,blob_sha,sha256,relative_path=f022_runner.load_manifest_identity(manifest_path)
  self.assertEqual(revision,manifest["revision"])
  self.assertEqual(manifest_id,manifest["manifest_id"])
  self.assertEqual(blob_sha,runner.git_blob_sha(manifest_path.read_bytes()))
  self.assertEqual(sha256,__import__("hashlib").sha256(manifest_path.read_bytes()).hexdigest())
  self.assertEqual(relative_path,"ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json")
  self.assertFalse(hasattr(f022_runner,"MANIFEST_REVISION"))
  with tempfile.TemporaryDirectory() as directory:
   outside=Path(directory)/"manifest.json"
   outside.write_text(json.dumps({"revision":"2.58","manifest_id":"NCVES-REV03-EXECUTION-ADAPTER-MANIFEST-062"}),encoding="utf-8")
   with self.assertRaises(ValueError): f022_runner.load_manifest_identity(outside)

 def test_required_pr_validation_workflow_is_pinned_and_read_only(self):
  root=Path(__file__).resolve().parents[2]
  manifest=json.loads((Path(__file__).resolve().parent/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json").read_text(encoding="utf-8"))
  path=".github/workflows/ncves-required-pr-validation.yml"
  workflow_path=root/path
  workflow=workflow_path.read_text(encoding="utf-8")
  self.assertEqual(manifest["execution_configuration_source_pins"][path],runner.git_blob_sha(workflow_path.read_bytes()))
  self.assertIn("pull_request:",workflow)
  self.assertIn("- main",workflow)
  self.assertIn("NCVES required PR validation",workflow)
  self.assertIn("contents: read",workflow)
  self.assertNotIn("id-token: write",workflow)
  self.assertIn("Execute NCVES regression suite",workflow)
  self.assertIn("Execute NCVES registry integration suite",workflow)

 def test_execution_manifest_schema_rejects_malformed_source_pin_policy(self):
  manifest=json.loads((Path(__file__).resolve().parent/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json").read_text(encoding="utf-8"))
  runner.validate_manifest_schema(manifest)
  malformed=json.loads(json.dumps(manifest));malformed["source_pin_policy"]={"0":"E","1":"v"}
  with self.assertRaises(Exception): runner.validate_manifest_schema(malformed)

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


 def test_dep01_sut_adapter_separates_direct_sut_returns_from_adapter_derived_values(self):
  root=Path(__file__).resolve().parent
  register=json.loads((root/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
  record=next(x for x in register["tests"] if x["test_id"]=="NCVES-RM-DEP-01")
  fixture=json.loads((root/"fixtures/dependencies/NCVES-RM-DEP-01.json").read_text(encoding="utf-8"))
  runner.validate_fixture(record,fixture)
  observation=observe_dep01(record,fixture)
  self.assertEqual(observation["sut_outputs"]["strongly_connected_components"],[["A","B"]])
  self.assertEqual(observation["sut_outputs"]["original_edge_records"],fixture["payload"]["edges"])
  self.assertEqual(set(observation["sut_outputs"]),{"strongly_connected_components","original_edge_records"})
  derived=observation["adapter_assessment"]["adapter_derived"]
  self.assertEqual(derived["derivation_origin"],"ENGINEERING_ADAPTER_DERIVED_FROM_SUT_RETURNS_AND_FROZEN_FIXTURE")
  self.assertTrue(derived["cycle_present"])
  self.assertEqual(derived["cyclic_edge_ids"],["NCVES-DEP-01-EDGE-A-TO-B","NCVES-DEP-01-EDGE-B-TO-A"])
  self.assertEqual(derived["normalized_original_edges"],fixture["expected_observation"]["original_edges"])
  self.assertEqual(derived["observed_edge_ids"],fixture["expected_observation"]["observed_edge_ids"])
  self.assertTrue(derived["original_edges_preserved"])
  self.assertEqual(derived["original_edge_preservation_status"],"SUT_RETURNED_FULL_CYCLIC_EDGE_RECORDS")
  self.assertEqual(observation["observation_type"],"SUT_EXECUTION")
  self.assertEqual(observation["execution_class"],"SUT_EXECUTED")
  self.assertEqual(observation["execution_scope"],"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
  self.assertNotIn("case_decision",observation)
  self.assertEqual(observation["adapter_assessment"]["metadata_validation"]["decision"],"PASS")
  self.assertFalse(observation["adapter_assessment"]["metadata_validation"]["owner_clarification_required"])
  self.assertNotIn("disposition",observation)

 def test_dep01_expected_observation_projection_contains_only_direct_sut_returns(self):
  from functional_runner import expected_observation_projection
  expected={"strongly_connected_components":[["A","B"]],"cycle_present":True,"cyclic_edge_ids":["e1","e2"],"original_edges":[{"relation_id":"e1"}],"observed_edge_ids":["e1","e2"],"original_edges_preserved":True}
  projected=expected_observation_projection("NCVES-RM-DEP-01",expected,"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
  self.assertEqual(projected,{"execution_scope":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS","sut_outputs":{"strongly_connected_components":[["A","B"]]}})
  self.assertEqual(len(expected),6)
  self.assertIs(expected_observation_projection("NCVES-RM-DEP-02",expected,None),expected)

 def test_dep01_observation_is_persisted_without_claiming_an_oracle_verdict(self):
  root=Path(__file__).resolve().parent
  register=json.loads((root/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
  record=next(x for x in register["tests"] if x["test_id"]=="NCVES-RM-DEP-01")
  binding={"adapter":{"module":"adapters.dep01","callable":"observe_dep01"},"execution_class":"SUT_EXECUTED","execution_scope":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"}
  with tempfile.TemporaryDirectory() as directory:
   result=runner.execute_case(record,root,binding,Path(directory))
   self.assertEqual(result["functional_execution"],"EXECUTED")
   self.assertEqual(result["disposition"],"EXECUTED_PENDING_INDEPENDENT_ORACLE")
   self.assertEqual(result["execution_class"],"SUT_EXECUTED")
   self.assertEqual(result["execution_scope"],"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
   evidence=json.loads(Path(result["evidence_path"]).read_text(encoding="utf-8"))
   self.assertIsNone(evidence["oracle_result"])
   self.assertEqual(evidence["execution_scope"],"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
   self.assertIn("NOT VERIFIED",evidence["independent_verification"])
   self.assertEqual(evidence["observation"]["sut_outputs"]["strongly_connected_components"],[["A","B"]])
   self.assertEqual(evidence["observation"]["adapter_assessment"]["metadata_validation"]["decision"],"PASS")
   self.assertFalse(evidence["observation"]["adapter_assessment"]["metadata_validation"]["owner_clarification_required"])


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


 def test_dep01_scope_is_required_at_manifest_binding_and_note_cannot_substitute(self):
  root=Path(__file__).resolve().parent
  manifest=json.loads((root/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json").read_text(encoding="utf-8"))
  dep=next(x for x in manifest["bindings"] if x["test_id"]=="NCVES-RM-DEP-01")
  self.assertEqual(dep["execution_scope"],"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
  self.assertEqual(sum(manifest["execution_scope_counts"].values()),250)
  self.assertEqual(manifest["execution_scope_counts"]["GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"],1)
  self.assertEqual(manifest["execution_scope_counts"]["STRUCTURAL_NCGS_TRACEABILITY_ONLY"],148)
  self.assertEqual(manifest["execution_scope_counts"]["SOURCE_CAPTURE_PLUS_SYNTHETIC_CONTROL_OBSERVATION"],17)
  missing=json.loads(json.dumps(manifest)); item=next(x for x in missing["bindings"] if x["test_id"]=="NCVES-RM-DEP-01")
  del item["execution_scope"]
  item["note"]="GRAPH_PROJECTION_ONLY"
  with self.assertRaises(Exception): runner.validate_manifest_schema(missing)
  unsupported=json.loads(json.dumps(manifest)); next(x for x in unsupported["bindings"] if x["test_id"]=="NCVES-RM-DEP-01")["execution_scope"]="FULL_RECORD_PRESERVATION"
  with self.assertRaises(Exception): runner.validate_manifest_schema(unsupported)
  contradictory=json.loads(json.dumps(manifest)); item=next(x for x in contradictory["bindings"] if x["test_id"]=="NCVES-RM-DEP-01")
  item["execution_class"]="CONTROL_OBSERVED"
  with self.assertRaises(Exception): runner.validate_manifest_schema(contradictory)
  non_dep=json.loads(json.dumps(manifest)); item=next(x for x in non_dep["bindings"] if x["test_id"]=="NCVES-RM-DEP-02")
  item["execution_scope"]="GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"
  with self.assertRaises(Exception): runner.validate_manifest_schema(non_dep)
  legacy=json.loads((root/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.89.json").read_text(encoding="utf-8"))
  with self.assertRaises(Exception): runner.validate_manifest_schema(legacy)

 def test_dep01_execution_scope_is_enforced_on_adapter_observation(self):
  observation={"execution_class":"SUT_EXECUTED","observation_type":"SUT_EXECUTION"}
  with self.assertRaisesRegex(ValueError,"execution_scope"):
   runner.validate_execution_classification("SUT_EXECUTED",observation,"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
  observation["execution_scope"]="FULL_RECORD_PRESERVATION"
  with self.assertRaisesRegex(ValueError,"execution_scope"):
   runner.validate_execution_classification("SUT_EXECUTED",observation,"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
  observation["execution_scope"]="GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"
  runner.validate_execution_classification("SUT_EXECUTED",observation,"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS")
  with self.assertRaisesRegex(ValueError,"not authorized"):
   runner.validate_execution_classification("SUT_EXECUTED",observation,None)

 def test_missing_dep01_manifest_scope_blocks_before_adapter_execution(self):
  root=Path(__file__).resolve().parent
  record={"test_id":"NCVES-RM-DEP-01","fixture":"missing.json"}
  binding={"adapter":{"module":"adapters.dep01","callable":"observe_dep01"},"execution_class":"SUT_EXECUTED"}
  with tempfile.TemporaryDirectory() as directory:
   result=runner.execute_case(record,root,binding,Path(directory))
  self.assertEqual(result["functional_execution"],"NOT EXECUTED")
  self.assertEqual(result["disposition"],"BLOCKED")
  self.assertIn("execution scope mismatch",result["reason"])


 def test_all_250_case_scopes_are_explicit_and_match_the_case_registry(self):
  root=Path(__file__).resolve().parent
  register=json.loads((root/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
  manifest=json.loads((root/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json").read_text(encoding="utf-8"))
  self.assertEqual(len(register["tests"]),250)
  self.assertEqual(len(manifest["bindings"]),250)
  counts={}
  for record in register["tests"]:
   tid=record["test_id"]
   binding=next(item for item in manifest["bindings"] if item["test_id"]==tid)
   expected=runner.required_execution_scope(tid)
   self.assertIsNotNone(expected,tid)
   self.assertEqual(binding.get("execution_scope"),expected,tid)
   counts[expected]=counts.get(expected,0)+1
  self.assertEqual(counts,manifest["execution_scope_counts"])
  self.assertEqual(sum(counts.values()),250)

 def test_missing_scope_is_rejected_for_non_dep01_case(self):
  root=Path(__file__).resolve().parent
  manifest=json.loads((root/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json").read_text(encoding="utf-8"))
  item=next(x for x in manifest["bindings"] if x["test_id"]=="NCVES-RM-AC-001")
  del item["execution_scope"]
  with self.assertRaises(Exception):
   runner.validate_manifest_schema(manifest)

 def test_scope_from_wrong_family_is_rejected_even_when_enum_value_is_valid(self):
  root=Path(__file__).resolve().parent
  manifest=json.loads((root/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json").read_text(encoding="utf-8"))
  item=next(x for x in manifest["bindings"] if x["test_id"]=="NCVES-RM-AC-001")
  item["execution_scope"]="GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"
  with self.assertRaises(Exception):
   runner.validate_manifest_schema(manifest)

 def test_manifest_schema_uses_python_false_for_additional_properties(self):
  schema=runner.EXECUTION_MANIFEST_SCHEMA["properties"]["execution_class_counts"]
  self.assertIs(schema["additionalProperties"],False)
  self.assertIs(runner.EXECUTION_MANIFEST_SCHEMA["additionalProperties"],True)
  manifest=json.loads((Path(__file__).resolve().parent/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v4.33.json").read_text(encoding="utf-8"))
  manifest["execution_class_counts"]["UNEXPECTED"]=0
  with self.assertRaises(Exception): runner.validate_manifest_schema(manifest)


 def test_run_register_integrates_signed_external_auditor_lifecycle(self):
  records=[{"test_id":f"NCVES-RM-DEP-{i:03d}"} for i in range(250)]
  lifecycle={
   "auditor_trust_model_status":"PARTIAL_EXTERNAL_ATTESTATION",
   "independent_oracle_authored_count":1,
   "independent_oracle_executed_count":1,
   "independent_oracle_verified_count":0,
   "independent_verdicts_issued_count":0,
   "independently_accepted_count":0,
   "owner_acceptance_count":0,
  }
  execution={"disposition":"BLOCKED","execution_class":"NOT_EXECUTED","oracle_decision":None,"evidence_path":None}
  with tempfile.TemporaryDirectory() as directory:
   with patch.object(runner,"execute_case",return_value=execution):
    with patch.object(runner,"lifecycle_from_environment",return_value=lifecycle) as lifecycle_call:
     report=runner.run_register({"tests":records},Path(directory),None,Path(directory)/"evidence",
       register_blob_sha="c"*40,manifest_blob_sha="b"*40,
       execution_context={"commit_sha":"a"*40})
  lifecycle_call.assert_called_once()
  args,kwargs=lifecycle_call.call_args
  self.assertEqual(args[0],records)
  self.assertEqual(args[1],runner.REPOSITORY_ROOT)
  self.assertEqual(kwargs["source_commit_sha"],"a"*40)
  self.assertEqual(kwargs["manifest_revision"],"")
  self.assertEqual(kwargs["manifest_blob_sha"],"b"*40)
  self.assertEqual(kwargs["register_blob_sha"],"c"*40)
  self.assertEqual(report["auditor_lifecycle"],lifecycle)
  self.assertEqual(report["auditor_trust_model_status"],"PARTIAL_EXTERNAL_ATTESTATION")
  self.assertEqual(report["independent_oracle_authored_count"],1)
  self.assertEqual(report["independent_oracle_executed_count"],1)
  self.assertEqual(report["independently_accepted_count"],0)
  self.assertEqual(report["owner_acceptance_count"],0)

if __name__=="__main__": unittest.main()
