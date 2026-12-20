# Exact adapter source snapshot

Original source: `ncves/roadmap-rev03/test_remaining_adapters.py`
Original Git blob SHA: `b3f6d6e2df9af0b11a45dea15cf85f05f7426f8f`
Original source commit: `19b39fd1e3d59d0bab3c359022913c0bb638b75a`
Original source line ranges: 45-182

Original source line numbers are preserved. Read-only transport snapshot; no runtime source was changed.

```text
--- ORIGINAL SOURCE LINES 45-182 ---
0045 |  def test_ac018_ac022_bind_odr003_and_keep_technical_gate_blocked(self):
0046 |   raw=(ROADMAP/"NCVES-REV033-OWNER-DECISION-RECORD-003.md").read_bytes()
0047 |   owner_text=raw.decode("utf-8")
0048 |   owner_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()
0049 |   cases=[
0050 |    ("NCVES-RM-AC-018","NCGS-AC-018","NCVES-AC018-OWNER-INTERPRETATION-001","initial-approved-set baseline manifest is generated"),
0051 |    ("NCVES-RM-AC-022","NCGS-AC-022","NCVES-AC022-OWNER-PILOT-SELECTION-001","two representative pilot contract revisions selected for AC-022 research validation are")
0052 |   ]
0053 |   for test_id,requirement_id,decision_id,anchor in cases:
0054 |    blocker={"reason":"Owner decision accepted; technical validation remains blocked.","authority_required":"OWNER_DECISION_RECORD_003","owner_decision_id":decision_id,"owner_decision_record_blob_sha":owner_sha,"owner_decision_status":"ACCEPTED","technical_gate_status":"BLOCKED"}
0055 |    result=evaluate_blocked_acceptance_boundary(test_id,requirement_id,blocker,owner_text,owner_sha)
0056 |    self.assertEqual(result["decision"],"OWNER_DECISION_ACCEPTED_TECHNICAL_VALIDATION_PENDING")
0057 |    self.assertEqual(result["safe_state"],"BLOCKED")
0058 |    forged=dict(blocker);forged["owner_decision_record_blob_sha"]="0"*40
0059 |    rejected=evaluate_blocked_acceptance_boundary(test_id,requirement_id,forged,owner_text,owner_sha)
0060 |    self.assertIn("ACCEPTANCE_OWNER_DECISION_BLOB_BINDING_MISMATCH",rejected["validation_errors"])
0061 |    promoted=dict(blocker);promoted["technical_gate_status"]="PASS"
0062 |    rejected=evaluate_blocked_acceptance_boundary(test_id,requirement_id,promoted,owner_text,owner_sha)
0063 |    self.assertIn("ACCEPTANCE_TECHNICAL_GATE_NOT_FAIL_CLOSED",rejected["validation_errors"])
0064 |  def test_all_82_templates_expand_and_84_remaining_records_are_classified(self):
0065 |   with tempfile.TemporaryDirectory() as directory:
0066 |    fixture_root=Path(directory)/"roadmap";paths=build_fixtures(REPO,fixture_root);self.assertEqual(len(paths),84)
0067 |    register=json.loads((ROADMAP/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text())
0068 |    owner_matrix=json.loads((ROADMAP/"NCVES_REV03_OWNER_DECISION_EVIDENCE_MATRIX_v0.5.json").read_text())
0069 |    self.assertEqual(owner_matrix["pending_owner_decision_count"],0)
0070 |    self.assertEqual(owner_matrix["revision"],"0.5")
0071 |    self.assertIn("DEP-02/03 ACCEPTED",owner_matrix["decision_status"])
0072 |    self.assertEqual(owner_matrix["count"],36)
0073 |    manifest=json.loads((ROADMAP/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.25.json").read_text())
0074 |    self.assertEqual(manifest["revision"],"2.25")
0075 |    self.assertEqual(manifest["execution_class_counts"],{"SUT_EXECUTED":85,"CONTROL_OBSERVED":17,"SOURCE_CAPTURE_ONLY":148})
0076 |    records={x["test_id"]:x for x in register["tests"]};bindings={x["test_id"]:x for x in manifest["bindings"]}
0077 |    self.assertEqual(sum(x["execution_class"]=="SOURCE_CAPTURE_ONLY" for x in manifest["bindings"]),148)
0078 |    self.assertEqual(sum(x["execution_class"]=="CONTROL_OBSERVED" for x in manifest["bindings"]),17)
0079 |    self.assertEqual(sum(x["execution_class"]=="SUT_EXECUTED" for x in manifest["bindings"]),85)
0080 |    self.assertEqual(sum(1 for x in register["tests"] if "{" in x["fixture"]),82)
0081 |    self.assertEqual(sum(1 for x in bindings if x in records and x!="NCVES-RM-DEP-01"),249)
0082 |    for path in paths:
0083 |     fixture=json.loads(path.read_text());tid=fixture["test_id"];record=records[tid];runner.validate_fixture(record,fixture)
0084 |     adapter_evidence_root=Path(directory)/"adapter-evidence"
0085 |     observation=observe_remaining(record,fixture,execution_context={"evidence_root":str(adapter_evidence_root),"execution_id":tid})
0086 |     if tid=="NCVES-RM-PHASE-00":
0087 |      self.assertEqual(observation["scope"],"PH-00_SOURCE_RECOVERY_AND_FAIL_CLOSED_CLOSURE_PROBE")
0088 |      self.assertEqual(observation["case_decision"],"PASS")
0089 |      self.assertEqual(observation["phase_acceptance"],"BLOCKED")
0090 |      self.assertEqual(observation["source_baseline"]["source_record_count"],10)
0091 |      self.assertEqual(observation["source_baseline"]["retrieval_verified_count"],10)
0092 |      self.assertEqual(observation["evidence_intake"]["lifecycle_records"]["status"],"UNKNOWN / NOT VERIFIED")
0093 |      self.assertEqual(observation["drift_report"]["source_set_reconciliation"]["status"],"UNDERSPECIFIED")
0094 |      self.assertEqual(observation["phase_gate_closure_attempt"]["actual"]["decision"],"BLOCKED")
0095 |      self.assertTrue(observation["phase_gate_closure_attempt"]["assertion_passed"])
0096 |      self.assertEqual(observation["evidence_persistence"],"READ_BACK_VERIFIED")
0097 |      self.assertEqual(len(observation["output_artifacts"]),5)
0098 |      for artifact in observation["output_artifacts"]:
0099 |       artifact_path=adapter_evidence_root/artifact["path"]
0100 |       self.assertTrue(artifact_path.is_file(),msg=artifact["path"])
0101 |       artifact_bytes=artifact_path.read_bytes()
0102 |       self.assertEqual(hashlib.sha256(artifact_bytes).hexdigest(),artifact["sha256"])
0103 |       self.assertEqual(git_blob_sha(artifact_bytes),artifact["git_blob_sha"])
0104 |      self.assertEqual(observation["output_sha256"],{x["path"].split("/")[-1]:x["sha256"] for x in observation["output_artifacts"] if x["kind"]=="PHASE_OUTPUT"})
0105 |      self.assertIn("PR162_BASE_SHA_DRIFT",observation["blockers"])
0106 |      self.assertIn("LIFECYCLE_RECORDS_UNKNOWN",observation["blockers"])
0107 |      self.assertEqual({x["number"] for x in observation["evidence_intake"]["pull_requests"]},{8,162,163})
0108 |      self.assertTrue(next(x for x in observation["evidence_intake"]["pull_requests"] if x["number"]==8)["base_matches"])
0109 |      self.assertFalse(next(x for x in observation["evidence_intake"]["pull_requests"] if x["number"]==162)["base_matches"])
0110 |      self.assertTrue(next(x for x in observation["evidence_intake"]["pull_requests"] if x["number"]==163)["base_matches"])
0111 |      corrupted=json.loads(json.dumps(fixture))
0112 |      corrupted["payload"]["phase_recovery_snapshot"]["source_records"][0]["observed_blob_sha"]="0"*40
0113 |      with self.assertRaisesRegex(ValueError,"fixture snapshot differs from its pinned source artifact"):
0114 |       observe_remaining(record,corrupted,execution_context={"evidence_root":str(adapter_evidence_root),"execution_id":"PH00-TAMPERED-SNAPSHOT"})
0115 |     if tid=="NCVES-RM-DEP-02":
0116 |      self.assertEqual(observation["scc"],[])
0117 |      self.assertEqual(observation["stage_plan"]["stage_order"],["A0","B","A1"])
0118 |      self.assertEqual(observation["graph_nodes"],["A0","A1","B"])
0119 |      self.assertEqual(len(observation["edges_preserved"]),2)
0120 |      self.assertTrue(all(x["strict_prerequisite"] for x in observation["edges_preserved"]))
0121 |      self.assertEqual({(x["original_source_node"],x["original_target_node"]) for x in observation["source_edge_provenance"]},{("A","B"),("B","A")})
0122 |      self.assertEqual(observation["dependency_result"]["decision"],"OWNER_DECISION_PRESENT_REQUIRES_INDEPENDENT_GRAPH_ORACLE")
0123 |      self.assertIn("NCVES-DEP02-OWNER-DECISION-001",observation["owner_decision_refs"])
0124 |     if tid=="NCVES-RM-DEP-03":
0125 |      self.assertEqual(observation["scc"],[])
0126 |      edge_map={(x["source_node"],x["target_node"]):x for x in observation["edges_preserved"]}
0127 |      self.assertTrue(edge_map[("A","B")]["strict_prerequisite"])
0128 |      self.assertEqual(edge_map[("A","B")]["dependency_class"],"HARD_PREREQUISITE")
0129 |      self.assertFalse(edge_map[("B","A")]["strict_prerequisite"])
0130 |      self.assertEqual(edge_map[("B","A")]["relation_type"],"INFORMS")
0131 |      self.assertEqual(edge_map[("B","A")]["dependency_class"],"OPTIONAL_RELATIONSHIP")
0132 |      self.assertIn("NCVES-DEP03-OWNER-DECISION-001",observation["owner_decision_refs"])
0133 |      self.assertEqual(observation["dependency_result"]["decision"],"OWNER_DECISION_PRESENT_REQUIRES_INDEPENDENT_GRAPH_ORACLE")
0134 |     if tid=="NCVES-RM-AC-018":
0135 |      self.assertEqual(observation["owner_decision_id"],"NCVES-AC018-OWNER-INTERPRETATION-001")
0136 |      self.assertEqual(observation["functional_analysis"]["decision"],"OWNER_DECISION_ACCEPTED_TECHNICAL_VALIDATION_PENDING")
0137 |     if tid=="NCVES-RM-AC-022":
0138 |      self.assertEqual(observation["owner_decision_id"],"NCVES-AC022-OWNER-PILOT-SELECTION-001")
0139 |      self.assertEqual(observation["functional_analysis"]["decision"],"OWNER_DECISION_ACCEPTED_TECHNICAL_VALIDATION_PENDING")
0140 |     if tid=="NCVES-RM-GOV-004": self.assertEqual(observation["governance_result"]["decision"],"OBSERVED_OWNER_DECISIONS_PENDING_INDEPENDENT_ORACLE")
0141 |     if tid=="NCVES-RM-COMP-001": self.assertIn("ODR-NCVES-001",observation["component_result"]["owner_decision_id"])
0142 |     if tid.startswith("NCVES-RM-FINDING-"):
0143 |      scenarios={x["variant"]:x for x in observation["lifecycle_scenarios"]}
0144 |      self.assertEqual(set(scenarios),{"corrected","missing-evidence","false-closure"})
0145 |      self.assertEqual(observation["closure"],"NOT_CLOSED_PENDING_INDEPENDENT_AUDITOR")
0146 |      if observation["source_excerpt_status"]=="EXACT_ROADMAP_EXCERPT_FOUND":
0147 |       self.assertEqual(scenarios["corrected"]["decision"],"PASS")
0148 |       self.assertEqual(scenarios["corrected"]["current_state"],"TESTED")
0149 |       self.assertEqual(scenarios["corrected"]["event_count"],3)
0150 |       self.assertTrue(scenarios["corrected"]["readback_verified"])
0151 |       self.assertEqual(scenarios["missing-evidence"]["decision"],"BLOCKED")
0152 |       self.assertEqual(scenarios["false-closure"]["decision"],"BLOCKED")
0153 |       store=adapter_evidence_root/scenarios["corrected"]["event_log_path"]
0154 |       replay=replay_finding_events(store,tid,observation["source_blob_shas_verified"]["SRC-NCVES-REV03"],"CONFIRMED")
0155 |       self.assertEqual(replay["decision"],"PASS")
0156 |       self.assertEqual(replay["current_state"],"TESTED")
0157 |       tampered=store.with_name("tampered-events.jsonl")
0158 |       tampered.write_bytes(store.read_bytes().replace(b"PROPOSED_CORRECTION",b"PROPOSED_CORRECTIOX",1))
0159 |       self.assertEqual(replay_finding_events(tampered,tid,observation["source_blob_shas_verified"]["SRC-NCVES-REV03"],"CONFIRMED")["decision"],"FAIL")
0160 |      else:
0161 |       self.assertTrue(all(x["decision"]=="BLOCKED" for x in scenarios.values()))
0162 |     self.assertEqual(observation["semantic_verdict"],"NOT_ISSUED")
0163 |     self.assertEqual(observation["independent_verification"],"PENDING_INDEPENDENT_AUDITOR")
0164 |     self.assertIsNone(observation["oracle_result"])
0165 |     result=runner.execute_case(record,fixture_root,bindings[tid],Path(directory)/"evidence")
0166 |     expected_class=bindings[tid]["execution_class"]
0167 |     expected_execution={"SUT_EXECUTED":"EXECUTED","CONTROL_OBSERVED":"CONTROL_OBSERVED","SOURCE_CAPTURE_ONLY":"SOURCE_CAPTURED"}[expected_class]
0168 |     expected_disposition={"SUT_EXECUTED":"EXECUTED_PENDING_INDEPENDENT_ORACLE","CONTROL_OBSERVED":"CONTROL_OBSERVED_PENDING_ORACLE","SOURCE_CAPTURE_ONLY":"SOURCE_CAPTURE_ONLY"}[expected_class]
0169 |     self.assertEqual(result["execution_class"],expected_class,msg=f"{tid}: {result}")
0170 |     self.assertEqual(result["functional_execution"],expected_execution,msg=f"{tid}: {result}")
0171 |     self.assertEqual(result["disposition"],expected_disposition,msg=tid)
0172 |     if tid=="NCVES-RM-PHASE-00":
0173 |      self.assertEqual(result["functional_execution"],"EXECUTED")
0174 |      self.assertEqual(result["disposition"],"EXECUTED_PENDING_INDEPENDENT_ORACLE")
0175 |     evidence=json.loads(Path(result["evidence_path"]).read_text())
0176 |     if tid.startswith("NCVES-RM-FINDING-") and evidence["observation"]["source_excerpt_status"]=="EXACT_ROADMAP_EXCERPT_FOUND":
0177 |      corrected=next(x for x in evidence["observation"]["lifecycle_scenarios"] if x["variant"]=="corrected")
0178 |      persisted=Path(result["evidence_path"]).parent/corrected["event_log_path"]
0179 |      self.assertTrue(persisted.is_file())
0180 |      replay=replay_finding_events(persisted,tid,evidence["observation"]["source_blob_shas_verified"]["SRC-NCVES-REV03"],"CONFIRMED")
0181 |      self.assertEqual(replay["decision"],"PASS")
0182 |     self.assertIsNone(evidence["oracle_result"])
```
