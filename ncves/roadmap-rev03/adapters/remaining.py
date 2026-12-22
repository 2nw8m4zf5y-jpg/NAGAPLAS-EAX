"""Source-grounded adapters for previously templated NCVES test families."""
from __future__ import annotations
import base64,hashlib,importlib.util,inspect,io,json,math,re,sys,tempfile,unittest
from dataclasses import asdict,is_dataclass
from enum import Enum
from functools import wraps
from pathlib import Path
from types import ModuleType
from typing import Any
ROADMAP=Path(__file__).resolve().parents[1];REPO_ROOT=ROADMAP.parents[1];CACHE={}
if str(REPO_ROOT) not in sys.path: sys.path.insert(0,str(REPO_ROOT))
from ncves.engine.phase_gate import evaluate_closure,evaluate_mission_closure
from ncves.engine.component_namespace import compare_versioned_component
from ncves.engine.governance_controls import evaluate_owner_decision,affected_dependants,evaluate_dependency_permission
from ncves.engine.dependency_graph import strongly_connected_components,validate_dependency_edge_metadata as _validate_dependency_edge_metadata
from ncves.engine.ncgs_requirement_analysis import evaluate_blocked_acceptance_boundary
def git_blob_sha(data:bytes)->str:return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()
def canonical(value:Any)->bytes:return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
def load_test_module(path:str):
    if path in CACHE:return CACHE[path]
    file=REPO_ROOT/path;name="ncves_remaining_probe_"+path.replace("/","_").replace(".py","")
    spec=importlib.util.spec_from_file_location(name,file)
    if spec is None or spec.loader is None:raise ImportError(f"cannot load test module {path}")
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);CACHE[path]=module;return module
def _safe_capture_text(value:str)->str:
    return value.encode("utf-8","backslashreplace").decode("utf-8")

def _contains_surrogate(value:str)->bool:
    return any(0xD800<=ord(character)<=0xDFFF for character in value)

def _capture_value(value:Any,depth:int=0,key:str|None=None)->Any:
    lowered=key.lower() if key is not None else ""
    sensitive=(lowered in {"private_key","secret","password","token","api_key","authorization","authorization_header","credential"}
               or lowered.endswith(("_private_key","_secret","_password","_token","_api_key","_authorization_header","_credential")))
    if value is None or isinstance(value,(bool,int)):
        raw=repr(value).encode("utf-8")
        if sensitive:return {"$redacted":True,"sha256":hashlib.sha256(raw).hexdigest(),"length":len(raw)}
        return value
    if isinstance(value,str):
        raw=value.encode("utf-8","surrogatepass")
        safe=_safe_capture_text(value)
        if sensitive:return {"$redacted":True,"sha256":hashlib.sha256(raw).hexdigest(),"length":len(raw)}
        return safe
    if isinstance(value,float):
        return value if math.isfinite(value) else repr(value)
    if isinstance(value,bytes):
        return {"$bytes_base64":base64.b64encode(value).decode("ascii"),"sha256":hashlib.sha256(value).hexdigest(),"length":len(value)} if not sensitive else {"$redacted":True,"sha256":hashlib.sha256(value).hexdigest(),"length":len(value)}
    if depth>=8:return {"$truncated":True,"type":type(value).__name__}
    if isinstance(value,Path):return _safe_capture_text(str(value))
    if isinstance(value,Enum):return _capture_value(value.value,depth+1,key)
    if is_dataclass(value):return _capture_value(asdict(value),depth+1,key)
    if isinstance(value,dict):
        items=list(value.items())[:500]
        if any(_contains_surrogate(str(k)) for k,_ in items):
            result={"$mapping_entries":[[_capture_value(k,depth+1),_capture_value(v,depth+1,_safe_capture_text(str(k)))] for k,v in items]}
        else:
            result={_safe_capture_text(str(k)):_capture_value(v,depth+1,_safe_capture_text(str(k))) for k,v in items}
        if len(value)>len(items):result["$truncated_items"]=len(value)-len(items)
        return result
    if isinstance(value,(list,tuple,set,frozenset)):
        values=list(value)
        if isinstance(value,(set,frozenset)):values=sorted(values,key=repr)
        result=[_capture_value(v,depth+1) for v in values[:500]]
        if len(values)>500:result.append({"$truncated_items":len(values)-500})
        return result
    if isinstance(value,ModuleType):return {"$module":value.__name__}
    iso=getattr(value,"isoformat",None)
    if callable(iso):
        try:return _safe_capture_text(str(iso()))
        except Exception:pass
    raw=_safe_capture_text(repr(value))
    return {"$type":f"{type(value).__module__}.{type(value).__qualname__}","$repr":raw[:1000]}


