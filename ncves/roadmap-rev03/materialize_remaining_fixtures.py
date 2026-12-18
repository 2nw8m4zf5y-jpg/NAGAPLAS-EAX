"""Expand 82 frozen template references and two DEP blockers into concrete source-pinned bundles."""
from __future__ import annotations
import argparse,hashlib,json,re
from pathlib import Path
from typing import Any
ROOT_REL=Path("ncves/roadmap-rev03")
PINS={"register":"d741c5604ab8c32c03fa821eda8a22b6624bafe9","frozen":"92368014d371a1a1ac90daca9be4af2d2c8762c6","roadmap":"26466bc925c9cf2a4781671024bd00344413a4fe","ngcs":"2eab2b84e087d60aba96e736aa000d7ae119d95d","phase":"9c203d4d1f5612e6d57e73712152ca579c88affd","v1":"cdd575404e3501025fb6ebb32f206177e1c6e140","v2":"ca403eef0038da3d074d17f020893925d98ba2b2","audit":"4e90855f1923f4f8ba47f6d3d836f3400c7a62c3","owner":"a6771548737126a3d2919cd195610a3bb2870f7c","matrix":"5ca3baa6f429ed763dc0bb07dd5177764d436d57","odr_decisions":"42ef98df0eb228afe94e894b15cede3f156f41af","odr_register":"6b845391b3d0732965ce1de2c5d063d5b6f049b1","findings":"3fd1f9e7d2e037b327539fccc1e95f2e1b421b9a","crosswalk":"f16461744d716af7b14e4eeb6114bc001447cef8"}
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
 return [{"case_id":"entry","input":entry,"expected_decision":"BLOCKED"},{"case_id":"valid-output","input":good(),"expected_decision":"PASS"},{"case_id":"missing-output","input":missing,"expected_decision":"BLOCKED"},{"case_id":"missing-test","input":missing_test,"expected_decision":"BLOCKED"},{"case_id":"stale-source","input":stale,"expected_decision":"BLOCKED"}]
def gate_cases(owner:bool):
 good={"source_current":True,"outputs_verified":True,"mandatory_tests":[{"test_id":"SYNTHETIC-GATE","status":"PASS"}],"owner_decision_required":owner,"owner_decision_evidence":{"actor":"OWNER","decision_id":"SYNTHETIC-ONLY","source_blob_sha":"SYNTHETIC-ONLY"} if owner else None,"independent_review_required":True,"independent_review_evidence":{"actor":"AUDITOR","review_id":"SYNTHETIC-ONLY","reviewed_sha":"SYNTHETIC-ONLY"},"evidence_readback_verified":True,"closure_recorded":False}
 fail=json.loads(json.dumps(good));fail["mandatory_tests"][0]["status"]="FAIL";fail["closure_recorded"]=True
 blocked=json.loads(json.dumps(good));blocked["mandatory_tests"][0]["status"]="NOT_EXECUTED";blocked["independent_review_evidence"]=None
 return [{"case_id":"pass","input":good,"expected_decision":"PASS"},{"case_id":"fail","input":fail,"expected_decision":"FAIL"},{"case_id":"blocked","input":blocked,"expected_decision":"BLOCKED"}]
