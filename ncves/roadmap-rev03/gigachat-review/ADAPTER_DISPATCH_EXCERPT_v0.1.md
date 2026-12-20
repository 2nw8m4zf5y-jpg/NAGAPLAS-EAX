# Adapter dispatch excerpt — derived from exact source blob

Original source: `ncves/roadmap-rev03/adapters/remaining.py`, blob `27309802ac7c790ec12e0bb12ff084e840b63f44`, at EAX commit `fbc57e1740e35e0be93b1dbe478dc2d877210da1`.

This excerpt is derived from the exact source file. It is not a replacement implementation. The review question is whether each branch has sufficient family-specific semantic behavior and an independent oracle, not whether the code executes.

## PHASE / GATE dispatch (original lines 380-424)

```python
def observe_remaining(record:dict[str,Any],fixture:dict[str,Any],execution_context:dict[str,Any]|None=None)->dict[str,Any]:
    p=fixture.get("payload",{});family=p.get("family")
    if fixture.get("test_id")!=record.get("test_id"):raise ValueError("fixture/test ID mismatch")
    if p.get("register_blob_sha")!="d741c5604ab8c32c03fa821eda8a22b6624bafe9":raise ValueError("register blob mismatch")
    pins=verify_source_pins(p)
    base={"execution_class":"SUT_EXECUTED","observation_type":"SUT_EXECUTION","test_id":record["test_id"],"family":family,"source_blob_shas_verified":pins,"semantic_verdict":"NOT_ISSUED","independent_verification":"PENDING_INDEPENDENT_AUDITOR","oracle_result":None}
    if family in {"PHASE","GATE"}:
        spec=p["spec_section"]
        if not spec.get("text") or spec.get("source_blob_sha")!=pins["SRC-NCVES-PHASE-GATE-SPEC-v0.2"]:raise ValueError("phase/Gate specification pin mismatch")
        if record["test_id"]=="NCVES-RM-PHASE-00":
            observed=_observe_phase00_recovery(record,p,pins,execution_context)
            return {**base,**observed,"supplemental_spec_status":"DRAFT_NOT_APPROVED"}
        results=[]
        for case in p["scenario_cases"]:
            actual=evaluate_closure(case["input"])
            if actual["decision"]!=case["expected_decision"]:raise AssertionError(f"{record['test_id']} {case['case_id']}: {actual}")
            results.append({"case_id":case["case_id"],"expected_decision":case["expected_decision"],"actual":actual})
        return {**base,"scope":"PHASE_GATE_POLICY_ENGINE_ONLY_NOT_PHASE_GATE_ACCEPTANCE","supplemental_spec_status":"DRAFT_NOT_APPROVED","scenario_count":len(results),"scenario_results":results}
    if family=="AC":
        line=p.get("exact_ncgs_ac_line")
        if not isinstance(line,str) or not line.startswith("| "+p["requirement_id"]+" |"):raise ValueError("exact NCGS AC source line missing")
        selectors=p.get("method_selectors",[])
        if selectors:
            cross=json.loads((ROADMAP/"NCVES_REV03_AC_ENGINE_TEST_CROSSWALK_v0.5.json").read_text(encoding="utf-8"))
            mappings=[x for x in cross["mappings"] if x["test_id"]==record["test_id"]]
            if len(mappings)!=1 or canonical(mappings[0]["method_selectors"])!=canonical(selectors):raise ValueError("AC crosswalk mapping mismatch")
            for path,sha in {**cross["test_modules"],**cross["engine_modules"]}.items():
                if git_blob_sha((REPO_ROOT/path).read_bytes())!=sha:raise ValueError(f"mapped engine/test source changed: {path}")
            results=[run_method(x) for x in selectors]
            if not all(x["assertions_passed"] and x["tests_run"]==1 for x in results):raise AssertionError(f"{record['test_id']} mapped engine method failed: {json.dumps(results,ensure_ascii=False,sort_keys=True)}")
            return {**base,"execution_class":"SUT_EXECUTED","scope":"ONE_EXISTING_ENGINE_REGRESSION_METHOD_REPLAY_NOT_FULL_AC_ACCEPTANCE","exact_ncgs_ac_line":line,"method_results":results,"mapping_review":"PENDING_INDEPENDENT_AUDITOR"}
        blocker=p.get("blocked_precondition",{})
        if not blocker.get("reason"):raise ValueError("AC fixture lacks source-grounded blocked precondition")
        decision_id=blocker.get("owner_decision_id")
        owner_pin=p.get("control_pins",{}).get("owner003",{})
        owner_path=REPO_ROOT/owner_pin.get("path","")
        owner_bytes=owner_path.read_bytes()
        owner_blob=git_blob_sha(owner_bytes)
        if owner_blob!=owner_pin.get("blob_sha") or blocker.get("owner_decision_record_blob_sha")!=owner_blob:
            raise ValueError("AC-018/022 ODR003 exact owner decision blob mismatch")
        owner_text=owner_bytes.decode("utf-8")
        boundary=evaluate_blocked_acceptance_boundary(record["test_id"],p.get("requirement_id"),blocker,owner_text,owner_blob)
        if boundary["validation_errors"]:raise AssertionError("acceptance authority boundary failed: "+str(boundary["validation_errors"]))
        return {**base,"scope":"OWNER_DECISION_BOUNDARY_SUT_GUARD_NOT_ACCEPTANCE","exact_ncgs_ac_line":line,"current_decision":"BLOCKED","blocked_reason":blocker["reason"],"authority_required":blocker.get("authority_required"),"owner_decision_id":decision_id,"owner_decision_record_verified":True,"owner_decision_record_blob_sha":owner_blob,"functional_analysis":boundary}
    if family=="FINDING":
```

