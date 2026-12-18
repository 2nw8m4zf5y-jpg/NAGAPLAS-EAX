"""Source-grounded adapters for previously templated NCVES test families."""
from __future__ import annotations
import hashlib,importlib.util,io,json,sys,tempfile,unittest
from pathlib import Path
from typing import Any
ROADMAP=Path(__file__).resolve().parents[1];REPO_ROOT=ROADMAP.parents[1];CACHE={}
if str(REPO_ROOT) not in sys.path: sys.path.insert(0,str(REPO_ROOT))
from ncves.engine.phase_gate import evaluate_closure,evaluate_mission_closure
from ncves.engine.component_namespace import compare_versioned_component
from ncves.engine.governance_controls import evaluate_owner_decision,affected_dependants,evaluate_dependency_permission
from ncves.engine.dependency_graph import strongly_connected_components
def git_blob_sha(data:bytes)->str:return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()
def canonical(value:Any)->bytes:return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
def load_test_module(path:str):
    if path in CACHE:return CACHE[path]
    file=REPO_ROOT/path;name="ncves_remaining_probe_"+path.replace("/","_").replace(".py","")
    spec=importlib.util.spec_from_file_location(name,file)
    if spec is None or spec.loader is None:raise ImportError(f"cannot load test module {path}")
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);CACHE[path]=module;return module
def run_method(selector:dict[str,Any])->dict[str,Any]:
    module=load_test_module(selector["module_path"]);cls=getattr(module,selector["class_name"],None)
    if cls is None or not callable(getattr(cls,selector["method_name"],None)):raise ValueError(f"missing mapped test method {selector}")
    stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=0).run(unittest.TestSuite([cls(selector["method_name"])]))
    return {"module_path":selector["module_path"],"class_name":selector["class_name"],"method_name":selector["method_name"],"tests_run":result.testsRun,"failures":len(result.failures),"errors":len(result.errors),"skipped":len(result.skipped),"assertions_passed":result.wasSuccessful(),"output":stream.getvalue()}
def verify_source_pins(payload:dict[str,Any])->dict[str,str]:
    verified={}
    for group in ("source_pins","control_pins"):
        for key,item in payload.get(group,{}).items():
            raw=(REPO_ROOT/item["path"]).read_bytes();actual=git_blob_sha(raw)
            if actual!=item["blob_sha"]:raise ValueError(f"pinned artifact changed: {key}")
            verified[key]=actual
    return verified

def _is_git_sha1(value):
    return isinstance(value,str) and len(value)==40 and all(character in "0123456789abcdef" for character in value)

