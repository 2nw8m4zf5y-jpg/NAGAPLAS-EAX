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

def validate_dependency_edge_metadata(test_id, payload, decision_id, decision_blob_sha):
    nodes=payload.get("node_bindings"); edges=payload.get("edges")
    if not isinstance(nodes,dict) or not isinstance(edges,list) or not edges: raise ValueError("dependency graph nodes/edges are missing")
    required=("id","source_node","target_node","relation_type","dependency_class","strict_prerequisite","owner","version","rationale","source_locator","exit_condition","test_id","decision_record_ref","decision_record_blob_sha","source_revision","target_revision")
    ids=set()
    for edge in edges:
        if not isinstance(edge,dict): raise ValueError("dependency edge must be an object")
        missing=[field for field in required if field not in edge or edge[field] in (None,"",{})]
        if missing: raise ValueError("dependency edge missing edge-level metadata: "+", ".join(missing))
        if edge["id"] in ids: raise ValueError("duplicate dependency edge ID")
        ids.add(edge["id"])
        if edge["test_id"]!=test_id: raise ValueError("dependency edge test_id mismatch")
        if edge["decision_record_ref"]!=decision_id or edge["decision_record_blob_sha"]!=decision_blob_sha: raise ValueError("dependency edge decision-record binding mismatch")
        if edge["source_node"] not in nodes or edge["target_node"] not in nodes: raise ValueError("dependency edge references an unknown endpoint")
        for endpoint in ("source","target"):
            node=nodes[edge[endpoint+"_node"]]; revision=edge[endpoint+"_revision"]
            expected={"source_id":node.get("source_id"),"source_blob_sha":node.get("source_blob_sha")}
            if not all(expected.values()) or revision!=expected: raise ValueError("dependency edge "+endpoint+" revision does not match its node binding")
        if not isinstance(edge["strict_prerequisite"],bool): raise ValueError("dependency edge strict_prerequisite must be boolean")
        if edge["owner"]!="repository-owner:2nw8m4zf5y-jpg": raise ValueError("dependency edge owner identity is not source-authorized")
        if not all(isinstance(edge[field],str) and edge[field].strip() for field in ("id","relation_type","dependency_class","owner","version","rationale","source_locator","exit_condition")): raise ValueError("dependency edge metadata contains an empty/non-string required value")

def validate_dep03_source_edge_provenance(edges, provenance):
    expected=[
        {"original_source_node":"A","original_target_node":"B","mapped_relation":"CONSTRAINS / HARD_PREREQUISITE","strict_prerequisite":True,"mapped_edge_id":"DEP-03-A-TO-B-STRICT"},
        {"original_source_node":"B","original_target_node":"A","mapped_relation":"INFORMS / OPTIONAL_RELATIONSHIP","strict_prerequisite":False,"mapped_edge_id":"DEP-03-B-TO-A-INFORMS-OPTIONAL"}
    ]
    if not isinstance(provenance,list) or len(provenance)!=2: raise ValueError("DEP-03 provenance must contain exactly both original directed edges")
    if not isinstance(edges,list) or len(edges)!=2: raise ValueError("DEP-03 executable graph must contain exactly two edges")
    by_id={edge.get("id"):edge for edge in edges}
    if len(by_id)!=2: raise ValueError("DEP-03 edge IDs must be unique")
    by_original={(item.get("original_source_node"),item.get("original_target_node")):item for item in provenance if isinstance(item,dict)}
    if len(by_original)!=2: raise ValueError("DEP-03 provenance directions are missing or duplicated")
    for wanted in expected:
        actual=by_original.get((wanted["original_source_node"],wanted["original_target_node"]))
        if actual is None: raise ValueError("DEP-03 original source direction is not preserved")
        for field,value in wanted.items():
            if actual.get(field)!=value: raise ValueError("DEP-03 provenance mismatch for "+field)
        edge=by_id.get(actual["mapped_edge_id"])
        if edge is None: raise ValueError("DEP-03 provenance maps to an unknown executable edge")
        if (edge.get("source_node"),edge.get("target_node"))!=(wanted["original_source_node"],wanted["original_target_node"]): raise ValueError("DEP-03 provenance mapping points to the wrong edge direction")
        relation=edge.get("relation_type")+" / "+edge.get("dependency_class")
        if relation!=wanted["mapped_relation"] or edge.get("strict_prerequisite") is not wanted["strict_prerequisite"]: raise ValueError("DEP-03 provenance semantics disagree with the mapped executable edge")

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

_observe_remaining_before_dep_audit_guards=observe_remaining
def observe_remaining(record, fixture):
    observation=_observe_remaining_before_dep_audit_guards(record,fixture)
    if fixture.get("test_id") not in {"NCVES-RM-DEP-02","NCVES-RM-DEP-03"}: return observation
    payload=fixture["payload"]; decision=payload["explicit_owner_decision"]
    validate_dependency_edge_metadata(record["test_id"],payload,decision["decision_id"],decision["source_blob_sha"])
    stage_results=[]
    if record["test_id"]=="NCVES-RM-DEP-03": validate_dep03_source_edge_provenance(payload["edges"],payload.get("source_edge_provenance"))
    else:
        scenarios=payload.get("stage_transition_scenarios")
        if not isinstance(scenarios,list) or len(scenarios)<8: raise ValueError("DEP-02 stage transition scenarios are missing or incomplete")
        for scenario in scenarios:
            actual=evaluate_dep02_stage_sequence(scenario.get("events",[]),payload["node_bindings"])
            if actual.get("decision")!=scenario.get("expected_decision"): raise AssertionError("DEP-02 stage guard "+scenario.get("case_id","<unknown>")+" expected "+str(scenario.get("expected_decision"))+", got "+str(actual))
            stage_results.append({"case_id":scenario["case_id"],"expected_decision":scenario["expected_decision"],"actual":actual})
    return {**observation,"stage_execution_results":stage_results,"edge_metadata_validation":"PASS","dep03_provenance_validation":"PASS" if record["test_id"]=="NCVES-RM-DEP-03" else "NOT_APPLICABLE"}
