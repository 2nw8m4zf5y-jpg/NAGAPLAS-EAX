import hashlib, json,sys,tempfile,unittest,types
from unittest.mock import patch
from pathlib import Path
ROADMAP=Path(__file__).resolve().parent;REPO=ROADMAP.parents[1]
if str(REPO) not in sys.path:sys.path.insert(0,str(REPO))
if str(ROADMAP) not in sys.path:sys.path.insert(0,str(ROADMAP))
import functional_runner as runner
from materialize_remaining_fixtures import build_fixtures
from adapters.remaining import observe_remaining,validate_dep03_source_edge_provenance,evaluate_dep02_stage_sequence,validate_dependency_edge_metadata,validate_dep02_stage_scenarios,DEP02_STAGE_EXPECTED_DECISIONS,evaluate_dep03_stage_sequence,validate_dep03_stage_scenarios,DEP03_STAGE_EXPECTED_DECISIONS,run_method
from l4_reference_oracle import verify_remaining_candidate
from ncves.engine.phase_gate import evaluate_closure,evaluate_mission_closure,git_blob_sha
from ncves.engine.lifecycle import replay_finding_events
from ncves.engine.component_namespace import compare_versioned_component
from ncves.engine.governance_controls import evaluate_owner_decision,affected_dependants,evaluate_dependency_permission
from ncves.engine.ncgs_requirement_analysis import evaluate_blocked_acceptance_boundary
class RemainingNCVESTemplateTests(unittest.TestCase):

 def test_run_method_fails_closed_for_skipped_and_expected_failure_methods(self):
  class PassingCase(unittest.TestCase):
   def test_probe(self): self.assertTrue(True)
  class SkippedCase(unittest.TestCase):
   @unittest.skip("deliberately skipped regression probe")
   def test_probe(self): self.fail("skipped method must not execute")
  class ExpectedFailureCase(unittest.TestCase):
   @unittest.expectedFailure
   def test_probe(self): self.fail("expected failure must not count as a successful execution")
  class UnexpectedSuccessCase(unittest.TestCase):
   @unittest.expectedFailure
   def test_probe(self): self.assertTrue(True)
  cases=[
   (PassingCase,True,0,0,0),
   (SkippedCase,False,1,0,0),
   (ExpectedFailureCase,False,0,1,0),
   (UnexpectedSuccessCase,False,0,0,1)
  ]
  for case,passed,skipped,expected_failures,unexpected_successes in cases:
   with self.subTest(case=case.__name__):
    module=types.SimpleNamespace(Probe=case)
    with patch("adapters.remaining.load_test_module",return_value=module):
     result=run_method({"module_path":"synthetic_probe.py","class_name":"Probe","method_name":"test_probe"})
    self.assertEqual(result["tests_run"],1)
    self.assertEqual(result["skipped"],skipped)
    self.assertEqual(result["expected_failures"],expected_failures)
    self.assertEqual(result["unexpected_successes"],unexpected_successes)
    self.assertEqual(result["assertions_passed"],passed)
 def test_ac018_ac022_bind_odr003_and_keep_technical_gate_blocked(self):
  raw=(ROADMAP/"NCVES-REV033-OWNER-DECISION-RECORD-003.md").read_bytes()
  owner_text=raw.decode("utf-8")
  owner_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()
  cases=[
   ("NCVES-RM-AC-018","NCGS-AC-018","NCVES-AC018-OWNER-INTERPRETATION-001","initial-approved-set baseline manifest is generated"),
   ("NCVES-RM-AC-022","NCGS-AC-022","NCVES-AC022-OWNER-PILOT-SELECTION-001","two representative pilot contract revisions selected for AC-022 research validation are")
  ]
  for test_id,requirement_id,decision_id,anchor in cases:
   blocker={"reason":"Owner decision accepted; technical validation remains blocked.","authority_required":"OWNER_DECISION_RECORD_003","owner_decision_id":decision_id,"owner_decision_record_blob_sha":owner_sha,"owner_decision_status":"ACCEPTED","technical_gate_status":"BLOCKED"}
   result=evaluate_blocked_acceptance_boundary(test_id,requirement_id,blocker,owner_text,owner_sha)
   self.assertEqual(result["decision"],"OWNER_DECISION_ACCEPTED_TECHNICAL_VALIDATION_PENDING")
   self.assertEqual(result["safe_state"],"BLOCKED")
   forged=dict(blocker);forged["owner_decision_record_blob_sha"]="0"*40
   rejected=evaluate_blocked_acceptance_boundary(test_id,requirement_id,forged,owner_text,owner_sha)
   self.assertIn("ACCEPTANCE_OWNER_DECISION_BLOB_BINDING_MISMATCH",rejected["validation_errors"])
   promoted=dict(blocker);promoted["technical_gate_status"]="PASS"
   rejected=evaluate_blocked_acceptance_boundary(test_id,requirement_id,promoted,owner_text,owner_sha)
   self.assertIn("ACCEPTANCE_TECHNICAL_GATE_NOT_FAIL_CLOSED",rejected["validation_errors"])
 def test_all_82_templates_expand_and_84_remaining_records_are_classified(self):
  with tempfile.TemporaryDirectory() as directory:
   fixture_root=Path(directory)/"roadmap";paths=build_fixtures(REPO,fixture_root);self.assertEqual(len(paths),84)
   register=json.loads((ROADMAP/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text())
   owner_matrix=json.loads((ROADMAP/"NCVES_REV03_OWNER_DECISION_EVIDENCE_MATRIX_v0.5.json").read_text())
   self.assertEqual(owner_matrix["pending_owner_decision_count"],0)
   self.assertEqual(owner_matrix["revision"],"0.5")
   self.assertIn("DEP-02/03 ACCEPTED",owner_matrix["decision_status"])
   self.assertEqual(owner_matrix["count"],36)
   manifest=json.loads((ROADMAP/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.25.json").read_text())
   self.assertEqual(manifest["revision"],"2.25")
   self.assertEqual(manifest["execution_class_counts"],{"SUT_EXECUTED":85,"CONTROL_OBSERVED":17,"SOURCE_CAPTURE_ONLY":148})
   records={x["test_id"]:x for x in register["tests"]};bindings={x["test_id"]:x for x in manifest["bindings"]}
   self.assertEqual(sum(x["execution_class"]=="SOURCE_CAPTURE_ONLY" for x in manifest["bindings"]),148)
   self.assertEqual(sum(x["execution_class"]=="CONTROL_OBSERVED" for x in manifest["bindings"]),17)
   self.assertEqual(sum(x["execution_class"]=="SUT_EXECUTED" for x in manifest["bindings"]),85)
   self.assertEqual(sum(1 for x in register["tests"] if "{" in x["fixture"]),82)
   self.assertEqual(sum(1 for x in bindings if x in records and x!="NCVES-RM-DEP-01"),249)
   for path in paths:
    fixture=json.loads(path.read_text());tid=fixture["test_id"];record=records[tid];runner.validate_fixture(record,fixture)
    adapter_evidence_root=Path(directory)/"adapter-evidence"
    observation=observe_remaining(record,fixture,execution_context={"evidence_root":str(adapter_evidence_root),"execution_id":tid})
    if tid=="NCVES-RM-PHASE-00":
     self.assertEqual(observation["scope"],"PH-00_SOURCE_RECOVERY_AND_FAIL_CLOSED_CLOSURE_PROBE")
     self.assertEqual(observation["case_decision"],"PASS")
     self.assertEqual(observation["phase_acceptance"],"BLOCKED")
     self.assertEqual(observation["source_baseline"]["source_record_count"],10)
     self.assertEqual(observation["source_baseline"]["retrieval_verified_count"],10)
     self.assertEqual(observation["evidence_intake"]["lifecycle_records"]["status"],"UNKNOWN / NOT VERIFIED")
     self.assertEqual(observation["drift_report"]["source_set_reconciliation"]["status"],"UNDERSPECIFIED")
     self.assertEqual(observation["phase_gate_closure_attempt"]["actual"]["decision"],"BLOCKED")
     self.assertTrue(observation["phase_gate_closure_attempt"]["assertion_passed"])
     self.assertEqual(observation["evidence_persistence"],"READ_BACK_VERIFIED")
     self.assertEqual(len(observation["output_artifacts"]),5)
     for artifact in observation["output_artifacts"]:
      artifact_path=adapter_evidence_root/artifact["path"]
      self.assertTrue(artifact_path.is_file(),msg=artifact["path"])
      artifact_bytes=artifact_path.read_bytes()
      self.assertEqual(hashlib.sha256(artifact_bytes).hexdigest(),artifact["sha256"])
      self.assertEqual(git_blob_sha(artifact_bytes),artifact["git_blob_sha"])
     self.assertEqual(observation["output_sha256"],{x["path"].split("/")[-1]:x["sha256"] for x in observation["output_artifacts"] if x["kind"]=="PHASE_OUTPUT"})
     self.assertIn("PR162_BASE_SHA_DRIFT",observation["blockers"])
     self.assertIn("LIFECYCLE_RECORDS_UNKNOWN",observation["blockers"])
     self.assertEqual({x["number"] for x in observation["evidence_intake"]["pull_requests"]},{8,162,163})
     self.assertTrue(next(x for x in observation["evidence_intake"]["pull_requests"] if x["number"]==8)["base_matches"])
     self.assertFalse(next(x for x in observation["evidence_intake"]["pull_requests"] if x["number"]==162)["base_matches"])
     self.assertTrue(next(x for x in observation["evidence_intake"]["pull_requests"] if x["number"]==163)["base_matches"])
     corrupted=json.loads(json.dumps(fixture))
     corrupted["payload"]["phase_recovery_snapshot"]["source_records"][0]["observed_blob_sha"]="0"*40
     with self.assertRaisesRegex(ValueError,"fixture snapshot differs from its pinned source artifact"):
      observe_remaining(record,corrupted,execution_context={"evidence_root":str(adapter_evidence_root),"execution_id":"PH00-TAMPERED-SNAPSHOT"})
    if tid=="NCVES-RM-DEP-02":
     self.assertEqual(observation["scc"],[])
     self.assertEqual(observation["stage_plan"]["stage_order"],["A0","B","A1"])
     self.assertEqual(observation["graph_nodes"],["A0","A1","B"])
     self.assertEqual(len(observation["edges_preserved"]),2)
     self.assertTrue(all(x["strict_prerequisite"] for x in observation["edges_preserved"]))
     self.assertEqual({(x["original_source_node"],x["original_target_node"]) for x in observation["source_edge_provenance"]},{("A","B"),("B","A")})
     self.assertEqual(observation["dependency_result"]["decision"],"OWNER_DECISION_PRESENT_REQUIRES_INDEPENDENT_GRAPH_ORACLE")
     self.assertIn("NCVES-DEP02-OWNER-DECISION-001",observation["owner_decision_refs"])
    if tid=="NCVES-RM-DEP-03":
     self.assertEqual(observation["scc"],[])
     edge_map={(x["source_node"],x["target_node"]):x for x in observation["edges_preserved"]}
     self.assertTrue(edge_map[("A","B")]["strict_prerequisite"])
     self.assertEqual(edge_map[("A","B")]["dependency_class"],"HARD_PREREQUISITE")
     self.assertFalse(edge_map[("B","A")]["strict_prerequisite"])
     self.assertEqual(edge_map[("B","A")]["relation_type"],"INFORMS")
     self.assertEqual(edge_map[("B","A")]["dependency_class"],"OPTIONAL_RELATIONSHIP")
     self.assertIn("NCVES-DEP03-OWNER-DECISION-001",observation["owner_decision_refs"])
     self.assertEqual(observation["dependency_result"]["decision"],"OWNER_DECISION_PRESENT_REQUIRES_INDEPENDENT_GRAPH_ORACLE")
    if tid=="NCVES-RM-AC-018":
     self.assertEqual(observation["owner_decision_id"],"NCVES-AC018-OWNER-INTERPRETATION-001")
     self.assertEqual(observation["functional_analysis"]["decision"],"OWNER_DECISION_ACCEPTED_TECHNICAL_VALIDATION_PENDING")
    if tid=="NCVES-RM-AC-022":
     self.assertEqual(observation["owner_decision_id"],"NCVES-AC022-OWNER-PILOT-SELECTION-001")
     self.assertEqual(observation["functional_analysis"]["decision"],"OWNER_DECISION_ACCEPTED_TECHNICAL_VALIDATION_PENDING")
    if tid=="NCVES-RM-GOV-004": self.assertEqual(observation["governance_result"]["decision"],"OBSERVED_OWNER_DECISIONS_PENDING_INDEPENDENT_ORACLE")
    if tid=="NCVES-RM-COMP-001": self.assertIn("ODR-NCVES-001",observation["component_result"]["owner_decision_id"])
    if tid.startswith("NCVES-RM-FINDING-"):
     scenarios={x["variant"]:x for x in observation["lifecycle_scenarios"]}
     self.assertEqual(set(scenarios),{"corrected","missing-evidence","false-closure"})
     self.assertEqual(observation["closure"],"NOT_CLOSED_PENDING_INDEPENDENT_AUDITOR")
     if observation["source_excerpt_status"]=="EXACT_ROADMAP_EXCERPT_FOUND":
      self.assertEqual(scenarios["corrected"]["decision"],"PASS")
      self.assertEqual(scenarios["corrected"]["current_state"],"TESTED")
      self.assertEqual(scenarios["corrected"]["event_count"],3)
      self.assertTrue(scenarios["corrected"]["readback_verified"])
      self.assertEqual(scenarios["missing-evidence"]["decision"],"BLOCKED")
      self.assertEqual(scenarios["false-closure"]["decision"],"BLOCKED")
      store=adapter_evidence_root/scenarios["corrected"]["event_log_path"]
      replay=replay_finding_events(store,tid,observation["source_blob_shas_verified"]["SRC-NCVES-REV03"],"CONFIRMED")
      self.assertEqual(replay["decision"],"PASS")
      self.assertEqual(replay["current_state"],"TESTED")
      tampered=store.with_name("tampered-events.jsonl")
      tampered.write_bytes(store.read_bytes().replace(b"PROPOSED_CORRECTION",b"PROPOSED_CORRECTIOX",1))
      self.assertEqual(replay_finding_events(tampered,tid,observation["source_blob_shas_verified"]["SRC-NCVES-REV03"],"CONFIRMED")["decision"],"FAIL")
     else:
      self.assertTrue(all(x["decision"]=="BLOCKED" for x in scenarios.values()))
    self.assertEqual(observation["semantic_verdict"],"NOT_ISSUED")
    self.assertEqual(observation["independent_verification"],"PENDING_INDEPENDENT_AUDITOR")
    self.assertIsNone(observation["oracle_result"])
    result=runner.execute_case(record,fixture_root,bindings[tid],Path(directory)/"evidence")
    expected_class=bindings[tid]["execution_class"]
    expected_execution={"SUT_EXECUTED":"EXECUTED","CONTROL_OBSERVED":"CONTROL_OBSERVED","SOURCE_CAPTURE_ONLY":"SOURCE_CAPTURED"}[expected_class]
    expected_disposition={"SUT_EXECUTED":"EXECUTED_PENDING_INDEPENDENT_ORACLE","CONTROL_OBSERVED":"CONTROL_OBSERVED_PENDING_ORACLE","SOURCE_CAPTURE_ONLY":"SOURCE_CAPTURE_ONLY"}[expected_class]
    self.assertEqual(result["execution_class"],expected_class,msg=f"{tid}: {result}")
    self.assertEqual(result["functional_execution"],expected_execution,msg=f"{tid}: {result}")
    self.assertEqual(result["disposition"],expected_disposition,msg=tid)
    if tid=="NCVES-RM-PHASE-00":
     self.assertEqual(result["functional_execution"],"EXECUTED")
     self.assertEqual(result["disposition"],"EXECUTED_PENDING_INDEPENDENT_ORACLE")
    evidence=json.loads(Path(result["evidence_path"]).read_text())
    if tid.startswith("NCVES-RM-FINDING-") and evidence["observation"]["source_excerpt_status"]=="EXACT_ROADMAP_EXCERPT_FOUND":
     corrected=next(x for x in evidence["observation"]["lifecycle_scenarios"] if x["variant"]=="corrected")
     persisted=Path(result["evidence_path"]).parent/corrected["event_log_path"]
     self.assertTrue(persisted.is_file())
     replay=replay_finding_events(persisted,tid,evidence["observation"]["source_blob_shas_verified"]["SRC-NCVES-REV03"],"CONFIRMED")
     self.assertEqual(replay["decision"],"PASS")
    self.assertIsNone(evidence["oracle_result"])
 def test_phase_gate_requires_exact_persisted_source_owner_and_auditor_evidence(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   source=b"# exact phase source\\n"
   output=b'{"test_id":"T1","result":"PASS"}'
   (root/"source.md").write_bytes(source)
   (root/"output.json").write_bytes(output)
   source_sha=git_blob_sha(source);output_sha=hashlib.sha256(output).hexdigest()
   owner_record={"test_id":"PH-01","decision_id":"ODR-PH-01","actor":"OWNER","decision":"ACCEPT","scope":"PH-01","source_blob_sha":source_sha,"test_ids":["PH-01"]}
   owner_bytes=json.dumps(owner_record,sort_keys=True,separators=(",",":")).encode()
   (root/"owner.json").write_bytes(owner_bytes);owner_blob=git_blob_sha(owner_bytes)
   review_record={"test_id":"PH-01","review_id":"AUDIT-PH-01","actor":"AUDITOR","decision":"PASS","reviewed_sha":"a"*40,"scope":"PH-01","source_blob_sha":source_sha,"owner_decision_blob_sha":owner_blob}
   review_bytes=json.dumps(review_record,sort_keys=True,separators=(",",":")).encode()
   (root/"review.json").write_bytes(review_bytes);review_sha=hashlib.sha256(review_bytes).hexdigest()
   scenario={
    "test_id":"PH-01","scope":"PH-01","implementation_sha":"a"*40,"source_current":True,
    "source_binding":{"source_id":"SRC-PHASE","repository":"2nw8m4zf5y-jpg/NAGAPLAS-EAX","path":"source.md","commit_sha":"b"*40,"blob_sha":source_sha,"scope":"PH-01"},
    "outputs":[{"path":"output.json","sha256":output_sha}],
    "mandatory_tests":[{"test_id":"T1","status":"PASS","evidence_path":"output.json","evidence_sha256":output_sha}],
    "owner_decision_required":True,"expected_owner_decision":"ACCEPT",
    "owner_decision_evidence":{"record_path":"owner.json","record_blob_sha":owner_blob,"test_id":"PH-01","decision_id":"ODR-PH-01","actor":"OWNER","decision":"ACCEPT","scope":"PH-01","source_blob_sha":source_sha,"test_ids":["PH-01"]},
    "independent_review_required":True,
    "independent_review_evidence":{"evidence_path":"review.json","evidence_sha256":review_sha,"test_id":"PH-01","review_id":"AUDIT-PH-01","actor":"AUDITOR","decision":"PASS","reviewed_sha":"a"*40,"scope":"PH-01","source_blob_sha":source_sha,"owner_decision_blob_sha":owner_blob},
    "closure_recorded":False
   }
   reader=lambda path:(root/path).read_bytes()
   self.assertEqual(evaluate_closure(scenario,reader)["decision"],"PASS")
   self.assertEqual(evaluate_closure(scenario)["decision"],"BLOCKED")
   stale={**scenario,"source_binding":{**scenario["source_binding"],"blob_sha":"0"*40}}
   self.assertEqual(evaluate_closure(stale,reader)["decision"],"BLOCKED")
   wrong_review={**scenario,"independent_review_evidence":{**scenario["independent_review_evidence"],"reviewed_sha":"c"*40}}
   self.assertEqual(evaluate_closure(wrong_review,reader)["decision"],"BLOCKED")
   synthetic={"source_current":True,"outputs_verified":True,"mandatory_tests":[{"test_id":"SYNTHETIC-ONLY","status":"PASS"}],"independent_review_required":True,"independent_review_evidence":{"actor":"AUDITOR","review_id":"SYNTHETIC-ONLY","reviewed_sha":"abc"},"evidence_readback_verified":True}
   self.assertEqual(evaluate_closure(synthetic)["decision"],"BLOCKED")
   false_closure={**synthetic,"closure_recorded":True}
   self.assertEqual(evaluate_closure(false_closure)["decision"],"FAIL")
  good={"source_current":True,"outputs_verified":True,"mandatory_tests":[{"test_id":"T1","status":"FAIL"}],"closure_recorded":True}
  self.assertEqual(evaluate_closure(good)["decision"],"FAIL")
 def test_phase_gate_rejects_false_closure_with_missing_output(self):
  scenario={"source_current":True,"outputs_verified":False,"mandatory_tests":[{"test_id":"T1","status":"PASS"}],"independent_review_required":True,"independent_review_evidence":{"actor":"AUDITOR","review_id":"R1","reviewed_sha":"abc"},"evidence_readback_verified":True,"closure_recorded":True}
  self.assertEqual(evaluate_closure(scenario)["decision"],"FAIL")
 def test_mission_closure_does_not_promote_blocked_gate(self):
  result=evaluate_mission_closure("BLOCKED",["missing owner decision"],True)
  self.assertEqual(result["decision"],"PASS")
  self.assertTrue(result["mission_closed"])
  self.assertEqual(result["gate_state_preserved"],"BLOCKED")
  self.assertFalse(result["gate_promoted"])
  self.assertEqual(evaluate_mission_closure("PASS",["missing owner decision"],True)["decision"],"FAIL")
 def test_component_namespaces_never_merge_without_owner_selection(self):
  result=compare_versioned_component("NCVES-001","v1 definition","v2 definition","ODR-NCVES-001")
  self.assertEqual(result["unqualified_cross_version_merge"],"REJECTED")
  self.assertEqual(result["active_namespace_selection"],"NO_SINGLE_SUCCESSOR_SELECTED_BY_ODR001")
  self.assertEqual(result["owner_decision_status"],"RECORDED_OPTION_C")
 def test_owner_decision_guard_requires_exact_actor_scope_and_record_blob(self):
  self.assertEqual(evaluate_owner_decision("T",None,None)["decision"],"BLOCKED")
  record=b"Decision ID: D\\nDecision actor: DELEGATED_ENGINEERING_AUTHORITY\\nDecision: ACCEPT\\nScope: T\\n"
  blob=git_blob_sha(record)
  matrix={"test_id":"T","decision_id":"D","allowed_actor":"DELEGATED_ENGINEERING_AUTHORITY","authority_kind":"DELEGATED","allowed_decisions":["ACCEPT"],"scope":"T","source_blob_sha":"a"*40,"record_blob_sha":blob,"record_required_text":["Decision ID: D","Decision actor: DELEGATED_ENGINEERING_AUTHORITY","Decision: ACCEPT","Scope: T"]}
  explicit={"test_id":"T","decision_id":"D","actor":"DELEGATED_ENGINEERING_AUTHORITY","decision":"ACCEPT","scope":"T","source_blob_sha":"a"*40,"record_blob_sha":blob,"rationale":"bounded delegated acceptance"}
  result=evaluate_owner_decision("T",matrix,explicit,record)
  self.assertEqual(result["decision"],"OBSERVED_DELEGATED_AUTHORITY_DECISION")
  self.assertEqual(result["authority_kind"],"DELEGATED")
  bad_actor={**explicit,"actor":"ENGINEERING"}
  self.assertEqual(evaluate_owner_decision("T",matrix,bad_actor,record)["decision"],"FAIL")
  bad_scope={**explicit,"scope":"OTHER"}
  self.assertEqual(evaluate_owner_decision("T",matrix,bad_scope,record)["decision"],"FAIL")
  bad_blob={**matrix,"record_blob_sha":"0"*40}
  self.assertEqual(evaluate_owner_decision("T",bad_blob,explicit,record)["decision"],"FAIL")
  owner_record=b"Decision authority: OWNER\\nDecision ID: D2\\nDecision: DEFER\\nScope: T2\\n"
  owner_blob=git_blob_sha(owner_record)
  owner_matrix={"test_id":"T2","decision_id":"D2","allowed_actor":"OWNER","authority_kind":"OWNER","allowed_decisions":["DEFER"],"scope":"T2","source_blob_sha":"b"*40,"record_blob_sha":owner_blob,"record_required_text":["Decision authority: OWNER","Decision ID: D2","Decision: DEFER","Scope: T2"]}
  owner_explicit={"test_id":"T2","decision_id":"D2","actor":"OWNER","decision":"DEFER","scope":"T2","source_blob_sha":"b"*40,"record_blob_sha":owner_blob,"rationale":"owner deferred activation"}
  self.assertEqual(evaluate_owner_decision("T2",owner_matrix,owner_explicit,owner_record)["decision"],"OBSERVED_OWNER_DECISION")
 def test_blocked_work_scope_follows_only_explicit_strict_edges(self):
  edges=[{"source_node":"A","target_node":"B","strict_prerequisite":True},{"source_node":"B","target_node":"C","strict_prerequisite":True},{"source_node":"A","target_node":"D","strict_prerequisite":False}]
  self.assertEqual(affected_dependants(["A"],edges),["A","B","C"])
 def test_dep_permission_remains_blocked_without_owner_decision(self):
  edges=[{"id":"A-B","source_node":"A","target_node":"B","strict_prerequisite":True},{"id":"B-A","source_node":"B","target_node":"A","strict_prerequisite":True}]
  self.assertEqual(evaluate_dependency_permission("DEP-02",edges,None)["decision"],"BLOCKED")

 def test_dep03_provenance_rejects_all_registered_corruptions(self):
  with tempfile.TemporaryDirectory() as directory:
   paths=build_fixtures(REPO,Path(directory)/"roadmap")
   path=next(x for x in paths if x.name=="NCVES-RM-DEP-03.json")
   payload=json.loads(path.read_text(encoding="utf-8"))["payload"];edges=payload["edges"];valid=payload["source_edge_provenance"]
   decision=payload["explicit_owner_decision"]
   validate_dep03_source_edge_provenance(edges,valid,decision["decision_id"],decision["source_blob_sha"])
   self.assertTrue(all(x["decision_record_ref"]==decision["decision_id"] for x in valid))
   self.assertTrue(all(x["decision_record_blob_sha"]==decision["source_blob_sha"] for x in valid))
   mutations=[
    [],
    [valid[0]],
    [valid[0],valid[0]],
    [{**valid[0],"original_source_node":"B"},valid[1]],
    [{**valid[0],"original_target_node":"A"},valid[1]],
    [{**valid[0],"original_relation_type":"INFORMS"},valid[1]],
    [{**valid[0],"original_dependency_class":"OPTIONAL_RELATIONSHIP"},valid[1]],
    [{**valid[0],"mapped_relation":"INFORMS / OPTIONAL_RELATIONSHIP"},valid[1]],
    [{**valid[0],"strict_prerequisite":False},valid[1]],
    [{**valid[0],"mapped_edge_id":"UNKNOWN-EDGE"},valid[1]],
    [{**valid[0],"decision_record_ref":"OTHER-DECISION"},valid[1]],
    [{**valid[0],"decision_record_blob_sha":"0"*40},valid[1]],
    [{**valid[0],"mapped_edge_id":valid[1]["mapped_edge_id"]},{**valid[1],"mapped_edge_id":valid[0]["mapped_edge_id"]}],
    [valid[0],valid[1],{**valid[0],"original_source_node":"C","original_target_node":"D"}]
   ]
   for index,corrupt in enumerate(mutations,1):
    with self.subTest(corruption=index):
     with self.assertRaises((ValueError,AssertionError)): validate_dep03_source_edge_provenance(edges,corrupt,decision["decision_id"],decision["source_blob_sha"])

 def test_dependency_edges_are_self_describing_and_reject_invalid_metadata(self):
  with tempfile.TemporaryDirectory() as directory:
   paths=build_fixtures(REPO,Path(directory)/"roadmap")
   for path in paths:
    if path.name not in {"NCVES-RM-DEP-02.json","NCVES-RM-DEP-03.json"}: continue
    fixture=json.loads(path.read_text(encoding="utf-8"));payload=fixture["payload"];decision=payload["explicit_owner_decision"]
    validate_dependency_edge_metadata(fixture["test_id"],payload,decision["decision_id"],decision["source_blob_sha"])
    fields=("id","source_node","target_node","relation_type","dependency_class","strict_prerequisite","owner","version","rationale","source_locator","exit_condition","test_id","decision_record_ref","decision_record_blob_sha","source_revision","target_revision")
    for field in fields:
     damaged=json.loads(json.dumps(payload));damaged["edges"][0].pop(field,None)
     with self.subTest(test=fixture["test_id"],missing=field):
      with self.assertRaises(ValueError): validate_dependency_edge_metadata(fixture["test_id"],damaged,decision["decision_id"],decision["source_blob_sha"])
    mutations=[
     {"relation_type":"DEPENDS_ON"},{"dependency_class":"SOFT_PREREQUISITE"},
     {"source_node":["A"]},{"target_node":{}},{"strict_prerequisite":"true"},
     {"decision_record_ref":"OTHER-DECISION"},{"decision_record_blob_sha":"not-a-sha"},
     {"source_revision":[]},{"owner":"OWNER"},{"version":7},{"rationale":{}},
     {"source_locator":1},{"exit_condition":[]},{"test_id":"OTHER-TEST"}
    ]
    for index,mutation in enumerate(mutations,1):
     damaged=json.loads(json.dumps(payload));damaged["edges"][0].update(mutation)
     with self.subTest(test=fixture["test_id"],mutation=index):
      with self.assertRaises(ValueError): validate_dependency_edge_metadata(fixture["test_id"],damaged,decision["decision_id"],decision["source_blob_sha"])
    damaged=json.loads(json.dumps(payload));damaged["edges"][1]["id"]=damaged["edges"][0]["id"]
    with self.assertRaises(ValueError): validate_dependency_edge_metadata(fixture["test_id"],damaged,decision["decision_id"],decision["source_blob_sha"])
    damaged=json.loads(json.dumps(payload));damaged["edges"][0]["source_node"]="UNKNOWN-NODE"
    with self.assertRaises(ValueError): validate_dependency_edge_metadata(fixture["test_id"],damaged,decision["decision_id"],decision["source_blob_sha"])
    damaged=json.loads(json.dumps(payload));damaged["edges"][0]["source_revision"]["source_blob_sha"]="0"*40
    with self.assertRaises(ValueError): validate_dependency_edge_metadata(fixture["test_id"],damaged,decision["decision_id"],decision["source_blob_sha"])

 def test_dep02_and_dep03_reject_semantically_wrong_edge_classifications(self):
  with tempfile.TemporaryDirectory() as directory:
   paths=build_fixtures(REPO,Path(directory)/"roadmap")
   for path in paths:
    if path.name not in {"NCVES-RM-DEP-02.json","NCVES-RM-DEP-03.json"}: continue
    fixture=json.loads(path.read_text(encoding="utf-8"));record={"test_id":fixture["test_id"]}
    for index,mutation in enumerate([
     {"relation_type":"INFORMS"},{"dependency_class":"OPTIONAL_RELATIONSHIP"}
    ],1):
     damaged=json.loads(json.dumps(fixture));damaged["payload"]["edges"][0].update(mutation)
     with self.subTest(test=fixture["test_id"],mutation=index):
      with self.assertRaises((ValueError,AssertionError)): observe_remaining(record,damaged)

 def test_dep02_stage_guards_accept_valid_sequence_and_reject_invalid_transitions(self):
  with tempfile.TemporaryDirectory() as directory:
   paths=build_fixtures(REPO,Path(directory)/"roadmap")
   path=next(x for x in paths if x.name=="NCVES-RM-DEP-02.json")
   payload=json.loads(path.read_text(encoding="utf-8"))["payload"]
   validate_dep02_stage_scenarios(payload["stage_transition_scenarios"])
   self.assertEqual({x["case_id"]:x["expected_decision"] for x in payload["stage_transition_scenarios"]},DEP02_STAGE_EXPECTED_DECISIONS)
   with self.assertRaises(ValueError): validate_dep02_stage_scenarios(payload["stage_transition_scenarios"][:-1])
   outcomes={}
   for scenario in payload["stage_transition_scenarios"]:
    outcomes[scenario["case_id"]]=evaluate_dep02_stage_sequence(scenario["events"],payload["node_bindings"])
    self.assertEqual(outcomes[scenario["case_id"]]["decision"],scenario["expected_decision"],scenario["case_id"])
   self.assertEqual(outcomes["valid-a0-b-a1"]["completed_order"],["A0","B","A1"])
   self.assertEqual(outcomes["b-before-a0"]["decision"],"BLOCKED")
   self.assertEqual(outcomes["a1-before-b"]["decision"],"BLOCKED")
   self.assertEqual(outcomes["a1-canonical-mutation"]["decision"],"FAIL")
   self.assertEqual(outcomes["valid-a0-b-a1"]["temporary_store_readback"],"VERIFIED")
   self.assertTrue(all(x.get("read_back_verified") is True for x in outcomes["valid-a0-b-a1"].get("stage_results",[])))


 def test_dep03_stage_guards_execute_strict_a_then_optional_b_with_readback(self):
  with tempfile.TemporaryDirectory() as directory:
   paths=build_fixtures(REPO,Path(directory)/"roadmap")
   path=next(x for x in paths if x.name=="NCVES-RM-DEP-03.json")
   fixture=json.loads(path.read_text(encoding="utf-8"))
   payload=fixture["payload"]
   scenarios=payload["stage_transition_scenarios"]
   validate_dep03_stage_scenarios(scenarios)
   self.assertEqual({x["case_id"]:x["expected_decision"] for x in scenarios},DEP03_STAGE_EXPECTED_DECISIONS)
   observation=observe_remaining({"test_id":"NCVES-RM-DEP-03"},fixture)
   self.assertEqual(observation["dep03_provenance_validation"],"PASS")
   self.assertEqual(len(observation["stage_execution_results"]),16)
   outcomes={x["case_id"]:x["actual"] for x in observation["stage_execution_results"]}
   self.assertEqual(outcomes["valid-a-b"]["decision"],"PASS")
   self.assertEqual(outcomes["valid-a-b"]["completed_order"],["A","B"])
   self.assertEqual(outcomes["valid-a-b"]["optional_context_status"],"RECORDED")
   self.assertTrue(outcomes["valid-a-b"]["a_remains_authoritative"])
   self.assertEqual(outcomes["valid-a-b"]["temporary_store_readback"],"VERIFIED")
   self.assertTrue(all(x.get("read_back_verified") is True for x in outcomes["valid-a-b"]["stage_results"]))
   self.assertEqual(outcomes["a-only-no-context"]["decision"],"PASS")
   self.assertEqual(outcomes["a-only-no-context"]["optional_context_status"],"NOT_SUPPLIED_NON_BLOCKING")
   self.assertEqual(outcomes["b-before-a"]["decision"],"BLOCKED")
   self.assertEqual(outcomes["b-attempts-authority-change"]["decision"],"FAIL")
   self.assertEqual(outcomes["a-output-readback-corruption"]["decision"],"FAIL")
   self.assertEqual(outcomes["b-output-readback-corruption"]["decision"],"FAIL")
   self.assertEqual(outcomes["repeated-b-stage"]["decision"],"FAIL")
   self.assertEqual(outcomes["b-source-identity-missing"]["decision"],"BLOCKED")
   self.assertEqual(outcomes["b-source-revision-mismatch"]["decision"],"FAIL")

   # Missing or malformed source bindings must never compare equal to absent event fields.
   valid_a = scenarios[0]["events"][0]
   valid_b = scenarios[0]["events"][1]
   self.assertEqual(evaluate_dep03_stage_sequence([valid_a],{})["decision"],"BLOCKED")
   self.assertEqual(
    evaluate_dep03_stage_sequence([valid_a,valid_b],{"A":payload["node_bindings"]["A"],"B":{}})["decision"],
    "BLOCKED",
   )
   self.assertEqual(
    evaluate_dep03_stage_sequence([valid_a],{"A":{**payload["node_bindings"]["A"],"source_blob_sha":"invalid"}})["decision"],
    "BLOCKED",
   )
   with self.assertRaises(ValueError):
    validate_dep03_stage_scenarios(scenarios[:-1])
   tampered=json.loads(json.dumps(fixture))
   tampered["payload"]["stage_transition_scenarios"]=scenarios[:-1]
   with self.assertRaises(ValueError):
    observe_remaining({"test_id":"NCVES-RM-DEP-03"},tampered)


 def test_dep03_reference_rejects_missing_or_incomplete_stage_execution_inventory(self):
  with tempfile.TemporaryDirectory() as directory:
   paths=build_fixtures(REPO,Path(directory)/"roadmap")
   path=next(x for x in paths if x.name=="NCVES-RM-DEP-03.json")
   fixture=json.loads(path.read_text(encoding="utf-8"))
   record={"test_id":"NCVES-RM-DEP-03"}
   observation=observe_remaining(record,fixture)
   valid=verify_remaining_candidate(record,fixture,observation)
   self.assertTrue(valid["matched"],valid["validation_errors"])
   missing=dict(observation)
   missing["stage_execution_results"]=[]
   rejected=verify_remaining_candidate(record,fixture,missing)
   self.assertFalse(rejected["matched"])
   self.assertIn("DEP_STAGE_RESULT_COUNT_MISMATCH",rejected["validation_errors"])
   duplicated=dict(observation)
   duplicated["stage_execution_results"]=observation["stage_execution_results"][:-1]+[observation["stage_execution_results"][0]]
   rejected=verify_remaining_candidate(record,fixture,duplicated)
   self.assertFalse(rejected["matched"])
   self.assertIn("DEP_STAGE_RESULT_INVENTORY_MISMATCH",rejected["validation_errors"])

if __name__=="__main__":unittest.main()