def validate_dependency_edge_metadata(test_id, payload, decision_id, decision_blob_sha):
    nodes=payload.get("node_bindings"); edges=payload.get("edges")
    if not isinstance(nodes,dict) or not nodes or not isinstance(edges,list) or not edges:
        raise ValueError("dependency graph nodes/edges are missing")
    if not isinstance(test_id,str) or not test_id.strip() or not isinstance(decision_id,str) or not decision_id.strip():
        raise ValueError("dependency test/decision identity is invalid")
    if not _is_git_sha1(decision_blob_sha):
        raise ValueError("dependency decision-record blob SHA is invalid")
    for node_id,node in nodes.items():
        if not isinstance(node_id,str) or not node_id.strip() or not isinstance(node,dict):
            raise ValueError("dependency node binding must have a non-empty string ID and object value")
        if not isinstance(node.get("source_id"),str) or not node["source_id"].strip() or not _is_git_sha1(node.get("source_blob_sha")):
            raise ValueError("dependency node source identity/revision is invalid")
    required=("id","source_node","target_node","relation_type","dependency_class","strict_prerequisite","owner","version","rationale","source_locator","exit_condition","test_id","decision_record_ref","decision_record_blob_sha","source_revision","target_revision")
    string_fields=("id","source_node","target_node","relation_type","dependency_class","owner","version","rationale","source_locator","exit_condition","test_id","decision_record_ref")
    relation_types={"GOVERNS","DERIVES_FROM","REFINES","CONSTRAINS","IMPLEMENTS","VERIFIES","INTERFACES_WITH","SUPERSEDES","CONFLICTS_WITH","INFORMS"}
    dependency_classes={"HARD_PREREQUISITE","API_OR_DATA_CONTRACT","RUNTIME_DEPENDENCY","INTEGRATION_DEPENDENCY","VERIFICATION_DEPENDENCY","OPTIONAL_RELATIONSHIP"}
    ids=set()
    for edge in edges:
        if not isinstance(edge,dict):
            raise ValueError("dependency edge must be an object")
        missing=[field for field in required if field not in edge or edge[field] is None or edge[field]=="" or edge[field]=={}]
        if missing:
            raise ValueError("dependency edge missing edge-level metadata: "+", ".join(missing))
        for field in string_fields:
            if not isinstance(edge[field],str) or not edge[field].strip():
                raise ValueError("dependency edge "+field+" must be a non-empty string")
        if edge["id"] in ids:
            raise ValueError("duplicate dependency edge ID")
        ids.add(edge["id"])
        if edge["test_id"]!=test_id:
            raise ValueError("dependency edge test_id mismatch")
        if edge["decision_record_ref"]!=decision_id or edge["decision_record_blob_sha"]!=decision_blob_sha:
            raise ValueError("dependency edge decision-record binding mismatch")
        if not _is_git_sha1(edge["decision_record_blob_sha"]):
            raise ValueError("dependency edge decision-record blob SHA is invalid")
        if edge["relation_type"] not in relation_types:
            raise ValueError("dependency edge relation_type is not a registered NCGS relation")
        if edge["dependency_class"] not in dependency_classes:
            raise ValueError("dependency edge dependency_class is not a registered NCGS class")
        if not isinstance(edge["strict_prerequisite"],bool):
            raise ValueError("dependency edge strict_prerequisite must be boolean")
        if edge["source_node"] not in nodes or edge["target_node"] not in nodes:
            raise ValueError("dependency edge references an unknown endpoint")
        for endpoint in ("source","target"):
            node=nodes[edge[endpoint+"_node"]]
            revision=edge[endpoint+"_revision"]
            if not isinstance(revision,dict):
                raise ValueError("dependency edge "+endpoint+" revision must be an object")
            expected={"source_id":node["source_id"],"source_blob_sha":node["source_blob_sha"]}
            if revision!=expected:
                raise ValueError("dependency edge "+endpoint+" revision does not match its node binding")
        if edge["owner"]!="repository-owner:2nw8m4zf5y-jpg":
            raise ValueError("dependency edge owner identity is not source-authorized")

def validate_dep03_source_edge_provenance(edges, provenance, decision_id, decision_blob_sha):
    expected=[
        {"original_source_node":"A","original_target_node":"B","original_relation_type":"CONSTRAINS","original_dependency_class":"HARD_PREREQUISITE","original_strict_prerequisite":True,"mapped_relation":"CONSTRAINS / HARD_PREREQUISITE","strict_prerequisite":True,"mapped_edge_id":"DEP-03-A-TO-B-STRICT","decision_record_ref":decision_id,"decision_record_blob_sha":decision_blob_sha},
        {"original_source_node":"B","original_target_node":"A","original_relation_type":"INFORMS","original_dependency_class":"OPTIONAL_RELATIONSHIP","original_strict_prerequisite":False,"mapped_relation":"INFORMS / OPTIONAL_RELATIONSHIP","strict_prerequisite":False,"mapped_edge_id":"DEP-03-B-TO-A-INFORMS-OPTIONAL","decision_record_ref":decision_id,"decision_record_blob_sha":decision_blob_sha}
    ]
    if not isinstance(provenance,list) or len(provenance)!=2:
        raise ValueError("DEP-03 provenance must contain exactly both original directed edges")
    if not isinstance(edges,list) or len(edges)!=2 or not all(isinstance(edge,dict) for edge in edges):
        raise ValueError("DEP-03 executable graph must contain exactly two edge objects")
    edge_ids=[edge.get("id") for edge in edges]
    if not all(isinstance(edge_id,str) and edge_id for edge_id in edge_ids) or len(set(edge_ids))!=2:
        raise ValueError("DEP-03 edge IDs must be unique non-empty strings")
    if not all(isinstance(item,dict) for item in provenance):
        raise ValueError("DEP-03 provenance records must be objects")
    directions=[(item.get("original_source_node"),item.get("original_target_node")) for item in provenance]
    if len(set(directions))!=2:
        raise ValueError("DEP-03 provenance directions are missing or duplicated")
    by_original={direction:item for direction,item in zip(directions,provenance)}
    by_id={edge["id"]:edge for edge in edges}
    for wanted in expected:
        direction=(wanted["original_source_node"],wanted["original_target_node"])
        actual=by_original.get(direction)
        if actual is None:
            raise ValueError("DEP-03 original source direction is not preserved")
        if set(actual)!=set(wanted):
            raise ValueError("DEP-03 provenance record has missing or unexpected fields")
        for field,value in wanted.items():
            if actual.get(field)!=value:
                raise ValueError("DEP-03 provenance mismatch for "+field)
        edge=by_id.get(actual["mapped_edge_id"])
        if edge is None:
            raise ValueError("DEP-03 provenance maps to an unknown executable edge")
        if (edge.get("source_node"),edge.get("target_node"))!=direction:
            raise ValueError("DEP-03 provenance mapping points to the wrong edge direction")
        relation=edge.get("relation_type")+" / "+edge.get("dependency_class")
        if relation!=wanted["mapped_relation"] or edge.get("strict_prerequisite") is not wanted["strict_prerequisite"]:
            raise ValueError("DEP-03 provenance semantics disagree with the mapped executable edge")
        if edge.get("decision_record_ref")!=decision_id or edge.get("decision_record_blob_sha")!=decision_blob_sha:
            raise ValueError("DEP-03 mapped edge decision-record binding mismatch")

