from __future__ import annotations
import argparse, hashlib, importlib, json, re, sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

REPOSITORY_ROOT=Path(__file__).resolve().parents[2]
if str(REPOSITORY_ROOT) not in sys.path: sys.path.insert(0,str(REPOSITORY_ROOT))

RUNNER_VERSION="0.2.0"
REQUIRED_FIXTURE_FIELDS={"fixture_id","test_id","source_revision","purpose","preconditions","expected_observation","oracle_id","payload","payload_sha256"}

def canonical_json_bytes(value:Any)->bytes:
 return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
def sha256_bytes(data:bytes)->str: return hashlib.sha256(data).hexdigest()
def is_fixture_template(reference:str)->bool: return "{" in reference or "}" in reference
def disposition_from_decision(decision:str,evidence_readback_verified:bool)->str:
 if not evidence_readback_verified: return "NOT_EXECUTED_EVIDENCE_NOT_PERSISTED"
 if decision=="PASS": return "EXECUTION_PASS_PENDING_INDEPENDENT_VERIFICATION"
 if decision=="FAIL": return "EXECUTION_FAIL"
 if decision=="BLOCKED": return "BLOCKED"
 return "INVALID_ORACLE_DECISION"
def resolve_fixture_path(root:Path,reference:str)->Path:
 if is_fixture_template(reference): raise ValueError("fixture reference is a template pattern, not a concrete payload path")
 relative=Path(reference)
 if relative.is_absolute() or ".." in relative.parts: raise ValueError("unsafe fixture path")
 path=(root/relative).resolve()
 if not path.is_relative_to(root.resolve()): raise ValueError("fixture path escapes fixture root")
 if not path.is_file(): raise FileNotFoundError(f"fixture payload missing: {reference}")
 return path
def validate_fixture(record:dict[str,Any],fixture:dict[str,Any])->None:
 missing=sorted(REQUIRED_FIXTURE_FIELDS-set(fixture))
 if missing: raise ValueError("fixture missing fields: "+", ".join(missing))
 if fixture["test_id"]!=record["test_id"]: raise ValueError("fixture test_id does not match frozen test record")
 if fixture["source_revision"]!=record["source_revision"]: raise ValueError("fixture source_revision does not match frozen source revision")
 if not isinstance(fixture["preconditions"],list) or not fixture["preconditions"]: raise ValueError("fixture preconditions must be a non-empty list")
 if not isinstance(fixture["expected_observation"],dict): raise ValueError("expected_observation must be an explicit object")
 actual=sha256_bytes(canonical_json_bytes(fixture["payload"]))
 if fixture["payload_sha256"]!=actual: raise ValueError("fixture payload SHA-256 mismatch")
def load_callable(spec:dict[str,str])->Callable[...,Any]:
 module_name=spec.get("module"); callable_name=spec.get("callable")
 if not module_name or not callable_name: raise ValueError("adapter/oracle binding requires module and callable")
 module=importlib.import_module(module_name); function=getattr(module,callable_name,None)
 if not callable(function): raise ValueError(f"configured callable not found: {module_name}:{callable_name}")
 return function
