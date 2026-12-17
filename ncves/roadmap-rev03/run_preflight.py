from __future__ import annotations
import hashlib, json, re, sys, unittest
from pathlib import Path
from typing import Any
from functional_runner import validate_fixture

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
FROZEN_REGISTER=ROOT/"NCVES_REV03_MASTER_TEST_REGISTER.json"
REGISTER=ROOT/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
MANIFEST=ROOT/"sources"/"NCVES_REV03_SOURCE_SNAPSHOT_MANIFEST.json"
FROZEN_REGISTER_BLOB="92368014d371a1a1ac90daca9be4af2d2c8762c6"
REGISTER_BLOB="d741c5604ab8c32c03fa821eda8a22b6624bafe9"
MANIFEST_BLOB="5da41c0d4ec0752bfaad0b9953a76e2f2177aa9a"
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

def validate_oracle_metadata(record:dict[str,Any])->None:
 tid=record.get("test_id","<unknown>")
 need("independent_oracle_required" in record,f"{tid}: missing independent_oracle_required; frozen-register correction requires an approved CR.")
 need(record["independent_oracle_required"] is True,f"{tid}: independent_oracle_required must be true for this mandatory record.")

def validate_manifest_identity(raw:bytes)->dict[str,Any]:
 need(blob_sha(raw)==MANIFEST_BLOB,"Source snapshot manifest blob SHA changed; do not trust self-updated source pins.")
 manifest=json.loads(raw.decode("utf-8"))
 need(manifest.get("manifest_id")=="NCVES-REV03-SOURCE-SNAPSHOT-MANIFEST-001","Wrong source snapshot manifest identity.")
 need(manifest.get("frozen_register_blob_sha")==FROZEN_REGISTER_BLOB,"Manifest does not bind the frozen register blob.")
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
 need(len(sources)==5,"Expected exactly five primary source snapshots.")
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

def review_packet():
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
   locator_reviews.append({"test_id":tid,"scenario":record.get("scenario"),"required_correction":record.get("required_correction"),"source_binding_count":len(record["source_bindings"]),"locator":{k:v for k,v in loc.items() if k!="excerpt"},"exact_excerpt":loc["excerpt"],"claim_support_disposition":"PENDING_INDEPENDENT_AUDITOR"})
  else:
   for binding in record["source_bindings"]:
    source=Preflight.sources[binding["source_id"]]; lines=source["lines"]
    marker=next((candidate for candidate in navigation_markers(record) if any(candidate in line for line in lines)),None)
    if marker:
     index=next(i for i,line in enumerate(lines) if marker in line); start,end=max(0,index-2),min(len(lines),index+4)
     excerpts.append({"source_id":binding["source_id"],"line_start":start+1,"line_end":end,"text":"\n".join(lines[start:end]),"excerpt_role":"SOURCE_NAVIGATION_ONLY","semantic_support":"PENDING_INDEPENDENT_AUDITOR"})
  nav_status="EXCERPT_AVAILABLE" if excerpts else "NO_NAVIGATION_EXCERPT_SOURCE_BINDINGS_PRESERVED"
  if not excerpts: missing_navigation.append({"test_id":tid,"source_bindings_present":bool(record["source_bindings"]),"source_binding_count":len(record["source_bindings"]),"source_locator_present":bool(record.get("source_locator")),"navigation_status":nav_status})
  entries.append({"test_id":tid,"requirement_id":record["requirement_id"],"phase_id":record["phase_id"],"gate_id":record["gate_id"],"frozen_fixture_reference":record["fixture"],"fixture_payload_status":"NOT MATERIALIZED; no synthetic inputs invented","expected_output":record["expected_output"],"pass_oracle":record["pass_oracle"],"fail_oracle":record["fail_oracle"],"blocked_condition":record["blocked_condition"],"source_bindings":record["source_bindings"],"source_locator":record.get("source_locator"),"navigation_excerpts":excerpts,"navigation_status":nav_status,"independent_oracle_required":record.get("independent_oracle_required"),"oracle_author":record["oracle_author"],"independence_boundary":record["independence_boundary"],"engineering_preflight":"PASS" if "independent_oracle_required" in record else "FAIL","functional_execution":"NOT EXECUTED","auditor_disposition":"PENDING"})
 packet={"packet_id":"NCVES-REV03-AUDITOR-REVIEW-PACKET-002","revision":"0.2","classification":"NON_NORMATIVE_NAVIGATION_AID","authority":"NOT AN ORACLE, TEST RESULT OR NORMATIVE ARTIFACT","register_blob_sha":REGISTER_BLOB,"source_manifest_blob_sha":MANIFEST_BLOB,"test_count":len(entries),"navigation_excerpt_count":len(entries)-len(missing_navigation),"navigation_excerpt_missing_count":len(missing_navigation),"auditor_instruction":"Independently retrieve every exact pinned source, reproduce observations and challenge each oracle. Navigation excerpts do not establish semantic support.","tests":entries}
 locreg={"register_id":"NCVES-REV03-LOCATOR-SEMANTIC-REVIEW-001","revision":"0.1","classification":"NON_NORMATIVE_AUDITOR_WORKPAPER","register_blob_sha":REGISTER_BLOB,"locator_source_manifest_blob_sha":MANIFEST_BLOB,"locator_count":len(locator_reviews),"content_integrity_verified":len(locator_reviews),"semantic_support_verified":0,"semantic_support_pending":len(locator_reviews),"locators":locator_reviews,"navigation_gaps":missing_navigation,"distinction":"A missing navigation excerpt does not imply a missing source_binding. Every listed gap preserves the exact source_bindings separately."}
 return packet,locreg