def _persist_and_readback_stage_output(store, stage_name, content, expected_sha256, corrupt_readback=False):
    path=store/(stage_name+".json")
    encoded=canonical(content)
    if hashlib.sha256(encoded).hexdigest()!=expected_sha256: return None
    try:
        path.write_bytes(encoded)
        if corrupt_readback: path.write_bytes(b'{"tampered":true}')
        if not path.is_file(): return None
        readback=path.read_bytes()
        if hashlib.sha256(readback).hexdigest()!=expected_sha256: return None
        return json.loads(readback.decode("utf-8"))
    except (OSError,ValueError,UnicodeDecodeError):
        return None

def evaluate_dep02_stage_sequence(events, node_bindings):
    """Run A0 -> B -> A1 with actual temporary-file writes and digest-checked read-back."""
    with tempfile.TemporaryDirectory(prefix="ncves-dep02-stage-") as temporary:
        store=Path(temporary)
        order=["A0","B","A1"]
        state={}; results=[]
        for index,event in enumerate(events):
            stage=event.get("stage")
            expected=order[index] if index<len(order) else None
            if stage!=expected:
                if stage in order[index+1:]: return {"decision":"BLOCKED","failed_stage":stage,"reason":"stage prerequisite has not completed"}
                if stage in order[:index] or expected is None: return {"decision":"FAIL","failed_stage":stage,"reason":"duplicate or out-of-order stage execution"}
                return {"decision":"FAIL","failed_stage":stage,"reason":"unknown DEP-02 stage"}
            if stage=="A0":
                node=node_bindings.get("A0",{})
                expected_blob=node.get("source_blob_sha");expected_source_id=node.get("source_id")
                if event.get("source_blob_sha")!=expected_blob or event.get("source_id")!=expected_source_id: return {"decision":"FAIL","failed_stage":stage,"reason":"A0 source identity/revision does not match the pinned node binding"}
                if event.get("source_identity_verified") is not True or event.get("minimum_interface_verified") is not True or event.get("evidence_persisted") is not True: return {"decision":"BLOCKED","failed_stage":stage,"reason":"A0 identity, minimum interface and persisted evidence are all required"}
                if event.get("canonical_source_mutation") is not False: return {"decision":"FAIL","failed_stage":stage,"reason":"A0 must not mutate canonical source"}
                output=event.get("output")
                if not isinstance(output,dict) or not event.get("output_id"): return {"decision":"BLOCKED","failed_stage":stage,"reason":"A0 baseline output identity and content are required"}
                digest=hashlib.sha256(canonical(output)).hexdigest()
                if event.get("output_sha256")!=digest: return {"decision":"FAIL","failed_stage":stage,"reason":"A0 output digest does not match its content"}
                if output.get("source_id")!=expected_source_id or output.get("source_blob_sha")!=expected_blob or output.get("minimum_interface_id")!="NCVES-DEP02-A0-MINIMUM-INTERFACE": return {"decision":"FAIL","failed_stage":stage,"reason":"A0 output does not bind the exact source and minimum interface"}
                readback=_persist_and_readback_stage_output(store,"A0",output,digest,event.get("simulate_readback_corruption") is True)
                if readback is None: return {"decision":"FAIL","failed_stage":stage,"reason":"A0 temporary evidence write/read-back or digest verification failed"}
                state["A0"]={"source_blob_sha":expected_blob,"source_id":expected_source_id,"output_id":event["output_id"],"output_sha256":digest,"output":readback}
                results.append({"stage":"A0","decision":"PASS","read_back_verified":True,"output_sha256":digest})
            elif stage=="B":
                a0_path=store/"A0.json"
                if not a0_path.is_file(): return {"decision":"BLOCKED","failed_stage":stage,"reason":"B requires persisted and readable A0 evidence"}
                a0_bytes=a0_path.read_bytes()
                if hashlib.sha256(a0_bytes).hexdigest()!=state["A0"]["output_sha256"]: return {"decision":"FAIL","failed_stage":stage,"reason":"A0 persisted evidence changed before B"}
                a0_readback=json.loads(a0_bytes.decode("utf-8"))
                if event.get("consumes_source_blob_sha")!=state["A0"]["source_blob_sha"] or event.get("consumes_a0_output_id")!=state["A0"]["output_id"] or event.get("consumes_a0_output_sha256")!=state["A0"]["output_sha256"]: return {"decision":"FAIL","failed_stage":stage,"reason":"B must consume the exact A0 source revision, output identity and output digest"}
                if event.get("canonical_source_mutation") is not False: return {"decision":"FAIL","failed_stage":stage,"reason":"B must not mutate canonical NCGS"}
                if event.get("completed") is not True or event.get("outputs_persisted") is not True: return {"decision":"BLOCKED","failed_stage":stage,"reason":"B completion and persisted outputs are required"}
                output=event.get("output")
                if not isinstance(output,dict) or not event.get("output_id"): return {"decision":"BLOCKED","failed_stage":stage,"reason":"B output identity and content are required"}
                digest=hashlib.sha256(canonical(output)).hexdigest()
                if event.get("output_sha256")!=digest: return {"decision":"FAIL","failed_stage":stage,"reason":"B output digest does not match its content"}
                if output.get("a0_output_id")!=state["A0"]["output_id"] or output.get("a0_output_sha256")!=state["A0"]["output_sha256"] or output.get("source_blob_sha")!=state["A0"]["source_blob_sha"] or output.get("research_scope")!="NON_NORMATIVE_SYNTHETIC" or output.get("outputs_recorded") is not True: return {"decision":"FAIL","failed_stage":stage,"reason":"B output does not retain exact A0 provenance and non-normative output record"}
                readback=_persist_and_readback_stage_output(store,"B",output,digest,event.get("simulate_readback_corruption") is True)
                if readback is None: return {"decision":"FAIL","failed_stage":stage,"reason":"B temporary evidence write/read-back or digest verification failed"}
                state["B"]={"output_id":event["output_id"],"output_sha256":digest,"output":readback}
                results.append({"stage":"B","decision":"PASS","read_back_verified":True,"output_sha256":digest})
            elif stage=="A1":
                b_path=store/"B.json"
                if not b_path.is_file(): return {"decision":"BLOCKED","failed_stage":stage,"reason":"A1 requires persisted and readable B evidence"}
                b_bytes=b_path.read_bytes()
                if hashlib.sha256(b_bytes).hexdigest()!=state["B"]["output_sha256"]: return {"decision":"FAIL","failed_stage":stage,"reason":"B persisted evidence changed before A1"}
                if event.get("consumes_b_output_id")!=state["B"]["output_id"] or event.get("consumes_b_output_sha256")!=state["B"]["output_sha256"]: return {"decision":"FAIL","failed_stage":stage,"reason":"A1 must consume the exact persisted B output"}
                if event.get("canonical_source_mutation") is not False: return {"decision":"FAIL","failed_stage":stage,"reason":"A1 must not mutate canonical NCGS"}
                if event.get("reconciled") is not True or event.get("evidence_persisted") is not True: return {"decision":"BLOCKED","failed_stage":stage,"reason":"A1 reconciliation and evidence read-back are required"}
                reconciliation=event.get("reconciliation")
                if not isinstance(reconciliation,dict) or reconciliation.get("b_output_sha256")!=state["B"]["output_sha256"] or reconciliation.get("source_blob_sha")!=state["A0"]["source_blob_sha"] or reconciliation.get("reconciled") is not True or reconciliation.get("canonical_source_mutation") is not False: return {"decision":"FAIL","failed_stage":stage,"reason":"A1 reconciliation does not bind exact B output and A0 baseline"}
                digest=hashlib.sha256(canonical(reconciliation)).hexdigest()
                if event.get("reconciliation_sha256")!=digest: return {"decision":"FAIL","failed_stage":stage,"reason":"A1 reconciliation digest does not match its content"}
                readback=_persist_and_readback_stage_output(store,"A1",reconciliation,digest,event.get("simulate_readback_corruption") is True)
                if readback is None: return {"decision":"FAIL","failed_stage":stage,"reason":"A1 temporary evidence write/read-back or digest verification failed"}
                results.append({"stage":"A1","decision":"PASS","read_back_verified":True,"reconciliation_sha256":digest})
        if len(events)<3 or len(events)!=3 or len(results)!=3: return {"decision":"BLOCKED","failed_stage":"A1","reason":"complete A0 -> B -> A1 sequence is required"}
        return {"decision":"PASS","stage_results":results,"completed_order":order,"temporary_store_readback":"VERIFIED"}

