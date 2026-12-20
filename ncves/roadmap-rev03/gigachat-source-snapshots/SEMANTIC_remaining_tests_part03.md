# Exact adapter source snapshot

Original source: `ncves/roadmap-rev03/test_remaining_adapters.py`
Original Git blob SHA: `b3f6d6e2df9af0b11a45dea15cf85f05f7426f8f`
Original source commit: `19b39fd1e3d59d0bab3c359022913c0bb638b75a`
Original source line ranges: 271-355

Original source line numbers are preserved. Read-only transport snapshot; no runtime source was changed.

```text
--- ORIGINAL SOURCE LINES 271-355 ---
0271 |    self.assertTrue(all(x["decision_record_blob_sha"]==decision["source_blob_sha"] for x in valid))
0272 |    mutations=[
0273 |     [],
0274 |     [valid[0]],
0275 |     [valid[0],valid[0]],
0276 |     [{**valid[0],"original_source_node":"B"},valid[1]],
0277 |     [{**valid[0],"original_target_node":"A"},valid[1]],
0278 |     [{**valid[0],"original_relation_type":"INFORMS"},valid[1]],
0279 |     [{**valid[0],"original_dependency_class":"OPTIONAL_RELATIONSHIP"},valid[1]],
0280 |     [{**valid[0],"mapped_relation":"INFORMS / OPTIONAL_RELATIONSHIP"},valid[1]],
0281 |     [{**valid[0],"strict_prerequisite":False},valid[1]],
0282 |     [{**valid[0],"mapped_edge_id":"UNKNOWN-EDGE"},valid[1]],
0283 |     [{**valid[0],"decision_record_ref":"OTHER-DECISION"},valid[1]],
0284 |     [{**valid[0],"decision_record_blob_sha":"0"*40},valid[1]],
0285 |     [{**valid[0],"mapped_edge_id":valid[1]["mapped_edge_id"]},{**valid[1],"mapped_edge_id":valid[0]["mapped_edge_id"]}],
0286 |     [valid[0],valid[1],{**valid[0],"original_source_node":"C","original_target_node":"D"}]
0287 |    ]
0288 |    for index,corrupt in enumerate(mutations,1):
0289 |     with self.subTest(corruption=index):
0290 |      with self.assertRaises((ValueError,AssertionError)): validate_dep03_source_edge_provenance(edges,corrupt,decision["decision_id"],decision["source_blob_sha"])
0291 | 
0292 |  def test_dependency_edges_are_self_describing_and_reject_invalid_metadata(self):
0293 |   with tempfile.TemporaryDirectory() as directory:
0294 |    paths=build_fixtures(REPO,Path(directory)/"roadmap")
0295 |    for path in paths:
0296 |     if path.name not in {"NCVES-RM-DEP-02.json","NCVES-RM-DEP-03.json"}: continue
0297 |     fixture=json.loads(path.read_text(encoding="utf-8"));payload=fixture["payload"];decision=payload["explicit_owner_decision"]
0298 |     validate_dependency_edge_metadata(fixture["test_id"],payload,decision["decision_id"],decision["source_blob_sha"])
0299 |     fields=("id","source_node","target_node","relation_type","dependency_class","strict_prerequisite","owner","version","rationale","source_locator","exit_condition","test_id","decision_record_ref","decision_record_blob_sha","source_revision","target_revision")
0300 |     for field in fields:
0301 |      damaged=json.loads(json.dumps(payload));damaged["edges"][0].pop(field,None)
0302 |      with self.subTest(test=fixture["test_id"],missing=field):
0303 |       with self.assertRaises(ValueError): validate_dependency_edge_metadata(fixture["test_id"],damaged,decision["decision_id"],decision["source_blob_sha"])
0304 |     mutations=[
0305 |      {"relation_type":"DEPENDS_ON"},{"dependency_class":"SOFT_PREREQUISITE"},
0306 |      {"source_node":["A"]},{"target_node":{}},{"strict_prerequisite":"true"},
0307 |      {"decision_record_ref":"OTHER-DECISION"},{"decision_record_blob_sha":"not-a-sha"},
0308 |      {"source_revision":[]},{"owner":"OWNER"},{"version":7},{"rationale":{}},
0309 |      {"source_locator":1},{"exit_condition":[]},{"test_id":"OTHER-TEST"}
0310 |     ]
0311 |     for index,mutation in enumerate(mutations,1):
0312 |      damaged=json.loads(json.dumps(payload));damaged["edges"][0].update(mutation)
0313 |      with self.subTest(test=fixture["test_id"],mutation=index):
0314 |       with self.assertRaises(ValueError): validate_dependency_edge_metadata(fixture["test_id"],damaged,decision["decision_id"],decision["source_blob_sha"])
0315 |     damaged=json.loads(json.dumps(payload));damaged["edges"][1]["id"]=damaged["edges"][0]["id"]
0316 |     with self.assertRaises(ValueError): validate_dependency_edge_metadata(fixture["test_id"],damaged,decision["decision_id"],decision["source_blob_sha"])
0317 |     damaged=json.loads(json.dumps(payload));damaged["edges"][0]["source_node"]="UNKNOWN-NODE"
0318 |     with self.assertRaises(ValueError): validate_dependency_edge_metadata(fixture["test_id"],damaged,decision["decision_id"],decision["source_blob_sha"])
0319 |     damaged=json.loads(json.dumps(payload));damaged["edges"][0]["source_revision"]["source_blob_sha"]="0"*40
0320 |     with self.assertRaises(ValueError): validate_dependency_edge_metadata(fixture["test_id"],damaged,decision["decision_id"],decision["source_blob_sha"])
0321 | 
0322 |  def test_dep02_and_dep03_reject_semantically_wrong_edge_classifications(self):
0323 |   with tempfile.TemporaryDirectory() as directory:
0324 |    paths=build_fixtures(REPO,Path(directory)/"roadmap")
0325 |    for path in paths:
0326 |     if path.name not in {"NCVES-RM-DEP-02.json","NCVES-RM-DEP-03.json"}: continue
0327 |     fixture=json.loads(path.read_text(encoding="utf-8"));record={"test_id":fixture["test_id"]}
0328 |     for index,mutation in enumerate([
0329 |      {"relation_type":"INFORMS"},{"dependency_class":"OPTIONAL_RELATIONSHIP"}
0330 |     ],1):
0331 |      damaged=json.loads(json.dumps(fixture));damaged["payload"]["edges"][0].update(mutation)
0332 |      with self.subTest(test=fixture["test_id"],mutation=index):
0333 |       with self.assertRaises((ValueError,AssertionError)): observe_remaining(record,damaged)
0334 | 
0335 |  def test_dep02_stage_guards_accept_valid_sequence_and_reject_invalid_transitions(self):
0336 |   with tempfile.TemporaryDirectory() as directory:
0337 |    paths=build_fixtures(REPO,Path(directory)/"roadmap")
0338 |    path=next(x for x in paths if x.name=="NCVES-RM-DEP-02.json")
0339 |    payload=json.loads(path.read_text(encoding="utf-8"))["payload"]
0340 |    validate_dep02_stage_scenarios(payload["stage_transition_scenarios"])
0341 |    self.assertEqual({x["case_id"]:x["expected_decision"] for x in payload["stage_transition_scenarios"]},DEP02_STAGE_EXPECTED_DECISIONS)
0342 |    with self.assertRaises(ValueError): validate_dep02_stage_scenarios(payload["stage_transition_scenarios"][:-1])
0343 |    outcomes={}
0344 |    for scenario in payload["stage_transition_scenarios"]:
0345 |     outcomes[scenario["case_id"]]=evaluate_dep02_stage_sequence(scenario["events"],payload["node_bindings"])
0346 |     self.assertEqual(outcomes[scenario["case_id"]]["decision"],scenario["expected_decision"],scenario["case_id"])
0347 |    self.assertEqual(outcomes["valid-a0-b-a1"]["completed_order"],["A0","B","A1"])
0348 |    self.assertEqual(outcomes["b-before-a0"]["decision"],"BLOCKED")
0349 |    self.assertEqual(outcomes["a1-before-b"]["decision"],"BLOCKED")
0350 |    self.assertEqual(outcomes["a1-canonical-mutation"]["decision"],"FAIL")
0351 |    self.assertEqual(outcomes["valid-a0-b-a1"]["temporary_store_readback"],"VERIFIED")
0352 |    self.assertTrue(all(x.get("read_back_verified") is True for x in outcomes["valid-a0-b-a1"].get("stage_results",[])))
0353 | 
0354 | if __name__=="__main__":unittest.main()
0355 | 
```
