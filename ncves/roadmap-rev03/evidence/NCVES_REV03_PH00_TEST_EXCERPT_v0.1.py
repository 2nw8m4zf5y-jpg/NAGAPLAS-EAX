# NCVES PH-00 Regression Test Excerpt v0.1

**Status:** NON-NORMATIVE VERBATIM SOURCE EXCERPT / READ-ONLY.
Source: `ncves/roadmap-rev03/test_remaining_adapters.py`
Blob SHA: `2815fe87b525db2e38553f70fae1d182ccc2a5d5`
Lines: 34-152

```python
 def test_all_82_templates_expand_and_84_remaining_records_are_classified(self):
  with tempfile.TemporaryDirectory() as directory:
   fixture_root=Path(directory)/"roadmap";paths=build_fixtures(REPO,fixture_root);self.assertEqual(len(paths),84)
   register=json.loads((ROADMAP/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text())
   owner_matrix=json.loads((ROADMAP/"NCVES_REV03_OWNER_DECISION_EVIDENCE_MATRIX_v0.5.json").read_text())
   self.assertEqual(owner_matrix["pending_owner_decision_count"],0)
   self.assertEqual(owner_matrix["revision"],"0.5")
   self.assertIn("DEP-02/03 ACCEPTED",owner_matrix["decision_status"])
   self.assertEqual(owner_matrix["count"],36)
   manifest=json.loads((ROADMAP/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.12.json").read_text())
   self.assertEqual(manifest["revision"],"2.12")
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
```