DEP02_STAGE_EXPECTED_DECISIONS={
    "valid-a0-b-a1":"PASS",
    "b-before-a0":"BLOCKED",
    "a1-before-b":"BLOCKED",
    "a0-identity-missing":"BLOCKED",
    "b-wrong-a0-revision":"FAIL",
    "b-output-not-persisted":"BLOCKED",
    "a1-output-missing":"BLOCKED",
    "a1-wrong-b-output":"FAIL",
    "a1-canonical-mutation":"FAIL",
    "b-canonical-mutation":"FAIL",
    "repeated-b-stage":"FAIL",
    "repeated-a1-stage":"FAIL",
    "a0-output-digest-mismatch":"FAIL",
    "b-output-digest-mismatch":"FAIL",
    "a1-reconciliation-digest-mismatch":"FAIL",
    "a1-reconciliation-evidence-missing":"BLOCKED",
    "a0-readback-corruption":"FAIL",
    "b-readback-corruption":"FAIL",
    "a1-readback-corruption":"FAIL"
}

def validate_dep02_stage_scenarios(scenarios):
    if not isinstance(scenarios,list) or len(scenarios)!=len(DEP02_STAGE_EXPECTED_DECISIONS):
        raise ValueError("DEP-02 must contain the complete frozen 19-case stage-transition set")
    by_id={item.get("case_id"):item for item in scenarios if isinstance(item,dict)}
    if len(by_id)!=len(scenarios) or set(by_id)!=set(DEP02_STAGE_EXPECTED_DECISIONS):
        raise ValueError("DEP-02 stage-transition case IDs are missing, duplicated or unexpected")
    for case_id,expected in DEP02_STAGE_EXPECTED_DECISIONS.items():
        item=by_id[case_id]
        if item.get("expected_decision")!=expected or not isinstance(item.get("events"),list):
            raise ValueError("DEP-02 stage-transition expected decision/events mismatch: "+case_id)
    return True

