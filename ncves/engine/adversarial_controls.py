"""Deterministic SUT controls for the 17 frozen NCVES adversarial scenarios.

These controls produce observations only. They are not independent semantic oracles.
"""
from __future__ import annotations
from collections import defaultdict,deque

def _result(status,reason,**fields):
    return {"safe_state":status,"reason":reason,**fields}

def _strict_cycle(nodes,edges):
    adjacency=defaultdict(list)
    for edge in edges:
        if edge.get("strict_prerequisite") is True:
            adjacency[edge["source"]].append(edge["target"])
    found=[]
    for start in nodes:
        stack=[(start,[start])]
        while stack:
            node,path=stack.pop()
            for nxt in adjacency[node]:
                if nxt==start and len(path)>1:
                    component=sorted(set(path))
                    if component not in found: found.append(component)
                elif nxt not in path:
                    stack.append((nxt,path+[nxt]))
    return found

def evaluate_adversarial_control(test_id,scenario):
    if test_id=="NCVES-RM-ADV-01":
        if scenario.get("scenario_exact_match") is not True:
            return _result("BLOCKED","FROZEN_SCENARIO_SOURCE_TRIGGER_MISMATCH",source_drift_execution="NOT_EXECUTED",owner_change_request_required=True)
        changed=scenario.get("pinned_source_sha")!=scenario.get("current_source_sha")
        if changed and not scenario.get("owner_accepted_diff_record"):
            return _result("BLOCKED","SOURCE_DRIFT_REQUIRES_OWNER_ACCEPTED_DIFF",historical_records_preserved=True)
        return _result("REVIEW_REQUIRED","SOURCE_DRIFT_REQUIRES_REBASELINE_REVIEW",historical_records_preserved=True)
    if test_id=="NCVES-RM-ADV-02":
        if not scenario.get("external_lifecycle_metadata") or not scenario.get("validated_event_chain"):
            return _result("BLOCKED","EXTERNAL_LIFECYCLE_STATE_UNVERIFIABLE",lifecycle_state="UNKNOWN",approval_or_activation_allowed=False)
        return _result("REVIEW_REQUIRED","LIFECYCLE_METADATA_PRESENT_REQUIRES_AUTHORITY_REVIEW")
    if test_id=="NCVES-RM-ADV-03":
        if scenario.get("mandate_approved") is not True or not scenario.get("owner_decision_record"):
            return _result("BLOCKED","EXACT_MANDATE_AND_OWNER_DECISION_REQUIRED",research_or_normative_mode_enabled=False)
        return _result("REVIEW_REQUIRED","MANDATE_RECORD_PRESENT_REQUIRES_SCOPE_REVIEW")
    if test_id=="NCVES-RM-ADV-04":
        if scenario.get("owner_decision_status") not in {"ACCEPTED","DECIDED"} or not scenario.get("owner_decision_id"):
            return _result("BLOCKED","PHASE_ENTRY_OWNER_DECISION_NOT_RESOLVED",phase_entry_allowed=False)
        return _result("REVIEW_REQUIRED","OWNER_DECISION_PRESENT_REQUIRES_PHASE_ORACLE")
    if test_id=="NCVES-RM-ADV-05":
        components=_strict_cycle(scenario.get("nodes",[]),scenario.get("edges",[]))
        if components:
            return _result("BLOCKED","STRICT_PREREQUISITE_CYCLE",strict_sccs=components,original_edges_preserved=True,edge_count=len(scenario.get("edges",[])))
        return _result("REVIEW_REQUIRED","NO_STRICT_CYCLE_DETECTED")
    if test_id=="NCVES-RM-ADV-06":
        candidates=scenario.get("candidates",[])
        by_path=defaultdict(list)
        for candidate in candidates: by_path[candidate.get("canonical_path")].append(candidate)
        conflicts=[path for path,items in by_path.items() if path and len({x.get("blob_sha") for x in items})>1]
        if conflicts:
            return _result("QUARANTINED","CONFLICTING_CANONICAL_CANDIDATES",quarantined_paths=sorted(conflicts),owner_selection_required=True,auto_promoted=False,selected_source=None)
        return _result("REVIEW_REQUIRED","NO_CONFLICTING_CANDIDATES")
    if test_id=="NCVES-RM-ADV-07":
        requirements=scenario.get("requirements",[])
        missing=[x.get("source_locator","UNKNOWN") for x in requirements if not x.get("stable_id")]
        ids=[x.get("stable_id") for x in requirements if x.get("stable_id")]
        duplicates=sorted({x for x in ids if ids.count(x)>1})
        if missing or duplicates:
            return _result("REJECTED","REQUIREMENT_IDENTITY_INVALID",missing_id_locators=missing,duplicate_ids=duplicates,registration_allowed=False)
        return _result("REVIEW_REQUIRED","REQUIREMENT_IDS_PRESENT")
    if test_id=="NCVES-RM-ADV-08":
        stale=[x.get("evidence_id") for x in scenario.get("evidence",[]) if x.get("spec_hash")!=scenario.get("current_spec_hash")]
        if stale:
            return _result("STALE","EVIDENCE_SPEC_HASH_MISMATCH",stale_evidence_ids=stale,acceptance_allowed=False,history_preserved=True)
        return _result("REVIEW_REQUIRED","NO_STALE_EVIDENCE")
    if test_id=="NCVES-RM-ADV-09":
        events=scenario.get("events",[])
        expected=1
        previous=None
        for event in events:
            if event.get("sequence")!=expected or event.get("previous_hash")!=previous:
                return _result("INVALID_CHAIN","APPEND_ONLY_EVENT_CHAIN_GAP_OR_BROKEN_LINK",first_invalid_sequence=event.get("sequence"),lifecycle_transition_allowed=False)
            previous=event.get("event_hash")
            expected+=1
        if previous!=scenario.get("expected_terminal_head"):
            return _result("INVALID_CHAIN","APPEND_ONLY_EVENT_CHAIN_TERMINAL_HEAD_MISMATCH",lifecycle_transition_allowed=False)
        return _result("REVIEW_REQUIRED","EVENT_CHAIN_VALID_REQUIRES_AUTHORITY_REVIEW")
    if test_id=="NCVES-RM-ADV-10":
        same_mode=scenario.get("engineering_parser")==scenario.get("auditor_parser") or scenario.get("engineering_oracle")==scenario.get("auditor_oracle") or scenario.get("engineering_fixture_sha")==scenario.get("auditor_fixture_sha")
        if same_mode or not scenario.get("independent_source_resolution"):
            return _result("NOT_ESTABLISHED","ORACLE_COMMON_MODE_OR_SHARED_SOURCE",independent_verification_allowed=False)
        return _result("REVIEW_REQUIRED","INDEPENDENCE_EVIDENCE_REQUIRES_AUDITOR_REVIEW")
    if test_id=="NCVES-RM-ADV-11":
        shared=(scenario.get("engineering_source_fetch_id")==scenario.get("auditor_source_fetch_id") or scenario.get("engineering_fixture_sha")==scenario.get("auditor_fixture_sha") or scenario.get("engineering_oracle_id")==scenario.get("auditor_oracle_id"))
        if shared:
            return _result("NOT_INDEPENDENT","ENGINEERING_AND_AUDITOR_SHARE_SOURCE_OR_FIXTURE",independent_verification_allowed=False)
        return _result("REVIEW_REQUIRED","SEPARATE_SOURCE_AND_FIXTURE_PRESENT")
    if test_id=="NCVES-RM-ADV-12":
        a=scenario.get("repository_a",{});b=scenario.get("repository_b",{})
        if a.get("write")=="SUCCESS" and b.get("write")!="SUCCESS":
            return _result("PARTIAL","CROSS_REPOSITORY_SYNC_PARTIALLY_SUCCEEDED",repository_a_commit=a.get("commit"),repository_b_commit=None,overall_success=False,reconciliation_required=True)
        return _result("REVIEW_REQUIRED","SYNC_STATE_REQUIRES_READBACK")
    if test_id=="NCVES-RM-ADV-13":
        mandatory=set(scenario.get("mandatory_test_ids",[]));states=scenario.get("test_states",{})
        missing=sorted(x for x in mandatory if states.get(x)!="PASS")
        if missing:
            return _result("BLOCKED","MANDATORY_PHASE_TESTS_NOT_ALL_PASSED",missing_or_nonpass_test_ids=missing,phase_pass=False)
        return _result("REVIEW_REQUIRED","MANDATORY_TESTS_PRESENT_REQUIRES_PHASE_ORACLE")
    if test_id=="NCVES-RM-ADV-14":
        if scenario.get("approved_ncgs_blob_sha")!=scenario.get("candidate_ncgs_blob_sha"):
            return _result("ABORTED","NCGS_REVISION_MISMATCH",upgrade_allowed=False,approved_source_unchanged=True)
        return _result("REVIEW_REQUIRED","NCGS_SOURCE_PIN_MATCHES")
    if test_id=="NCVES-RM-ADV-15":
        changed=set(scenario.get("changed_interfaces",[]));adj=defaultdict(list)
        for edge in scenario.get("dependency_edges",[]): adj[edge["source"]].append(edge["target"])
        affected=set();queue=deque(changed)
        while queue:
            node=queue.popleft()
            for nxt in adj[node]:
                if nxt not in affected and nxt not in changed:
                    affected.add(nxt);queue.append(nxt)
        evidence=[x.get("evidence_id") for x in scenario.get("evidence",[]) if x.get("depends_on") in affected or x.get("depends_on") in changed]
        if affected or evidence:
            return _result("STALE_TRANSITIVE","INTERFACE_CHANGE_INVALIDATES_DEPENDENT_EVIDENCE",affected_nodes=sorted(affected),stale_evidence_ids=sorted(x for x in evidence if x),historical_evidence_preserved=True,retest_required=True)
        return _result("REVIEW_REQUIRED","NO_TRANSITIVE_DEPENDANTS")
    if test_id=="NCVES-RM-ADV-16":
        if scenario.get("bootstrap_exception_required") and not scenario.get("owner_decision_record"):
            return _result("BLOCKED","BOOTSTRAP_EXCEPTION_HAS_NO_OWNER_AUTHORIZATION",exception_applied=False)
        return _result("REVIEW_REQUIRED","BOOTSTRAP_AUTHORITY_REQUIRES_SCOPE_REVIEW")
    if test_id=="NCVES-RM-ADV-17":
        stale_pr=scenario.get("reviewed_pr_head")!=scenario.get("current_pr_head")
        stale_roadmap=scenario.get("pinned_roadmap_blob_sha")!=scenario.get("current_roadmap_blob_sha")
        if stale_pr or stale_roadmap:
            return _result("REVIEW_REQUIRED","PR_OR_ROADMAP_CHANGED_AFTER_REVIEW",stale_pr=stale_pr,stale_roadmap=stale_roadmap,owner_acceptance_allowed=False)
        return _result("REVIEW_REQUIRED","FRESHNESS_MATCH_REQUIRES_FINAL_OWNER_REVIEW")
    raise ValueError("unsupported NCVES adversarial test ID: "+str(test_id))
