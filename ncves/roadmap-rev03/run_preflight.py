from __future__ import annotations
import hashlib, json, re, sys, unittest
from pathlib import Path
from typing import Any
from functional_runner import validate_fixture

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
FROZEN_REGISTER=ROOT/"NCVES_REV03_MASTER_TEST_REGISTER.json"
REGISTER=ROOT/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
MANIFEST=ROOT/"sources"/"NCVES_REV03_SOURCE_SNAPSHOT_MANIFEST_v0.2.json"
FROZEN_REGISTER_BLOB="92368014d371a1a1ac90daca9be4af2d2c8762c6"
REGISTER_BLOB="d741c5604ab8c32c03fa821eda8a22b6624bafe9"
MANIFEST_BLOB="caeb6f83adff153a13f049e79f8da8d08ccb73f8"
PACKET_FILENAME="NCVES_REV03_AUDITOR_REVIEW_PACKET_v0.6.json"
LOCATOR_FILENAME="NCVES_REV03_LOCATOR_SEMANTIC_REVIEW_v0.3.json"
REPORT_FILENAME="NCVES_REV03_AUTOMATED_PREFLIGHT_REPORT_v0.5.json"
COUNT=250
LOCATOR_PIN={
 "source_id":"SRC-NCVES-REV02-AUDIT-LOCATOR",
 "repository":"2nw8m4zf5y-jpg/NAGAPLAS-EAX",
 "path":"ncves/отчет аудитора/NCVES_RM_AUDIT_001_Independent_Audit_Report_v1.0.md",
 "commit_sha":"8e83647e618dbdcdc81d3e50f1647b872025004a",
 "blob_sha":"dbd076dd15215aa0b0efd5c434ae1be32c0c7970",
 "snapshot_path":"ncves/roadmap-rev03/sources/SRC-NCVES-REV02-AUDIT-LOCATOR.md",
 "binding_role":"LOCATOR_ONLY_SUPPLEMENT",
 "locator_aliases":["NCVES_RM_AUDIT_001_Independent_Audit_Report_v1.0.md"]
}
REQUIRED_FIELDS=("requirement_id","phase_id","gate_id","preconditions","fixture","procedure","expected_output","pass_oracle","fail_oracle","blocked_condition","evidence_path","source_bindings","observation_method","oracle_author","oracle_source","assumptions","independence_boundary","common_mode_dependencies","evidence_identity","test_specification_status","result_status","independent_verification_status","classification")

def blob_sha(data:bytes)->str:
 return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()

def need(ok:bool,message:str)->None:
 if not ok: raise AssertionError(message)

LOCATOR_SEMANTIC_CROSSWALK_BLOB="cd824ac3a36d8e6f22b543590f0c4850c40c793d"
CANDIDATE_ROADMAP_BLOB="8744b28b6f9d0a246e82a2b40c255fb685d7ab6a"

def load_locator_semantic_crosswalk()->tuple[dict[str,Any],dict[str,Any]]:
 cross_path=ROOT/"NCVES_REV03_LOCATOR_SEMANTIC_CROSSWALK_v0.5.json"
 cross_raw=cross_path.read_bytes()
 need(blob_sha(cross_raw)==LOCATOR_SEMANTIC_CROSSWALK_BLOB,"Rev0.3 locator semantic crosswalk blob changed.")
 cross=json.loads(cross_raw.decode("utf-8"))
 source=cross.get("candidate_roadmap_source",{})
 candidate_path=ROOT/"sources"/"SRC-NCVES-REV03-REV0.3.3.md"
 candidate_raw=candidate_path.read_bytes()
 need(blob_sha(candidate_raw)==CANDIDATE_ROADMAP_BLOB,"Rev0.3.3 candidate roadmap snapshot blob changed.")
 need(source.get("blob_sha")==CANDIDATE_ROADMAP_BLOB and source.get("revision")=="0.3.3","Locator crosswalk candidate roadmap identity mismatch.")
 lines=candidate_raw.decode("utf-8").splitlines()
 locators=cross.get("locators",[])
 expected={f"NCVES-RM-ADV-{i:02d}" for i in range(1,18)}
 need(len(locators)==17 and {x.get("test_id") for x in locators}==expected,"Locator semantic crosswalk must bind exactly ADV-01..ADV-17.")
 for item in locators:
  loc=item.get("candidate_control_locator",{})
  line=loc.get("line")
  need(isinstance(line,int) and 1<=line<=len(lines),f"{item.get('test_id')}: candidate control line is invalid.")
  need(lines[line-1]==item.get("candidate_control_text"),f"{item.get('test_id')}: candidate control text differs from pinned roadmap.")
 return cross,source

def validate_oracle_metadata(record:dict[str,Any])->None:
 tid=record.get("test_id","<unknown>")
 need("independent_oracle_required" in record,f"{tid}: missing independent_oracle_required; frozen-register correction requires an approved CR.")
 need(record["independent_oracle_required"] is True,f"{tid}: independent_oracle_required must be true for this mandatory record.")