def persist_evidence(root:Path,test_id:str,evidence:dict[str,Any])->tuple[str,str]:
 safe_id=re.sub(r"[^A-Za-z0-9_.-]","_",test_id); root.mkdir(parents=True,exist_ok=True)
 path=root/f"{safe_id}.json"; data=(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
 temp=path.with_suffix(".json.tmp"); temp.write_bytes(data); temp.replace(path)
 readback=path.read_bytes()
 if readback!=data: raise IOError("evidence read-back mismatch")
 return str(path),sha256_bytes(readback)
def execute_case(record:dict[str,Any],fixture_root:Path,binding:dict[str,Any]|None,evidence_root:Path)->dict[str,Any]:
 tid=record["test_id"]; base={"test_id":tid,"functional_execution":"NOT EXECUTED","independent_verification":"NOT VERIFIED","evidence_path":None,"evidence_sha256":None,"fixture_reference":record.get("fixture"),"fixture_path_used":None}
 if binding is None: return {**base,"disposition":"BLOCKED","reason":"no SUT adapter binding registered"}
 try:
  fixture_reference=record["fixture"]; fixture_path_reference=binding.get("fixture_path_override",fixture_reference)
  fixture_path=resolve_fixture_path(fixture_root,fixture_path_reference); fixture=json.loads(fixture_path.read_text(encoding="utf-8")); validate_fixture(record,fixture)
  base={**base,"fixture_path_used":fixture_path_reference}
  adapter=load_callable(binding.get("adapter",{}))
  observation=adapter(record,fixture)
  if not isinstance(observation,dict) or not observation: raise ValueError("SUT adapter must return a non-empty observation object")
  oracle_spec=binding.get("oracle")
  if oracle_spec is None:
   evidence={"test_id":tid,"runner_version":RUNNER_VERSION,"executed_at":datetime.now(timezone.utc).isoformat(),"source_revision":record["source_revision"],"fixture_reference":fixture_reference,"fixture_path_used":fixture_path_reference,"fixture_file_sha256":sha256_bytes(fixture_path.read_bytes()),"observation":observation,"oracle_result":None,"independent_verification":"NOT VERIFIED; independent Auditor oracle binding is not registered"}
   evidence_path,evidence_sha=persist_evidence(evidence_root,tid,evidence)
   return {**base,"functional_execution":"EXECUTED","disposition":"EXECUTED_PENDING_INDEPENDENT_ORACLE","reason":"SUT observation persisted; no verdict issued because the independent Auditor oracle is not registered","evidence_path":evidence_path,"evidence_sha256":evidence_sha}
  oracle=load_callable(oracle_spec)
  result=oracle(record,fixture,observation)
  if not isinstance(result,dict): raise ValueError("oracle must return a structured decision object")
  decision=result.get("decision")
  if decision not in {"PASS","FAIL","BLOCKED"}: raise ValueError("oracle decision must be PASS, FAIL or BLOCKED")
  if not isinstance(result.get("rationale"),str) or not result["rationale"].strip(): raise ValueError("oracle rationale is mandatory")
  evidence={"test_id":tid,"runner_version":RUNNER_VERSION,"executed_at":datetime.now(timezone.utc).isoformat(),"source_revision":record["source_revision"],"fixture_reference":record["fixture"],"fixture_file_sha256":sha256_bytes(fixture_path.read_bytes()),"observation":observation,"oracle_result":result,"independent_verification":"NOT VERIFIED; separate Auditor action required"}
  evidence_path,evidence_sha=persist_evidence(evidence_root,tid,evidence)
  return {**base,"functional_execution":"EXECUTED","disposition":disposition_from_decision(decision,True),"oracle_decision":decision,"reason":result["rationale"],"evidence_path":evidence_path,"evidence_sha256":evidence_sha}
 except (ValueError,FileNotFoundError,KeyError,ImportError,AttributeError,json.JSONDecodeError,IOError) as exc:
  return {**base,"disposition":"BLOCKED","reason":str(exc)}

def run_register(register:dict[str,Any],fixture_root:Path,adapter_manifest:dict[str,Any]|None,evidence_root:Path)->dict[str,Any]:
 records=register.get("tests")
 if not isinstance(records,list) or len(records)!=250: raise ValueError("runner requires exactly 250 frozen test records")
 if len({record.get("test_id") for record in records})!=250: raise ValueError("test IDs are missing or duplicated")
 bindings={}
 if adapter_manifest is not None:
  for item in adapter_manifest.get("bindings",[]):
   test_id=item.get("test_id")
   if not test_id or test_id in bindings: raise ValueError("adapter manifest has missing or duplicate test_id")
   bindings[test_id]=item
 results=[execute_case(record,fixture_root,bindings.get(record["test_id"]),evidence_root) for record in records]
 counts={}
 for result in results: counts[result["disposition"]]=counts.get(result["disposition"],0)+1
 return {"report_id":"NCVES-REV03-FUNCTIONAL-EXECUTION-REPORT-001","runner_version":RUNNER_VERSION,"execution_mode":"READINESS_ONLY_NO_ADAPTER_MANIFEST" if adapter_manifest is None else "EXECUTION","classification":"NON_NORMATIVE_EXECUTION_EVIDENCE","register_id":register.get("register_id"),"register_revision":register.get("revision"),"test_count":len(records),"summary":counts,"executed_count":sum(1 for item in results if item["functional_execution"]=="EXECUTED"),"independently_verified_count":0,"results":results,"non_claims":["Structural register validation is not functional execution.","Execution PASS remains pending separate independent verification.","The runner never changes the frozen register."]}
def main()->int:
 parser=argparse.ArgumentParser()
 parser.add_argument("--register",required=True); parser.add_argument("--fixture-root",required=True); parser.add_argument("--evidence-root",required=True); parser.add_argument("--adapter-manifest"); parser.add_argument("--readiness-only",action="store_true"); parser.add_argument("--allow-partial",action="store_true"); parser.add_argument("--output",required=True)
 args=parser.parse_args()
 register=json.loads(Path(args.register).read_text(encoding="utf-8"))
 manifest=None if args.readiness_only else (json.loads(Path(args.adapter_manifest).read_text(encoding="utf-8")) if args.adapter_manifest else None)
 report=run_register(register,Path(args.fixture_root),manifest,Path(args.evidence_root))
 output=Path(args.output); output.parent.mkdir(parents=True,exist_ok=True)
 data=(json.dumps(report,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
 temp=output.with_suffix(output.suffix+".tmp"); temp.write_bytes(data); temp.replace(output)
 if output.read_bytes()!=data: raise IOError("execution report read-back mismatch")
 print(json.dumps(report["summary"],ensure_ascii=False,indent=2))
 if args.readiness_only: return 0 if report["executed_count"]==0 and report["summary"].get("BLOCKED")==250 else 3
 if args.allow_partial:
  fatal=any(item["disposition"] in {"EXECUTION_FAIL","INVALID_ORACLE_DECISION"} for item in report["results"])
  return 0 if report["executed_count"]>0 and not fatal else 2
 return 0 if report["executed_count"]==250 else 2
if __name__=="__main__": raise SystemExit(main())