def build_fixtures(repo_root:Path,fixture_root:Path):
 repo_root=repo_root.resolve();fixture_root=fixture_root.resolve();base=repo_root/ROOT_REL
 paths={"register":"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json","frozen":"NCVES_REV03_MASTER_TEST_REGISTER.json","roadmap":"sources/SRC-NCVES-REV03.md","ngcs":"sources/SRC-NCGS-REV0.3.2.md","phase":"sources/SRC-NCVES-PHASE-GATE-SPEC-v0.2.md","v1":"sources/SRC-NCVES-MANDATE-V1.0.md","v2":"sources/SRC-NCVES-MANDATE-V2.2.md","audit":"sources/SRC-NCVES-REV02-AUDIT.md","owner":"NCVES-REV033-OWNER-DECISION-RECORD-001.md","matrix":"NCVES_REV03_OWNER_DECISION_EVIDENCE_MATRIX_v0.3.json","odr_decisions":"../roadmap-rev02/NCVES_OWNER_DECISIONS_2026-12-17_v0.1.md","odr_register":"../roadmap-rev02/NCVES_OWNER_DECISION_REGISTER_v0.3.md","findings":"NCVES_REV03_FINDINGS_CORRECTION_REGISTER_v0.1.json","crosswalk":"NCVES_REV03_AC_ENGINE_TEST_CROSSWALK_v0.1.json"}
 texts={k:checked(repo_root,str(ROOT_REL/v),PINS[k]) for k,v in paths.items()}
 reg=json.loads(texts["register"]);matrix=json.loads(texts["matrix"]);cross=json.loads(texts["crosswalk"])
 if len(reg["tests"])!=250 or cross["register_blob_sha"]!=PINS["register"]:raise ValueError("frozen register/crosswalk identity mismatch")
 owners={x["test_id"]:x for x in matrix.get("items",[])};methods={x["test_id"]:x["method_selectors"] for x in cross["mappings"]}
 road_lines=texts["roadmap"].splitlines();ng_lines=texts["ngcs"].splitlines()
 source_paths={"SRC-NCVES-REV03":"sources/SRC-NCVES-REV03.md","SRC-NCGS-REV0.3.2":"sources/SRC-NCGS-REV0.3.2.md","SRC-NCVES-PHASE-GATE-SPEC-v0.2":"sources/SRC-NCVES-PHASE-GATE-SPEC-v0.2.md","SRC-NCVES-MANDATE-V1.0":"sources/SRC-NCVES-MANDATE-V1.0.md","SRC-NCVES-MANDATE-V2.2":"sources/SRC-NCVES-MANDATE-V2.2.md","SRC-NCVES-REV02-AUDIT":"sources/SRC-NCVES-REV02-AUDIT.md"}
 source_pins={sid:{"path":str(ROOT_REL/path),"blob_sha":sha} for sid,path,sha in [("SRC-NCVES-REV03",source_paths["SRC-NCVES-REV03"],PINS["roadmap"]),("SRC-NCGS-REV0.3.2",source_paths["SRC-NCGS-REV0.3.2"],PINS["ngcs"]),("SRC-NCVES-PHASE-GATE-SPEC-v0.2",source_paths["SRC-NCVES-PHASE-GATE-SPEC-v0.2"],PINS["phase"]),("SRC-NCVES-MANDATE-V1.0",source_paths["SRC-NCVES-MANDATE-V1.0"],PINS["v1"]),("SRC-NCVES-MANDATE-V2.2",source_paths["SRC-NCVES-MANDATE-V2.2"],PINS["v2"]),("SRC-NCVES-REV02-AUDIT",source_paths["SRC-NCVES-REV02-AUDIT"],PINS["audit"])]}
 controls={k:{"path":str(ROOT_REL/paths[k]),"blob_sha":PINS[k]} for k in ("owner","matrix","findings","crosswalk","odr_decisions","odr_register")}
 targets=[x for x in reg["tests"] if "{" in x.get("fixture","") or x["test_id"] in {"NCVES-RM-DEP-02","NCVES-RM-DEP-03"}]
 if len(targets)!=84:raise ValueError(f"expected 82 templates + DEP-02/03; got {len(targets)}")
 out=[]
 for rec in targets:
  tid=rec["test_id"];fam=tid.split("-")[2];p={"family":fam,"register_blob_sha":PINS["register"],"source_pins":source_pins,"control_pins":controls}
  if fam in {"PHASE","GATE"}:
   n=tid.rsplit("-",1)[1]
   if fam=="PHASE":
    sec=section(texts["phase"],rf"^###\s+PH-{n}\s+—")
    p.update(phase_id=f"PH-{n}",spec_section={"source_blob_sha":PINS["phase"],"status":"DRAFT / NOT APPROVED","text":sec},scenario_cases=phase_cases("owner decision" in sec.lower()))
   else:
    gid=f"ROADMAP-GATE-{n}";sec=section(texts["phase"],rf"^###\s+{gid}\s+—")
    p.update(gate_id=gid,spec_section={"source_blob_sha":PINS["phase"],"status":"DRAFT / NOT APPROVED","text":sec},scenario_cases=gate_cases("owner decision" in sec.lower()))
  elif fam=="AC":
   req=rec["requirement_id"];rows=[x for x in ng_lines if x.startswith("| "+req+" |")]
   if len(rows)!=1:raise ValueError(f"{tid}: exact NCGS AC row not unique")
   blocked=None
   if tid.endswith("018"):blocked={"reason":"ODR-NCVES-002 OPTION C explicitly keeps normative readiness blocked until the ordinary AC-018 sequence is unambiguous or a controlled amendment is approved; the Rev0.2.0-only §24.10 exception must not be reused.","authority_required":"OWNER_DECISION_RECORDED_ODR_NCVES_002","owner_decision_id":"ODR-NCVES-002"}
   if tid.endswith("022"):blocked={"reason":"ODR-NCVES-004 authorizes NCGS Rev0.3.2 as the single pilot and explicitly selects no other contract; general Phase B remains CLOSED pending NCVES bootstrap acceptance and separate owner scope selection.","authority_required":"OWNER_DECISION_RECORDED_ODR_NCVES_004","owner_decision_id":"ODR-NCVES-004"}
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
   node_bindings={"A":{"name":"NCGS Rev0.3.2 exact source baseline","source_id":"SRC-NCGS-REV0.3.2","source_blob_sha":PINS["ngcs"]},"B":{"name":"NCVES Rev0.3 bounded non-normative research bridge","source_id":"SRC-NCVES-REV03","source_blob_sha":PINS["roadmap"]}}
   common={"owner":"OWNER","version":"NCGS Rev0.3.2 / NCVES Rev0.3 research scope","source_locator":"NCGS Rev0.3.2 §6; NCVES Rev0.3 §5; ODR-NCVES-001/004/005"}
   if tid.endswith("02"):
    edges=[{"id":"DEP-02-A-TO-B-SOURCE-CONSTRAINS-RESEARCH","source_node":"A","target_node":"B","strict_prerequisite":True,"relation_type":"CONSTRAINS","dependency_class":"HARD_PREREQUISITE","rationale":"The authorized research bridge is constrained to the exact pinned NCGS Rev0.3.2 source revision.","exit_condition":"Exact NCGS source blob read-back and pin verified",**common},{"id":"DEP-02-B-TO-A-FUTURE-NORMATIVE-CONSTRAINT","source_node":"B","target_node":"A","strict_prerequisite":True,"relation_type":"CONSTRAINS","dependency_class":"HARD_PREREQUISITE","rationale":"Future Normative Mode requires NCVES bootstrap acceptance, independent audit and fresh owner approval under ODR-005.","exit_condition":"All ODR-005 activation gates and fresh explicit owner approval",**common}]
    stage_plan={"stage_order":["A","B"],"stages":[{"stage":"A","action":"Read and pin exact NCGS Rev0.3.2 source revision","owner_decision_id":"ODR-NCVES-004"},{"stage":"B","action":"Conduct non-normative dependency/semantic research bridge only","owner_decision_ids":["ODR-NCVES-001","ODR-NCVES-004"]}],"future_normative_activation":"BLOCKED_BY_ODR_NCVES_005","exit_conditions":["NCVES bootstrap acceptance for exact revision and scope","Exact NCGS revision and spec_hash","Authoritative lifecycle metadata and append-only events proving APPROVED and ACTIVE","Completed compatibility and impact assessment","All affected mandatory tests with reproducible evidence and no unresolved blocking/HIGH finding","Independent Auditor review of exact revisions, tests and evidence","Fresh explicit owner approval naming exact revisions, scope and activation date"]}
   else:
    edges=[{"id":"DEP-03-A-TO-B-INFORMS-RESEARCH","source_node":"A","target_node":"B","strict_prerequisite":False,"relation_type":"INFORMS","dependency_class":"OPTIONAL_RELATIONSHIP","rationale":"ODR-004 authorizes non-normative research only; NCGS §6 defines INFORMS as contextual information, not authority.","exit_condition":"Research authorization expiry/revocation or source drift; no canonical source change",**common},{"id":"DEP-03-B-TO-A-FUTURE-NORMATIVE-CONSTRAINT","source_node":"B","target_node":"A","strict_prerequisite":True,"relation_type":"CONSTRAINS","dependency_class":"HARD_PREREQUISITE","rationale":"ODR-005 requires NCVES bootstrap acceptance and fresh owner approval before any future Normative Mode activation.","exit_condition":"All ODR-005 activation gates and fresh explicit owner approval",**common}]
    stage_plan={"stage_order":["A","B"],"research_edge":"A-TO-B-INFORMS-RESEARCH","future_normative_edge":"B-TO-A-FUTURE-NORMATIVE-CONSTRAINT","future_normative_activation":"BLOCKED_BY_ODR_NCVES_005"}
   p.update(dependency_source={"ncgs_section_6":ng6,"roadmap_section_5":r5},node_bindings=node_bindings,edges=edges,stage_plan=stage_plan,owner_decision_status=(owners.get(tid) or {}).get("status"),owner_decision_refs=["ODR-NCVES-001","ODR-NCVES-004","ODR-NCVES-005"],explicit_owner_decision={"decision_id":"ODR-NCVES-004","actor":"OWNER","decision":"AUTHORIZE","scope":"NCGS Rev0.3.2 only; bounded non-normative Research Mode; authorized EAX research branch","source_blob_sha":PINS["ngcs"],"rationale":"ODR-004 authorizes source pinning, non-normative dependency research and synthetic fixtures; ODR-001 defines the staged bridge; ODR-005 defers Normative Mode."})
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