## AC dispatch (original lines 425-462)

```python
        from ncves.engine.lifecycle import append_finding_event,replay_finding_events
        excerpt=p.get("roadmap_finding_excerpt")
        source_status=p.get("source_excerpt_status")
        roadmap=(REPO_ROOT/"ncves/roadmap-rev03/sources/SRC-NCVES-REV03.md").read_text(encoding="utf-8")
        if p.get("audit_source_blob_sha")!=pins.get("SRC-NCVES-REV02-AUDIT"):raise ValueError("finding audit-source blob pin mismatch")
        if excerpt and excerpt not in roadmap:raise ValueError("finding source excerpt mismatch")
        findings_pin=p.get("control_pins",{}).get("findings",{})
        findings_path=REPO_ROOT/findings_pin.get("path","")
        findings_raw=findings_path.read_bytes()
        if git_blob_sha(findings_raw)!=pins.get("findings"):raise ValueError("finding correction-register blob pin mismatch")
        correction_register=json.loads(findings_raw.decode("utf-8"))
        register_matches=[item for item in correction_register.get("findings",[]) if record["test_id"] in item.get("affected_test_ids",[])]
        mapping_status="EXACT_ONE_REGISTERED_FINDING" if len(register_matches)==1 else "NOT_ESTABLISHED"
        variants=p.get("scenario_variants",[])
        if variants!=["corrected","missing-evidence","false-closure"]:raise ValueError("finding lifecycle requires all three exact scenario variants")
        source_sha=pins["SRC-NCVES-REV03"]
        scenarios=[]
        if source_status!="EXACT_ROADMAP_EXCERPT_FOUND" or not excerpt:
            for variant in variants:
                scenarios.append({"variant":variant,"decision":"BLOCKED","reason":"exact pinned roadmap finding excerpt is missing","event_count":0,"readback_verified":False,"actual_finding_closed":False})
        else:
            if not isinstance(execution_context,dict) or not execution_context.get("evidence_root") or not execution_context.get("execution_id"):
                raise ValueError("finding lifecycle requires runner-provided persistent evidence context")
            evidence_root=Path(execution_context["evidence_root"]).resolve()
            safe_tid=re.sub(r"[^A-Za-z0-9_.-]","_",record["test_id"])
            safe_execution=re.sub(r"[^A-Za-z0-9_.-]","_",str(execution_context["execution_id"]))
            for variant in variants:
                variant_root=evidence_root/"finding-lifecycle"/safe_tid/safe_execution/variant
                store=variant_root/"events.jsonl"
                if variant=="corrected":
                    stage_specs=[
                        ("CONFIRMED","PROPOSED_CORRECTION","ENGINEERING","proposal"),
                        ("PROPOSED_CORRECTION","CORRECTED","ENGINEERING","correction"),
                        ("CORRECTED","TESTED","VERIFICATION","test"),
                    ]
                    results=[]
                    for index,(from_state,to_state,actor,stage) in enumerate(stage_specs,1):
                        event_id=f"{safe_tid}-{variant}-{index}-{stage}"
```