def validate_manifest_identity(raw:bytes)->dict[str,Any]:
 need(blob_sha(raw)==MANIFEST_BLOB,"Source snapshot manifest blob SHA changed; do not trust self-updated source pins.")
 manifest=json.loads(raw.decode("utf-8"))
 need(manifest.get("manifest_id")=="NCVES-REV03-SOURCE-SNAPSHOT-MANIFEST-002","Wrong source snapshot manifest identity.")
 need(manifest.get("frozen_register_blob_sha")==FROZEN_REGISTER_BLOB,"Manifest does not bind the frozen register blob.")
 successor=next((x for x in manifest.get("register_lineage",[]) if x.get("revision")=="0.3.2"),None)
 need(successor is not None and successor.get("blob_sha")==REGISTER_BLOB,"Manifest does not bind the v0.3.2 successor register.")
 return manifest

def safe_snapshot_file(relative_path:str)->Path:
 rel=Path(relative_path)
 need(not rel.is_absolute() and ".." not in rel.parts,f"Unsafe snapshot path: {relative_path}")
 candidate=(REPO/rel).resolve()
 need(candidate.is_relative_to(REPO.resolve()),f"Snapshot path escapes repository: {relative_path}")
 need(candidate.is_file(),f"Snapshot file missing: {relative_path}")
 return candidate

def validate_locator(locator:dict[str,Any],locator_sources:dict[str,Any])->dict[str,Any]:
 document=locator.get("document")
 entry=next((x for x in locator_sources.values() if document in x.get("locator_aliases",[]) or document==Path(x["path"]).name),None)
 need(entry is not None,f"Unpinned source locator document: {document}")
 lines=entry["lines"]
 start,end=int(locator["line_start"]),int(locator["line_end"])
 need(1<=start<=end<=len(lines),f"Locator line range out of bounds: {document}:{start}-{end}")
 excerpt="\n".join(lines[start-1:end])
 need(any(line.strip() for line in lines[start-1:end]),f"Locator points to blank lines: {document}:{start}-{end}")
 section_match=re.search(r"(\d+)",str(locator.get("section","")))
 need(section_match is not None,f"Locator section is not parseable: {locator.get('section')}")
 expected_section=section_match.group(1)
 headings=[]
 for index,line in enumerate(lines[:start],start=1):
  match=re.match(r"^#{1,6}\s+(\d+)\.\s+",line)
  if match: headings.append((index,match.group(1)))
 nearest=headings[-1][1] if headings else None
 need(nearest==expected_section,f"Locator section mismatch: declared §{expected_section}, nearest source heading is {nearest}")
 return {"source_id":entry["source_id"],"path":entry["path"],"line_start":start,"line_end":end,"section":f"§{expected_section}","excerpt":excerpt,"content_integrity":"VERIFIED","semantic_support":"NOT ASSESSED; INDEPENDENT AUDITOR REQUIRED"}

def load_sources():
 manifest=validate_manifest_identity(MANIFEST.read_bytes())
 sources,locators={},{}
 for collection,target in ((manifest["sources"],sources),(manifest["locator_only_sources"],locators)):
  for src in collection:
   sid=src["source_id"]
   need(sid not in target,f"Duplicate source identity: {sid}")
   for field in ("repository","path","commit_sha","blob_sha","snapshot_path"):
    need(isinstance(src.get(field),str) and src[field],f"{sid}: missing source identity field {field}")
   need(re.fullmatch(r"[0-9a-f]{40}",src["commit_sha"]) is not None,f"{sid}: malformed commit SHA")
   need(re.fullmatch(r"[0-9a-f]{40}",src["blob_sha"]) is not None,f"{sid}: malformed Git blob SHA")
   raw=safe_snapshot_file(src["snapshot_path"]).read_bytes()
   need(blob_sha(raw)==src["blob_sha"],f"Source snapshot SHA mismatch: {sid}")
   decoded=raw.decode("utf-8")
   target[sid]={**src,"text":decoded,"lines":decoded.splitlines()}
 need(len(sources)==6,"Expected exactly six primary source snapshots.")
 need(len(locators)==1,"Expected exactly one locator-only supplemental source.")
 actual=next(iter(locators.values()))
 for field,expected in LOCATOR_PIN.items():
  need(actual.get(field)==expected,f"Locator source identity drift: {field}")
 return manifest,sources,locators

def validate_record(record:dict[str,Any],sources:dict[str,Any],locator_sources:dict[str,Any])->None:
 tid=record.get("test_id","<unknown>")
 for field in REQUIRED_FIELDS: need(record.get(field) not in (None,"",[]),f"{tid}: missing {field}")
 validate_oracle_metadata(record)
 need(record["classification"]=="MANDATORY",tid+": not mandatory")
 need(record["execution_status"]=="NOT EXECUTED" and record["result_status"]=="NOT OBSERVED" and record["independent_verification_status"]=="NOT VERIFIED",tid+": frozen execution state was altered")
 fixture=record["fixture"]
 need(isinstance(fixture,str) and fixture.startswith("fixtures/") and ".." not in Path(fixture).parts,tid+": unsafe fixture reference")
 need("Independent Auditor" in record["oracle_author"],tid+": Auditor oracle authority missing")
 need(bool(record["independence_boundary"]) and bool(record["common_mode_dependencies"]),tid+": incomplete oracle independence metadata")
 bound=set()
 for binding in record["source_bindings"]:
  sid=binding["source_id"]
  need(sid in sources,tid+": missing source pin "+sid)
  source=sources[sid]
  for field in ("repository","path","commit_sha","blob_sha"):
   need(binding.get(field)==source[field],f"{tid}: source mismatch {sid}.{field}")
  need(binding["commit_sha"] in record["source_revision"] and binding["blob_sha"] in record["source_revision"],tid+": exact source revision pin absent")
  bound.add(binding["blob_sha"])
 for oracle in record["oracle_source"]:
  need(any(oracle.get("commit_sha")==binding.get("commit_sha") and oracle.get("blob_sha")==binding.get("blob_sha") and oracle.get("path")==binding.get("path") for binding in record["source_bindings"]),tid+": oracle source not bound")
 need(bound.issubset(set(record["evidence_identity"].get("required_source_blob_shas",[]))),tid+": evidence hash list incomplete")
 if record.get("source_locator"): validate_locator(record["source_locator"],locator_sources)
 if tid.startswith("NCVES-RM-NCGS-OBL-"):
  source=sources["SRC-NCGS-REV0.3.2"]
  match=re.search(r"line\s+(\d+)"," ".join(record["procedure"]))
  need(match is not None,tid+": exact NCGS line missing")
  line=int(match.group(1))
  need(1<=line<=len(source["lines"]),tid+": NCGS line out of bounds")
  need(any(text.strip() for text in source["lines"][max(0,line-3):min(len(source["lines"]),line+2)]),tid+": NCGS line has no context")