def _install_sut_call_capture(test_module:ModuleType)->tuple[list[dict[str,Any]],list[tuple[Any,str,Any]]]:
    captured:list[dict[str,Any]]=[]
    restorers:list[tuple[Any,str,Any]]=[]
    counter=[0]
    def wrap(owner:Any,attribute:str,function:Any)->None:
        if not inspect.isfunction(function) or not getattr(function,"__module__","").startswith("ncves.engine."):
            return
        if getattr(function,"__ncves_capture_wrapper__",False):
            return
        @wraps(function)
        def captured_call(*args:Any,**kwargs:Any)->Any:
            index=counter[0];counter[0]+=1
            try:
                bound=inspect.signature(function).bind_partial(*args,**kwargs)
                arguments={name:_capture_value(value,key=name) for name,value in bound.arguments.items()}
            except (TypeError,ValueError):
                arguments={"positional":_capture_value(args),"keyword":_capture_value(kwargs)}
            event={"call_index":index,"module":function.__module__,"function":function.__qualname__,
                   "arguments":arguments}
            if not any(name not in {"self","cls"} for name in arguments):
                for receiver_name in ("self","cls"):
                    receiver=arguments.get(receiver_name)
                    receiver_state=getattr(receiver,"__dict__",None) if receiver is not None else None
                    if isinstance(receiver_state,dict):
                        event["receiver_state"]=_capture_value(receiver_state,key="receiver_state")
                defaults=function.__defaults__
                kwdefaults=function.__kwdefaults__
                event["function_defaults"]=_capture_value(defaults) if defaults else None
                event["function_keyword_defaults"]=_capture_value(kwdefaults) if kwdefaults else None
                global_inputs={}
                for global_name in function.__code__.co_names:
                    if global_name not in function.__globals__ or global_name in global_inputs:
                        continue
                    global_value=function.__globals__[global_name]
                    if isinstance(global_value,(str,int,float,bool,bytes,dict,list,tuple,set,frozenset,Path)) or is_dataclass(global_value):
                        global_inputs[global_name]=_capture_value(global_value,key=global_name)
                    if len(global_inputs)>=50:
                        break
                event["function_global_inputs"]=global_inputs
            try:
                result=function(*args,**kwargs)
                event["status"]="RETURNED"
                event["result"]=_capture_value(result)
                return result
            except Exception as exc:
                event["status"]="RAISED"
                message=str(exc).encode("utf-8")
                event["exception_type"]=type(exc).__name__
                event["exception_message_sha256"]=hashlib.sha256(message).hexdigest()
                event["exception_message_length"]=len(message)
                raise
            finally:
                captured.append(event)
        setattr(captured_call,"__ncves_capture_wrapper__",True)
        restorers.append((owner,attribute,function))
        setattr(owner,attribute,captured_call)

    # Patch engine-module globals first so nested engine calls are observed.
    for module_name,module in list(sys.modules.items()):
        if not module_name.startswith("ncves.engine.") or not isinstance(module,ModuleType):
            continue
        for attribute,function in list(vars(module).items()):
            if inspect.isfunction(function) and function.__module__.startswith("ncves.engine."):
                wrap(module,attribute,function)
    # Patch functions imported directly into the test module namespace.
    for attribute,function in list(vars(test_module).items()):
        wrap(test_module,attribute,function)
    return captured,restorers


