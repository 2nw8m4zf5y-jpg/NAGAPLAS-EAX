# PH-00 Implementation Excerpts v0.1

**NON-NORMATIVE VERBATIM CODE EXCERPTS / READ-ONLY.** Findings must cite original source paths and original line ranges.

## Phase-gate implementation
Source: `ncves/engine/phase_gate.py`; blob `ffe81bcf89daee2691a49f976f278e3e2a0261f1`; lines 244-260.
```python
def evaluate_closure(scenario: dict[str, Any], evidence_reader: Callable[[str], bytes] | None = None) -> dict[str, Any]:
    """Evaluate closure only when exact source, output, owner and Auditor evidence read back."""
    blockers: list[str] = []
    failures: list[str] = []
    source = _verify_source(scenario, evidence_reader, blockers)
    outputs = _verify_outputs(scenario, evidence_reader, blockers)
    _verify_mandatory_tests(scenario, outputs, blockers, failures)
    owner_blob = _verify_owner_decision(scenario, source, evidence_reader, blockers)
    review_hash = _verify_independent_review(scenario, source, owner_blob, evidence_reader, blockers)
    if failures:
        return {"decision": "FAIL", "failures": sorted(set(failures)), "blockers": sorted(set(blockers)), "gate_state": "FAIL"}
    if blockers:
        decision = "FAIL" if scenario.get("closure_recorded") is True else "BLOCKED"
        return {"decision": decision, "blockers": sorted(set(blockers)), "gate_state": decision}
    return {"decision": "PASS", "gate_state": "PASS", "verified_source_blob_sha": source["blob_sha"] if source else None, "verified_output_sha256": outputs, "verified_owner_decision_blob_sha": owner_blob, "verified_independent_review_sha256": review_hash, "closure_recorded": scenario.get("closure_recorded") is True}
```

## PH-00 helper dependencies
Source: `ncves/roadmap-rev03/adapters/remaining.py`; blob `28215d5ed830784edf835cbf09985395160775b4`.
```python
# Original source lines 1-14
"""Source-grounded adapters for previously templated NCVES test families."""
from __future__ import annotations
import hashlib,importlib.util,io,json,re,sys,tempfile,unittest
from pathlib import Path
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

# Original source lines 17-17
    file=REPO_ROOT/path;name="ncves_remaining_probe_"+path.replace("/","_").replace(".py","")

# Original source lines 19-19
    if spec is None or spec.loader is None:raise ImportError(f"cannot load test module {path}")
```

## PH-00 adapter implementation
Source: `ncves/roadmap-rev03/adapters/remaining.py`; blob `28215d5ed830784edf835cbf09985395160775b4`; lines 194-375.
```python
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
```

## PH-00 dispatch
Source: `ncves/roadmap-rev03/adapters/remaining.py`; blob `28215d5ed830784edf835cbf09985395160775b4`; lines 385-401.
```python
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
            if len(mappings)!=1 or canonical(mappings[0]["method_selectors"])!=canonical(selectors):raise ValueError("AC crosswalk mapping mismat
```
