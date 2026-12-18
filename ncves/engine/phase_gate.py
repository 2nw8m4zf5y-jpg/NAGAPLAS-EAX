"""Fail-closed phase/Gate closure evaluator grounded in the Rev0.2 acceptance invariant."""
from __future__ import annotations
from typing import Any
VALID_TEST_STATES={"PASS","FAIL","BLOCKED","NOT_EXECUTED","UNKNOWN","STALE"}
def evaluate_closure(scenario:dict[str,Any])->dict[str,Any]:
    if not isinstance(scenario,dict): return {"decision":"BLOCKED","reason":"scenario must be an object"}
    tests=scenario.get("mandatory_tests")
    if not isinstance(tests,list) or not tests: return {"decision":"BLOCKED","reason":"mandatory test set is missing or empty"}
    if any(not isinstance(x,dict) or x.get("status") not in VALID_TEST_STATES for x in tests): return {"decision":"BLOCKED","reason":"mandatory test state is missing or invalid"}
    failed=[x for x in tests if x["status"]=="FAIL"]
    if failed: return {"decision":"FAIL","reason":"one or more mandatory tests failed","failed_test_ids":[x.get("test_id") for x in failed]}
    blockers=[]
    if scenario.get("source_current") is not True: blockers.append("source is stale or unverified")
    if scenario.get("outputs_verified") is not True: blockers.append("phase/Gate outputs are not verified")
    if any(x["status"]!="PASS" for x in tests): blockers.append("mandatory tests are not all PASS")
    if scenario.get("owner_decision_required") is True:
        d=scenario.get("owner_decision_evidence")
        if not isinstance(d,dict) or d.get("actor")!="OWNER" or not d.get("decision_id") or not d.get("source_blob_sha"): blockers.append("required owner decision evidence is absent or invalid")
    if scenario.get("independent_review_required") is True:
        r=scenario.get("independent_review_evidence")
        if not isinstance(r,dict) or r.get("actor")!="AUDITOR" or not r.get("review_id") or not r.get("reviewed_sha"): blockers.append("independent Auditor review evidence is absent or invalid")
    if scenario.get("evidence_readback_verified") is not True: blockers.append("evidence read-back is not verified")
    if blockers:
        if scenario.get("closure_recorded") is True: return {"decision":"FAIL","reason":"closure was recorded despite mandatory closure blockers","blockers":blockers}
        return {"decision":"BLOCKED","reason":"closure preconditions are incomplete","blockers":blockers}
    return {"decision":"PASS","reason":"all declared closure preconditions are satisfied"}
def evaluate_mission_closure(gate_state:str,blockers:list[str],test_states_preserved:bool)->dict[str,Any]:
    if gate_state=="PASS" and blockers: return {"decision":"FAIL","reason":"blocked Gate was promoted to PASS"}
    if not blockers: return {"decision":"BLOCKED","reason":"bounded closure requires an explicit blocker record when Gate remains blocked"}
    if test_states_preserved is not True: return {"decision":"FAIL","reason":"mission closure rewrote or omitted mandatory test dispositions"}
    if gate_state!="BLOCKED": return {"decision":"FAIL","reason":"limited mission closure must preserve the affected Gate as BLOCKED"}
    return {"decision":"PASS","reason":"mission may close with exact blocker retained; Gate remains BLOCKED"}