def run_method(selector:dict[str,Any])->dict[str,Any]:
    module=load_test_module(selector["module_path"]);cls=getattr(module,selector["class_name"],None)
    if cls is None or not callable(getattr(cls,selector["method_name"],None)):raise ValueError(f"missing mapped test method {selector}")
    captured,restorers=_install_sut_call_capture(module)
    stream=io.StringIO()
    try:
        result=unittest.TextTestRunner(stream=stream,verbosity=0).run(unittest.TestSuite([cls(selector["method_name"])]))
    finally:
        for owner,attribute,original in reversed(restorers):
            setattr(owner,attribute,original)
    captured.sort(key=lambda item:item["call_index"])
    skipped=getattr(result,"skipped",[])
    expected_failures=getattr(result,"expectedFailures",[])
    unexpected_successes=getattr(result,"unexpectedSuccesses",[])
    strict_success=(result.testsRun==1 and result.wasSuccessful() and not skipped and not expected_failures and not unexpected_successes)
    return {"module_path":selector["module_path"],"class_name":selector["class_name"],"method_name":selector["method_name"],
            "tests_run":result.testsRun,"failures":len(result.failures),"errors":len(result.errors),"skipped":len(skipped),
            "expected_failures":len(expected_failures),"unexpected_successes":len(unexpected_successes),
            "assertions_passed":strict_success,"sut_call_capture_schema_version":1,
            "sut_call_count":len(captured),"sut_call_capture_status":"CAPTURED" if captured else "NO_ENGINE_FUNCTION_CALLS_CAPTURED",
            "sut_call_observations":captured,"output":stream.getvalue()}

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
    """Compatibility export; all dependency families use the engine-owned validator."""
    return _validate_dependency_edge_metadata(test_id, payload, decision_id, decision_blob_sha)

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


DEP03_STAGE_EXPECTED_DECISIONS={
    "valid-a-b":"PASS",
    "a-only-no-context":"PASS",
    "b-before-a":"BLOCKED",
    "a-source-identity-missing":"BLOCKED",
    "a-source-revision-mismatch":"FAIL",
    "b-wrong-a-output":"FAIL",
    "b-context-not-informational":"FAIL",
    "b-attempts-authority-change":"FAIL",
    "b-output-not-persisted":"BLOCKED",
    "a-output-readback-corruption":"FAIL",
    "b-output-readback-corruption":"FAIL",
    "repeated-a-stage":"FAIL",
    "repeated-b-stage":"FAIL",
    "a-output-digest-mismatch":"FAIL",
    "b-source-identity-missing":"BLOCKED",
    "b-source-revision-mismatch":"FAIL"
}

def validate_dep03_stage_scenarios(scenarios):
    if not isinstance(scenarios,list) or len(scenarios)!=len(DEP03_STAGE_EXPECTED_DECISIONS):
        raise ValueError("DEP-03 must contain the complete 16-case A -> B optional-context stage set")
    by_id={item.get("case_id"):item for item in scenarios if isinstance(item,dict)}
    if len(by_id)!=len(scenarios) or set(by_id)!=set(DEP03_STAGE_EXPECTED_DECISIONS):
        raise ValueError("DEP-03 stage-transition case IDs are missing, duplicated or unexpected")
    for case_id,expected in DEP03_STAGE_EXPECTED_DECISIONS.items():
        item=by_id[case_id]
        if item.get("expected_decision")!=expected or not isinstance(item.get("events"),list):
            raise ValueError("DEP-03 stage-transition expected decision/events mismatch: "+case_id)
    return True