def observe_remaining(record:dict[str,Any],fixture:dict[str,Any])->dict[str,Any]:
    p=fixture.get("payload",{});family=p.get("family")
    if fixture.get("test_id")!=record.get("test_id"):raise ValueError("fixture/test ID mismatch")
    if p.get("register_blob_sha")!="d741c5604ab8c32c03fa821eda8a22b6624bafe9":raise ValueError("register blob mismatch")
    pins=verify_source_pins(p)
    base={"observation_type":"SOURCE_GROUNDED_CONTROL_OR_ENGINE_OBSERVATION","test_id":record["test_id"],"family":family,"source_blob_shas_verified":pins,"semantic_verdict":"NOT_ISSUED","independent_verification":"PENDING_INDEPENDENT_AUDITOR","oracle_result":None}
    if family in {"PHASE","GATE"}:
        spec=p["spec_section"]
        if not spec.get("text") or spec.get("source_blob_sha")!=pins["SRC-NCVES-PHASE-GATE-SPEC-v0.2"]:raise ValueError("phase/Gate specification pin mismatch")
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
            cross=json.loads((ROADMAP/"NCVES_REV03_AC_ENGINE_TEST_CROSSWALK_v0.2.json").read_text(encoding="utf-8"))
            mappings=[x for x in cross["mappings"] if x["test_id"]==record["test_id"]]
            if len(mappings)!=1 or canonical(mappings[0]["method_selectors"])!=canonical(selectors):raise ValueError("AC crosswalk mapping mismatch")
            for path,sha in {**cross["test_modules"],**cross["engine_modules"]}.items():
                if git_blob_sha((REPO_ROOT/path).read_bytes())!=sha:raise ValueError(f"mapped engine/test source changed: {path}")
            results=[run_method(x) for x in selectors]
            if not all(x["assertions_passed"] and x["tests_run"]==1 for x in results):raise AssertionError(f"{record['test_id']} mapped engine method failed")
            return {**base,"scope":"ONE_EXISTING_ENGINE_REGRESSION_METHOD_REPLAY_NOT_FULL_AC_ACCEPTANCE","exact_ncgs_ac_line":line,"method_results":results,"mapping_review":"PENDING_INDEPENDENT_AUDITOR"}
        blocker=p.get("blocked_precondition",{})
        if not blocker.get("reason"):raise ValueError("AC fixture lacks source-grounded blocked precondition")
        owner_text=(REPO_ROOT/"ncves/roadmap-rev02/NCVES_OWNER_DECISIONS_2026-12-17_v0.1.md").read_text(encoding="utf-8")
        decision_id=blocker.get("owner_decision_id")
        if decision_id=="ODR-NCVES-002" and "keep normative readiness blocked until the ordinary sequence is established" not in owner_text.lower():raise ValueError("AC-018 ODR-002 owner decision text missing")
        if decision_id=="ODR-NCVES-004" and "No other contract is selected." not in owner_text:raise ValueError("AC-022 ODR-004 pilot boundary missing")
        return {**base,"scope":"OWNER_DECISION_BOUNDARY_OBSERVATION_NOT_ACCEPTANCE","exact_ncgs_ac_line":line,"current_decision":"BLOCKED","blocked_reason":blocker["reason"],"authority_required":blocker.get("authority_required"),"owner_decision_id":decision_id,"owner_decision_record_verified":True}
    if family=="FINDING":
        excerpt=p.get("roadmap_finding_excerpt")
        if excerpt and excerpt not in (REPO_ROOT/"ncves/roadmap-rev03/sources/SRC-NCVES-REV03.md").read_text(encoding="utf-8"):raise ValueError("finding source excerpt mismatch")
        from ncves.engine.lifecycle import check_finding_transition
        eng_aud=check_finding_transition("TESTED","INDEPENDENTLY_VERIFIED","ENGINEERING",["synthetic-evidence"])
        eng_owner=check_finding_transition("OWNER_DECISION_REQUIRED","OWNER_ACCEPTED","ENGINEERING",["synthetic-evidence"])
        auditor=check_finding_transition("TESTED","INDEPENDENTLY_VERIFIED","AUDITOR",["synthetic-evidence"])
        if eng_aud[0] or eng_owner[0] or not auditor[0]:raise AssertionError("finding authority guard regression")
        return {**base,"scope":"FINDING_SOURCE_AND_LIFECYCLE_GUARD_ONLY_NOT_AUDITOR_DISPOSITION","roadmap_finding_excerpt":excerpt,"source_excerpt_status":p["source_excerpt_status"],"engineering_cannot_independently_verify":not eng_aud[0],"engineering_cannot_accept_for_owner":not eng_owner[0],"auditor_evidence_transition_guard":auditor[0],"closure":"NOT_CLOSED_PENDING_AUDITOR"}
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
        return {**base,"scope":"OWNER_ACCEPTED_SYNTHETIC_DEPENDENCY_SCENARIO_PENDING_INDEPENDENT_AUDITOR","graph_nodes":nodes,"scc":cycle,"node_bindings":p["node_bindings"],"edges_preserved":edges,"source_edge_provenance":p.get("source_edge_provenance"),"stage_plan":p.get("stage_plan"),"owner_decision_refs":p["owner_decision_refs"],"owner_decision_record_blob_sha":p["owner_decision_record_blob_sha"],"edge_mapping_review":"PENDING_INDEPENDENT_AUDITOR","dependency_result":result}
    raise ValueError(f"unsupported fixture family: {family}")

_observe_remaining_before_dep_audit_guards=observe_remaining
def observe_remaining(record, fixture):
    observation=_observe_remaining_before_dep_audit_guards(record,fixture)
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