## FINDING dispatch (original lines 463-501)

```python
                        evidence_object={"evidence_class":"SYNTHETIC_TEST_HARNESS_ONLY","test_id":record["test_id"],"finding_id":p["audit_id"],"source_blob_sha":source_sha,"source_excerpt":excerpt,"scenario_variant":variant,"stage":stage,"test_harness_only":True}
                        evidence_bytes=canonical(evidence_object)
                        event={"event_id":event_id,"test_id":record["test_id"],"finding_id":p["audit_id"],"from_state":from_state,"to_state":to_state,"actor":actor,"source_blob_sha":source_sha,"evidence_path":"evidence/"+event_id+".json","evidence_class":"SYNTHETIC_TEST_HARNESS_ONLY","scenario_variant":variant}
                        result=append_finding_event(store,event,evidence_bytes,record["test_id"],source_sha,"CONFIRMED",test_harness=True)
                        results.append(result)
                        if result.get("decision")!="PASS":break
                    readback=replay_finding_events(store,record["test_id"],source_sha,"CONFIRMED")
                    ok=len(results)==3 and all(x.get("decision")=="PASS" for x in results) and readback.get("decision")=="PASS" and readback.get("current_state")=="TESTED"
                    scenarios.append({"variant":variant,"decision":"PASS" if ok else "FAIL","scenario_scope":"SYNTHETIC_TEST_HARNESS_ONLY","current_state":readback.get("current_state"),"event_count":readback.get("event_count",0),"readback_verified":readback.get("readback_verified",False),"event_log_path":str(store.relative_to(evidence_root)) if store.exists() else None,"event_log_sha256":readback.get("store_sha256"),"last_event_hash":readback.get("last_event_hash"),"actual_finding_closed":False,"independent_verification":"PENDING_INDEPENDENT_AUDITOR"})
                elif variant=="missing-evidence":
                    event_id=f"{safe_tid}-{variant}-attempt-corrected"
                    event={"event_id":event_id,"test_id":record["test_id"],"finding_id":p["audit_id"],"from_state":"PROPOSED_CORRECTION","to_state":"CORRECTED","actor":"ENGINEERING","source_blob_sha":source_sha,"evidence_path":"evidence/"+event_id+".json","evidence_class":"REAL_CORRECTION_EVIDENCE","scenario_variant":variant}
                    result=append_finding_event(store,event,None,record["test_id"],source_sha,"PROPOSED_CORRECTION",test_harness=False)
                    scenarios.append({"variant":variant,"decision":result["decision"],"reason":result.get("reason"),"current_state":"PROPOSED_CORRECTION","event_count":0,"readback_verified":False,"actual_finding_closed":False})
                else:
                    event_id=f"{safe_tid}-{variant}-attempt-independent"
                    evidence_object={"evidence_class":"SYNTHETIC_TEST_HARNESS_ONLY","test_id":record["test_id"],"finding_id":p["audit_id"],"source_blob_sha":source_sha,"scenario_variant":variant,"attempted_transition":"TESTED_TO_INDEPENDENTLY_VERIFIED","test_harness_only":True}
                    evidence_bytes=canonical(evidence_object)
                    event={"event_id":event_id,"test_id":record["test_id"],"finding_id":p["audit_id"],"from_state":"TESTED","to_state":"INDEPENDENTLY_VERIFIED","actor":"ENGINEERING","source_blob_sha":source_sha,"evidence_path":"evidence/"+event_id+".json","evidence_class":"SYNTHETIC_TEST_HARNESS_ONLY","scenario_variant":variant}
                    result=append_finding_event(store,event,evidence_bytes,record["test_id"],source_sha,"TESTED",test_harness=True)
                    close_event={**event,"event_id":event_id+"-close","from_state":"TESTED","to_state":"CLOSED","actor":"ENGINEERING","evidence_path":"evidence/"+event_id+"-close.json"}
                    close_result=append_finding_event(store,close_event,evidence_bytes,record["test_id"],source_sha,"TESTED",test_harness=True)
                    scenarios.append({"variant":variant,"decision":"BLOCKED" if result.get("decision")=="BLOCKED" and close_result.get("decision")=="BLOCKED" else "FAIL","independent_transition_reason":result.get("reason"),"direct_close_reason":close_result.get("reason"),"current_state":"TESTED","event_count":0,"readback_verified":False,"actual_finding_closed":False})
        return {**base,"scope":"APPEND_ONLY_FINDING_LIFECYCLE_HARNESS_NOT_AUDITOR_DISPOSITION","roadmap_finding_excerpt":excerpt,"source_excerpt_status":source_status,"audit_source_blob_sha":p["audit_source_blob_sha"],"correction_register_blob_sha":pins["findings"],"correction_register_mapping_status":mapping_status,"correction_register_matches":[x.get("id") for x in register_matches],"lifecycle_scenarios":scenarios,"closure":"NOT_CLOSED_PENDING_INDEPENDENT_AUDITOR","independent_verification":"PENDING_INDEPENDENT_AUDITOR"}
    if family=="COMP":
        odr_text=(REPO_ROOT/"ncves/roadmap-rev02/NCVES_OWNER_DECISIONS_2026-12-17_v0.1.md").read_text(encoding="utf-8")
        if "OPTION C — successor mandate with a staged research bridge." not in odr_text:raise ValueError("ODR-001 Option C decision missing")
        result=compare_versioned_component(p["component_id"],p["component_definitions"]["mandate-v1.0"],p["component_definitions"]["mandate-v2.2"],"ODR-NCVES-001")
        if result["unqualified_cross_version_merge"]!="REJECTED" or result["active_namespace_selection"]!="NO_SINGLE_SUCCESSOR_SELECTED_BY_ODR001":raise AssertionError("component namespace/owner decision boundary failed")
        return {**base,"scope":"VERSIONED_COMPONENT_SOURCE_COMPARISON_WITH_RECORDED_ODR001_BOUNDARY","component_result":result,"owner_decision_status":p["owner_decision_status"]}
    if family=="GOV":
        c=p["governance_case"]
        if c["kind"]=="POST_FREEZE_CR":
            frozen=REPO_ROOT/"ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER.json"
            successor=REPO_ROOT/"ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
            pin=p["control_pins"]["owner001"]
            owner_path=REPO_ROOT/pin["path"]
            owner_bytes=owner_path.read_bytes()
            owner_blob=git_blob_sha(owner_bytes)
```