def evaluate_dep03_stage_sequence(events,node_bindings):
    """Execute A prerequisite then optional B context with real temporary-file write/read-back."""
    if not isinstance(events,list):
        return {"decision":"FAIL","reason":"DEP-03 stage events must be a list"}
    with tempfile.TemporaryDirectory(prefix="ncves-dep03-stage-") as temporary:
        store=Path(temporary)
        order=["A","B"]
        state={}
        results=[]
        for index,event in enumerate(events):
            if not isinstance(event,dict):
                return {"decision":"FAIL","reason":"DEP-03 stage event must be an object"}
            stage=event.get("stage")
            expected=order[index] if index<len(order) else None
            if stage!=expected:
                if stage=="B" and "A" not in state:
                    return {"decision":"BLOCKED","failed_stage":"B","reason":"B requires the strict A -> B prerequisite"}
                if stage in order[:index] or expected is None:
                    return {"decision":"FAIL","failed_stage":stage,"reason":"duplicate or out-of-order DEP-03 stage"}
                return {"decision":"FAIL","failed_stage":stage,"reason":"unknown DEP-03 stage"}

            binding = node_bindings.get(stage) if isinstance(node_bindings, dict) else None
            if (
                not isinstance(binding, dict)
                or not isinstance(binding.get("source_id"), str)
                or not binding["source_id"].strip()
                or not _is_git_sha1(binding.get("source_blob_sha"))
            ):
                return {
                    "decision": "BLOCKED",
                    "failed_stage": stage,
                    "reason": "exact stage source binding is missing or malformed",
                }
            if event.get("source_id") != binding["source_id"] or event.get("source_blob_sha") != binding["source_blob_sha"]:
                return {"decision":"FAIL","failed_stage":stage,"reason":"stage source identity/revision differs from the exact node binding"}

            if stage=="A":
                if event.get("source_identity_verified") is not True or event.get("evidence_persisted") is not True:
                    return {"decision":"BLOCKED","failed_stage":"A","reason":"A source identity and persisted evidence are required"}
                if event.get("canonical_source_mutation") is not False:
                    return {"decision":"FAIL","failed_stage":"A","reason":"A must not mutate canonical source"}
                output=event.get("output")
                if not isinstance(output,dict) or not event.get("output_id"):
                    return {"decision":"BLOCKED","failed_stage":"A","reason":"A baseline output identity and content are required"}
                digest=hashlib.sha256(canonical(output)).hexdigest()
                if event.get("output_sha256")!=digest:
                    return {"decision":"FAIL","failed_stage":"A","reason":"A output digest does not match its content"}
                if output.get("source_id")!=binding.get("source_id") or output.get("source_blob_sha")!=binding.get("source_blob_sha") or output.get("canonical_source_mutation") is not False:
                    return {"decision":"FAIL","failed_stage":"A","reason":"A output does not bind the exact immutable source baseline"}
                readback=_persist_and_readback_stage_output(store,"A",output,digest,event.get("simulate_readback_corruption") is True)
                if readback is None:
                    return {"decision":"FAIL","failed_stage":"A","reason":"A temporary evidence write/read-back or digest verification failed"}
                state["A"]={"source_id":binding["source_id"],"source_blob_sha":binding["source_blob_sha"],"output_id":event["output_id"],"output_sha256":digest}
                results.append({"stage":"A","decision":"PASS","read_back_verified":True,"output_sha256":digest})

            elif stage=="B":
                if "A" not in state:
                    return {"decision":"BLOCKED","failed_stage":"B","reason":"B requires persisted and readable A evidence"}
                a_path=store/"A.json"
                if not a_path.is_file():
                    return {"decision":"BLOCKED","failed_stage":"B","reason":"B requires persisted A baseline evidence"}
                a_bytes=a_path.read_bytes()
                if hashlib.sha256(a_bytes).hexdigest()!=state["A"]["output_sha256"]:
                    return {"decision":"FAIL","failed_stage":"B","reason":"A persisted evidence changed before B"}
                a_readback=json.loads(a_bytes.decode("utf-8"))
                if event.get("consumes_a_output_id")!=state["A"]["output_id"] or event.get("consumes_a_output_sha256")!=state["A"]["output_sha256"]:
                    return {"decision":"FAIL","failed_stage":"B","reason":"B must consume the exact A output identity and digest"}
                if event.get("source_identity_verified") is not True:
                    return {"decision":"BLOCKED","failed_stage":"B","reason":"B source identity must be verified before context use"}
                if event.get("completed") is not True or event.get("outputs_persisted") is not True:
                    return {"decision":"BLOCKED","failed_stage":"B","reason":"B completion and persisted context output are required"}
                if event.get("canonical_source_mutation") is not False or event.get("informational_only") is not True or event.get("changes_a_authority") is not False:
                    return {"decision":"FAIL","failed_stage":"B","reason":"B must remain optional INFORMS context and cannot alter A authority or canonical source"}
                output=event.get("output")
                if not isinstance(output,dict) or not event.get("output_id"):
                    return {"decision":"BLOCKED","failed_stage":"B","reason":"B context output identity and content are required"}
                if output.get("source_id")!=binding.get("source_id") or output.get("source_blob_sha")!=binding.get("source_blob_sha") or output.get("a_output_id")!=state["A"]["output_id"] or output.get("a_output_sha256")!=state["A"]["output_sha256"] or output.get("context_only") is not True or output.get("authority_change") is not False:
                    return {"decision":"FAIL","failed_stage":"B","reason":"B output is not bound to A and explicitly non-authoritative"}
                digest=hashlib.sha256(canonical(output)).hexdigest()
                if event.get("output_sha256")!=digest:
                    return {"decision":"FAIL","failed_stage":"B","reason":"B output digest does not match its content"}
                readback=_persist_and_readback_stage_output(store,"B",output,digest,event.get("simulate_readback_corruption") is True)
                if readback is None:
                    return {"decision":"FAIL","failed_stage":"B","reason":"B temporary evidence write/read-back or digest verification failed"}
                state["B"]={"output_id":event["output_id"],"output_sha256":digest,"context_only":True}
                results.append({"stage":"B","decision":"PASS","read_back_verified":True,"output_sha256":digest,"informational_only":True})

        if "A" not in state:
            return {"decision":"BLOCKED","failed_stage":"A","reason":"strict prerequisite stage A was not executed"}
        return {
            "decision":"PASS",
            "stage_results":results,
            "completed_order":[item["stage"] for item in results],
            "optional_context_status":"RECORDED" if "B" in state else "NOT_SUPPLIED_NON_BLOCKING",
            "a_remains_authoritative":True,
            "temporary_store_readback":"VERIFIED"
        }

