"""Expand 82 frozen template references and two DEP blockers into concrete source-pinned bundles."""
from __future__ import annotations
import argparse,hashlib,json,re
from pathlib import Path
from typing import Any
ROOT_REL=Path("ncves/roadmap-rev03")
PINS={"register":"d741c5604ab8c32c03fa821eda8a22b6624bafe9","frozen":"92368014d371a1a1ac90daca9be4af2d2c8762c6","roadmap":"26466bc925c9cf2a4781671024bd00344413a4fe","ngcs":"2eab2b84e087d60aba96e736aa000d7ae119d95d","phase":"9c203d4d1f5612e6d57e73712152ca579c88affd","baseline":"d6afa98f967a3fe2fa60ba14df8ce8f62b092217","phase00_snapshot":"2d62690f9e06d86066db275ee783c681de45a3d2","v1":"cdd575404e3501025fb6ebb32f206177e1c6e140","v2":"ca403eef0038da3d074d17f020893925d98ba2b2","audit":"4e90855f1923f4f8ba47f6d3d836f3400c7a62c3","owner":"a2d29fe985b9d06b502cf9aeb9a525a51e307961","owner003":"73a920f2729572bf9a59a829b7b83ae72703a522","owner001":"a6771548737126a3d2919cd195610a3bb2870f7c","matrix":"2bd004333110e6945f70b1e60fd5f8975dcc58ee","odr_decisions":"42ef98df0eb228afe94e894b15cede3f156f41af","odr_register":"6b845391b3d0732965ce1de2c5d063d5b6f049b1","findings":"3fd1f9e7d2e037b327539fccc1e95f2e1b421b9a","crosswalk":"c59d39a4e08cc5e335241169eabc03492d0f0576"}
def blob(data:bytes)->str:return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()
def canon(v:Any)->bytes:return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
def checked(root:Path,path:str,sha:str)->str:
 raw=(root/path).read_bytes()
 if blob(raw)!=sha:raise ValueError(f"source/control blob mismatch: {path}")
 return raw.decode("utf-8")
def section(text:str,pattern:str)->str:
 ls=text.splitlines();hits=[i for i,x in enumerate(ls) if re.match(pattern,x)]
 if len(hits)!=1:raise ValueError(f"expected unique section {pattern}, got {len(hits)}")
 i=hits[0];level=len(ls[i])-len(ls[i].lstrip("#"));j=i+1
 while j<len(ls):
  x=ls[j]
  if x.startswith("#") and len(x)-len(x.lstrip("#"))<=level:break
  j+=1
 value="\n".join(ls[i:j]).strip()
 if not value:raise ValueError("empty source section")
 return value
def component(text:str,cid:str)->str:
 ls=text.splitlines();hits=[i for i,x in enumerate(ls) if re.match(r"^"+re.escape(cid)+r"\s+—\s+",x)]
 if len(hits)!=1:raise ValueError(f"{cid}: expected one mandate definition, found {len(hits)}")
 i=hits[0];j=i+1
 while j<len(ls) and not re.match(r"^NCVES-\d{3}\s+—\s+",ls[j]):j+=1
 return "\n".join(ls[i:j]).strip()
def phase_cases(owner:bool):
 def good():
  return {"source_current":True,"outputs_verified":True,"mandatory_tests":[{"test_id":"SYNTHETIC-ONLY","status":"PASS"}],"owner_decision_required":owner,"owner_decision_evidence":{"actor":"OWNER","decision_id":"SYNTHETIC-ONLY","source_blob_sha":"SYNTHETIC-ONLY"} if owner else None,"independent_review_required":True,"independent_review_evidence":{"actor":"AUDITOR","review_id":"SYNTHETIC-ONLY","reviewed_sha":"SYNTHETIC-ONLY"},"evidence_readback_verified":True,"closure_recorded":False}
 entry={"source_current":True,"outputs_verified":False,"mandatory_tests":[{"test_id":"SYNTHETIC-ENTRY","status":"NOT_EXECUTED"}],"owner_decision_required":owner,"independent_review_required":True,"evidence_readback_verified":False,"closure_recorded":False}
 missing=good();missing["outputs_verified"]=False
 missing_test=good();missing_test["mandatory_tests"].append({"test_id":"SYNTHETIC-MISSING","status":"NOT_EXECUTED"})
 stale=good();stale["source_current"]=False
 return [{"case_id":"entry","input":entry,"expected_decision":"BLOCKED"},{"case_id":"valid-output","input":good(),"expected_decision":"BLOCKED"},{"case_id":"missing-output","input":missing,"expected_decision":"BLOCKED"},{"case_id":"missing-test","input":missing_test,"expected_decision":"BLOCKED"},{"case_id":"stale-source","input":stale,"expected_decision":"BLOCKED"}]
