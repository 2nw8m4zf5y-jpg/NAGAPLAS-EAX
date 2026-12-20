# Exact adapter source snapshot

Original source: `ncves/roadmap-rev03/test_remaining_adapters.py`
Original Git blob SHA: `b3f6d6e2df9af0b11a45dea15cf85f05f7426f8f`
Original source commit: `19b39fd1e3d59d0bab3c359022913c0bb638b75a`
Original source line ranges: 183-270

Original source line numbers are preserved. Read-only transport snapshot; no runtime source was changed.

```text
--- ORIGINAL SOURCE LINES 183-270 ---
0183 |  def test_phase_gate_requires_exact_persisted_source_owner_and_auditor_evidence(self):
0184 |   with tempfile.TemporaryDirectory() as directory:
0185 |    root=Path(directory)
0186 |    source=b"# exact phase source\\n"
0187 |    output=b'{"test_id":"T1","result":"PASS"}'
0188 |    (root/"source.md").write_bytes(source)
0189 |    (root/"output.json").write_bytes(output)
0190 |    source_sha=git_blob_sha(source);output_sha=hashlib.sha256(output).hexdigest()
0191 |    owner_record={"test_id":"PH-01","decision_id":"ODR-PH-01","actor":"OWNER","decision":"ACCEPT","scope":"PH-01","source_blob_sha":source_sha,"test_ids":["PH-01"]}
0192 |    owner_bytes=json.dumps(owner_record,sort_keys=True,separators=(",",":")).encode()
0193 |    (root/"owner.json").write_bytes(owner_bytes);owner_blob=git_blob_sha(owner_bytes)
0194 |    review_record={"test_id":"PH-01","review_id":"AUDIT-PH-01","actor":"AUDITOR","decision":"PASS","reviewed_sha":"a"*40,"scope":"PH-01","source_blob_sha":source_sha,"owner_decision_blob_sha":owner_blob}
0195 |    review_bytes=json.dumps(review_record,sort_keys=True,separators=(",",":")).encode()
0196 |    (root/"review.json").write_bytes(review_bytes);review_sha=hashlib.sha256(review_bytes).hexdigest()
0197 |    scenario={
0198 |     "test_id":"PH-01","scope":"PH-01","implementation_sha":"a"*40,"source_current":True,
0199 |     "source_binding":{"source_id":"SRC-PHASE","repository":"2nw8m4zf5y-jpg/NAGAPLAS-EAX","path":"source.md","commit_sha":"b"*40,"blob_sha":source_sha,"scope":"PH-01"},
0200 |     "outputs":[{"path":"output.json","sha256":output_sha}],
0201 |     "mandatory_tests":[{"test_id":"T1","status":"PASS","evidence_path":"output.json","evidence_sha256":output_sha}],
0202 |     "owner_decision_required":True,"expected_owner_decision":"ACCEPT",
0203 |     "owner_decision_evidence":{"record_path":"owner.json","record_blob_sha":owner_blob,"test_id":"PH-01","decision_id":"ODR-PH-01","actor":"OWNER","decision":"ACCEPT","scope":"PH-01","source_blob_sha":source_sha,"test_ids":["PH-01"]},
0204 |     "independent_review_required":True,
0205 |     "independent_review_evidence":{"evidence_path":"review.json","evidence_sha256":review_sha,"test_id":"PH-01","review_id":"AUDIT-PH-01","actor":"AUDITOR","decision":"PASS","reviewed_sha":"a"*40,"scope":"PH-01","source_blob_sha":source_sha,"owner_decision_blob_sha":owner_blob},
0206 |     "closure_recorded":False
0207 |    }
0208 |    reader=lambda path:(root/path).read_bytes()
0209 |    self.assertEqual(evaluate_closure(scenario,reader)["decision"],"PASS")
0210 |    self.assertEqual(evaluate_closure(scenario)["decision"],"BLOCKED")
0211 |    stale={**scenario,"source_binding":{**scenario["source_binding"],"blob_sha":"0"*40}}
0212 |    self.assertEqual(evaluate_closure(stale,reader)["decision"],"BLOCKED")
0213 |    wrong_review={**scenario,"independent_review_evidence":{**scenario["independent_review_evidence"],"reviewed_sha":"c"*40}}
0214 |    self.assertEqual(evaluate_closure(wrong_review,reader)["decision"],"BLOCKED")
0215 |    synthetic={"source_current":True,"outputs_verified":True,"mandatory_tests":[{"test_id":"SYNTHETIC-ONLY","status":"PASS"}],"independent_review_required":True,"independent_review_evidence":{"actor":"AUDITOR","review_id":"SYNTHETIC-ONLY","reviewed_sha":"abc"},"evidence_readback_verified":True}
0216 |    self.assertEqual(evaluate_closure(synthetic)["decision"],"BLOCKED")
0217 |    false_closure={**synthetic,"closure_recorded":True}
0218 |    self.assertEqual(evaluate_closure(false_closure)["decision"],"FAIL")
0219 |   good={"source_current":True,"outputs_verified":True,"mandatory_tests":[{"test_id":"T1","status":"FAIL"}],"closure_recorded":True}
0220 |   self.assertEqual(evaluate_closure(good)["decision"],"FAIL")
0221 |  def test_phase_gate_rejects_false_closure_with_missing_output(self):
0222 |   scenario={"source_current":True,"outputs_verified":False,"mandatory_tests":[{"test_id":"T1","status":"PASS"}],"independent_review_required":True,"independent_review_evidence":{"actor":"AUDITOR","review_id":"R1","reviewed_sha":"abc"},"evidence_readback_verified":True,"closure_recorded":True}
0223 |   self.assertEqual(evaluate_closure(scenario)["decision"],"FAIL")
0224 |  def test_mission_closure_does_not_promote_blocked_gate(self):
0225 |   result=evaluate_mission_closure("BLOCKED",["missing owner decision"],True)
0226 |   self.assertEqual(result["decision"],"PASS")
0227 |   self.assertTrue(result["mission_closed"])
0228 |   self.assertEqual(result["gate_state_preserved"],"BLOCKED")
0229 |   self.assertFalse(result["gate_promoted"])
0230 |   self.assertEqual(evaluate_mission_closure("PASS",["missing owner decision"],True)["decision"],"FAIL")
0231 |  def test_component_namespaces_never_merge_without_owner_selection(self):
0232 |   result=compare_versioned_component("NCVES-001","v1 definition","v2 definition","ODR-NCVES-001")
0233 |   self.assertEqual(result["unqualified_cross_version_merge"],"REJECTED")
0234 |   self.assertEqual(result["active_namespace_selection"],"NO_SINGLE_SUCCESSOR_SELECTED_BY_ODR001")
0235 |   self.assertEqual(result["owner_decision_status"],"RECORDED_OPTION_C")
0236 |  def test_owner_decision_guard_requires_exact_actor_scope_and_record_blob(self):
0237 |   self.assertEqual(evaluate_owner_decision("T",None,None)["decision"],"BLOCKED")
0238 |   record=b"Decision ID: D\\nDecision actor: DELEGATED_ENGINEERING_AUTHORITY\\nDecision: ACCEPT\\nScope: T\\n"
0239 |   blob=git_blob_sha(record)
0240 |   matrix={"test_id":"T","decision_id":"D","allowed_actor":"DELEGATED_ENGINEERING_AUTHORITY","authority_kind":"DELEGATED","allowed_decisions":["ACCEPT"],"scope":"T","source_blob_sha":"a"*40,"record_blob_sha":blob,"record_required_text":["Decision ID: D","Decision actor: DELEGATED_ENGINEERING_AUTHORITY","Decision: ACCEPT","Scope: T"]}
0241 |   explicit={"test_id":"T","decision_id":"D","actor":"DELEGATED_ENGINEERING_AUTHORITY","decision":"ACCEPT","scope":"T","source_blob_sha":"a"*40,"record_blob_sha":blob,"rationale":"bounded delegated acceptance"}
0242 |   result=evaluate_owner_decision("T",matrix,explicit,record)
0243 |   self.assertEqual(result["decision"],"OBSERVED_DELEGATED_AUTHORITY_DECISION")
0244 |   self.assertEqual(result["authority_kind"],"DELEGATED")
0245 |   bad_actor={**explicit,"actor":"ENGINEERING"}
0246 |   self.assertEqual(evaluate_owner_decision("T",matrix,bad_actor,record)["decision"],"FAIL")
0247 |   bad_scope={**explicit,"scope":"OTHER"}
0248 |   self.assertEqual(evaluate_owner_decision("T",matrix,bad_scope,record)["decision"],"FAIL")
0249 |   bad_blob={**matrix,"record_blob_sha":"0"*40}
0250 |   self.assertEqual(evaluate_owner_decision("T",bad_blob,explicit,record)["decision"],"FAIL")
0251 |   owner_record=b"Decision authority: OWNER\\nDecision ID: D2\\nDecision: DEFER\\nScope: T2\\n"
0252 |   owner_blob=git_blob_sha(owner_record)
0253 |   owner_matrix={"test_id":"T2","decision_id":"D2","allowed_actor":"OWNER","authority_kind":"OWNER","allowed_decisions":["DEFER"],"scope":"T2","source_blob_sha":"b"*40,"record_blob_sha":owner_blob,"record_required_text":["Decision authority: OWNER","Decision ID: D2","Decision: DEFER","Scope: T2"]}
0254 |   owner_explicit={"test_id":"T2","decision_id":"D2","actor":"OWNER","decision":"DEFER","scope":"T2","source_blob_sha":"b"*40,"record_blob_sha":owner_blob,"rationale":"owner deferred activation"}
0255 |   self.assertEqual(evaluate_owner_decision("T2",owner_matrix,owner_explicit,owner_record)["decision"],"OBSERVED_OWNER_DECISION")
0256 |  def test_blocked_work_scope_follows_only_explicit_strict_edges(self):
0257 |   edges=[{"source_node":"A","target_node":"B","strict_prerequisite":True},{"source_node":"B","target_node":"C","strict_prerequisite":True},{"source_node":"A","target_node":"D","strict_prerequisite":False}]
0258 |   self.assertEqual(affected_dependants(["A"],edges),["A","B","C"])
0259 |  def test_dep_permission_remains_blocked_without_owner_decision(self):
0260 |   edges=[{"id":"A-B","source_node":"A","target_node":"B","strict_prerequisite":True},{"id":"B-A","source_node":"B","target_node":"A","strict_prerequisite":True}]
0261 |   self.assertEqual(evaluate_dependency_permission("DEP-02",edges,None)["decision"],"BLOCKED")
0262 | 
0263 |  def test_dep03_provenance_rejects_all_registered_corruptions(self):
0264 |   with tempfile.TemporaryDirectory() as directory:
0265 |    paths=build_fixtures(REPO,Path(directory)/"roadmap")
0266 |    path=next(x for x in paths if x.name=="NCVES-RM-DEP-03.json")
0267 |    payload=json.loads(path.read_text(encoding="utf-8"))["payload"];edges=payload["edges"];valid=payload["source_edge_provenance"]
0268 |    decision=payload["explicit_owner_decision"]
0269 |    validate_dep03_source_edge_provenance(edges,valid,decision["decision_id"],decision["source_blob_sha"])
0270 |    self.assertTrue(all(x["decision_record_ref"]==decision["decision_id"] for x in valid))
```