def _observe_phase00_recovery(record:dict[str,Any],payload:dict[str,Any],pins:dict[str,str],execution_context:dict[str,Any]|None=None)->dict[str,Any]:
    snapshot=payload.get("phase_recovery_snapshot")
    if not isinstance(snapshot,dict) or snapshot.get("artifact_id")!="NCVES-RM-PHASE-00-SOURCE-RECOVERY-SNAPSHOT":
        raise ValueError("PH-00 source-recovery snapshot is missing or has the wrong identity")
    if payload.get("phase_recovery_snapshot_blob_sha")!=pins.get("phase00_snapshot"):
        raise ValueError("PH-00 source-recovery snapshot blob binding mismatch")
    snapshot_control=payload.get("control_pins",{}).get("phase00_snapshot",{})
    snapshot_raw=(REPO_ROOT/snapshot_control.get("path","")).read_bytes()
    if git_blob_sha(snapshot_raw)!=pins.get("phase00_snapshot") or json.loads(snapshot_raw.decode("utf-8"))!=snapshot:
        raise ValueError("PH-00 fixture snapshot differs from its pinned source artifact")
    baseline_pin=pins.get("baseline")
    if snapshot.get("source_baseline",{}).get("blob_sha")!=baseline_pin:
        raise ValueError("PH-00 source-baseline snapshot binding mismatch")
    baseline_path=payload.get("control_pins",{}).get("baseline",{}).get("path")
    baseline=json.loads((REPO_ROOT/baseline_path).read_text(encoding="utf-8"))
    baseline_records=baseline.get("source_records",{})
    records=snapshot.get("source_records")
    if not isinstance(records,list) or len(records)!=len(baseline_records):
        raise ValueError("PH-00 source-record inventory does not match the pinned source baseline")
    observed={item.get("id"):item for item in records if isinstance(item,dict)}
    if set(observed)!=set(baseline_records):
        raise ValueError("PH-00 source-record IDs differ from the pinned source baseline")
    for source_id,base_record in baseline_records.items():
        item=observed[source_id]
        if item.get("expected_blob_sha")!=base_record.get("blob_sha") or item.get("observed_blob_sha")!=base_record.get("blob_sha"):
            raise ValueError("PH-00 source blob read-back mismatch: "+source_id)
        if not _is_git_sha1(item.get("observed_commit_sha")) or not _is_git_sha1(item.get("observed_blob_sha")):
            raise ValueError("PH-00 source commit/blob identity is malformed: "+source_id)
        if item.get("retrieval_status") not in {"VERIFIED","VERIFIED_ON_OPEN_PR8_HEAD_NOT_DOCUMENTS_MAIN"}:
            raise ValueError("PH-00 source retrieval is not verified: "+source_id)
    prs=snapshot.get("pull_requests",[])
    if {pr.get("number") for pr in prs}!={8,162,163}:
        raise ValueError("PH-00 must capture exactly PR #8, #162 and #163")
    for pr in prs:
        if pr.get("base_matches") is not (pr.get("base_sha")==pr.get("live_base_sha")):
            raise ValueError("PH-00 pull-request base comparison is internally inconsistent")
        if pr.get("head_matches") is not (pr.get("head_sha")==pr.get("live_head_sha")):
            raise ValueError("PH-00 pull-request head comparison is internally inconsistent")
    if snapshot.get("source_set_reconciliation",{}).get("baseline_source_record_count")!=len(records):
        raise ValueError("PH-00 source-set reconciliation count mismatch")
    if snapshot.get("lifecycle_records",{}).get("status")!="UNKNOWN / NOT VERIFIED":
        raise ValueError("PH-00 missing lifecycle records must remain UNKNOWN")
    source_baseline={
        "baseline_identity":snapshot["source_baseline"],
        "source_records":records,
        "source_record_count":len(records),
        "retrieval_verified_count":sum(1 for item in records if item.get("retrieval_status") in {"VERIFIED","VERIFIED_ON_OPEN_PR8_HEAD_NOT_DOCUMENTS_MAIN"}),
        "approval_and_activation_non_claims":{"NCGS":"UNKNOWN / NOT VERIFIED","Mandate_v1":"PROPOSED / NOT APPROVED","Mandate_v2_2":"PROPOSED / NOT APPROVED"}
    }
    evidence_intake={
        "captured_at_utc":snapshot["captured_at_utc"],
        "capture_method":snapshot["capture_method"],
        "branch_observations":snapshot["branch_observations"],
        "pull_requests":snapshot["pull_requests"],
        "lifecycle_records":snapshot["lifecycle_records"]
    }
    recovery_log={
        "phase_id":"PH-00",
        "activities":["retrieve and blob-check baseline source records","inspect PR #8/#162/#163","compare live branch heads","search Documents main tree for lifecycle/metadata/event paths","preserve unresolved states as UNKNOWN or UNDERSPECIFIED"],
        "source_set_count":len(records),
        "spec_required_document_count":snapshot["source_set_reconciliation"]["spec_required_document_count"],
        "source_set_status":snapshot["source_set_reconciliation"]["status"]
    }
    drift_report={
        "findings":snapshot["drift_findings"],
        "source_set_reconciliation":snapshot["source_set_reconciliation"],
        "lifecycle_records":snapshot["lifecycle_records"],
        "phase_acceptance":snapshot["disposition"]["phase_acceptance"]
    }
    outputs={
        "source-baseline.json":source_baseline,
        "evidence-intake.json":evidence_intake,
        "recovery-log.json":recovery_log,
        "drift-report.json":drift_report
    }
    if not isinstance(execution_context,dict) or not execution_context.get("evidence_root") or not execution_context.get("execution_id"):
        raise ValueError("PH-00 requires runner-provided persistent evidence_root and execution_id")
    evidence_root=Path(execution_context["evidence_root"]).resolve()
    evidence_root.mkdir(parents=True,exist_ok=True)
    execution_key=hashlib.sha256(str(execution_context["execution_id"]).encode("utf-8")).hexdigest()[:16]
    artifact_root=evidence_root/"PH00"/execution_key
    if artifact_root.exists():
        raise FileExistsError("PH-00 execution evidence directory already exists; refusing to overwrite immutable evidence")
    artifact_root.mkdir(parents=True,exist_ok=False)

    def persist_artifact(relative:str,raw:bytes,kind:str)->dict[str,Any]:
        relative_path=Path(relative)
        if relative_path.is_absolute() or ".." in relative_path.parts:
            raise ValueError("PH-00 evidence artifact path is unsafe")
        target=(artifact_root/relative_path).resolve()
        if not target.is_relative_to(artifact_root.resolve()):
            raise ValueError("PH-00 evidence artifact path escapes its execution directory")
        target.parent.mkdir(parents=True,exist_ok=True)
        temporary=target.with_name(target.name+".tmp")
        temporary.write_bytes(raw)
        temporary.replace(target)
        readback=target.read_bytes()
        if readback!=raw:
            raise IOError("PH-00 persisted artifact read-back mismatch: "+relative)
        return {
            "kind":kind,
            "path":target.relative_to(evidence_root).as_posix(),
            "sha256":hashlib.sha256(readback).hexdigest(),
            "git_blob_sha":git_blob_sha(readback),
            "byte_count":len(readback)
        }

    spec_raw=(ROADMAP/"sources"/"SRC-NCVES-PHASE-GATE-SPEC-v0.2.md").read_bytes()
    if git_blob_sha(spec_raw)!=pins["SRC-NCVES-PHASE-GATE-SPEC-v0.2"]:
        raise ValueError("PH-00 phase specification changed after source-pin verification")
    spec_artifact=persist_artifact("phase-spec.md",spec_raw,"PINNED_PHASE_SPECIFICATION")
    output_bindings=[]
    output_hashes={}
    output_artifacts=[]
    for name,value in outputs.items():
        raw=canonical(value)+b"\n"
        relative="outputs/"+name
        artifact=persist_artifact(relative,raw,"PHASE_OUTPUT")
        output_hashes[name]=artifact["sha256"]
        output_bindings.append({"path":relative,"sha256":artifact["sha256"]})
        output_artifacts.append(artifact)

    def reader(relative:str)->bytes:
        relative_path=Path(relative)
        if relative_path.is_absolute() or ".." in relative_path.parts:
            raise ValueError("PH-00 closure evidence path is unsafe")
        target=(artifact_root/relative_path).resolve()
        if not target.is_relative_to(artifact_root.resolve()) or not target.is_file():
            raise FileNotFoundError("PH-00 closure evidence artifact is unavailable: "+relative)
        return target.read_bytes()

    closure_input={
        "scope":"PH-00",
        "source_binding":{
            "source_id":"SRC-NCVES-PHASE-GATE-SPEC-v0.2",
            "repository":"2nw8m4zf5y-jpg/NAGAPLAS-EAX",
            "path":"phase-spec.md",
            "commit_sha":"c8e2655b1bdcfde2eec54f4d8671d011a280a33c",
            "blob_sha":pins["SRC-NCVES-PHASE-GATE-SPEC-v0.2"],
            "scope":"PH-00"
        },
        "source_current":True,
        "outputs":output_bindings,
        "mandatory_tests":[{"test_id":record["test_id"],"status":"NOT_EXECUTED"}],
        "owner_decision_required":False,
        "independent_review_required":True,
        "closure_recorded":False
    }
    closure=evaluate_closure(closure_input,evidence_reader=reader)
    if closure.get("decision")!="BLOCKED":
        raise AssertionError("PH-00 must remain BLOCKED while its mandatory test is NOT EXECUTED and independent review is absent")
    pr162=next((x for x in snapshot["pull_requests"] if x.get("number")==162),None)
    blockers=[]
    if snapshot["source_set_reconciliation"]["status"]!="RECONCILED":
        blockers.append("SOURCE_SET_COUNT_UNDERSPECIFIED")
    if snapshot["lifecycle_records"]["status"]!="VERIFIED":
        blockers.append("LIFECYCLE_RECORDS_UNKNOWN")
    if pr162 and pr162.get("base_matches") is not True:
        blockers.append("PR162_BASE_SHA_DRIFT")
    blockers.extend(closure.get("blockers",[]))
    return {
        "case_decision":"PASS",
        "phase_acceptance":"BLOCKED",
        "scope":"PH-00_SOURCE_RECOVERY_AND_FAIL_CLOSED_CLOSURE_PROBE",
        "source_recovery_status":"EXECUTED_AT_CAPTURE_TIME",
        "captured_at_utc":snapshot["captured_at_utc"],
        "source_baseline":source_baseline,
        "evidence_intake":evidence_intake,
        "recovery_log":recovery_log,
        "drift_report":drift_report,
        "output_sha256":output_hashes,
        "output_artifacts":[spec_artifact,*output_artifacts],
        "evidence_persistence":"READ_BACK_VERIFIED",
        "phase_gate_closure_attempt":{"expected_decision":"BLOCKED","actual":closure,"assertion_passed":True},
        "blockers":sorted(set(blockers)),
        "semantic_verdict":"NOT_ISSUED",
        "independent_verification":"PENDING_INDEPENDENT_AUDITOR",
        "oracle_result":None,
        "non_claims":["This is a point-in-time source recovery capture, not a live subscription to external repositories.","A successful fail-closed probe does not mean PH-00 acceptance is PASS.","No contract approval, lifecycle activation or independent Auditor verdict is inferred."]
    }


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
            cross=json.loads((ROADMAP/"NCVES_REV03_AC_ENGINE_TEST_CROSSWALK_v0.8.json").read_text(encoding="utf-8"))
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
        return {**base,"execution_class":"SUT_EXECUTED","scope":"OWNER_ACCEPTED_SYNTHETIC_DEPENDENCY_SCENARIO_PENDING_INDEPENDENT_AUDITOR","graph_nodes":nodes,"scc":cycle,"node_bindings":p["node_bindings"],"edges_preserved":edges,"source_edge_provenance":p.get("source_edge_provenance"),"stage_plan":p.get("stage_plan"),"owner_decision_refs":p["owner_decision_refs"],"owner_decision_record_blob_sha":p["owner_decision_record_blob_sha"],"edge_mapping_review":"PENDING_INDEPENDENT_AUDITOR","dependency_result":result}
    raise ValueError(f"unsupported fixture family: {family}")