def gate_cases(owner:bool):
 good={"source_current":True,"outputs_verified":True,"mandatory_tests":[{"test_id":"SYNTHETIC-GATE","status":"PASS"}],"owner_decision_required":owner,"owner_decision_evidence":{"actor":"OWNER","decision_id":"SYNTHETIC-ONLY","source_blob_sha":"SYNTHETIC-ONLY"} if owner else None,"independent_review_required":True,"independent_review_evidence":{"actor":"AUDITOR","review_id":"SYNTHETIC-ONLY","reviewed_sha":"SYNTHETIC-ONLY"},"evidence_readback_verified":True,"closure_recorded":False}
 fail=json.loads(json.dumps(good));fail["mandatory_tests"][0]["status"]="FAIL";fail["closure_recorded"]=True
 blocked=json.loads(json.dumps(good));blocked["mandatory_tests"][0]["status"]="NOT_EXECUTED";blocked["independent_review_evidence"]=None
 return [{"case_id":"pass","input":good,"expected_decision":"BLOCKED"},{"case_id":"fail","input":fail,"expected_decision":"FAIL"},{"case_id":"blocked","input":blocked,"expected_decision":"BLOCKED"}]
def build_fixtures(repo_root:Path,fixture_root:Path):
 repo_root=repo_root.resolve();fixture_root=fixture_root.resolve();base=repo_root/ROOT_REL
 paths={"register":"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json","frozen":"NCVES_REV03_MASTER_TEST_REGISTER.json","roadmap":"sources/SRC-NCVES-REV03.md","ngcs":"sources/SRC-NCGS-REV0.3.2.md","phase":"sources/SRC-NCVES-PHASE-GATE-SPEC-v0.2.md","baseline":"../roadmap-rev02/NCVES_RM_SOURCE_BASELINE_v0.3.json","phase00_snapshot":"sources/NCVES_RM_PHASE00_SOURCE_RECOVERY_SNAPSHOT_v0.1.json","v1":"sources/SRC-NCVES-MANDATE-V1.0.md","v2":"sources/SRC-NCVES-MANDATE-V2.2.md","audit":"sources/SRC-NCVES-REV02-AUDIT.md","owner":"NCVES-REV033-OWNER-DECISION-RECORD-002.md","owner003":"NCVES-REV033-OWNER-DECISION-RECORD-003.md","owner001":"NCVES-REV033-OWNER-DECISION-RECORD-001.md","matrix":"NCVES_REV03_OWNER_DECISION_EVIDENCE_MATRIX_v0.5.json","odr_decisions":"../roadmap-rev02/NCVES_OWNER_DECISIONS_2026-12-17_v0.1.md","odr_register":"../roadmap-rev02/NCVES_OWNER_DECISION_REGISTER_v0.3.md","findings":"NCVES_REV03_FINDINGS_CORRECTION_REGISTER_v0.1.json","crosswalk":"NCVES_REV03_AC_ENGINE_TEST_CROSSWALK_v0.4.json"}
 texts={k:checked(repo_root,str(ROOT_REL/v),PINS[k]) for k,v in paths.items()}
 reg=json.loads(texts["register"]);matrix=json.loads(texts["matrix"]);cross=json.loads(texts["crosswalk"])
 if len(reg["tests"])!=250 or cross["register_blob_sha"]!=PINS["register"]:raise ValueError("frozen register/crosswalk identity mismatch")
 owners={x["test_id"]:x for x in matrix.get("items",[])};methods={x["test_id"]:x["method_selectors"] for x in cross["mappings"]}
 road_lines=texts["roadmap"].splitlines();ng_lines=texts["ngcs"].splitlines()
 source_paths={"SRC-NCVES-REV03":"sources/SRC-NCVES-REV03.md","SRC-NCGS-REV0.3.2":"sources/SRC-NCGS-REV0.3.2.md","SRC-NCVES-PHASE-GATE-SPEC-v0.2":"sources/SRC-NCVES-PHASE-GATE-SPEC-v0.2.md","SRC-NCVES-MANDATE-V1.0":"sources/SRC-NCVES-MANDATE-V1.0.md","SRC-NCVES-MANDATE-V2.2":"sources/SRC-NCVES-MANDATE-V2.2.md","SRC-NCVES-REV02-AUDIT":"sources/SRC-NCVES-REV02-AUDIT.md"}
 source_pins={sid:{"path":str(ROOT_REL/path),"blob_sha":sha} for sid,path,sha in [("SRC-NCVES-REV03",source_paths["SRC-NCVES-REV03"],PINS["roadmap"]),("SRC-NCGS-REV0.3.2",source_paths["SRC-NCGS-REV0.3.2"],PINS["ngcs"]),("SRC-NCVES-PHASE-GATE-SPEC-v0.2",source_paths["SRC-NCVES-PHASE-GATE-SPEC-v0.2"],PINS["phase"]),("SRC-NCVES-MANDATE-V1.0",source_paths["SRC-NCVES-MANDATE-V1.0"],PINS["v1"]),("SRC-NCVES-MANDATE-V2.2",source_paths["SRC-NCVES-MANDATE-V2.2"],PINS["v2"]),("SRC-NCVES-REV02-AUDIT",source_paths["SRC-NCVES-REV02-AUDIT"],PINS["audit"])]}
 controls={k:{"path":str(ROOT_REL/paths[k]),"blob_sha":PINS[k]} for k in ("owner","owner003","owner001","matrix","findings","crosswalk","odr_decisions","odr_register","baseline","phase00_snapshot")}
 targets=[x for x in reg["tests"] if "{" in x.get("fixture","") or x["test_id"] in {"NCVES-RM-DEP-02","NCVES-RM-DEP-03"}]
 if len(targets)!=84:raise ValueError(f"expected 82 templates + DEP-02/03; got {len(targets)}")
 out=[]
 for rec in targets:
  tid=rec["test_id"];fam=tid.split("-")[2];p={"family":fam,"register_blob_sha":PINS["register"],"source_pins":source_pins,"control_pins":controls}
  if fam in {"PHASE","GATE"}:
   n=tid.rsplit("-",1)[1]
   if fam=="PHASE":
    sec=section(texts["phase"],rf"^###\s+PH-{n}\s+—")
    p.update(phase_id=f"PH-{n}",spec_section={"source_blob_sha":PINS["phase"],"status":"DRAFT / NOT APPROVED","text":sec})
    if n=="00":
     p.update(phase_recovery_snapshot=json.loads(texts["phase00_snapshot"]),phase_recovery_snapshot_blob_sha=PINS["phase00_snapshot"],phase_recovery_snapshot_path=str(ROOT_REL/paths["phase00_snapshot"]))
    else:
     p["scenario_cases"]=phase_cases("owner decision" in sec.lower())
   else:
    gid=f"ROADMAP-GATE-{n}";sec=section(texts["phase"],rf"^###\s+{gid}\s+—")
    p.update(gate_id=gid,spec_section={"source_blob_sha":PINS["phase"],"status":"DRAFT / NOT APPROVED","text":sec},scenario_cases=gate_cases("owner decision" in sec.lower()))
  elif fam=="AC":
   req=rec["requirement_id"];rows=[x for x in ng_lines if x.startswith("| "+req+" |")]
   if len(rows)!=1:raise ValueError(f"{tid}: exact NCGS AC row not unique")
   blocked=None
   if tid.endswith("018"):blocked={"reason":"ODR003 accepts the NCGS Rev0.3.2 sequence interpretation, but technical validation remains BLOCKED until external metadata/lifecycle records, deterministic baseline generation, read-back and independent review are complete; the Rev0.2.0-only §24.10 exception is not reused.","authority_required":"OWNER_DECISION_RECORD_003","owner_decision_id":"NCVES-AC018-OWNER-INTERPRETATION-001","owner_decision_record_blob_sha":PINS["owner003"],"owner_decision_status":"ACCEPTED","technical_gate_status":"BLOCKED"}
   if tid.endswith("022"):blocked={"reason":"ODR003 selects NCGS Rev0.3.2 and SEC-001 Rev0.5 as two bounded research pilots; all five validation dimensions remain BLOCKED pending external lifecycle/trust artifacts and separate Documents authorization.","authority_required":"OWNER_DECISION_RECORD_003","owner_decision_id":"NCVES-AC022-OWNER-PILOT-SELECTION-001","owner_decision_record_blob_sha":PINS["owner003"],"owner_decision_status":"ACCEPTED","technical_gate_status":"BLOCKED"}
   p.update(requirement_id=req,exact_ncgs_ac_line=rows[0],method_selectors=methods.get(tid,[]),blocked_precondition=blocked)
  elif fam=="FINDING":
   aid=rec["requirement_id"].replace("NCVES-RM-","");hits=[x for x in road_lines if re.search(r"\b"+re.escape(aid)+r"\b",x)]
   p.update(audit_id=aid,roadmap_finding_excerpt=hits[0] if len(hits)==1 else None,source_excerpt_status="EXACT_ROADMAP_EXCERPT_FOUND" if len(hits)==1 else "NOT_FOUND_IN_PINNED_REV03_ROADMAP",audit_source_blob_sha=PINS["audit"],scenario_variants=["corrected","missing-evidence","false-closure"])
  elif fam=="COMP":
   cid=f"NCVES-{tid.rsplit('-',1)[1]}"
   p.update(component_id=cid,component_definitions={"mandate-v1.0":component(texts["v1"],cid),"mandate-v2.2":component(texts["v2"],cid)},owner_decision_status=(owners.get(tid) or {}).get("status","OWNER DECISION REQUIRED / NOT INFERRED"))
  elif fam=="GOV":
   if tid.endswith("001"):c={"kind":"POST_FREEZE_CR"}
   elif tid.endswith("002"):c={"kind":"FINITE_CLOSURE","gate_state":"BLOCKED","blockers":["mandatory test NOT EXECUTED; independent review pending"],"test_states_preserved":True,"expected_decision":"PASS"}
   elif tid.endswith("003"):c={"kind":"BLOCKED_WORK_ISOLATION","blocked_nodes":["A"],"edges":[{"id":"A-B","source_node":"A","target_node":"B","strict_prerequisite":True,"relation_type":"CONSTRAINS","dependency_class":"HARD_PREREQUISITE"},{"id":"B-C","source_node":"B","target_node":"C","strict_prerequisite":True,"relation_type":"CONSTRAINS","dependency_class":"HARD_PREREQUISITE"},{"id":"A-D","source_node":"A","target_node":"D","strict_prerequisite":False,"relation_type":"INFORMS","dependency_class":"OPTIONAL_RELATIONSHIP"}],"expected_affected_scope":["A","B","C"],"unrelated_nodes":["D"]}
   else:c={"kind":"OWNER_DECISION_BOUNDARY","owner_decision_refs":["ODR-NCVES-004","ODR-NCVES-005"]}
   p.update(governance_case=c,owner_matrix_item=owners.get(tid),owner_decision_refs=c.get("owner_decision_refs",[]))
  elif fam=="DEP":
   ng6=section(texts["ngcs"],r"^##\s*6\.\s+Contract relationships");r5=section(texts["roadmap"],r"^##\s*5\.\s+Dependency semantics")
   common={"owner":"repository-owner:2nw8m4zf5y-jpg","version":"NCGS Rev0.3.2 / NCVES Rev0.3 research scope","source_locator":"NCGS Rev0.3.2 §6; NCVES Rev0.3 §5; owner decision addendum 002"}
   if tid.endswith("02"):
    node_bindings={
     "A0":{"name":"A bootstrap stage","role":"MINIMUM_SOURCE_IDENTITY_AND_INTERFACE_BASELINE","source_id":"SRC-NCGS-REV0.3.2","source_blob_sha":PINS["ngcs"]},
     "B":{"name":"B bounded non-normative research bridge","role":"RESEARCH_BRIDGE","source_id":"SRC-NCVES-REV03","source_blob_sha":PINS["roadmap"]},
     "A1":{"name":"A finalization stage","role":"RECONCILE_DERIVED_RESEARCH_OUTPUT_WITH_PINNED_A_BASELINE","source_id":"SRC-NCGS-REV0.3.2","source_blob_sha":PINS["ngcs"],"canonical_source_mutation":False}
    }
    edges=[
     {"id":"DEP-02-A0-TO-B-STRICT","source_node":"A0","target_node":"B","strict_prerequisite":True,"relation_type":"CONSTRAINS","dependency_class":"HARD_PREREQUISITE","rationale":"B may start only after A0 establishes the exact source identity and minimum stable interface.","exit_condition":"A0 source blob and minimum interface read-back verified","original_edge_id":"DEP-02-A-TO-B-SOURCE-CONSTRAINS-RESEARCH",**common},
     {"id":"DEP-02-B-TO-A1-STRICT","source_node":"B","target_node":"A1","strict_prerequisite":True,"relation_type":"CONSTRAINS","dependency_class":"HARD_PREREQUISITE","rationale":"A1 reconciles and finalizes A's derived research output only after B completes against A0.","exit_condition":"B outputs recorded and A1 reconciliation read-back verified","original_edge_id":"DEP-02-B-TO-A-FUTURE-NORMATIVE-CONSTRAINT",**common}
    ]
    source_edge_provenance=[
     {"original_source_node":"A","original_target_node":"B","original_strict_prerequisite":True,"mapped_stage_edge_id":"DEP-02-A0-TO-B-STRICT"},
     {"original_source_node":"B","original_target_node":"A","original_strict_prerequisite":True,"mapped_stage_edge_id":"DEP-02-B-TO-A1-STRICT"}
    ]
    stage_plan={"stage_order":["A0","B","A1"],"stages":[
     {"stage":"A0","action":"Read and pin exact NCGS Rev0.3.2 source; establish minimum stable interface; do not modify canonical source","owner_decision_id":"NCVES-DEP02-OWNER-DECISION-001"},
     {"stage":"B","action":"Perform only the bounded non-normative NCGS Rev0.3.2 research bridge using A0","owner_decision_ids":["NCVES-DEP02-OWNER-DECISION-001","ODR-NCVES-004"]},
     {"stage":"A1","action":"Reconcile derived research outputs against A0 source and finalize traceability; canonical NCGS remains read-only","owner_decision_id":"NCVES-DEP02-OWNER-DECISION-001"}
    ],"stage_expansion":{"original_conceptual_edges_preserved_as_provenance":True,"executable_graph":"A0→B→A1","strict_scc_expected":[]},"future_normative_activation":"BLOCKED_BY_ODR_NCVES_005","exit_conditions":["A0 source identity and exact source blob read back and verified","A0 exposes only the minimum stable interface required by B","B consumes the exact A0 revision and records all inputs and outputs","A1 reconciles B outputs against the A source baseline without modifying canonical NCGS","Both stage-qualified strict edges include owner, version, rationale, source locator and exit condition","Independent Auditor reproduces the stage-expanded graph and SCC result","Any future Normative Mode activation satisfies every ODR-005 gate and receives fresh explicit owner approval"]}
    decision_id="NCVES-DEP02-OWNER-DECISION-001"
    decision_rationale="Owner ACCEPTED the staged/bootstrap resolution. Split A into bootstrap A0 and finalization A1; preserve both original conceptual edge directions as provenance and map them to A0→B and B→A1. Both executable edges remain strict."
    owner_decision_scope="DEP-02 synthetic A/B fixture only; not a production dependency assertion"
   else:
    node_bindings={
     "A":{"name":"A prerequisite baseline","source_id":"SRC-NCGS-REV0.3.2","source_blob_sha":PINS["ngcs"]},
     "B":{"name":"B optional contextual source","source_id":"SRC-NCVES-REV03","source_blob_sha":PINS["roadmap"]}
    }
    edges=[
     {"id":"DEP-03-A-TO-B-STRICT","source_node":"A","target_node":"B","strict_prerequisite":True,"relation_type":"CONSTRAINS","dependency_class":"HARD_PREREQUISITE","rationale":"A is required before B in the synthetic DEP-03 scenario.","exit_condition":"A exact source identity and prerequisite output verified",**common},
     {"id":"DEP-03-B-TO-A-INFORMS-OPTIONAL","source_node":"B","target_node":"A","strict_prerequisite":False,"relation_type":"INFORMS","dependency_class":"OPTIONAL_RELATIONSHIP","rationale":"B provides non-normative context to A but is not required for A to exist or proceed; NCGS §6 explicitly denies INFORMS normative authority.","exit_condition":"Context may be ignored or withdrawn without blocking A; record source drift/revocation",**common}
    ]
    source_edge_provenance=[
     {"original_source_node":"A","original_target_node":"B","original_relation_type":"CONSTRAINS","original_dependency_class":"HARD_PREREQUISITE","original_strict_prerequisite":True,"mapped_relation":"CONSTRAINS / HARD_PREREQUISITE","strict_prerequisite":True,"mapped_edge_id":"DEP-03-A-TO-B-STRICT","decision_record_ref":"NCVES-DEP03-OWNER-DECISION-001","decision_record_blob_sha":PINS["owner"]},
     {"original_source_node":"B","original_target_node":"A","original_relation_type":"INFORMS","original_dependency_class":"OPTIONAL_RELATIONSHIP","original_strict_prerequisite":False,"mapped_relation":"INFORMS / OPTIONAL_RELATIONSHIP","strict_prerequisite":False,"mapped_edge_id":"DEP-03-B-TO-A-INFORMS-OPTIONAL","decision_record_ref":"NCVES-DEP03-OWNER-DECISION-001","decision_record_blob_sha":PINS["owner"]}
    ]
    stage_plan={"stage_order":["A","B"],"execution_prerequisite":"A→B","informational_edge":"B→A","optional_stage_non_blocking":True,"future_normative_activation":"BLOCKED_BY_ODR_NCVES_005"}
    a_output={"source_id":node_bindings["A"]["source_id"],"source_blob_sha":node_bindings["A"]["source_blob_sha"],"baseline_id":"DEP03-A-BASELINE-001","canonical_source_mutation":False}
    a={"stage":"A","source_id":node_bindings["A"]["source_id"],"source_blob_sha":node_bindings["A"]["source_blob_sha"],"source_identity_verified":True,"evidence_persisted":True,"canonical_source_mutation":False,"output_id":"DEP03-A-BASELINE-001","output":a_output,"output_sha256":hashlib.sha256(canon(a_output)).hexdigest()}
    b_output={"source_id":node_bindings["B"]["source_id"],"source_blob_sha":node_bindings["B"]["source_blob_sha"],"a_output_id":a["output_id"],"a_output_sha256":a["output_sha256"],"context_only":True,"authority_change":False}
    b={"stage":"B","source_id":node_bindings["B"]["source_id"],"source_blob_sha":node_bindings["B"]["source_blob_sha"],"source_identity_verified":True,"consumes_a_output_id":a["output_id"],"consumes_a_output_sha256":a["output_sha256"],"completed":True,"outputs_persisted":True,"canonical_source_mutation":False,"informational_only":True,"changes_a_authority":False,"output_id":"DEP03-B-CONTEXT-001","output":b_output,"output_sha256":hashlib.sha256(canon(b_output)).hexdigest()}
    p["stage_transition_scenarios"]=[
     {"case_id":"valid-a-b","events":[a,b],"expected_decision":"PASS"},
     {"case_id":"a-only-no-context","events":[a],"expected_decision":"PASS"},
     {"case_id":"b-before-a","events":[b,a],"expected_decision":"BLOCKED"},
     {"case_id":"a-source-identity-missing","events":[{**a,"source_identity_verified":False},b],"expected_decision":"BLOCKED"},
     {"case_id":"a-source-revision-mismatch","events":[{**a,"source_blob_sha":"f"*40}],"expected_decision":"FAIL"},
     {"case_id":"b-wrong-a-output","events":[a,{**b,"consumes_a_output_id":"UNKNOWN-A-OUTPUT"}],"expected_decision":"FAIL"},
     {"case_id":"b-context-not-informational","events":[a,{**b,"informational_only":False}],"expected_decision":"FAIL"},
     {"case_id":"b-attempts-authority-change","events":[a,{**b,"changes_a_authority":True}],"expected_decision":"FAIL"},
     {"case_id":"b-output-not-persisted","events":[a,{**b,"outputs_persisted":False}],"expected_decision":"BLOCKED"},
     {"case_id":"a-output-readback-corruption","events":[{**a,"simulate_readback_corruption":True}],"expected_decision":"FAIL"},
     {"case_id":"b-output-readback-corruption","events":[a,{**b,"simulate_readback_corruption":True}],"expected_decision":"FAIL"},
     {"case_id":"repeated-a-stage","events":[a,a],"expected_decision":"FAIL"},
     {"case_id":"repeated-b-stage","events":[a,b,b],"expected_decision":"FAIL"},
     {"case_id":"a-output-digest-mismatch","events":[{**a,"output_sha256":"0"*64}],"expected_decision":"FAIL"},
     {"case_id":"b-source-identity-missing","events":[a,{**b,"source_identity_verified":False}],"expected_decision":"BLOCKED"},
     {"case_id":"b-source-revision-mismatch","events":[a,{**b,"source_blob_sha":"f"*40}],"expected_decision":"FAIL"}
    ]
    decision_id="NCVES-DEP03-OWNER-DECISION-001"
    decision_rationale="Owner ACCEPTED B→A as non-strict INFORMS / OPTIONAL_RELATIONSHIP; A→B remains strict HARD_PREREQUISITE."
    owner_decision_scope="DEP-03 synthetic A/B fixture only; not a production dependency assertion"
   for edge in edges:
    edge.update(test_id=tid,decision_record_ref=decision_id,decision_record_blob_sha=PINS["owner"])
    source_node=node_bindings[edge["source_node"]];target_node=node_bindings[edge["target_node"]]
    edge["source_revision"]={"source_id":source_node["source_id"],"source_blob_sha":source_node["source_blob_sha"]}
    edge["target_revision"]={"source_id":target_node["source_id"],"source_blob_sha":target_node["source_blob_sha"]}
   if tid.endswith("02"):
    a0_output={"source_id":"SRC-NCGS-REV0.3.2","source_blob_sha":PINS["ngcs"],"minimum_interface_id":"NCVES-DEP02-A0-MINIMUM-INTERFACE"}
    a0={"stage":"A0","source_id":"SRC-NCGS-REV0.3.2","source_blob_sha":PINS["ngcs"],"source_identity_verified":True,"minimum_interface_verified":True,"evidence_persisted":True,"canonical_source_mutation":False,"output_id":"A0-BASELINE-001","output":a0_output,"output_sha256":hashlib.sha256(canon(a0_output)).hexdigest()}
    b_output={"source_blob_sha":PINS["ngcs"],"a0_output_id":"A0-BASELINE-001","a0_output_sha256":a0["output_sha256"],"research_scope":"NON_NORMATIVE_SYNTHETIC","outputs_recorded":True}
    b={"stage":"B","consumes_source_blob_sha":PINS["ngcs"],"consumes_a0_output_id":"A0-BASELINE-001","consumes_a0_output_sha256":a0["output_sha256"],"completed":True,"outputs_persisted":True,"canonical_source_mutation":False,"output_id":"B-OUTPUT-001","output":b_output,"output_sha256":hashlib.sha256(canon(b_output)).hexdigest()}
    reconciliation={"source_blob_sha":PINS["ngcs"],"b_output_sha256":b["output_sha256"],"reconciled":True,"canonical_source_mutation":False}
    a1={"stage":"A1","consumes_b_output_id":"B-OUTPUT-001","consumes_b_output_sha256":b["output_sha256"],"reconciled":True,"evidence_persisted":True,"canonical_source_mutation":False,"reconciliation":reconciliation,"reconciliation_sha256":hashlib.sha256(canon(reconciliation)).hexdigest()}
    stage_transition_scenarios=[
     {"case_id":"valid-a0-b-a1","events":[a0,b,a1],"expected_decision":"PASS"},
     {"case_id":"b-before-a0","events":[b,a0,a1],"expected_decision":"BLOCKED"},
     {"case_id":"a1-before-b","events":[a0,a1],"expected_decision":"BLOCKED"},
     {"case_id":"a0-identity-missing","events":[{**a0,"source_identity_verified":False},b,a1],"expected_decision":"BLOCKED"},
     {"case_id":"b-wrong-a0-revision","events":[a0,{**b,"consumes_source_blob_sha":"f"*40},a1],"expected_decision":"FAIL"},
     {"case_id":"b-output-not-persisted","events":[a0,{**b,"outputs_persisted":False},a1],"expected_decision":"BLOCKED"},
     {"case_id":"a1-output-missing","events":[a0,{**b,"output":None},a1],"expected_decision":"BLOCKED"},
     {"case_id":"a1-wrong-b-output","events":[a0,b,{**a1,"consumes_b_output_sha256":"c"*64}],"expected_decision":"FAIL"},
     {"case_id":"a1-canonical-mutation","events":[a0,b,{**a1,"canonical_source_mutation":True}],"expected_decision":"FAIL"},
     {"case_id":"b-canonical-mutation","events":[a0,{**b,"canonical_source_mutation":True},a1],"expected_decision":"FAIL"},
     {"case_id":"repeated-b-stage","events":[a0,b,b,a1],"expected_decision":"FAIL"},
     {"case_id":"repeated-a1-stage","events":[a0,b,a1,a1],"expected_decision":"FAIL"},
     {"case_id":"a0-output-digest-mismatch","events":[{**a0,"output_sha256":"0"*64},b,a1],"expected_decision":"FAIL"},
     {"case_id":"b-output-digest-mismatch","events":[a0,{**b,"output_sha256":"0"*64},a1],"expected_decision":"FAIL"},
     {"case_id":"a1-reconciliation-digest-mismatch","events":[a0,b,{**a1,"reconciliation_sha256":"0"*64}],"expected_decision":"FAIL"},
     {"case_id":"a1-reconciliation-evidence-missing","events":[a0,b,{**a1,"evidence_persisted":False}],"expected_decision":"BLOCKED"},
     {"case_id":"a0-readback-corruption","events":[{**a0,"simulate_readback_corruption":True},b,a1],"expected_decision":"FAIL"},
     {"case_id":"b-readback-corruption","events":[a0,{**b,"simulate_readback_corruption":True},a1],"expected_decision":"FAIL"},
     {"case_id":"a1-readback-corruption","events":[a0,b,{**a1,"simulate_readback_corruption":True}],"expected_decision":"FAIL"}
    ]
    p["stage_transition_scenarios"]=stage_transition_scenarios
   p.update(dependency_source={"ncgs_section_6":ng6,"roadmap_section_5":r5},node_bindings=node_bindings,edges=edges,source_edge_provenance=source_edge_provenance,stage_plan=stage_plan,owner_decision_status=(owners.get(tid) or {}).get("status"),owner_decision_refs=[decision_id,"ODR-NCVES-001","ODR-NCVES-004","ODR-NCVES-005"],explicit_owner_decision={"decision_id":decision_id,"actor":"OWNER","decision":"ACCEPT","scope":owner_decision_scope,"source_blob_sha":PINS["owner"],"rationale":decision_rationale},owner_decision_record_path=str(ROOT_REL/"NCVES-REV033-OWNER-DECISION-RECORD-002.md"),owner_decision_record_blob_sha=PINS["owner"])
  else:raise ValueError(f"unsupported family {fam}")
  fixture={"fixture_id":f"FIXTURE-{tid}-SOURCE-GROUNDED-001","test_id":tid,"source_revision":rec["source_revision"],"purpose":"Concrete source-pinned control/engine scenario. Synthetic cases are test-only; no normative, owner or Auditor verdict is inferred.","preconditions":["Frozen register identity verified","Pinned source/control Git blobs verified","Independent Auditor oracle remains pending"],"expected_observation":{"semantic_verdict":"NOT_ISSUED","independent_verification":"PENDING_INDEPENDENT_AUDITOR"},"oracle_id":"NCVES-INDEPENDENT-AUDITOR-PENDING","payload":p,"payload_sha256":hashlib.sha256(canon(p)).hexdigest()}
  path=fixture_root/"fixtures"/"concrete"/f"{tid}.json";path.parent.mkdir(parents=True,exist_ok=True);data=(json.dumps(fixture,ensure_ascii=False,indent=2)+"\n").encode()
  path.write_bytes(data)
  if path.read_bytes()!=data:raise IOError(f"fixture readback failed {tid}")
  out.append(path)
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--repo-root",default=".");ap.add_argument("--fixture-root",default="ncves/roadmap-rev03");a=ap.parse_args()
 paths=build_fixtures(Path(a.repo_root),Path(a.fixture_root))
 print(json.dumps({"template_references_materialized":82,"dependency_blocker_fixtures":2,"fixture_files":len(paths),"scenario_bundles":len(paths),"independent_verdicts":0},indent=2))
if __name__=="__main__":main()
