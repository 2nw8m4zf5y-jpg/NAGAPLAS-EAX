# Exact adapter source snapshot

Original source: `ncves/roadmap-rev03/adapters/remaining.py`
Original Git blob SHA: `27309802ac7c790ec12e0bb12ff084e840b63f44`
Original source commit: `19b39fd1e3d59d0bab3c359022913c0bb638b75a`
Original source line ranges: 451-520

Original source line numbers are preserved. Read-only transport snapshot; no runtime source was changed.

```text
--- ORIGINAL SOURCE LINES 451-520 ---
0451 |             for variant in variants:
0452 |                 variant_root=evidence_root/"finding-lifecycle"/safe_tid/safe_execution/variant
0453 |                 store=variant_root/"events.jsonl"
0454 |                 if variant=="corrected":
0455 |                     stage_specs=[
0456 |                         ("CONFIRMED","PROPOSED_CORRECTION","ENGINEERING","proposal"),
0457 |                         ("PROPOSED_CORRECTION","CORRECTED","ENGINEERING","correction"),
0458 |                         ("CORRECTED","TESTED","VERIFICATION","test"),
0459 |                     ]
0460 |                     results=[]
0461 |                     for index,(from_state,to_state,actor,stage) in enumerate(stage_specs,1):
0462 |                         event_id=f"{safe_tid}-{variant}-{index}-{stage}"
0463 |                         evidence_object={"evidence_class":"SYNTHETIC_TEST_HARNESS_ONLY","test_id":record["test_id"],"finding_id":p["audit_id"],"source_blob_sha":source_sha,"source_excerpt":excerpt,"scenario_variant":variant,"stage":stage,"test_harness_only":True}
0464 |                         evidence_bytes=canonical(evidence_object)
0465 |                         event={"event_id":event_id,"test_id":record["test_id"],"finding_id":p["audit_id"],"from_state":from_state,"to_state":to_state,"actor":actor,"source_blob_sha":source_sha,"evidence_path":"evidence/"+event_id+".json","evidence_class":"SYNTHETIC_TEST_HARNESS_ONLY","scenario_variant":variant}
0466 |                         result=append_finding_event(store,event,evidence_bytes,record["test_id"],source_sha,"CONFIRMED",test_harness=True)
0467 |                         results.append(result)
0468 |                         if result.get("decision")!="PASS":break
0469 |                     readback=replay_finding_events(store,record["test_id"],source_sha,"CONFIRMED")
0470 |                     ok=len(results)==3 and all(x.get("decision")=="PASS" for x in results) and readback.get("decision")=="PASS" and readback.get("current_state")=="TESTED"
0471 |                     scenarios.append({"variant":variant,"decision":"PASS" if ok else "FAIL","scenario_scope":"SYNTHETIC_TEST_HARNESS_ONLY","current_state":readback.get("current_state"),"event_count":readback.get("event_count",0),"readback_verified":readback.get("readback_verified",False),"event_log_path":str(store.relative_to(evidence_root)) if store.exists() else None,"event_log_sha256":readback.get("store_sha256"),"last_event_hash":readback.get("last_event_hash"),"actual_finding_closed":False,"independent_verification":"PENDING_INDEPENDENT_AUDITOR"})
0472 |                 elif variant=="missing-evidence":
0473 |                     event_id=f"{safe_tid}-{variant}-attempt-corrected"
0474 |                     event={"event_id":event_id,"test_id":record["test_id"],"finding_id":p["audit_id"],"from_state":"PROPOSED_CORRECTION","to_state":"CORRECTED","actor":"ENGINEERING","source_blob_sha":source_sha,"evidence_path":"evidence/"+event_id+".json","evidence_class":"REAL_CORRECTION_EVIDENCE","scenario_variant":variant}
0475 |                     result=append_finding_event(store,event,None,record["test_id"],source_sha,"PROPOSED_CORRECTION",test_harness=False)
0476 |                     scenarios.append({"variant":variant,"decision":result["decision"],"reason":result.get("reason"),"current_state":"PROPOSED_CORRECTION","event_count":0,"readback_verified":False,"actual_finding_closed":False})
0477 |                 else:
0478 |                     event_id=f"{safe_tid}-{variant}-attempt-independent"
0479 |                     evidence_object={"evidence_class":"SYNTHETIC_TEST_HARNESS_ONLY","test_id":record["test_id"],"finding_id":p["audit_id"],"source_blob_sha":source_sha,"scenario_variant":variant,"attempted_transition":"TESTED_TO_INDEPENDENTLY_VERIFIED","test_harness_only":True}
0480 |                     evidence_bytes=canonical(evidence_object)
0481 |                     event={"event_id":event_id,"test_id":record["test_id"],"finding_id":p["audit_id"],"from_state":"TESTED","to_state":"INDEPENDENTLY_VERIFIED","actor":"ENGINEERING","source_blob_sha":source_sha,"evidence_path":"evidence/"+event_id+".json","evidence_class":"SYNTHETIC_TEST_HARNESS_ONLY","scenario_variant":variant}
0482 |                     result=append_finding_event(store,event,evidence_bytes,record["test_id"],source_sha,"TESTED",test_harness=True)
0483 |                     close_event={**event,"event_id":event_id+"-close","from_state":"TESTED","to_state":"CLOSED","actor":"ENGINEERING","evidence_path":"evidence/"+event_id+"-close.json"}
0484 |                     close_result=append_finding_event(store,close_event,evidence_bytes,record["test_id"],source_sha,"TESTED",test_harness=True)
0485 |                     scenarios.append({"variant":variant,"decision":"BLOCKED" if result.get("decision")=="BLOCKED" and close_result.get("decision")=="BLOCKED" else "FAIL","independent_transition_reason":result.get("reason"),"direct_close_reason":close_result.get("reason"),"current_state":"TESTED","event_count":0,"readback_verified":False,"actual_finding_closed":False})
0486 |         return {**base,"scope":"APPEND_ONLY_FINDING_LIFECYCLE_HARNESS_NOT_AUDITOR_DISPOSITION","roadmap_finding_excerpt":excerpt,"source_excerpt_status":source_status,"audit_source_blob_sha":p["audit_source_blob_sha"],"correction_register_blob_sha":pins["findings"],"correction_register_mapping_status":mapping_status,"correction_register_matches":[x.get("id") for x in register_matches],"lifecycle_scenarios":scenarios,"closure":"NOT_CLOSED_PENDING_INDEPENDENT_AUDITOR","independent_verification":"PENDING_INDEPENDENT_AUDITOR"}
0487 |     if family=="COMP":
0488 |         odr_text=(REPO_ROOT/"ncves/roadmap-rev02/NCVES_OWNER_DECISIONS_2026-12-17_v0.1.md").read_text(encoding="utf-8")
0489 |         if "OPTION C — successor mandate with a staged research bridge." not in odr_text:raise ValueError("ODR-001 Option C decision missing")
0490 |         result=compare_versioned_component(p["component_id"],p["component_definitions"]["mandate-v1.0"],p["component_definitions"]["mandate-v2.2"],"ODR-NCVES-001")
0491 |         if result["unqualified_cross_version_merge"]!="REJECTED" or result["active_namespace_selection"]!="NO_SINGLE_SUCCESSOR_SELECTED_BY_ODR001":raise AssertionError("component namespace/owner decision boundary failed")
0492 |         return {**base,"scope":"VERSIONED_COMPONENT_SOURCE_COMPARISON_WITH_RECORDED_ODR001_BOUNDARY","component_result":result,"owner_decision_status":p["owner_decision_status"]}
0493 |     if family=="GOV":
0494 |         c=p["governance_case"]
0495 |         if c["kind"]=="POST_FREEZE_CR":
0496 |             frozen=REPO_ROOT/"ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER.json"
0497 |             successor=REPO_ROOT/"ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
0498 |             pin=p["control_pins"]["owner001"]
0499 |             owner_path=REPO_ROOT/pin["path"]
0500 |             owner_bytes=owner_path.read_bytes()
0501 |             owner_blob=git_blob_sha(owner_bytes)
0502 |             if owner_blob!=pin["blob_sha"]:raise AssertionError("GOV-001 delegated decision record blob pin mismatch")
0503 |             if git_blob_sha(frozen.read_bytes())!="92368014d371a1a1ac90daca9be4af2d2c8762c6":raise AssertionError("frozen register changed")
0504 |             if git_blob_sha(successor.read_bytes())!="d741c5604ab8c32c03fa821eda8a22b6624bafe9":raise AssertionError("successor register changed")
0505 |             cr_id="NCVES-CR-REV03-TEST-REGISTER-QUALITY-001"
0506 |             source_blob=p["register_blob_sha"]
0507 |             matrix_item={"test_id":record["test_id"],"decision_id":cr_id,"allowed_actor":"DELEGATED_ENGINEERING_AUTHORITY","authority_kind":"DELEGATED","allowed_decisions":["ACCEPT"],"scope":cr_id,"source_blob_sha":source_blob,"record_blob_sha":owner_blob,"record_required_text":[cr_id,"DELEGATED_ENGINEERING_AUTHORITY","Decision:** **ACCEPT**"]}
0508 |             explicit={"test_id":record["test_id"],"decision_id":cr_id,"actor":"DELEGATED_ENGINEERING_AUTHORITY","decision":"ACCEPT","scope":cr_id,"source_blob_sha":source_blob,"record_blob_sha":owner_blob,"rationale":"Quality-only successor-register correction; no semantic change to the frozen register."}
0509 |             decision=evaluate_owner_decision(record["test_id"],matrix_item,explicit,owner_bytes)
0510 |             if decision["decision"]!="OBSERVED_DELEGATED_AUTHORITY_DECISION":raise AssertionError("GOV-001 delegated authority binding failed: "+str(decision))
0511 |             result={"decision":"OBSERVED_DELEGATED_AUTHORITY_DECISION","frozen_register_immutable":True,"successor_register_pinned":True,"owner_cr_acceptance_present":False,"delegated_cr_acceptance_present":True,"authority_kind":"DELEGATED","owner_decision":decision}
0512 |         elif c["kind"]=="FINITE_CLOSURE":
0513 |             result=evaluate_mission_closure(c["gate_state"],c["blockers"],c["test_states_preserved"])
0514 |             if result["decision"]!=c["expected_decision"]:raise AssertionError("finite mission closure guard mismatch")
0515 |             if result.get("gate_state_preserved")!="BLOCKED" or result.get("gate_promoted") is not False:raise AssertionError("mission closure promoted a blocked Gate")
0516 |         elif c["kind"]=="BLOCKED_WORK_ISOLATION":
0517 |             affected=affected_dependants(c["blocked_nodes"],c["edges"])
0518 |             if affected!=c["expected_affected_scope"]:raise AssertionError("blocked work scope mismatch")
0519 |             result={"decision":"OBSERVATION_PASS_PENDING_INDEPENDENT_ORACLE","affected_scope":affected,"unrelated_nodes_remain_executable":c["unrelated_nodes"]}
0520 |         elif c["kind"]=="OWNER_DECISION_BOUNDARY":
```