def make_case(record):
 def run(self): self.check_record(record)
 run.__name__="test_"+re.sub(r"[^A-Za-z0-9_]","_",record["test_id"])
 run.__doc__="Source and metadata preflight: "+record["test_id"]
 return run

class Preflight(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  frozen_raw=FROZEN_REGISTER.read_bytes()
  need(blob_sha(frozen_raw)==FROZEN_REGISTER_BLOB,"Original frozen Rev0.3.1 register blob changed.")
  frozen=json.loads(frozen_raw.decode("utf-8"))
  need(frozen.get("revision")=="0.3.1" and frozen.get("freeze",{}).get("state")=="FROZEN","Original frozen register identity/state changed.")
  raw=REGISTER.read_bytes()
  need(blob_sha(raw)==REGISTER_BLOB,"Approved successor register blob SHA mismatch.")
  cls.register=json.loads(raw.decode("utf-8"))
  need(cls.register.get("register_id")=="NCVES_REV03_MASTER_TEST_REGISTER","Wrong successor register identity.")
  need(cls.register.get("revision")=="0.3.2" and cls.register.get("freeze",{}).get("state")=="FROZEN","Wrong successor register revision/freeze.")
  change=cls.register.get("change_control",{})
  need(change.get("previous_revision")=="0.3.1" and change.get("previous_register_blob_sha")==FROZEN_REGISTER_BLOB,"Successor does not preserve exact frozen parent identity.")
  need(change.get("approved_change_request_id")=="NCVES-CR-REV03-TEST-REGISTER-QUALITY-001" and change.get("authorized_decision")=="ACCEPT","Successor lacks accepted CR authority.")
  need(len(cls.register.get("tests",[]))==COUNT,"Successor register must contain exactly 250 records.")
  old_ids={item["test_id"] for item in frozen.get("tests",[])}
  new_ids={item["test_id"] for item in cls.register["tests"]}
  need(old_ids==new_ids and len(new_ids)==COUNT,"Successor changed the frozen test ID set.")
  cls.manifest,cls.sources,cls.locators=load_sources()
  cls.tests=cls.register["tests"]
  need(len({x["test_id"] for x in cls.tests})==COUNT,"Duplicate test IDs.")
  need(len({x["fixture"] for x in cls.tests})==COUNT,"Fixture refs are not unique.")
 def check_record(self,record): validate_record(record,self.sources,self.locators)

for _record in json.loads(REGISTER.read_text(encoding="utf-8"))["tests"]:
 _case=make_case(_record)
 setattr(Preflight,_case.__name__,_case)

def navigation_markers(record):
 markers=[record.get("requirement_id"),record.get("test_id")]
 component=record.get("component_id","")
 if component: markers.append(component.split("@",1)[0])
 phase=record.get("phase_id","")
 if phase.startswith("PH-"):
  number=int(phase[3:]); markers.extend([f"Phase {number}",f"Phase {number:02d}"])
 gate=record.get("gate_id","")
 match=re.search(r"(\d+)$",gate)
 if match:
  number=int(match.group(1)); markers.extend([f"Gate {number}",f"Gate {number:02d}",f"GATE-{number:02d}"])
 markers.extend(record.get("related_requirement_ids",[]))
 return [m for m in markers if isinstance(m,str) and m]

def load_functional_execution_report():
 path=ROOT/"generated-preflight"/"NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json"
 if not path.is_file(): return None
 try:
  return {"path":str(path.relative_to(ROOT)),"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"data":json.loads(path.read_text(encoding="utf-8"))}
 except (OSError,json.JSONDecodeError):
  return None


def packet_test_status(test_id, fixture_inventory, functional_report):
 fixture=(fixture_inventory or {}).get("items",{}).get(test_id)
 if fixture is None:
  fixture_status="UNKNOWN_FIXTURE_INVENTORY"
  fixture_fields={}
 else:
  fixture_status=fixture.get("fixture_status","UNKNOWN")
  fixture_fields={k:fixture.get(k) for k in ("fixture_file_sha256","payload_sha256","fixture_reference","frozen_fixture_reference","reference_type") if k in fixture}
 results=(functional_report or {}).get("data",{}).get("results",[])
 result=next((x for x in results if x.get("test_id")==test_id),None)
 if result is None:
  execution="UNKNOWN_REPORT_NOT_AVAILABLE" if functional_report is None else "NOT_REPRESENTED_IN_REPORT"
  disposition="UNKNOWN";independent="UNKNOWN";execution_class="UNKNOWN";observation_type="UNKNOWN";case_decision="UNKNOWN";oracle_status="UNKNOWN"
  evidence_path=evidence_sha=reason=oracle_decision=None
 else:
  execution=result.get("functional_execution","UNKNOWN")
  disposition=result.get("disposition","UNKNOWN")
  independent=result.get("independent_verification","UNKNOWN")
  execution_class=result.get("execution_class","UNKNOWN")
  observation_type=result.get("observation_type","UNKNOWN")
  case_decision=result.get("case_decision")
  oracle_status=result.get("oracle_status","UNKNOWN")
  evidence_path=result.get("evidence_path")
  evidence_sha=result.get("evidence_sha256")
  reason=result.get("reason")
  oracle_decision=result.get("oracle_decision")
 return {
  "fixture_payload_status":fixture_status,**fixture_fields,
  "functional_execution":execution,"execution_class":execution_class,
  "observation_type":observation_type,"case_decision":case_decision,
  "functional_disposition":disposition,"oracle_status":oracle_status,
  "independent_verification":independent,"evidence_path":evidence_path,
  "evidence_sha256":evidence_sha,"execution_reason":reason,"oracle_decision":oracle_decision,
 }


def functional_execution_summary(functional_report, declared_count):
 if functional_report is None:
  return {"report_available":False,"executed":0,"sut_class_count":0,"sut_completed_count":0,"sut_blocked_count":0,
   "control_observed":0,"source_captured":0,"adapter_observations":0,"evidence_persisted_count":0,
   "not_sut_executed":declared_count,"execution_pending_independent_oracle":0,"control_observed_pending_oracle":0,
   "source_capture_only":0,"execution_pass_pending_independent":0,"execution_fail_pending_independent":0,
   "blocked":0,"not_executed":declared_count,"unclassified_dispositions":0,"execution_count_matches_results":False,
   "execution_class_count_matches_results":False,"execution_class_population_matches_expected":False,
   "disposition_count_matches_results":False,"oracle_evaluated":0,"independently_verified":0,
   "functional_fail_count":0,"execution_class_counts":{},"status":"UNKNOWN_REPORT_NOT_AVAILABLE"}
 data=functional_report.get("data",{}); results=data.get("results",[])
 dispositions=[x.get("disposition","UNKNOWN") for x in results]
 classes=[x.get("execution_class","NOT_EXECUTED") for x in results]
 sut_rows=sum(x=="SUT_EXECUTED" for x in classes); control_rows=sum(x=="CONTROL_OBSERVED" for x in classes)
 source_rows=sum(x=="SOURCE_CAPTURE_ONLY" for x in classes); not_executed=sum(x=="NOT_EXECUTED" for x in classes)
 pending=sum(x=="EXECUTED_PENDING_INDEPENDENT_ORACLE" for x in dispositions)
 control_pending=sum(x=="CONTROL_OBSERVED_PENDING_ORACLE" for x in dispositions)
 source_capture=sum(x=="SOURCE_CAPTURE_ONLY" for x in dispositions)
 pass_pending=sum(x=="EXECUTION_PASS_PENDING_INDEPENDENT_VERIFICATION" for x in dispositions)
 fail_pending=sum(x=="EXECUTION_FAIL" for x in dispositions); blocked=sum(x=="BLOCKED" for x in dispositions)
 known={"EXECUTED_PENDING_INDEPENDENT_ORACLE","CONTROL_OBSERVED_PENDING_ORACLE","SOURCE_CAPTURE_ONLY","EXECUTION_PASS_PENDING_INDEPENDENT_VERIFICATION","EXECUTION_FAIL","BLOCKED","NOT_EXECUTED_EVIDENCE_NOT_PERSISTED"}
 unclassified=sum(x not in known for x in dispositions)
 sut_completed=sum(c=="SUT_EXECUTED" and d in {"EXECUTED_PENDING_INDEPENDENT_ORACLE","EXECUTION_PASS_PENDING_INDEPENDENT_VERIFICATION","EXECUTION_FAIL"} for c,d in zip(classes,dispositions))
 sut_blocked=sum(c=="SUT_EXECUTED" and d=="BLOCKED" for c,d in zip(classes,dispositions))
 class_counts={}
 for c in classes: class_counts[c]=class_counts.get(c,0)+1
 adapter_observations=sut_rows+control_rows+source_rows
 evidence_count=int(data.get("evidence_persisted_count",sum(bool(x.get("evidence_path")) for x in results)))
 oracle_count=int(data.get("oracle_evaluated_count",sum(x.get("oracle_decision") is not None for x in results)))
 independent_count=int(data.get("independently_verified_count",0))
 failures=int(data.get("functional_fail_count",fail_pending))
 summary_counts=data.get("summary",{}); reported_classes=data.get("execution_class_counts",{})
 reported_executed=int(data.get("executed_count",sut_completed))
 return {"report_available":True,"executed":sut_completed,"sut_class_count":sut_rows,
  "sut_completed_count":sut_completed,"sut_blocked_count":sut_blocked,"control_observed":control_rows,
  "source_captured":source_rows,"adapter_observations":adapter_observations,"evidence_persisted_count":evidence_count,
  "not_sut_executed":declared_count-sut_completed,"execution_pending_independent_oracle":pending,
  "control_observed_pending_oracle":control_pending,"source_capture_only":source_capture,
  "execution_pass_pending_independent":pass_pending,"execution_fail_pending_independent":fail_pending,
  "blocked":blocked,"not_executed":not_executed,"unclassified_dispositions":unclassified,
  "execution_count_matches_results":reported_executed==sut_completed,
  "execution_class_count_matches_results":not reported_classes or reported_classes==class_counts,
  "execution_class_population_matches_expected":class_counts=={"SUT_EXECUTED":233,"CONTROL_OBSERVED":17},
  "disposition_count_matches_results":len(dispositions)==declared_count and (not summary_counts or sum(summary_counts.values())==len(dispositions)),
  "oracle_evaluated":oracle_count,"independently_verified":independent_count,"functional_fail_count":failures,
  "execution_class_counts":class_counts,"status":data.get("execution_mode","UNKNOWN")}


def functional_execution_gate(summary,declared_count):
 checks=[
  ("functional execution report available",summary.get("report_available") is True),
  ("all adapter observations present",summary.get("adapter_observations")==declared_count),
  ("all evidence records persisted",summary.get("evidence_persisted_count")==declared_count),
  ("all Oracle evaluations present",summary.get("oracle_evaluated")==declared_count),
  ("all independent verifications present",summary.get("independently_verified")==declared_count),
  ("no blocked dispositions",summary.get("blocked")==0),
  ("no unexecuted cases",summary.get("not_executed")==0),
  ("no unclassified dispositions",summary.get("unclassified_dispositions")==0),
  ("no pending SUT Oracle decisions",summary.get("execution_pending_independent_oracle")==0),
  ("no pending control Oracle decisions",summary.get("control_observed_pending_oracle")==0),
  ("no source-capture-only cases",summary.get("source_capture_only")==0),
  ("no pending independent PASS decisions",summary.get("execution_pass_pending_independent")==0),
  ("no execution failures",summary.get("functional_fail_count")==0 and summary.get("execution_fail_pending_independent")==0),
  ("SUT completion count reconciles",summary.get("execution_count_matches_results") is True),
  ("execution-class count reconciles",summary.get("execution_class_count_matches_results") is True),
  ("frozen execution-class population reconciles",summary.get("execution_class_population_matches_expected") is True),
  ("case disposition count reconciles",summary.get("disposition_count_matches_results") is True)]
 failures=[label for label,ok in checks if not ok]
 return {"status":"PASS" if not failures else "INCOMPLETE","failures":failures}


def engineering_preflight_status(record:dict[str,Any],sources:dict[str,Any])->str:
 bindings=record.get("source_bindings",[])
 if not bindings: return "MISSING_SOURCE_BINDINGS"
 for binding in bindings:
  source=sources.get(binding.get("source_id"))
  if source is None: return "UNRESOLVED_SOURCE_BINDING"
  if source.get("commit_sha")!=binding.get("commit_sha") or source.get("blob_sha")!=binding.get("blob_sha"):
   return "SOURCE_BINDING_MISMATCH"
 return "SOURCE_BINDINGS_PRESENT"

def semantic_rationale_fields(semantic:dict[str,Any])->dict[str,Any]:
 rationale=semantic.get("engineering_semantic_rationale")
 present=isinstance(rationale,str) and bool(rationale.strip())
 return {"engineering_semantic_rationale":rationale if present else None,
         "engineering_semantic_rationale_status":"PRESENT" if present else "UNKNOWN_MISSING"}


def review_artifact_errors(packet,locreg)->list[str]:
 errors=[]
 if not isinstance(packet,dict) or not isinstance(packet.get("tests"),list) or len(packet["tests"])!=COUNT:
  errors.append("required Auditor review packet must contain exactly 250 case entries")
 if not isinstance(locreg,dict) or not isinstance(locreg.get("locators"),list) or len(locreg["locators"])!=17 or locreg.get("locator_count")!=17:
  errors.append("required locator semantic workpaper must contain exactly 17 case entries")
 return errors


def review_packet(fixture_inventory=None, functional_report=None):
 if fixture_inventory is None: fixture_inventory=fixture_payload_inventory()
 if functional_report is None: functional_report=load_functional_execution_report()
 locator_crosswalk,locator_source=load_locator_semantic_crosswalk()
 semantic_by_id={x["test_id"]:x for x in locator_crosswalk["locators"]}
 entries=[]; locator_reviews=[]; missing_navigation=[]
 for record in Preflight.tests:
  tid=record["test_id"]; excerpts=[]
  if tid.startswith("NCVES-RM-NCGS-OBL-"):
   source=Preflight.sources["SRC-NCGS-REV0.3.2"]
   match=re.search(r"line\s+(\d+)"," ".join(record["procedure"]))
   line=int(match.group(1)); start,end=max(1,line-3),min(len(source["lines"]),line+3)
   excerpts.append({"source_id":"SRC-NCGS-REV0.3.2","line_start":start,"line_end":end,"text":"\n".join(source["lines"][start-1:end]),"excerpt_role":"SOURCE_NAVIGATION_ONLY","semantic_support":"PENDING_INDEPENDENT_AUDITOR"})
  elif record.get("source_locator"):
   loc=validate_locator(record["source_locator"],Preflight.locators)
   excerpts.append({"source_id":loc["source_id"],"line_start":loc["line_start"],"line_end":loc["line_end"],"text":loc["excerpt"],"excerpt_role":"LOCATOR_ONLY_NAVIGATION","semantic_support":loc["semantic_support"]})
   semantic=semantic_by_id.get(tid)
   need(semantic is not None,f"{tid}: missing Rev0.3.3 semantic support assessment.")
   locator_reviews.append({"test_id":tid,"scenario":record.get("scenario"),"required_correction":record.get("required_correction"),"source_binding_count":len(record["source_bindings"]),"locator":{k:v for k,v in loc.items() if k!="excerpt"},"exact_excerpt":loc["excerpt"],"candidate_control_locator":semantic["candidate_control_locator"],"candidate_control_text":semantic["candidate_control_text"],"candidate_roadmap_source":semantic["candidate_roadmap_source"],"engineering_semantic_support":semantic["engineering_semantic_support"],**semantic_rationale_fields(semantic),"semantic_verdict":"PRELIMINARY_ENGINEERING_ASSESSMENT_ONLY","independent_semantic_support_verified":False,"claim_support_disposition":"PENDING_INDEPENDENT_AUDITOR"})
  else:
   for binding in record["source_bindings"]:
    source=Preflight.sources[binding["source_id"]]; lines=source["lines"]
    marker=next((candidate for candidate in navigation_markers(record) if any(candidate in line for line in lines)),None)
    if marker:
     index=next(i for i,line in enumerate(lines) if marker in line); start,end=max(0,index-2),min(len(lines),index+4)
     excerpts.append({"source_id":binding["source_id"],"line_start":start+1,"line_end":end,"text":"\n".join(lines[start:end]),"excerpt_role":"SOURCE_NAVIGATION_ONLY","semantic_support":"PENDING_INDEPENDENT_AUDITOR"})
  nav_status="EXCERPT_AVAILABLE" if excerpts else "NO_NAVIGATION_EXCERPT_SOURCE_BINDINGS_PRESERVED"
  if not excerpts: missing_navigation.append({"test_id":tid,"source_bindings_present":bool(record["source_bindings"]),"source_binding_count":len(record["source_bindings"]),"source_locator_present":bool(record.get("source_locator")),"navigation_status":nav_status})
  status=packet_test_status(tid,fixture_inventory,functional_report)
  entries.append({"test_id":tid,"requirement_id":record["requirement_id"],"phase_id":record["phase_id"],"gate_id":record["gate_id"],"frozen_fixture_reference":record["fixture"],**status,"expected_output":record["expected_output"],"pass_oracle":record["pass_oracle"],"fail_oracle":record["fail_oracle"],"blocked_condition":record["blocked_condition"],"source_bindings":record["source_bindings"],"source_locator":record.get("source_locator"),"navigation_excerpts":excerpts,"navigation_status":nav_status,"independent_oracle_required":record.get("independent_oracle_required"),"oracle_author":record["oracle_author"],"independence_boundary":record["independence_boundary"],"engineering_preflight":engineering_preflight_status(record,Preflight.sources),"engineering_preflight_scope":"SOURCE_IDENTITY_ONLY_NOT_FUNCTIONAL_OR_SEMANTIC","auditor_disposition":"PENDING"})
 report_identity=None if functional_report is None else {k:functional_report.get(k) for k in ("path","sha256")}
 packet={"packet_id":"NCVES-REV03-AUDITOR-REVIEW-PACKET-006","revision":"0.6","classification":"NON_NORMATIVE_NAVIGATION_AID","authority":"NOT AN ORACLE, TEST RESULT OR NORMATIVE ARTIFACT","register_blob_sha":REGISTER_BLOB,"source_manifest_blob_sha":MANIFEST_BLOB,"locator_semantic_crosswalk":{"path":"NCVES_REV03_LOCATOR_SEMANTIC_CROSSWALK_v0.5.json","blob_sha":LOCATOR_SEMANTIC_CROSSWALK_BLOB,"candidate_roadmap_revision":"0.3.3","candidate_roadmap_blob_sha":CANDIDATE_ROADMAP_BLOB,"engineering_source_support_confirmed":16,"partial_pending_formal_cr_and_owner_decision":1,"independent_semantic_support_verified":0},"functional_execution_report":report_identity,"fixture_inventory_summary":{k:v for k,v in fixture_inventory.items() if k!="items"},"functional_execution_summary":functional_execution_summary(functional_report,len(Preflight.tests)),"test_count":len(entries),"navigation_excerpt_count":len(entries)-len(missing_navigation),"navigation_excerpt_missing_count":len(missing_navigation),"auditor_instruction":"Independently retrieve every exact pinned source, reproduce observations and challenge each oracle. Navigation excerpts and SUT observations do not establish independent semantic support or owner acceptance.","tests":entries}
 locreg={"register_id":"NCVES-REV03-LOCATOR-SEMANTIC-REVIEW-003","revision":"0.3","classification":"NON_NORMATIVE_AUDITOR_WORKPAPER","register_blob_sha":REGISTER_BLOB,"locator_source_manifest_blob_sha":MANIFEST_BLOB,"candidate_roadmap_source":locator_source,"engineering_source_support_counts":{"SUPPORTED_PENDING_INDEPENDENT_AUDITOR":16,"PARTIAL_PENDING_FORMAL_CR_AND_OWNER_DECISION":1},"locator_count":len(locator_reviews),"content_integrity_verified":len(locator_reviews),"engineering_semantic_assessments":len(locator_reviews),"independent_semantic_support_verified":0,"semantic_support_pending":len(locator_reviews),"locators":locator_reviews,"navigation_gaps":missing_navigation,"distinction":"Engineering source-support assessment is not independent semantic verification. A missing navigation excerpt does not imply a missing source_binding. Every listed gap preserves the exact source_bindings separately."}
 return packet,locreg


def fixture_payload_inventory()->dict[str,Any]:
 materialized=0; missing=0; templates=0; invalid=[]; items={}
 root=ROOT.resolve()
 manifest_path=ROOT/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.6.json"
 manifest=json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {"bindings":[]}
 overrides={x.get("test_id"):x.get("fixture_path_override") for x in manifest.get("bindings",[]) if x.get("fixture_path_override")}
 template_ids={x.get("test_id") for x in Preflight.tests if "{" in x.get("fixture","")}
 frozen_templates=len(template_ids); resolved_templates=0
 for record in Preflight.tests:
  tid=record.get("test_id"); frozen_reference=record.get("fixture","")
  reference=overrides.get(tid) or frozen_reference
  if tid in overrides and tid in template_ids: resolved_templates+=1
  item={"test_id":tid,"fixture_reference":reference,"frozen_fixture_reference":frozen_reference,"payload_exists":False,"fixture_status":"UNKNOWN"}
  if not isinstance(reference,str) or "{" in reference or "}" in reference:
   templates+=1; item.update(reference_type="TEMPLATE",fixture_status="TEMPLATE_REFERENCE");items[tid]=item;continue
  item["reference_type"]="CONCRETE";relative=Path(reference)
  if relative.is_absolute() or ".." in relative.parts:
   error="unsafe fixture path";invalid.append({"test_id":tid,"fixture":reference,"error":error});item.update(fixture_status="INVALID_PATH",error=error);items[tid]=item;continue
  path=(ROOT/relative).resolve()
  if not path.is_relative_to(root):
   error="fixture path escapes root";invalid.append({"test_id":tid,"fixture":reference,"error":error});item.update(fixture_status="INVALID_PATH",error=error);items[tid]=item;continue
  if not path.is_file():
   missing+=1;item["fixture_status"]="CONCRETE_PAYLOAD_MISSING";items[tid]=item;continue
  try:
   raw=path.read_bytes();fixture=json.loads(raw.decode("utf-8"));validate_fixture(record,fixture)
  except (ValueError,FileNotFoundError,KeyError,json.JSONDecodeError,UnicodeDecodeError) as exc:
   error=str(exc);invalid.append({"test_id":tid,"fixture":reference,"error":error});item.update(fixture_status="INVALID_PAYLOAD",error=error);items[tid]=item
  else:
   materialized+=1;item.update(payload_exists=True,fixture_status="MATERIALIZED_SCHEMA_AND_HASH_VALIDATED",fixture_file_sha256=hashlib.sha256(raw).hexdigest(),payload_sha256=fixture.get("payload_sha256"));items[tid]=item
 return {"materialized":materialized,"missing_concrete":missing,"template_references":templates,"frozen_template_references":frozen_templates,"resolved_template_references":resolved_templates,"invalid":invalid,"items":items}

def write_verified_json(directory,name,value):
 path=directory/name; data=(json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
 temporary=path.with_suffix(path.suffix+".tmp"); temporary.write_bytes(data); temporary.replace(path)
 readback=path.read_bytes(); need(readback==data,f"Generated artifact read-back mismatch: {name}")
 return hashlib.sha256(readback).hexdigest()

def main():
 output=ROOT/"generated-preflight"; output.mkdir(parents=True,exist_ok=True)
 suite=unittest.defaultTestLoader.loadTestsFromTestCase(Preflight); discovered=suite.countTestCases()
 result=unittest.TextTestRunner(verbosity=2).run(suite) if discovered==COUNT else None
 failures=[] if result is None else [{"test":test.id(),"message":message} for test,message in result.failures+result.errors]
 packet=locreg=None; packet_generation_error=None
 executed=0 if result is None else result.testsRun; passed=0 if result is None else executed-len(failures)
 fixture_inventory=fixture_payload_inventory() if result is not None else {"materialized":0,"missing_concrete":0,"template_references":0,"invalid":[],"items":{}}
 functional_report=load_functional_execution_report()
 functional_summary=functional_execution_summary(functional_report,COUNT)
 failures.extend({"test":"fixture_inventory:"+item["test_id"],"message":item["error"]} for item in fixture_inventory["invalid"])
 try: packet,locreg=review_packet(fixture_inventory,functional_report)
 except Exception as exc:
  packet_generation_error=f"{type(exc).__name__}: {exc}"
  print(f"REVIEW_PACKET_GENERATION_ERROR: {packet_generation_error}",file=sys.stderr)
 review_errors=review_artifact_errors(packet,locreg)
 failures.extend({"test":"required_review_artifact","message":message} for message in review_errors)
 functional_gate=functional_execution_gate(functional_summary,COUNT)
 report={"report_id":"NCVES-REV03-AUTOMATED-PREFLIGHT-005","revision":"0.5","classification":"NON_NORMATIVE_STRUCTURAL_AND_SOURCE_IDENTITY_PREFLIGHT","source":{"register_path":str(REGISTER.relative_to(REPO)),"register_blob_sha":REGISTER_BLOB,"manifest_path":str(MANIFEST.relative_to(REPO)),"manifest_blob_sha":MANIFEST_BLOB},"summary":{"declared_register_tests":COUNT,"automated_preflight_cases_discovered":discovered,"automated_preflight_cases_executed":executed,"automated_preflight_passed":passed,"automated_preflight_failed":len(failures),"automated_preflight_skipped":0 if result is None else len(result.skipped),"functional_tests_executed":functional_summary["executed"],"functional_tests_sut_classified":functional_summary["sut_class_count"],"functional_tests_sut_completed":functional_summary["sut_completed_count"],"functional_tests_sut_blocked":functional_summary["sut_blocked_count"],"functional_tests_passed":0,"functional_tests_failed":0,"functional_tests_not_executed":functional_summary["not_executed"],"functional_tests_not_sut_executed":functional_summary["not_sut_executed"],"functional_tests_control_observed":functional_summary["control_observed"],"functional_tests_source_captured":functional_summary["source_captured"],"functional_tests_adapter_observations":functional_summary["adapter_observations"],"functional_tests_oracle_evaluated":functional_summary["oracle_evaluated"],"functional_execution_class_counts":functional_summary["execution_class_counts"],"functional_execution_pending_independent_oracle":functional_summary["execution_pending_independent_oracle"],"functional_execution_control_observed_pending_oracle":functional_summary["control_observed_pending_oracle"],"functional_execution_source_capture_only":functional_summary["source_capture_only"],"functional_execution_pass_pending_independent":functional_summary["execution_pass_pending_independent"],"functional_execution_fail_pending_independent":functional_summary["execution_fail_pending_independent"],"functional_execution_blocked":functional_summary["blocked"],"functional_execution_unclassified":functional_summary["unclassified_dispositions"],"independently_verified":functional_summary["independently_verified"],"functional_execution_report_available":functional_summary["report_available"],"functional_evidence_persisted_count":functional_summary["evidence_persisted_count"],"functional_execution_report_sha256":None if functional_report is None else functional_report["sha256"],"locator_content_integrity_checked":0 if locreg is None else locreg["content_integrity_verified"],"locator_semantic_support_verified":0,"locator_semantic_support_pending":0 if locreg is None else locreg["semantic_support_pending"],"navigation_excerpt_missing":0 if packet is None else packet["navigation_excerpt_missing_count"],"fixture_payloads_materialized":fixture_inventory["materialized"],"fixture_payloads_missing_concrete":fixture_inventory["missing_concrete"],"fixture_template_references":fixture_inventory["template_references"],"frozen_template_references":fixture_inventory.get("frozen_template_references",0),"resolved_template_references":fixture_inventory.get("resolved_template_references",0),"fixture_payloads_invalid":len(fixture_inventory["invalid"])},"preflight_status":"PASS" if result is not None and result.wasSuccessful() and executed==COUNT and not fixture_inventory["invalid"] and not review_errors else "FAIL","review_packet_generation_status":"PASS" if not review_errors else "FAIL","review_packet_generation_error":packet_generation_error,"functional_execution_gate_status":functional_gate["status"],"functional_execution_gate_failures":functional_gate["failures"],"workflow_status":"SUCCESS" if result is not None and result.wasSuccessful() and executed==COUNT and not fixture_inventory["invalid"] and not review_errors and functional_gate["status"]=="PASS" else "FAIL","failures":failures,"limitations":["Structural/source-identity preflight is distinct from functional execution and independent verification.","Functional execution fields are derived from the exact generated functional execution report when available; absence of that report is UNKNOWN, not NOT EXECUTED.","SUT_EXECUTED, CONTROL_OBSERVED and SOURCE_CAPTURE_ONLY are separate classes; none establishes independent verification or owner acceptance.","Fixture inventory counts only concrete payloads that pass source-revision and canonical payload-hash validation; materialization does not imply functional execution.","The Independent Auditor retains independent semantic and oracle authority.","The frozen register is immutable; missing mandatory metadata requires an approved Change Request and new revision.","AC-018 remains BLOCKED / AMBIGUOUS; ODR-NCVES-002 remains BLOCKED; Normative Mode remains OFF."]}
 hashes={}
 if packet is not None: hashes[PACKET_FILENAME]=write_verified_json(output,PACKET_FILENAME,packet)
 if locreg is not None: hashes[LOCATOR_FILENAME]=write_verified_json(output,LOCATOR_FILENAME,locreg)
 report["generated_artifact_sha256"]=hashes
 report_sha=write_verified_json(output,REPORT_FILENAME,report)
 print(json.dumps(report,ensure_ascii=False,indent=2))
 print(f"NCVES_REV03_PREFLIGHT_{report['preflight_status']} discovered={discovered} executed={executed} failed={len(failures)} report_sha256={report_sha}")
 print(f"NCVES_REV03_FUNCTIONAL_EXECUTION_GATE_{functional_gate['status']} failures={len(functional_gate['failures'])}")
 print(f"NCVES_REV03_WORKFLOW_{report['workflow_status']}")
 return 0 if report["workflow_status"]=="SUCCESS" else 1

if __name__=="__main__": raise SystemExit(main())