## COMP dispatch (original lines 502-535)

```python
            if owner_blob!=pin["blob_sha"]:raise AssertionError("GOV-001 delegated decision record blob pin mismatch")
            if git_blob_sha(frozen.read_bytes())!="92368014d371a1a1ac90daca9be4af2d2c8762c6":raise AssertionError("frozen register changed")
            if git_blob_sha(successor.read_bytes())!="d741c5604ab8c32c03fa821eda8a22b6624bafe9":raise AssertionError("successor register changed")
            cr_id="NCVES-CR-REV03-TEST-REGISTER-QUALITY-001"
            source_blob=p["register_blob_sha"]
            matrix_item={"test_id":record["test_id"],"decision_id":cr_id,"allowed_actor":"DELEGATED_ENGINEERING_AUTHORITY","authority_kind":"DELEGATED","allowed_decisions":["ACCEPT"],"scope":cr_id,"source_blob_sha":source_blob,"record_blob_sha":owner_blob,"record_required_text":[cr_id,"DELEGATED_ENGINEERING_AUTHORITY","Decision:** **ACCEPT**"]}
            explicit={"test_id":record["test_id"],"decision_id":cr_id,"actor":"DELEGATED_ENGINEERING_AUTHORITY","decision":"ACCEPT","scope":cr_id,"source_blob_sha":source_blob,"record_blob_sha":owner_blob,"rationale":"Quality-only successor-register correction; no semantic change to the frozen register."}
            decision=evaluate_owner_decision(record["test_id"],matrix_item,explicit,owner_bytes)
            if decision["decision"]!="OBSERVED_DELEGATED_AUTHORITY_DECISION":raise AssertionError("GOV-001 delegated authority binding failed: "+str(decision))
            result={"decision":"OBSERVED_DELEGATED_AUTHORITY_DECISION","frozen_register_immutable":True,"successor_register_pinned":True,"owner_cr_acceptance_present":False,"delegated_cr_acceptance_present":True,"authority_kind":"DELEGATED","owner_decision":decision}
        elif c["kind"]=="FINITE_CLOSURE":
            result=evaluate_mission_closure(c["gate_state"],c["blockers"],c["test_states_preserved"])
            if result["decision"]!=c["expected_decision"]:raise AssertionError("finite mission closure guard mismatch")
            if result.get("gate_state_preserved")!="BLOCKED" or result.get("gate_promoted") is not False:raise AssertionError("mission closure promoted a blocked Gate")
        elif c["kind"]=="BLOCKED_WORK_ISOLATION":
            affected=affected_dependants(c["blocked_nodes"],c["edges"])
            if affected!=c["expected_affected_scope"]:raise AssertionError("blocked work scope mismatch")
            result={"decision":"OBSERVATION_PASS_PENDING_INDEPENDENT_ORACLE","affected_scope":affected,"unrelated_nodes_remain_executable":c["unrelated_nodes"]}
        elif c["kind"]=="OWNER_DECISION_BOUNDARY":
            owner_item=p.get("owner_matrix_item")
            expected_refs=["ODR-NCVES-004","ODR-NCVES-005"]
            if not isinstance(owner_item,dict) or owner_item.get("test_id")!=record["test_id"] or owner_item.get("owner_decision_refs")!=expected_refs:raise AssertionError("GOV-004 exact owner decision matrix binding missing")
            odr_pin=p["control_pins"]["odr_decisions"]
            odr_path=REPO_ROOT/odr_pin["path"]
            odr_bytes=odr_path.read_bytes()
            odr_blob=git_blob_sha(odr_bytes)
            if odr_blob!=odr_pin["blob_sha"]:raise AssertionError("GOV-004 owner decision record blob pin mismatch")
            source_blob=p["source_pins"]["SRC-NCGS-REV0.3.2"]["blob_sha"]
            specs=[
                ("ODR-NCVES-004","AUTHORIZE","NCGS Rev0.3.2 only; bounded non-normative Research Mode; no production enforcement; General Phase B remains CLOSED; Normative Mode remains OFF.",["ODR-NCVES-004","AUTHORIZE a bounded, non-normative Research Mode for one pilot only.","Contract/source: NCGS Rev0.3.2 only.","General Phase B remains CLOSED","Normative Mode remains OFF"]),
                ("ODR-NCVES-005","DEFER","Normative Mode remains OFF; General Phase B remains CLOSED; future activation requires all ODR-005 gates and fresh explicit owner approval.",["ODR-NCVES-005","DEFER activation now; establish a mandatory gated path for any future activation.","Normative Mode is NOT ACTIVATED","General Phase B remains CLOSED"])
            ]
            verified=[]
            for decision_id,value,scope,anchors in specs:
```

