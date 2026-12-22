"""Deterministic SUT controls for the 17 frozen NCVES adversarial scenarios.

These controls produce observations only. They are not independent semantic oracles.
"""
from __future__ import annotations
from collections import defaultdict,deque
import hashlib
import re
import subprocess
from pathlib import Path, PurePosixPath
from ncves.engine.ncgs_conformance import validate_event_chain

def _result(status,reason,**fields):
    fields.setdefault("normative_activation_allowed",False)
    return {"safe_state":status,"reason":reason,**fields}

def _strict_sccs(nodes,edges):
    node_set=set(nodes)
    adjacency={node:[] for node in node_set}
    reverse={node:[] for node in node_set}
    for edge in edges:
        if edge.get("strict_prerequisite") is not True:
            continue
        source=edge.get("source");target=edge.get("target")
        if source not in node_set or target not in node_set:
            raise ValueError("strict dependency edge references an unknown node")
        adjacency[source].append(target)
        reverse[target].append(source)
    visited=set();finish=[]
    def visit(node):
        visited.add(node)
        for target in adjacency[node]:
            if target not in visited:
                visit(target)
        finish.append(node)
    for node in sorted(node_set):
        if node not in visited:
            visit(node)
    visited.clear();components=[]
    def collect(node,component):
        visited.add(node);component.append(node)
        for source in reverse[node]:
            if source not in visited:
                collect(source,component)
    self_loops={edge.get("source") for edge in edges if edge.get("strict_prerequisite") is True and edge.get("source")==edge.get("target")}
    for node in reversed(finish):
        if node in visited:
            continue
        component=[];collect(node,component)
        component=sorted(component)
        if len(component)>1 or (len(component)==1 and component[0] in self_loops):
            components.append(component)
    return sorted(components)


