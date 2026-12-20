# Exact adapter source snapshot

Original source: `ncves/roadmap-rev03/adapters/remaining.py`
Original Git blob SHA: `27309802ac7c790ec12e0bb12ff084e840b63f44`
Original source commit: `19b39fd1e3d59d0bab3c359022913c0bb638b75a`
Original source line ranges: 521-604

Original source line numbers are preserved. Read-only transport snapshot; no runtime source was changed.

```text
--- ORIGINAL SOURCE LINES 521-604 ---
0521 |             owner_item=p.get("owner_matrix_item")
0522 |             expected_refs=["ODR-NCVES-004","ODR-NCVES-005"]
0523 |             if not isinstance(owner_item,dict) or owner_item.get("test_id")!=record["test_id"] or owner_item.get("owner_decision_refs")!=expected_refs:raise AssertionError("GOV-004 exact owner decision matrix binding missing")
0524 |             odr_pin=p["control_pins"]["odr_decisions"]
0525 |             odr_path=REPO_ROOT/odr_pin["path"]
0526 |             odr_bytes=odr_path.read_bytes()
0527 |             odr_blob=git_blob_sha(odr_bytes)
0528 |             if odr_blob!=odr_pin["blob_sha"]:raise AssertionError("GOV-004 owner decision record blob pin mismatch")
0529 |             source_blob=p["source_pins"]["SRC-NCGS-REV0.3.2"]["blob_sha"]
0530 |             specs=[
0531 |                 ("ODR-NCVES-004","AUTHORIZE","NCGS Rev0.3.2 only; bounded non-normative Research Mode; no production enforcement; General Phase B remains CLOSED; Normative Mode remains OFF.",["ODR-NCVES-004","AUTHORIZE a bounded, non-normative Research Mode for one pilot only.","Contract/source: NCGS Rev0.3.2 only.","General Phase B remains CLOSED","Normative Mode remains OFF"]),
0532 |                 ("ODR-NCVES-005","DEFER","Normative Mode remains OFF; General Phase B remains CLOSED; future activation requires all ODR-005 gates and fresh explicit owner approval.",["ODR-NCVES-005","DEFER activation now; establish a mandatory gated path for any future activation.","Normative Mode is NOT ACTIVATED","General Phase B remains CLOSED"])
0533 |             ]
0534 |             verified=[]
0535 |             for decision_id,value,scope,anchors in specs:
0536 |                 matrix_item={"test_id":record["test_id"],"decision_id":decision_id,"allowed_actor":"OWNER","authority_kind":"OWNER","allowed_decisions":[value],"scope":scope,"source_blob_sha":source_blob,"record_blob_sha":odr_blob,"record_required_text":anchors}
0537 |                 explicit={"test_id":record["test_id"],"decision_id":decision_id,"actor":"OWNER","decision":value,"scope":scope,"source_blob_sha":source_blob,"record_blob_sha":odr_blob,"rationale":"Exact owner decision retained within the bounded NCGS Rev0.3.2 research scope."}
0538 |                 observed=evaluate_owner_decision(record["test_id"],matrix_item,explicit,odr_bytes)
0539 |                 if observed["decision"]!="OBSERVED_OWNER_DECISION":raise AssertionError("GOV-004 owner decision binding failed: "+str(observed))
0540 |                 verified.append(observed)
0541 |             result={"decision":"OBSERVED_OWNER_DECISIONS_PENDING_INDEPENDENT_ORACLE","owner_decision_refs":expected_refs,"verified_owner_decisions":verified,"record_blob_sha":odr_blob,"research_scope":"NCGS Rev0.3.2 only","general_phase_b":"CLOSED","normative_mode":"OFF","independent_authority_review":"PENDING"}
0542 |         else:raise ValueError("unknown governance case")
0543 |         return {**base,"scope":"GOVERNANCE_CONTROL_SCENARIO_NOT_NORMATIVE_APPROVAL","governance_result":result}
0544 |     if family=="DEP":
0545 |         edges=p["edges"]
0546 |         strict_hard_edges=[edge for edge in edges if edge.get("strict_prerequisite") is True and edge.get("dependency_class")=="HARD_PREREQUISITE"]
0547 |         nodes=sorted(p["node_bindings"])
0548 |         cycle=strongly_connected_components(nodes,strict_hard_edges)
0549 |         decision=p.get("explicit_owner_decision")
0550 |         decision_id="NCVES-DEP02-OWNER-DECISION-001" if record["test_id"].endswith("DEP-02") else "NCVES-DEP03-OWNER-DECISION-001"
0551 |         owner_path=REPO_ROOT/"ncves/roadmap-rev03/NCVES-REV033-OWNER-DECISION-RECORD-002.md"
0552 |         owner_text=owner_path.read_text(encoding="utf-8")
0553 |         if decision_id not in owner_text or "Normative Mode remains OFF" not in owner_text or "General Phase B remains CLOSED" not in owner_text:
0554 |             raise ValueError("DEP owner decision addendum or retained authority boundary missing")
0555 |         if not isinstance(decision,dict) or decision.get("decision_id")!=decision_id or decision.get("actor")!="OWNER" or decision.get("decision")!="ACCEPT":
0556 |             raise ValueError("exact owner decision evidence missing or mismatched")
0557 |         if decision.get("source_blob_sha")!=git_blob_sha(owner_path.read_bytes()):
0558 |             raise ValueError("owner decision record blob pin mismatch")
0559 |         if record["test_id"].endswith("DEP-02"):
0560 |             plan=p.get("stage_plan",{})
0561 |             if nodes!=["A0","A1","B"] or plan.get("stage_order")!=["A0","B","A1"] or cycle!=[]:
0562 |                 raise AssertionError("DEP-02 stage-expanded graph or strict SCC is invalid")
0563 |             if len(edges)!=2 or not all(e.get("strict_prerequisite") is True and e.get("relation_type")=="CONSTRAINS" and e.get("dependency_class")=="HARD_PREREQUISITE" for e in edges):
0564 |                 raise AssertionError("DEP-02 must retain both strict stage-qualified prerequisites")
0565 |             if { (x.get("original_source_node"),x.get("original_target_node")) for x in p.get("source_edge_provenance",[]) }!={("A","B"),("B","A")}:
0566 |                 raise AssertionError("DEP-02 original conceptual edge directions were not both preserved as provenance")
0567 |             if {x.get("mapped_stage_edge_id") for x in p.get("source_edge_provenance",[])}!={e.get("id") for e in edges}:
0568 |                 raise AssertionError("DEP-02 stage-edge provenance mapping is incomplete")
0569 |             if plan.get("future_normative_activation")!="BLOCKED_BY_ODR_NCVES_005" or len(plan.get("exit_conditions",[]))<7:
0570 |                 raise AssertionError("DEP-02 ODR-005 gate or staged exit conditions missing")
0571 |         else:
0572 |             if nodes!=["A","B"] or cycle!=[] or len(edges)!=2:
0573 |                 raise AssertionError("DEP-03 graph nodes, edge count or strict SCC invalid")
0574 |             by_direction={(e.get("source_node"),e.get("target_node")):e for e in edges}
0575 |             ab=by_direction.get(("A","B"));ba=by_direction.get(("B","A"))
0576 |             if not ab or ab.get("strict_prerequisite") is not True or ab.get("relation_type")!="CONSTRAINS" or ab.get("dependency_class")!="HARD_PREREQUISITE":
0577 |                 raise AssertionError("DEP-03 A→B must remain strict HARD_PREREQUISITE")
0578 |             if not ba or ba.get("strict_prerequisite") is not False or ba.get("relation_type")!="INFORMS" or ba.get("dependency_class")!="OPTIONAL_RELATIONSHIP":
0579 |                 raise AssertionError("DEP-03 B→A must be non-strict INFORMS / OPTIONAL_RELATIONSHIP")
0580 |             if "Non-normative source provides context" not in p["dependency_source"]["ncgs_section_6"] or "Must not be treated as authority" not in p["dependency_source"]["ncgs_section_6"]:
0581 |                 raise ValueError("NCGS §6 INFORMS semantics missing")
0582 |         result=evaluate_dependency_permission(record["test_id"],edges,decision)
0583 |         if result["decision"]!="OWNER_DECISION_PRESENT_REQUIRES_INDEPENDENT_GRAPH_ORACLE":
0584 |             raise AssertionError("recorded owner decision not recognized or Auditor gate bypassed")
0585 |         return {**base,"execution_class":"SUT_EXECUTED","scope":"OWNER_ACCEPTED_SYNTHETIC_DEPENDENCY_SCENARIO_PENDING_INDEPENDENT_AUDITOR","graph_nodes":nodes,"scc":cycle,"node_bindings":p["node_bindings"],"edges_preserved":edges,"source_edge_provenance":p.get("source_edge_provenance"),"stage_plan":p.get("stage_plan"),"owner_decision_refs":p["owner_decision_refs"],"owner_decision_record_blob_sha":p["owner_decision_record_blob_sha"],"edge_mapping_review":"PENDING_INDEPENDENT_AUDITOR","dependency_result":result}
0586 |     raise ValueError(f"unsupported fixture family: {family}")
0587 | 
0588 | _observe_remaining_before_dep_audit_guards=observe_remaining
0589 | def observe_remaining(record, fixture, execution_context:dict[str,Any]|None=None):
0590 |     observation=_observe_remaining_before_dep_audit_guards(record,fixture,execution_context=execution_context)
0591 |     if fixture.get("test_id") not in {"NCVES-RM-DEP-02","NCVES-RM-DEP-03"}: return observation
0592 |     payload=fixture["payload"]; decision=payload["explicit_owner_decision"]
0593 |     validate_dependency_edge_metadata(record["test_id"],payload,decision["decision_id"],decision["source_blob_sha"])
0594 |     stage_results=[]
0595 |     if record["test_id"]=="NCVES-RM-DEP-03": validate_dep03_source_edge_provenance(payload["edges"],payload.get("source_edge_provenance"),decision["decision_id"],decision["source_blob_sha"])
0596 |     else:
0597 |         scenarios=payload.get("stage_transition_scenarios")
0598 |         validate_dep02_stage_scenarios(scenarios)
0599 |         for scenario in scenarios:
0600 |             actual=evaluate_dep02_stage_sequence(scenario.get("events",[]),payload["node_bindings"])
0601 |             if actual.get("decision")!=scenario.get("expected_decision"): raise AssertionError("DEP-02 stage guard "+scenario.get("case_id","<unknown>")+" expected "+str(scenario.get("expected_decision"))+", got "+str(actual))
0602 |             stage_results.append({"case_id":scenario["case_id"],"expected_decision":scenario["expected_decision"],"actual":actual})
0603 |     return {**observation,"stage_execution_results":stage_results,"edge_metadata_validation":"PASS","dep03_provenance_validation":"PASS" if record["test_id"]=="NCVES-RM-DEP-03" else "NOT_APPLICABLE"}
0604 | 
```