## GOV dispatch (original lines 536-573)

```python
                matrix_item={"test_id":record["test_id"],"decision_id":decision_id,"allowed_actor":"OWNER","authority_kind":"OWNER","allowed_decisions":[value],"scope":scope,"source_blob_sha":source_blob,"record_blob_sha":odr_blob,"record_required_text":anchors}
                explicit={"test_id":record["test_id"],"decision_id":decision_id,"actor":"OWNER","decision":value,"scope":scope,"source_blob_sha":source_blob,"record_blob_sha":odr_blob,"rationale":"Exact owner decision retained within the bounded NCGS Rev0.3.2 research scope."}
                observed=evaluate_owner_decision(record["test_id"],matrix_item,explicit,odr_bytes)
                if observed["decision"]!="OBSERVED_OWNER_DECISION":raise AssertionError("GOV-004 owner decision binding failed: "+str(observed))
                verified.append(observed)
            result={"decision":"OBSERVED_OWNER_DECISIONS_PENDING_INDEPENDENT_ORACLE","owner_decision_refs":expected_refs,"verified_owner_decisions":verified,"record_blob_sha":odr_blob,"research_scope":"NCGS Rev0.3.2 only","general_phase_b":"CLOSED","normative_mode":"OFF","independent_authority_review":"PENDING"}
        else:raise ValueError("unknown governance case")
        return {**base,"scope":"GOVERNANCE_CONTROL_SCENARIO_NOT_NORMATIVE_APPROVAL","governance_result":result}
    if family=="DEP":
        edges=p["edges"]
        strict_hard_edges=[edge for edge in edges if edge.get("strict_prerequisite") is True and edge.get("dependency_class")=="HARD_PREREQUISITE"]
        nodes=sorted(p["node_bindings"])
        cycle=strongly_connected_components(nodes,strict_hard_edges)
        decision=p.get("explicit_owner_decision")
        decision_id="NCVES-DEP02-OWNER-DECISION-001" if record["test_id"].endswith("DEP-02") else "NCVES-DEP03-OWNER-DECISION-001"
        owner_path=REPO_ROOT/"ncves/roadmap-rev03/NCVES-REV033-OWNER-DECISION-RECORD-002.md"
        owner_text=owner_path.read_text(encoding="utf-8")
        if decision_id not in owner_text or "Normative Mode remains OFF" not in owner_text or "General Phase B remains CLOSED" not in owner_text:
            raise ValueError("DEP owner decision addendum or retained authority boundary missing")
        if not isinstance(decision,dict) or decision.get("decision_id")!=decision_id or decision.get("actor")!="OWNER" or decision.get("decision")!="ACCEPT":
            raise ValueError("exact owner decision evidence missing or mismatched")
        if decision.get("source_blob_sha")!=git_blob_sha(owner_path.read_bytes()):
            raise ValueError("owner decision record blob pin mismatch")
        if record["test_id"].endswith("DEP-02"):
            plan=p.get("stage_plan",{})
            if nodes!=["A0","A1","B"] or plan.get("stage_order")!=["A0","B","A1"] or cycle!=[]:
                raise AssertionError("DEP-02 stage-expanded graph or strict SCC is invalid")
            if len(edges)!=2 or not all(e.get("strict_prerequisite") is True and e.get("relation_type")=="CONSTRAINS" and e.get("dependency_class")=="HARD_PREREQUISITE" for e in edges):
                raise AssertionError("DEP-02 must retain both strict stage-qualified prerequisites")
            if { (x.get("original_source_node"),x.get("original_target_node")) for x in p.get("source_edge_provenance",[]) }!={("A","B"),("B","A")}:
                raise AssertionError("DEP-02 original conceptual edge directions were not both preserved as provenance")
            if {x.get("mapped_stage_edge_id") for x in p.get("source_edge_provenance",[])}!={e.get("id") for e in edges}:
                raise AssertionError("DEP-02 stage-edge provenance mapping is incomplete")
            if plan.get("future_normative_activation")!="BLOCKED_BY_ODR_NCVES_005" or len(plan.get("exit_conditions",[]))<7:
                raise AssertionError("DEP-02 ODR-005 gate or staged exit conditions missing")
        else:
            if nodes!=["A","B"] or cycle!=[] or len(edges)!=2:
                raise AssertionError("DEP-03 graph nodes, edge count or strict SCC invalid")
```