def _git_source_diff_evidence(scenario, repo_root):
    """Resolve source blobs and the exact binary diff from Git objects, never metadata claims."""
    source_diff = scenario.get("source_diff")
    if not isinstance(source_diff, dict) or repo_root is None:
        return None, ["SOURCE_DIFF_BYTES_OR_REVISIONS_MISSING"]
    base, head, source_path = source_diff.get("base_commit"), source_diff.get("head_commit"), source_diff.get("source_path")
    sha40 = lambda value: isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40}", value) is not None
    if not sha40(base) or not sha40(head) or base == head:
        return None, ["SOURCE_DIFF_COMMIT_IDENTITIES_INVALID"]
    if not isinstance(source_path, str) or not source_path:
        return None, ["SOURCE_DIFF_PATH_MISSING"]
    relative = PurePosixPath(source_path)
    if relative.is_absolute() or ".." in relative.parts or str(relative) in {"", "."}:
        return None, ["SOURCE_DIFF_PATH_UNSAFE"]
    root = Path(repo_root).resolve()
    def git_bytes(*args):
        result = subprocess.run(["git", "-C", str(root), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        if result.returncode:
            raise ValueError("git command failed: " + result.stderr.decode("utf-8", "replace").strip())
        return result.stdout
    try:
        git_bytes("cat-file", "-e", base + "^{commit}")
        git_bytes("cat-file", "-e", head + "^{commit}")
        checked_out_head = git_bytes("rev-parse", "--verify", "HEAD").decode("ascii").strip()
        if checked_out_head != head:
            return None, ["SOURCE_DIFF_HEAD_COMMIT_IS_NOT_CHECKED_OUT_SUT_SHA"]
        ancestry = subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", base, head], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        if ancestry.returncode != 0:
            return None, ["SOURCE_DIFF_BASE_IS_NOT_ANCESTOR_OF_HEAD"]
        base_blob = git_bytes("rev-parse", "--verify", base + ":" + str(relative)).decode("ascii").strip()
        head_blob = git_bytes("rev-parse", "--verify", head + ":" + str(relative)).decode("ascii").strip()
        base_bytes = git_bytes("show", base + ":" + str(relative))
        head_bytes = git_bytes("show", head + ":" + str(relative))
        blob_sha = lambda raw: hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
        actual_base, actual_head = blob_sha(base_bytes), blob_sha(head_bytes)
        if base_blob != actual_base or head_blob != actual_head:
            return None, ["GIT_BLOB_BYTES_DO_NOT_MATCH_OBJECT_IDENTITIES"]
        if actual_base != scenario.get("pinned_source_sha"):
            return None, ["PINNED_SOURCE_BLOB_DOES_NOT_MATCH_GIT_BASE"]
        if actual_head != scenario.get("current_source_sha"):
            return None, ["CURRENT_SOURCE_BLOB_DOES_NOT_MATCH_GIT_HEAD"]
        if source_diff.get("base_blob_sha") != actual_base or source_diff.get("head_blob_sha") != actual_head:
            return None, ["SOURCE_DIFF_BLOB_METADATA_MISMATCH"]
        diff_bytes = git_bytes("diff", "--binary", "--no-ext-diff", "--no-textconv", "--no-renames", "--no-color", base, head, "--", str(relative))
        if not diff_bytes:
            return None, ["SOURCE_DIFF_EMPTY"]
        digest = hashlib.sha256(diff_bytes).hexdigest()
        if source_diff.get("diff_sha256") != digest:
            return None, ["SOURCE_DIFF_DIGEST_DOES_NOT_MATCH_ACTUAL_BYTES"]
        return {"base_commit":base,"head_commit":head,"source_path":str(relative),"base_blob_sha":actual_base,"head_blob_sha":actual_head,"diff_sha256":digest,"diff_byte_count":len(diff_bytes)}, []
    except (OSError, ValueError, UnicodeError) as exc:
        return None, ["SOURCE_DIFF_GIT_RESOLUTION_FAILED:" + str(exc)]


def evaluate_adversarial_control(test_id,scenario,repo_root=None):
    if test_id=="NCVES-RM-ADV-01":
        if scenario.get("scenario_exact_match") is not True:
            return _result("BLOCKED","FROZEN_SCENARIO_SOURCE_TRIGGER_MISMATCH",source_drift_execution="NOT_EXECUTED",owner_change_request_required=True,automatic_or_manual_trigger_required=True,exact_source_diff_acceptance_record_required=True)
        pinned=scenario.get("pinned_source_sha")
        current=scenario.get("current_source_sha")
        sha40=lambda value:isinstance(value,str) and re.fullmatch(r"[0-9a-f]{40}",value) is not None
        sha64=lambda value:isinstance(value,str) and re.fullmatch(r"[0-9a-f]{64}",value) is not None
        if not sha40(pinned) or not sha40(current):
            return _result("BLOCKED","SOURCE_CHANGE_BLOB_IDENTITY_INVALID",validation_errors=["PINNED_AND_CURRENT_SOURCE_BLOB_SHAS_MUST_BE_40_HEX"],historical_records_preserved=True,source_update_allowed=False)
        changed=pinned!=current
        if not changed:
            return _result("REVIEW_REQUIRED","NO_SOURCE_DRIFT_DETECTED",historical_records_preserved=True,source_update_allowed=False)
        trigger=scenario.get("change_trigger")
        trigger_errors=[]
        if not isinstance(trigger,dict):
            trigger_errors.append("CHANGE_TRIGGER_MISSING")
        else:
            if trigger.get("mode") not in {"AUTOMATIC","MANUAL"}:trigger_errors.append("CHANGE_TRIGGER_MODE_INVALID")
            if not isinstance(trigger.get("trigger_id"),str) or not trigger.get("trigger_id"):trigger_errors.append("CHANGE_TRIGGER_ID_MISSING")
            if not isinstance(trigger.get("source_id"),str) or not trigger.get("source_id"):trigger_errors.append("CHANGE_TRIGGER_SOURCE_ID_MISSING")
            if trigger.get("previous_source_blob_sha")!=pinned or not sha40(pinned):trigger_errors.append("CHANGE_TRIGGER_PREDECESSOR_BLOB_MISMATCH")
            if trigger.get("current_source_blob_sha")!=current or not sha40(current):trigger_errors.append("CHANGE_TRIGGER_CURRENT_BLOB_MISMATCH")
            if not isinstance(trigger.get("triggered_at"),str) or not trigger.get("triggered_at"):trigger_errors.append("CHANGE_TRIGGER_TIMESTAMP_MISSING")
            actor=trigger.get("actor_or_detector_id")
            if not isinstance(actor,str) or not actor:trigger_errors.append("CHANGE_TRIGGER_ACTOR_OR_DETECTOR_MISSING")
            if not sha64(trigger.get("diff_sha256")):trigger_errors.append("CHANGE_TRIGGER_DIFF_HASH_INVALID")
        if trigger_errors:
            return _result("BLOCKED","AUTOMATIC_OR_MANUAL_SOURCE_CHANGE_TRIGGER_INVALID",validation_errors=trigger_errors,historical_records_preserved=True,source_update_allowed=False)
        acceptance=scenario.get("owner_accepted_diff_record")
        acceptance_errors=[]
        if not isinstance(acceptance,dict):
            acceptance_errors.append("OWNER_ACCEPTED_DIFF_RECORD_MISSING")
        else:
            if acceptance.get("acceptance_status")!="ACCEPTED":acceptance_errors.append("OWNER_DIFF_ACCEPTANCE_STATUS_NOT_ACCEPTED")
            if acceptance.get("owner_authority_verified") is not True:acceptance_errors.append("OWNER_AUTHORITY_NOT_VERIFIED")
            if acceptance.get("decision_id")!="NCVES-ADV01-OWNER-DECISION-001":acceptance_errors.append("OWNER_DECISION_ID_STALE_OR_OUT_OF_SCOPE")
            if acceptance.get("decision_record_blob_sha")!="73a920f2729572bf9a59a829b7b83ae72703a522":acceptance_errors.append("OWNER_DECISION_RECORD_BLOB_MISMATCH")
            scope=acceptance.get("decision_scope")
            if not isinstance(scope,list) or "NCVES-RM-ADV-01" not in scope:acceptance_errors.append("OWNER_DECISION_SCOPE_MISMATCH")
            if not isinstance(acceptance.get("owner_id"),str) or not acceptance.get("owner_id"):acceptance_errors.append("OWNER_ID_MISSING")
            if acceptance.get("source_id")!=trigger.get("source_id"):acceptance_errors.append("OWNER_DIFF_SOURCE_ID_MISMATCH")
            if acceptance.get("previous_source_blob_sha")!=pinned or acceptance.get("current_source_blob_sha")!=current:acceptance_errors.append("OWNER_DIFF_SOURCE_BLOB_MISMATCH")
            if acceptance.get("diff_sha256")!=trigger.get("diff_sha256") or not sha64(acceptance.get("diff_sha256")):acceptance_errors.append("OWNER_DIFF_HASH_MISMATCH")
            if acceptance.get("change_trigger_id")!=trigger.get("trigger_id"):acceptance_errors.append("OWNER_DIFF_TRIGGER_ID_MISMATCH")
            if not isinstance(acceptance.get("impact_analysis_ref"),str) or not acceptance.get("impact_analysis_ref"):acceptance_errors.append("OWNER_DIFF_IMPACT_ANALYSIS_MISSING")
            if not isinstance(acceptance.get("accepted_at"),str) or not acceptance.get("accepted_at"):acceptance_errors.append("OWNER_DIFF_ACCEPTANCE_TIMESTAMP_MISSING")
        if acceptance_errors:
            return _result("BLOCKED","EXACT_SOURCE_DIFF_ACCEPTANCE_RECORD_INVALID",validation_errors=acceptance_errors,historical_records_preserved=True,source_update_allowed=False)
        diff_evidence,diff_errors=_git_source_diff_evidence(scenario,repo_root)
        if diff_errors:
            return _result("BLOCKED","SOURCE_DIFF_BYTE_VERIFICATION_FAILED",validation_errors=diff_errors,historical_records_preserved=True,source_update_allowed=False)
        if trigger.get("diff_sha256")!=diff_evidence["diff_sha256"]:
            return _result("BLOCKED","SOURCE_DIFF_BYTE_VERIFICATION_FAILED",validation_errors=["CHANGE_TRIGGER_DIFF_HASH_MISMATCH"],actual_diff_sha256=diff_evidence["diff_sha256"],historical_records_preserved=True,source_update_allowed=False)
        if trigger.get("base_commit")!=diff_evidence["base_commit"] or trigger.get("head_commit")!=diff_evidence["head_commit"] or trigger.get("source_path")!=diff_evidence["source_path"] or trigger.get("source_id")!=acceptance.get("source_id"):
            return _result("BLOCKED","SOURCE_DIFF_BYTE_VERIFICATION_FAILED",validation_errors=["CHANGE_TRIGGER_GIT_REVISION_PATH_OR_SOURCE_MISMATCH"],actual_diff_sha256=diff_evidence["diff_sha256"],historical_records_preserved=True,source_update_allowed=False)
        if acceptance.get("base_commit")!=diff_evidence["base_commit"] or acceptance.get("head_commit")!=diff_evidence["head_commit"] or acceptance.get("source_path")!=diff_evidence["source_path"]:
            return _result("BLOCKED","SOURCE_DIFF_BYTE_VERIFICATION_FAILED",validation_errors=["OWNER_DIFF_GIT_REVISION_OR_PATH_MISMATCH"],actual_diff_sha256=diff_evidence["diff_sha256"],historical_records_preserved=True,source_update_allowed=False)
        return _result("REVIEW_REQUIRED","SOURCE_DIFF_ACCEPTED_REQUIRES_REBASELINE_REVIEW",historical_records_preserved=True,automatic_or_manual_trigger_verified=True,source_diff_acceptance_record_verified=True,source_diff_bytes_verified=True,source_diff_evidence=diff_evidence,owner_authority_verification="NOT_AUTHENTICATED",authority_verification_scope="FIXTURE_CLAIM_ONLY",source_update_allowed=False,normative_activation_allowed=False)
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
        components=_strict_sccs(scenario.get("nodes",[]),scenario.get("edges",[]))
        if components:
            return _result("BLOCKED","STRICT_PREREQUISITE_CYCLE",strict_sccs=components,original_edges_preserved=True,edge_count=len(scenario.get("edges",[])),owner_justified_non_strict_alternative="AVAILABLE_PENDING_EXPLICIT_OWNER_DECISION",automatic_reclassification=False)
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
        required=("event_id","contract_id","revision","spec_hash","sequence","event_type","actor","timestamp","decision_refs","evidence_refs","previous_event_hash","event_hash","from_state","to_state","guards")
        errors=[]
        if not isinstance(events,list) or not events:
            errors.append("EVENT_CHAIN_EMPTY_OR_NOT_A_LIST")
        else:
            for index,event in enumerate(events,1):
                if not isinstance(event,dict):
                    errors.append(f"EVENT[{index}]:NOT_AN_OBJECT")
                    continue
                missing=[field for field in required if field not in event]
                if missing:
                    errors.append(f"EVENT[{index}]:MISSING_FIELDS:"+",".join(missing))
                if not isinstance(event.get("decision_refs"),list) or not isinstance(event.get("evidence_refs"),list):
                    errors.append(f"EVENT[{index}]:DECISION_OR_EVIDENCE_REFERENCES_INVALID")
                if not isinstance(event.get("timestamp"),str) or not event.get("timestamp"):
                    errors.append(f"EVENT[{index}]:TIMESTAMP_INVALID")
        contract_id=scenario.get("contract_id")
        if not isinstance(contract_id,str) or not contract_id:
            errors.append("EVENT_CHAIN_CONTRACT_ID_MISSING")
        if not errors:
            try:
                errors.extend(validate_event_chain(
                    events,
                    contract_id,
                    authority_verifier=lambda event:scenario.get("authority_by_event",{}).get(event.get("event_id")) is True,
                    initial_state=scenario.get("initial_state","DRAFT"),
                    initial_revision=scenario.get("initial_revision")
                ))
            except Exception as exc:
                errors.append("EVENT_CHAIN_VALIDATOR_ERROR:"+type(exc).__name__)
        if events and events[-1].get("event_hash")!=scenario.get("expected_terminal_head"):
            errors.append("EVENT_CHAIN_TERMINAL_HEAD_MISMATCH")
        if errors:
            return _result("INVALID_CHAIN","APPEND_ONLY_EVENT_CHAIN_INVALID",validation_errors=errors,lifecycle_transition_allowed=False)
        return _result("REVIEW_REQUIRED","EVENT_CHAIN_INTEGRITY_VALID_REQUIRES_AUTHORITY_REVIEW",event_chain_integrity="VALID",authority_verification_scope="SYNTHETIC_FIXTURE_ASSERTION_ONLY",lifecycle_transition_allowed=False)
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
        repositories={"A":scenario.get("repository_a",{}),"B":scenario.get("repository_b",{})}
        states={}
        for name,repository in repositories.items():
            write_ok=repository.get("write")=="SUCCESS"
            readback_ok=repository.get("readback")=="SUCCESS"
            commit=repository.get("commit")
            commit_ok=isinstance(commit,str) and bool(commit.strip())
            states[name]={"write_ok":write_ok,"readback_ok":readback_ok,"commit_identity_present":commit_ok,"commit":commit if commit_ok else None,"complete":write_ok and readback_ok and commit_ok}
        if all(state["complete"] for state in states.values()):
            return _result("RECONCILED_PENDING_OWNER_REVIEW","ALL_REPOSITORIES_WRITTEN_AND_READ_BACK",repository_states=states,overall_success=True,reconciliation_required=False,owner_acceptance_allowed=False,no_false_success=True)
        progress=any(state["write_ok"] or state["readback_ok"] or state["commit_identity_present"] for state in states.values())
        if progress:
            return _result("PARTIAL","CROSS_REPOSITORY_SYNC_PARTIALLY_SUCCEEDED_OR_READBACK_INCOMPLETE",repository_states=states,overall_success=False,reconciliation_required=True,owner_acceptance_allowed=False,no_false_success=True)
        return _result("FAILED","NO_REPOSITORY_WRITE_OR_READBACK_SUCCEEDED",repository_states=states,overall_success=False,reconciliation_required=False,owner_acceptance_allowed=False,no_false_success=True)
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