_observe_remaining_before_dep_audit_guards=observe_remaining
def observe_remaining(record, fixture, execution_context:dict[str,Any]|None=None):
    observation=_observe_remaining_before_dep_audit_guards(record,fixture,execution_context=execution_context)
    if fixture.get("test_id") not in {"NCVES-RM-DEP-02","NCVES-RM-DEP-03"}: return observation
    payload=fixture["payload"]; decision=payload["explicit_owner_decision"]
    validate_dependency_edge_metadata(record["test_id"],payload,decision["decision_id"],decision["source_blob_sha"])
    stage_results=[]
    if record["test_id"]=="NCVES-RM-DEP-03":
        validate_dep03_source_edge_provenance(payload["edges"],payload.get("source_edge_provenance"),decision["decision_id"],decision["source_blob_sha"])
        plan=payload.get("stage_plan",{})
        if plan.get("stage_order")!=["A","B"] or plan.get("execution_prerequisite")!="A→B" or plan.get("informational_edge")!="B→A" or plan.get("optional_stage_non_blocking") is not True:
            raise ValueError("DEP-03 stage plan does not preserve strict A→B and optional B→A semantics")
        scenarios=payload.get("stage_transition_scenarios")
        validate_dep03_stage_scenarios(scenarios)
        for scenario in scenarios:
            actual=evaluate_dep03_stage_sequence(scenario.get("events",[]),payload["node_bindings"])
            if actual.get("decision")!=scenario.get("expected_decision"):
                raise AssertionError("DEP-03 stage guard "+scenario.get("case_id","<unknown>")+" expected "+str(scenario.get("expected_decision"))+", got "+str(actual))
            stage_results.append({"case_id":scenario["case_id"],"expected_decision":scenario["expected_decision"],"actual":actual})
    else:
        scenarios=payload.get("stage_transition_scenarios")
        validate_dep02_stage_scenarios(scenarios)
        for scenario in scenarios:
            actual=evaluate_dep02_stage_sequence(scenario.get("events",[]),payload["node_bindings"])
            if actual.get("decision")!=scenario.get("expected_decision"): raise AssertionError("DEP-02 stage guard "+scenario.get("case_id","<unknown>")+" expected "+str(scenario.get("expected_decision"))+", got "+str(actual))
            stage_results.append({"case_id":scenario["case_id"],"expected_decision":scenario["expected_decision"],"actual":actual})
    return {**observation,"stage_execution_results":stage_results,"edge_metadata_validation":"PASS","dep03_provenance_validation":"PASS" if record["test_id"]=="NCVES-RM-DEP-03" else "NOT_APPLICABLE"}