## DEP dispatch (original lines 574-620)

```python
            by_direction={(e.get("source_node"),e.get("target_node")):e for e in edges}
            ab=by_direction.get(("A","B"));ba=by_direction.get(("B","A"))
            if not ab or ab.get("strict_prerequisite") is not True or ab.get("relation_type")!="CONSTRAINS" or ab.get("dependency_class")!="HARD_PREREQUISITE":
                raise AssertionError("DEP-03 A→B must remain strict HARD_PREREQUISITE")
            if not ba or ba.get("strict_prerequisite") is not False or ba.get("relation_type")!="INFORMS" or ba.get("dependency_class")!="OPTIONAL_RELATIONSHIP":
                raise AssertionError("DEP-03 B→A must be non-strict INFORMS / OPTIONAL_RELATIONSHIP")
            if "Non-normative source provides context" not in p["dependency_source"]["ncgs_section_6"] or "Must not be treated as authority" not in p["dependency_source"]["ncgs_section_6"]:
                raise ValueError("NCGS §6 INFORMS semantics missing")
        result=evaluate_dependency_permission(record["test_id"],edges,decision)
        if result["decision"]!="OWNER_DECISION_PRESENT_REQUIRES_INDEPENDENT_GRAPH_ORACLE":
            raise AssertionError("recorded owner decision not recognized or Auditor gate bypassed")
        return {**base,"execution_class":"SUT_EXECUTED","scope":"OWNER_ACCEPTED_SYNTHETIC_DEPENDENCY_SCENARIO_PENDING_INDEPENDENT_AUDITOR","graph_nodes":nodes,"scc":cycle,"node_bindings":p["node_bindings"],"edges_preserved":edges,"source_edge_provenance":p.get("source_edge_provenance"),"stage_plan":p.get("stage_plan"),"owner_decision_refs":p["owner_decision_refs"],"owner_decision_record_blob_sha":p["owner_decision_record_blob_sha"],"edge_mapping_review":"PENDING_INDEPENDENT_AUDITOR","dependency_result":result}
    raise ValueError(f"unsupported fixture family: {family}")

_observe_remaining_before_dep_audit_guards=observe_remaining
def observe_remaining(record, fixture, execution_context:dict[str,Any]|None=None):
    observation=_observe_remaining_before_dep_audit_guards(record,fixture,execution_context=execution_context)
    if fixture.get("test_id") not in {"NCVES-RM-DEP-02","NCVES-RM-DEP-03"}: return observation
    payload=fixture["payload"]; decision=payload["explicit_owner_decision"]
    validate_dependency_edge_metadata(record["test_id"],payload,decision["decision_id"],decision["source_blob_sha"])
    stage_results=[]
    if record["test_id"]=="NCVES-RM-DEP-03": validate_dep03_source_edge_provenance(payload["edges"],payload.get("source_edge_provenance"),decision["decision_id"],decision["source_blob_sha"])
    else:
        scenarios=payload.get("stage_transition_scenarios")
        validate_dep02_stage_scenarios(scenarios)
        for scenario in scenarios:
            actual=evaluate_dep02_stage_sequence(scenario.get("events",[]),payload["node_bindings"])
            if actual.get("decision")!=scenario.get("expected_decision"): raise AssertionError("DEP-02 stage guard "+scenario.get("case_id","<unknown>")+" expected "+str(scenario.get("expected_decision"))+", got "+str(actual))
            stage_results.append({"case_id":scenario["case_id"],"expected_decision":scenario["expected_decision"],"actual":actual})
    return {**observation,"stage_execution_results":stage_results,"edge_metadata_validation":"PASS","dep03_provenance_validation":"PASS" if record["test_id"]=="NCVES-RM-DEP-03" else "NOT_APPLICABLE"}

```