def fixture_payload_inventory()->dict[str,Any]:
 materialized=0; missing=0; templates=0; invalid=[]
 root=ROOT.resolve()
 for record in Preflight.tests:
  reference=record.get("fixture","")
  if not isinstance(reference,str) or "{" in reference or "}" in reference:
   templates+=1
   continue
  relative=Path(reference)
  if relative.is_absolute() or ".." in relative.parts:
   invalid.append({"test_id":record.get("test_id"),"fixture":reference,"error":"unsafe fixture path"})
   continue
  path=(ROOT/relative).resolve()
  if not path.is_relative_to(root):
   invalid.append({"test_id":record.get("test_id"),"fixture":reference,"error":"fixture path escapes root"})
   continue
  if not path.is_file():
   missing+=1
   continue
  try:
   fixture=json.loads(path.read_text(encoding="utf-8"))
   validate_fixture(record,fixture)
  except (ValueError,FileNotFoundError,KeyError,json.JSONDecodeError) as exc:
   invalid.append({"test_id":record.get("test_id"),"fixture":reference,"error":str(exc)})
  else:
   materialized+=1
 return {"materialized":materialized,"missing_concrete":missing,"template_references":templates,"invalid":invalid}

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
 packet=locreg=None
 try: packet,locreg=review_packet()
 except Exception as exc: print(f"REVIEW_PACKET_GENERATION_ERROR: {exc}",file=sys.stderr)
 executed=0 if result is None else result.testsRun; passed=0 if result is None else executed-len(failures)
 fixture_inventory=fixture_payload_inventory() if result is not None else {"materialized":0,"missing_concrete":0,"template_references":0,"invalid":[]}
 failures.extend({"test":"fixture_inventory:"+item["test_id"],"message":item["error"]} for item in fixture_inventory["invalid"])
 report={"report_id":"NCVES-REV03-AUTOMATED-PREFLIGHT-002","revision":"0.2","classification":"NON_NORMATIVE_STRUCTURAL_AND_SOURCE_IDENTITY_PREFLIGHT","source":{"register_path":str(REGISTER.relative_to(REPO)),"register_blob_sha":REGISTER_BLOB,"manifest_path":str(MANIFEST.relative_to(REPO)),"manifest_blob_sha":MANIFEST_BLOB},"summary":{"declared_register_tests":COUNT,"automated_preflight_cases_discovered":discovered,"automated_preflight_cases_executed":executed,"automated_preflight_passed":passed,"automated_preflight_failed":len(failures),"automated_preflight_skipped":0 if result is None else len(result.skipped),"functional_tests_executed":0,"functional_tests_passed":0,"functional_tests_failed":0,"functional_tests_not_executed":COUNT,"locator_content_integrity_checked":0 if locreg is None else locreg["content_integrity_verified"],"locator_semantic_support_verified":0,"locator_semantic_support_pending":0 if locreg is None else locreg["semantic_support_pending"],"navigation_excerpt_missing":0 if packet is None else packet["navigation_excerpt_missing_count"],"fixture_payloads_materialized":fixture_inventory["materialized"],"fixture_payloads_missing_concrete":fixture_inventory["missing_concrete"],"fixture_template_references":fixture_inventory["template_references"],"fixture_payloads_invalid":len(fixture_inventory["invalid"])},"preflight_status":"PASS" if result is not None and result.wasSuccessful() and executed==COUNT and not fixture_inventory["invalid"] else "FAIL","failures":failures,"limitations":["TEST SPECIFICATION COMPLETE is a frozen author-declared field, not proof of semantic completeness or executability.","Preflight validates source identity, structure, metadata and locator integrity; it does not establish semantic support for claims.","All functional procedures remain NOT EXECUTED.","Fixture inventory counts only concrete payloads that pass source-revision and canonical payload-hash validation; materialization does not imply functional execution.","The Independent Auditor retains independent semantic and oracle authority.","The frozen register is immutable; missing mandatory metadata requires an approved Change Request and new revision.","AC-018 remains BLOCKED / AMBIGUOUS; ODR-NCVES-002 remains BLOCKED; Normative Mode remains OFF."]}
 hashes={}
 if packet is not None: hashes["NCVES_REV03_AUDITOR_REVIEW_PACKET_v0.2.json"]=write_verified_json(output,"NCVES_REV03_AUDITOR_REVIEW_PACKET_v0.2.json",packet)
 if locreg is not None: hashes["NCVES_REV03_LOCATOR_SEMANTIC_REVIEW_v0.1.json"]=write_verified_json(output,"NCVES_REV03_LOCATOR_SEMANTIC_REVIEW_v0.1.json",locreg)
 report["generated_artifact_sha256"]=hashes
 report_sha=write_verified_json(output,"NCVES_REV03_AUTOMATED_PREFLIGHT_REPORT_v0.2.json",report)
 print(json.dumps(report,ensure_ascii=False,indent=2))
 print(f"NCVES_REV03_PREFLIGHT_{report['preflight_status']} discovered={discovered} executed={executed} failed={len(failures)} report_sha256={report_sha}")
 return 0 if report["preflight_status"]=="PASS" else 1

if __name__=="__main__": raise SystemExit(main())
