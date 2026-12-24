from __future__ import annotations
import argparse, hashlib, importlib, inspect, json, os, re, sys, uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

# Direct script execution sets sys.path[0] to this nested directory, not the
# repository root. Add the root before importing the ncves namespace package.
REPOSITORY_ROOT=Path(__file__).resolve().parents[2]
if str(REPOSITORY_ROOT) not in sys.path: sys.path.insert(0,str(REPOSITORY_ROOT))

from ncves.engine.phase_gate import git_blob_sha
from auditor_provenance import lifecycle_from_environment
from fixture_authority import validate_fixture_authority_manifest

RUNNER_VERSION="0.3.8"
RUNNER_ID="NCVES-FUNCTIONAL-RUNNER-0.3.8"
REQUIRED_FIXTURE_FIELDS={"fixture_id","test_id","source_revision","purpose","preconditions","expected_observation","oracle_id","payload","payload_sha256"}

EXECUTION_OBSERVATION_TYPES={
 "SUT_EXECUTED":"SUT_EXECUTION",
 "CONTROL_OBSERVED":"CONTROL_OBSERVATION",
 "SOURCE_CAPTURE_ONLY":"SOURCE_CAPTURE",
}

MANIFEST_COMPATIBILITY_POLICY={
 "policy_id":"NCVES-MANIFEST-COMPAT-002",
 "legacy_manifests":"HISTORICAL_ONLY_NO_CURRENT_EXECUTION_OR_ACCEPTANCE",
 "all_case_execution_scope_required":"REJECT_FAIL_CLOSED",
 "missing_dep01_execution_scope":"REJECT_FAIL_CLOSED",
 "missing_ncgs_structural_execution_scope":"REJECT_FAIL_CLOSED",
 "scope_note_inference":"PROHIBITED",
}

def required_execution_scope(test_id:str)->str|None:
 if test_id=="NCVES-RM-DEP-01":
  return "GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"
 if re.fullmatch(r"NCVES-RM-NCGS-OBL-\d{4}",test_id) or re.fullmatch(r"NCVES-RM-CG-\d{2}",test_id):
  return "STRUCTURAL_NCGS_TRACEABILITY_ONLY"
 if re.fullmatch(r"NCVES-RM-ADV-(?:0[1-9]|1[0-7])",test_id):
  return "SOURCE_CAPTURE_PLUS_SYNTHETIC_CONTROL_OBSERVATION"
 if test_id=="NCVES-RM-PHASE-00":
  return "PH-00_SOURCE_RECOVERY_AND_FAIL_CLOSED_CLOSURE_PROBE"
 if re.fullmatch(r"NCVES-RM-PHASE-(?:0[1-9]|1[0-3])",test_id) or re.fullmatch(r"NCVES-RM-GATE-(?:0[1-9]|1[0-2])",test_id):
  return "PHASE_GATE_POLICY_ENGINE_ONLY_NOT_PHASE_GATE_ACCEPTANCE"
 if re.fullmatch(r"NCVES-RM-AC-(?:00[1-9]|01[0-7]|019|020|021)",test_id):
  return "ONE_EXISTING_ENGINE_REGRESSION_METHOD_REPLAY_NOT_FULL_AC_ACCEPTANCE"
 if re.fullmatch(r"NCVES-RM-AC-(?:018|022)",test_id):
  return "OWNER_DECISION_BOUNDARY_SUT_GUARD_NOT_ACCEPTANCE"
 if re.fullmatch(r"NCVES-RM-FINDING-(?:00[1-9]|010)",test_id):
  return "APPEND_ONLY_FINDING_LIFECYCLE_HARNESS_NOT_AUDITOR_DISPOSITION"
 if re.fullmatch(r"NCVES-RM-COMP-(?:00[1-9]|01[0-9]|020)",test_id):
  return "VERSIONED_COMPONENT_SOURCE_COMPARISON_WITH_RECORDED_ODR001_BOUNDARY"
 if re.fullmatch(r"NCVES-RM-GOV-00[1-4]",test_id):
  return "GOVERNANCE_CONTROL_SCENARIO_NOT_NORMATIVE_APPROVAL"
 if re.fullmatch(r"NCVES-RM-DEP-0[23]",test_id):
  return "OWNER_ACCEPTED_SYNTHETIC_DEPENDENCY_SCENARIO_PENDING_INDEPENDENT_AUDITOR"
 return None
def validate_execution_classification(expected_class:str, observation:dict[str,Any], expected_scope:str|None=None)->None:
 """Fail closed unless class, observation type and the manifest-pinned scope all match."""
 expected_type=EXECUTION_OBSERVATION_TYPES.get(expected_class)
 if expected_type is None:
  raise ValueError("adapter manifest execution_class is invalid")
 if not isinstance(observation,dict) or not observation:
  raise ValueError("adapter must return a non-empty structured observation")
 if observation.get("execution_class")!=expected_class:
  raise ValueError("adapter must explicitly declare the execution_class pinned by the manifest")
 if observation.get("observation_type")!=expected_type:
  raise ValueError("adapter observation_type is inconsistent with its execution_class")
 if expected_scope is None and "execution_scope" in observation:
  raise ValueError("adapter emitted an execution_scope not authorized for this case")
 if expected_scope is not None and observation.get("execution_scope")!=expected_scope:
  raise ValueError("adapter execution_scope differs from the structured manifest binding")


CASE_FAMILY_REGISTRY=(
 (re.compile(r"^NCVES-RM-NCGS-OBL-(\d{4})$"),1,138,{"module":"adapters.ncgs_obligation","callable":"observe_ncgs_obligation"},"SUT_EXECUTED"),
 (re.compile(r"^NCVES-RM-CG-(\d{2})$"),1,10,{"module":"adapters.ncgs_review","callable":"observe_ncgs_principle"},"SUT_EXECUTED"),
 (re.compile(r"^NCVES-RM-ADV-(\d{2})$"),1,17,{"module":"adapters.ncgs_review","callable":"observe_adversarial_locator"},"CONTROL_OBSERVED"),
 (re.compile(r"^NCVES-RM-PHASE-(\d{2})$"),0,13,{"module":"adapters.remaining","callable":"observe_remaining"},"SUT_EXECUTED"),
 (re.compile(r"^NCVES-RM-GATE-(\d{2})$"),1,12,{"module":"adapters.remaining","callable":"observe_remaining"},"SUT_EXECUTED"),
 (re.compile(r"^NCVES-RM-AC-(\d{3})$"),1,22,{"module":"adapters.remaining","callable":"observe_remaining"},"SUT_EXECUTED"),
 (re.compile(r"^NCVES-RM-FINDING-(\d{3})$"),1,10,{"module":"adapters.remaining","callable":"observe_remaining"},"SUT_EXECUTED"),
 (re.compile(r"^NCVES-RM-COMP-(\d{3})$"),1,20,{"module":"adapters.remaining","callable":"observe_remaining"},"SUT_EXECUTED"),
 (re.compile(r"^NCVES-RM-GOV-(\d{3})$"),1,4,{"module":"adapters.remaining","callable":"observe_remaining"},"SUT_EXECUTED"),
 (re.compile(r"^NCVES-RM-DEP-0([23])$"),2,3,{"module":"adapters.remaining","callable":"observe_remaining"},"SUT_EXECUTED"),
)

def required_case_binding(test_id:str)->tuple[dict[str,str],str]:
 if not isinstance(test_id,str) or not test_id:
  raise ValueError("CASE ID is missing or malformed")
 if test_id=="NCVES-RM-DEP-01":
  return {"module":"adapters.dep01","callable":"observe_dep01"},"SUT_EXECUTED"
 for pattern,minimum,maximum,adapter,execution_class in CASE_FAMILY_REGISTRY:
  match=pattern.fullmatch(test_id)
  if match and minimum<=int(match.group(1))<=maximum:
   return dict(adapter),execution_class
 raise ValueError(f"unknown or unsupported CASE family/ID: {test_id}")

def required_adapter_binding(test_id:str)->dict[str,str]:
 return required_case_binding(test_id)[0]

def required_execution_class(test_id:str)->str:
 return required_case_binding(test_id)[1]



EXECUTION_MANIFEST_SCHEMA={
 "type":"object",
 "required":["schema_version","manifest_id","revision","bindings","execution_class_counts","execution_scope_counts","source_pin_policy","implementation_source_pins","regression_test_source_pins","execution_configuration_source_pins","compatibility_policy"],
 "properties":{
  "schema_version":{"type":"string","minLength":1},
  "manifest_id":{"type":"string","minLength":1},
  "revision":{"type":"string","minLength":1},
  "source_pin_policy":{"type":"string","minLength":1},
  "compatibility_policy":{"type":"object","required":["policy_id","legacy_manifests","all_case_execution_scope_required","missing_dep01_execution_scope","missing_ncgs_structural_execution_scope","scope_note_inference"],"properties":{"policy_id":{"const":"NCVES-MANIFEST-COMPAT-002"},"legacy_manifests":{"const":"HISTORICAL_ONLY_NO_CURRENT_EXECUTION_OR_ACCEPTANCE"},"all_case_execution_scope_required":{"const":"REJECT_FAIL_CLOSED"},"missing_dep01_execution_scope":{"const":"REJECT_FAIL_CLOSED"},"missing_ncgs_structural_execution_scope":{"const":"REJECT_FAIL_CLOSED"},"scope_note_inference":{"const":"PROHIBITED"}},"additionalProperties":False},
  "bindings":{"type":"array","minItems":250,"maxItems":250,"items":{"type":"object","required":["test_id","adapter","execution_class","execution_scope"],"properties":{"test_id":{"type":"string","minLength":1},"adapter":{"type":"object","required":["module","callable"],"properties":{"module":{"type":"string","minLength":1},"callable":{"type":"string","minLength":1}}},"execution_class":{"enum":["SUT_EXECUTED","CONTROL_OBSERVED","SOURCE_CAPTURE_ONLY"]},"execution_scope":{"enum":["GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS","STRUCTURAL_NCGS_TRACEABILITY_ONLY","SOURCE_CAPTURE_PLUS_SYNTHETIC_CONTROL_OBSERVATION","PH-00_SOURCE_RECOVERY_AND_FAIL_CLOSED_CLOSURE_PROBE","PHASE_GATE_POLICY_ENGINE_ONLY_NOT_PHASE_GATE_ACCEPTANCE","ONE_EXISTING_ENGINE_REGRESSION_METHOD_REPLAY_NOT_FULL_AC_ACCEPTANCE","OWNER_DECISION_BOUNDARY_SUT_GUARD_NOT_ACCEPTANCE","APPEND_ONLY_FINDING_LIFECYCLE_HARNESS_NOT_AUDITOR_DISPOSITION","VERSIONED_COMPONENT_SOURCE_COMPARISON_WITH_RECORDED_ODR001_BOUNDARY","GOVERNANCE_CONTROL_SCENARIO_NOT_NORMATIVE_APPROVAL","OWNER_ACCEPTED_SYNTHETIC_DEPENDENCY_SCENARIO_PENDING_INDEPENDENT_AUDITOR"]},"oracle":{"type":["object","null"]}},"allOf":[{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-DEP-01$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"}}},{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-NCGS-OBL-\\d{4}$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"STRUCTURAL_NCGS_TRACEABILITY_ONLY"}}},{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-CG-\\d{2}$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"STRUCTURAL_NCGS_TRACEABILITY_ONLY"}}},{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-ADV-(0[1-9]|1[0-7])$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"SOURCE_CAPTURE_PLUS_SYNTHETIC_CONTROL_OBSERVATION"}}},{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-PHASE-00$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"PH-00_SOURCE_RECOVERY_AND_FAIL_CLOSED_CLOSURE_PROBE"}}},{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-PHASE-(0[1-9]|1[0-3])$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"PHASE_GATE_POLICY_ENGINE_ONLY_NOT_PHASE_GATE_ACCEPTANCE"}}},{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-GATE-(0[1-9]|1[0-2])$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"PHASE_GATE_POLICY_ENGINE_ONLY_NOT_PHASE_GATE_ACCEPTANCE"}}},{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-AC-(00[1-9]|01[0-7]|019|020|021)$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"ONE_EXISTING_ENGINE_REGRESSION_METHOD_REPLAY_NOT_FULL_AC_ACCEPTANCE"}}},{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-AC-(018|022)$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"OWNER_DECISION_BOUNDARY_SUT_GUARD_NOT_ACCEPTANCE"}}},{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-FINDING-(00[1-9]|010)$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"APPEND_ONLY_FINDING_LIFECYCLE_HARNESS_NOT_AUDITOR_DISPOSITION"}}},{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-COMP-(00[1-9]|01[0-9]|020)$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"VERSIONED_COMPONENT_SOURCE_COMPARISON_WITH_RECORDED_ODR001_BOUNDARY"}}},{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-GOV-00[1-4]$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"GOVERNANCE_CONTROL_SCENARIO_NOT_NORMATIVE_APPROVAL"}}},{"if":{"properties":{"test_id":{"pattern":"^NCVES-RM-DEP-0[23]$"}},"required":["test_id"]},"then":{"properties":{"execution_scope":{"const":"OWNER_ACCEPTED_SYNTHETIC_DEPENDENCY_SCENARIO_PENDING_INDEPENDENT_AUDITOR"}}}]}},
  "execution_class_counts":{"type":"object","required":["SUT_EXECUTED","CONTROL_OBSERVED","SOURCE_CAPTURE_ONLY"],"properties":{"SUT_EXECUTED":{"type":"integer","minimum":0},"CONTROL_OBSERVED":{"type":"integer","minimum":0},"SOURCE_CAPTURE_ONLY":{"type":"integer","minimum":0}},"additionalProperties":False},
  "execution_scope_counts":{"type":"object","minProperties":1,"additionalProperties":{"type":"integer","minimum":0}},
  "implementation_source_pins":{"type":"object","minProperties":1,"additionalProperties":{"type":"string","pattern":"^[0-9a-f]{40}$"}},
  "regression_test_source_pins":{"type":"object","minProperties":1,"additionalProperties":{"type":"string","pattern":"^[0-9a-f]{40}$"}},
  "execution_configuration_source_pins":{"type":"object","minProperties":1,"additionalProperties":{"type":"string","pattern":"^[0-9a-f]{40}$"}}
 },
 "additionalProperties":True
}
def validate_manifest_schema(manifest:dict[str,Any])->None:
 import jsonschema
 jsonschema.validate(instance=manifest,schema=EXECUTION_MANIFEST_SCHEMA)


def canonical_json_bytes(value:Any)->bytes:
 return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
def sha256_bytes(data:bytes)->str: return hashlib.sha256(data).hexdigest()
def verify_evidence_integrity(path:Path,expected_sha256:str)->bool:
 """Return true only when the persisted evidence bytes match the recorded SHA-256."""
 if not isinstance(expected_sha256,str) or not re.fullmatch(r"[0-9a-f]{64}",expected_sha256):
  return False
 try:
  actual=sha256_bytes(Path(path).read_bytes())
 except OSError:
  return False
 return actual==expected_sha256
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

DEP01_ADAPTER_DERIVED_EXPECTED_FIELDS=frozenset({
 "disposition","case_decision","cycle_present","cyclic_edge_ids","original_edges",
 "observed_edge_ids","original_edges_preserved","metadata_validation","scope_limit",
 "edge_deletion_permitted","edge_relabeling_permitted"
})
def expected_observation_projection(test_id:str, expected:dict[str,Any], execution_scope:str|None=None)->dict[str,Any]:
 required_scope=required_execution_scope(test_id)
 if execution_scope!=required_scope:
  raise ValueError(f"{test_id}: expected-observation projection scope differs from manifest binding")
 if test_id!="NCVES-RM-DEP-01":
  return expected
 if not isinstance(expected,dict) or not isinstance(expected.get("strongly_connected_components"),list):
  raise ValueError("DEP-01 expected_observation must contain strongly_connected_components")
 return {"execution_scope":required_scope,"sut_outputs":{"strongly_connected_components":expected["strongly_connected_components"]}}

def validate_dep01_direct_sut_outputs(observation:dict[str,Any], fixture:dict[str,Any])->None:
 outputs=observation.get("sut_outputs") if isinstance(observation,dict) else None
 if not isinstance(outputs,dict) or set(outputs)!={"strongly_connected_components","original_edge_records"}:
  raise ValueError("DEP-01 sut_outputs must contain only direct production returns: SCC and raw cyclic-edge records")
 expected=fixture.get("expected_observation",{})
 payload=fixture.get("payload",{})
 expected_ids=expected.get("cyclic_edge_ids") if isinstance(expected,dict) else None
 edges=payload.get("edges") if isinstance(payload,dict) else None
 if not isinstance(expected_ids,list) or not isinstance(edges,list):
  raise ValueError("DEP-01 frozen fixture lacks cyclic-edge expectations")
 expected_id_set=set(expected_ids)
 expected_records=sorted([edge for edge in edges if isinstance(edge,dict) and edge.get("relation_id") in expected_id_set],key=lambda edge:edge.get("relation_id",""))
 returned=outputs.get("original_edge_records")
 if not isinstance(returned,list):
  raise ValueError("DEP-01 raw cyclic-edge return records are missing")
 returned_ids=[edge.get("relation_id") if isinstance(edge,dict) else None for edge in returned]
 if returned_ids!=expected_ids:
  raise ValueError("DEP-01 raw returned edge identifiers differ from the frozen fixture")
 if json.dumps(returned,ensure_ascii=False,sort_keys=True,separators=(",",":"))!=json.dumps(expected_records,ensure_ascii=False,sort_keys=True,separators=(",",":")):
  raise ValueError("DEP-01 raw returned cyclic-edge records differ from the frozen fixture")
 if outputs.get("strongly_connected_components")!=expected.get("strongly_connected_components"):
  raise ValueError("DEP-01 direct SCC return differs from the frozen fixture")
 assessment=observation.get("adapter_assessment")
 derived=assessment.get("adapter_derived") if isinstance(assessment,dict) else None
 if not isinstance(derived,dict) or derived.get("derivation_origin")!="ENGINEERING_ADAPTER_DERIVED_FROM_SUT_RETURNS_AND_FROZEN_FIXTURE":
  raise ValueError("DEP-01 adapter-derived values are not explicitly separated from direct SUT returns")


def validate_expected_observation(expected:dict[str,Any],actual:dict[str,Any])->None:
 """Require every fixture-declared expected field to be present and equal in the adapter observation."""
 if not isinstance(expected,dict) or not isinstance(actual,dict):
  raise ValueError("expected_observation and adapter observation must both be objects")
 def subset_matches(wanted_value:Any,observed_value:Any)->bool:
  if isinstance(wanted_value,dict):
   return isinstance(observed_value,dict) and all(key in observed_value and subset_matches(value,observed_value[key]) for key,value in wanted_value.items())
  if isinstance(wanted_value,list):
   return isinstance(observed_value,list) and len(wanted_value)==len(observed_value) and all(subset_matches(left,right) for left,right in zip(wanted_value,observed_value))
  if isinstance(wanted_value,bool):
   return isinstance(observed_value,bool) and wanted_value is observed_value
  if isinstance(wanted_value,(int,float)):
   return not isinstance(observed_value,bool) and isinstance(observed_value,(int,float)) and wanted_value==observed_value
  return type(wanted_value) is type(observed_value) and wanted_value==observed_value
 def has_bool_number_type_confusion(wanted_value:Any,observed_value:Any)->bool:
  if isinstance(wanted_value,dict) and isinstance(observed_value,dict):
   return any(key in observed_value and has_bool_number_type_confusion(value,observed_value[key]) for key,value in wanted_value.items())
  if isinstance(wanted_value,list) and isinstance(observed_value,list):
   return len(wanted_value)==len(observed_value) and any(has_bool_number_type_confusion(left,right) for left,right in zip(wanted_value,observed_value))
  if isinstance(wanted_value,bool):
   return isinstance(observed_value,(int,float)) and not isinstance(observed_value,bool)
  if isinstance(wanted_value,(int,float)) and not isinstance(wanted_value,bool):
   return isinstance(observed_value,bool)
  return False
 def compare(wanted:Any,observed:Any,path:str)->None:
  if isinstance(wanted,dict):
   if not isinstance(observed,dict):
    raise ValueError(f"expected observation type mismatch at {path}: expected object")
   for key,value in wanted.items():
    if key not in observed:
     raise ValueError(f"expected observation field missing: {path}.{key}")
    compare(value,observed[key],f"{path}.{key}")
  elif isinstance(wanted,list):
   if not isinstance(observed,list) or len(wanted)!=len(observed):
    raise ValueError(f"expected observation list mismatch at {path}")
   if not subset_matches(wanted,observed):
    if has_bool_number_type_confusion(wanted,observed):
     for index,(expected_item,actual_item) in enumerate(zip(wanted,observed)):
      compare(expected_item,actual_item,f"{path}[{index}]")
    raise ValueError(f"expected observation list mismatch at {path}")
   for index,(expected_item,actual_item) in enumerate(zip(wanted,observed)):
    compare(expected_item,actual_item,f"{path}[{index}]")
  elif isinstance(wanted,bool):
   if not isinstance(observed,bool) or wanted is not observed:
    raise ValueError(f"expected observation value mismatch at {path}: expected {wanted!r}, got {observed!r}")
  elif isinstance(wanted,(int,float)):
   # JSON has one number type; Python bool must not be accepted as a number.
   if isinstance(observed,bool) or not isinstance(observed,(int,float)) or wanted!=observed:
    raise ValueError(f"expected observation value mismatch at {path}: expected {wanted!r}, got {observed!r}")
  elif type(wanted) is not type(observed) or wanted!=observed:
   raise ValueError(f"expected observation value mismatch at {path}: expected {wanted!r}, got {observed!r}")
 for key,value in expected.items():
  if key not in actual:
   raise ValueError(f"expected observation field missing: $.{key}")
  compare(value,actual[key],f"$.{key}")
def load_callable(spec:dict[str,str])->Callable[...,Any]:
 module_name=spec.get("module"); callable_name=spec.get("callable")
 if not module_name or not callable_name: raise ValueError("adapter/oracle binding requires module and callable")
 module=importlib.import_module(module_name); function=getattr(module,callable_name,None)
 if not callable(function): raise ValueError(f"configured callable not found: {module_name}:{callable_name}")
 return function
def persist_evidence(root:Path,test_id:str,evidence:dict[str,Any],run_id:str|None=None)->tuple[str,str]:
 safe_id=re.sub(r"[^A-Za-z0-9_.-]","_",test_id)
 safe_run_id=run_id or evidence.get("run_id")
 if not isinstance(safe_run_id,str) or not re.fullmatch(r"[A-Za-z0-9_.-]{8,160}",safe_run_id):
  raise ValueError("a unique, safe RUN_ID is required for evidence persistence")
 run_root=root/safe_run_id
 run_root.mkdir(parents=True,exist_ok=True)
 path=run_root/f"{safe_id}.json"
 data=(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
 temp=run_root/f".{safe_id}.{uuid.uuid4().hex}.tmp"
 fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:
  with os.fdopen(fd,"wb") as stream:
   stream.write(data); stream.flush(); os.fsync(stream.fileno())
  # Atomic no-overwrite publication: prior evidence can never be replaced.
  os.link(temp,path)
 finally:
  try: temp.unlink()
  except FileNotFoundError: pass
 readback=path.read_bytes()
 if readback!=data: raise IOError("evidence read-back mismatch")
 digest=sha256_bytes(readback)
 if not verify_evidence_integrity(path,digest): raise IOError("evidence SHA-256 verification failed after publication")
 try:
  directory_fd=os.open(run_root,os.O_RDONLY)
  try: os.fsync(directory_fd)
  finally: os.close(directory_fd)
 except OSError:
  pass
 return str(path),digest
def _execution_context(context:dict[str,Any]|None)->dict[str,Any]:
 return dict(context or {})


def _persist_failure(record:dict[str,Any],evidence_root:Path,base:dict[str,Any],reason:str,error_code:str,context:dict[str,Any]|None,manifest_blob_sha:str|None,register_blob_sha:str|None)->dict[str,Any]:
 evidence={
  "evidence_version":"0.4","test_id":record["test_id"],"case_id":record["test_id"],
  "runner_id":RUNNER_ID,"runner_version":RUNNER_VERSION,"run_id":_execution_context(context).get("run_id"),
  "baseline_commit_sha":_execution_context(context).get("commit_sha"),"input_sha256":None,
  "executed_at":datetime.now(timezone.utc).isoformat(),"source_revision":record.get("source_revision"),
  "execution_class":"NOT_EXECUTED","functional_execution":"NOT EXECUTED","disposition":"BLOCKED",
  "error_code":error_code,"reason":reason,"observation":None,"oracle_result":None,
  "adapter_manifest_blob_sha":manifest_blob_sha,"register_blob_sha":register_blob_sha,
  "execution_context":_execution_context(context),
  "fixture_authority_manifest_sha256":_execution_context(context).get("fixture_authority_manifest_sha256"),
  "independent_verification":"NOT VERIFIED; independent Auditor execution is separate."
 }
 try:
  path,digest=persist_evidence(evidence_root,record["test_id"],evidence,_execution_context(context).get("run_id"))
  return {**base,"run_id":_execution_context(context).get("run_id"),"execution_class":"NOT_EXECUTED","functional_execution":"NOT EXECUTED","disposition":"BLOCKED","reason":reason,"error_code":error_code,"evidence_path":path,"evidence_sha256":digest,"oracle_status":"NOT_REGISTERED"}
 except Exception as exc:
  return {**base,"execution_class":"NOT_EXECUTED","functional_execution":"NOT EXECUTED","disposition":"NOT_EXECUTED_EVIDENCE_NOT_PERSISTED","reason":reason+"; evidence persistence failed: "+str(exc),"error_code":"EVIDENCE_PERSISTENCE_FAILED","oracle_status":"NOT_REGISTERED"}


def execute_case(record:dict[str,Any],fixture_root:Path,binding:dict[str,Any]|None,evidence_root:Path,manifest_blob_sha:str|None=None,register_blob_sha:str|None=None,execution_context:dict[str,Any]|None=None,fixture_authority_entry:dict[str,Any]|None=None)->dict[str,Any]:
 tid=record["test_id"]
 base={"test_id":tid,"functional_execution":"NOT EXECUTED","execution_class":"NOT_EXECUTED","independent_verification":"NOT VERIFIED","evidence_path":None,"evidence_sha256":None,"execution_scope":None,"fixture_reference":record.get("fixture"),"fixture_path_used":None,"oracle_status":"NOT_REGISTERED"}
 adapter_context=_execution_context(execution_context)
 adapter_context.setdefault("run_id",f"ncves-{uuid.uuid4().hex}")
 adapter_context.setdefault("runner_id",RUNNER_ID)
 run_evidence_root=Path(evidence_root)/adapter_context["run_id"]
 run_evidence_root.mkdir(parents=True,exist_ok=True)
 adapter_context["evidence_root"]=str(run_evidence_root.resolve())
 adapter_context.setdefault("execution_id",f"{adapter_context.get('run_id')}-{adapter_context.get('run_attempt','0')}-{uuid.uuid4().hex}")
 base["execution_id"] = adapter_context["execution_id"]
 try:
  expected_adapter=required_adapter_binding(tid)
 except ValueError as exc:
  return _persist_failure(record,evidence_root,base,str(exc),"UNKNOWN_CASE_FAMILY",adapter_context,manifest_blob_sha,register_blob_sha)
 if binding is None:
  return _persist_failure(record,evidence_root,base,"no SUT adapter binding registered","ADAPTER_BINDING_MISSING",adapter_context,manifest_blob_sha,register_blob_sha)
 fixture_reference=record.get("fixture")
 fixture_path_reference=None
 try:
  if binding.get("adapter")!=expected_adapter:
   raise ValueError(f"adapter binding does not match the reviewed execution family for {tid}")
  manifest_class=binding.get("execution_class")
  if manifest_class not in {"SUT_EXECUTED","CONTROL_OBSERVED","SOURCE_CAPTURE_ONLY"}:
   raise ValueError("adapter manifest execution_class is missing or invalid; adapter self-classification is not trusted")
  required_class=required_execution_class(tid)
  if manifest_class!=required_class:
   raise ValueError(f"test-family execution classification mismatch: {tid} requires {required_class}")
  manifest_scope=binding.get("execution_scope")
  required_scope=required_execution_scope(tid)
  if manifest_scope!=required_scope:
   raise ValueError(f"test-family execution scope mismatch: {tid} requires {required_scope or 'NO_SCOPE'}")
  base["execution_scope"]=manifest_scope
  fixture_path_reference=binding.get("fixture_path_override",fixture_reference)
  if fixture_authority_entry is not None:
   if fixture_authority_entry.get("fixture_reference")!=fixture_reference or fixture_authority_entry.get("fixture_path")!=fixture_path_reference:
    raise ValueError("fixture selection differs from pre-execution fixture authority")
  fixture_path=resolve_fixture_path(fixture_root,fixture_path_reference)
  fixture_bytes=fixture_path.read_bytes()
  if fixture_authority_entry is not None and sha256_bytes(fixture_bytes)!=fixture_authority_entry.get("fixture_file_sha256"):
   raise ValueError("fixture bytes differ from pre-execution fixture authority")
  fixture=json.loads(fixture_bytes.decode("utf-8"))
  validate_fixture(record,fixture)
  adapter=load_callable(binding.get("adapter",{}))
  try:
   accepts_context="execution_context" in inspect.signature(adapter).parameters
  except (TypeError,ValueError):
   accepts_context=False
  observation=adapter(record,fixture,execution_context=adapter_context) if accepts_context else adapter(record,fixture)
  if not isinstance(observation,dict) or not observation:
   raise ValueError("adapter must return a non-empty structured observation")
  validate_execution_classification(manifest_class,observation,required_scope)
  expected_observation=expected_observation_projection(tid,fixture["expected_observation"],required_scope)
  if tid=="NCVES-RM-DEP-01":
   validate_dep01_direct_sut_outputs(observation,fixture)
  validate_expected_observation(expected_observation,observation)
  case_decision=observation.get("case_decision")
  if case_decision not in {None,"PASS","FAIL","BLOCKED"}:
   raise ValueError("adapter case_decision is invalid")
  oracle_spec=binding.get("oracle")
  oracle_result=None
  oracle_status="NOT_REGISTERED" if oracle_spec is None else "PENDING"
  if oracle_spec is not None and record.get("oracle_author") in {"INDEPENDENT_AUDITOR","AUDITOR"}:
   oracle_status="DEFERRED_INDEPENDENT_AUDITOR"
  elif oracle_spec is not None:
   oracle=load_callable(oracle_spec)
   oracle_result=oracle(record,fixture,observation)
   if not isinstance(oracle_result,dict) or oracle_result.get("decision") not in {"PASS","FAIL","BLOCKED"}:
    raise ValueError("engineering oracle must return PASS, FAIL or BLOCKED")
   if not isinstance(oracle_result.get("rationale"),str) or not oracle_result["rationale"].strip():
    raise ValueError("oracle rationale is mandatory")
   oracle_status="ENGINEERING_REFERENCE_EXECUTED"
  functional_execution={"SUT_EXECUTED":"EXECUTED","CONTROL_OBSERVED":"CONTROL_OBSERVED","SOURCE_CAPTURE_ONLY":"SOURCE_CAPTURED"}[manifest_class]
  if case_decision=="FAIL":
   disposition="EXECUTION_FAIL"
  elif oracle_result is not None:
   disposition=disposition_from_decision(oracle_result["decision"],True)
  elif case_decision=="BLOCKED":
   disposition="BLOCKED"
  else:
   disposition={"SUT_EXECUTED":"EXECUTED_PENDING_INDEPENDENT_ORACLE","CONTROL_OBSERVED":"CONTROL_OBSERVED_PENDING_ORACLE","SOURCE_CAPTURE_ONLY":"SOURCE_CAPTURE_ONLY"}[manifest_class]
  evidence={
   "evidence_version":"0.4","test_id":tid,"case_id":tid,"runner_id":RUNNER_ID,
   "runner_version":RUNNER_VERSION,"run_id":adapter_context["run_id"],
   "baseline_commit_sha":adapter_context.get("commit_sha"),
   "input_sha256":sha256_bytes(canonical_json_bytes(fixture["payload"])),
   "executed_at":datetime.now(timezone.utc).isoformat(),"source_revision":record.get("source_revision"),
   "fixture_reference":fixture_reference,"fixture_path_used":fixture_path_reference,
   "fixture_file_sha256":sha256_bytes(fixture_path.read_bytes()),
   "execution_class":manifest_class,"execution_scope":required_scope,"functional_execution":functional_execution,
   "observation_type":observation.get("observation_type"),"case_decision":case_decision,
   "observation":observation,"oracle_result":oracle_result,"oracle_status":oracle_status,
   "adapter_binding":binding.get("adapter"),"oracle_binding":oracle_spec,
   "adapter_manifest_blob_sha":manifest_blob_sha,"register_blob_sha":register_blob_sha,
   "fixture_authority_manifest_sha256":adapter_context.get("fixture_authority_manifest_sha256"),
   "execution_context":_execution_context(adapter_context),
   "independent_verification":"NOT VERIFIED; separate independent Auditor execution and evidence are required."
  }
  evidence_path,evidence_sha=persist_evidence(evidence_root,tid,evidence,adapter_context["run_id"])
  return {
   **base,"run_id":adapter_context["run_id"],"functional_execution":functional_execution,"execution_class":manifest_class,
   "observation_type":observation.get("observation_type"),"execution_scope":required_scope,"case_decision":case_decision,
   "disposition":disposition,"oracle_status":oracle_status,
   "oracle_decision":oracle_result.get("decision") if oracle_result else None,
   "reason":oracle_result.get("rationale") if oracle_result else observation.get("reason"),
   "fixture_path_used":fixture_path_reference,"fixture_file_sha256":evidence["fixture_file_sha256"],
   "evidence_path":evidence_path,"evidence_sha256":evidence_sha,
   "independent_verification":"NOT VERIFIED; separate independent Auditor execution and evidence are required."
  }
 except Exception as exc:
  base={**base,"fixture_path_used":fixture_path_reference}
  return _persist_failure(record,evidence_root,base,str(exc),"ADAPTER_EXECUTION_ERROR",adapter_context,manifest_blob_sha,register_blob_sha)


def verify_manifest_source_pins(manifest:dict[str,Any],repo_root:Path=REPOSITORY_ROOT)->dict[str,Any]:
    """Verify every implementation and regression-test source pin before execution."""
    verified={}
    for group in ("implementation_source_pins","regression_test_source_pins","execution_configuration_source_pins"):
        pins=manifest.get(group,{})
        if not isinstance(pins,dict) or not pins:
            raise ValueError(f"adapter manifest requires non-empty {group}")
        for relative,expected in sorted(pins.items()):
            path=Path(relative)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"unsafe source pin path: {relative}")
            resolved=(repo_root/path).resolve()
            if not resolved.is_relative_to(repo_root.resolve()):
                raise ValueError(f"source pin escapes repository root: {relative}")
            actual=git_blob_sha(resolved.read_bytes())
            if actual!=expected:
                raise ValueError(f"source pin mismatch for {relative}: expected {expected}, got {actual}")
            verified[relative]=actual
    return {
        "implementation_source_pin_count":len(manifest["implementation_source_pins"]),
        "regression_test_source_pin_count":len(manifest["regression_test_source_pins"]),
        "execution_configuration_source_pin_count":len(manifest["execution_configuration_source_pins"]),
        "verified_source_pins":verified,
    }


def run_register(register:dict[str,Any],fixture_root:Path,adapter_manifest:dict[str,Any]|None,evidence_root:Path,register_blob_sha:str|None=None,manifest_blob_sha:str|None=None,execution_context:dict[str,Any]|None=None,fixture_authority_manifest:dict[str,Any]|None=None,fixture_authority_manifest_sha256:str|None=None)->dict[str,Any]:
 records=register.get("tests")
 if not isinstance(records,list) or len(records)!=250: raise ValueError("runner requires exactly 250 frozen test records")
 source_pin_verification=verify_manifest_source_pins(adapter_manifest) if adapter_manifest is not None else None
 record_ids=[record.get("test_id") for record in records]
 if len(set(record_ids))!=250 or any(not isinstance(x,str) or not x for x in record_ids): raise ValueError("test IDs are missing or duplicated")
 bindings={}
 if adapter_manifest is not None:
  validate_manifest_schema(adapter_manifest)
  if adapter_manifest.get("compatibility_policy")!=MANIFEST_COMPATIBILITY_POLICY:
   raise ValueError("active manifest compatibility policy is missing or unsupported")
  items=adapter_manifest.get("bindings")
  expected_scope_counts={}
  for item in items:
   scope=item.get("execution_scope")
   if scope is not None: expected_scope_counts[scope]=expected_scope_counts.get(scope,0)+1
  if adapter_manifest.get("execution_scope_counts")!=expected_scope_counts:
   raise ValueError("active manifest execution_scope_counts differ from structured bindings")
  if not isinstance(items,list) or len(items)!=250: raise ValueError("adapter manifest must bind exactly 250 test records")
  for item in items:
   test_id=item.get("test_id")
   if not isinstance(test_id,str) or not test_id or test_id in bindings:
    raise ValueError("adapter manifest has missing or duplicate test_id")
   bindings[test_id]=item
  if set(bindings)!=set(record_ids): raise ValueError("adapter manifest test ID set does not exactly match the frozen register")
  if register_blob_sha and adapter_manifest.get("successor_register_blob_sha")!=register_blob_sha: raise ValueError("adapter manifest successor register blob SHA mismatch")
  actual_classes={"SUT_EXECUTED":0,"CONTROL_OBSERVED":0,"SOURCE_CAPTURE_ONLY":0}
  for item in bindings.values(): actual_classes[item["execution_class"]]+=1
  if adapter_manifest.get("execution_class_counts")!=actual_classes: raise ValueError("adapter manifest execution class counts mismatch")
 run_context=_execution_context(execution_context)
 host_run_id=run_context.get("run_id")
 fixture_authority_by_id={}
 fixture_authority_digest=None
 if adapter_manifest is not None:
  if not isinstance(fixture_authority_manifest,dict) or not isinstance(fixture_authority_manifest_sha256,str) or not re.fullmatch(r"[0-9a-f]{64}",fixture_authority_manifest_sha256):
   raise ValueError("a verified pre-execution fixture authority manifest and SHA-256 are required")
  fixture_authority_by_id=validate_fixture_authority_manifest(
   fixture_authority_manifest,register,adapter_manifest,register_blob_sha or "",manifest_blob_sha or "",run_context
  )
  fixture_authority_digest=fixture_authority_manifest_sha256
 run_context["host_run_id"]=host_run_id
 run_context["run_id"]=f"ncves-{uuid.uuid4().hex}"
 run_context["runner_id"]=RUNNER_ID
 run_context["fixture_authority_manifest_sha256"]=fixture_authority_digest
 results=[execute_case(record,fixture_root,bindings.get(record["test_id"]),evidence_root,manifest_blob_sha,register_blob_sha,run_context,fixture_authority_by_id.get(record["test_id"])) for record in records]
 counts={}
 class_counts={}
 for result in results:
  counts[result["disposition"]]=counts.get(result["disposition"],0)+1
  cls=result.get("execution_class","NOT_EXECUTED")
  class_counts[cls]=class_counts.get(cls,0)+1
 sut=sum(x.get("execution_class")=="SUT_EXECUTED" for x in results)
 controls=sum(x.get("execution_class")=="CONTROL_OBSERVED" for x in results)
 captures=sum(x.get("execution_class")=="SOURCE_CAPTURE_ONLY" for x in results)
 oracle_count=sum(x.get("oracle_decision") is not None for x in results)
 evidence_count=sum(bool(x.get("evidence_path")) for x in results)
 adapter_count=sut+controls+captures
 failures=sum(x.get("disposition")=="EXECUTION_FAIL" for x in results)
 auditor_lifecycle=lifecycle_from_environment(
  records,REPOSITORY_ROOT,
  source_commit_sha=run_context.get("commit_sha") or "",
  manifest_revision=adapter_manifest.get("revision") if adapter_manifest else "",
  manifest_blob_sha=manifest_blob_sha or "",
  register_blob_sha=register_blob_sha or "",
 )
 return {
  "report_id":"NCVES-REV03-FUNCTIONAL-EXECUTION-REPORT-003","runner_id":RUNNER_ID,
  "run_id":run_context["run_id"],"runner_version":RUNNER_VERSION,
  "execution_mode":"READINESS_ONLY_NO_ADAPTER_MANIFEST" if adapter_manifest is None else "EXECUTION_CLASSIFIED",
  "classification":"NON_NORMATIVE_EXECUTION_EVIDENCE","completion_status":"NOT COMPLETE",
  "register_id":register.get("register_id"),"register_revision":register.get("revision"),
  "test_count":len(records),"summary":counts,"execution_class_counts":class_counts,
  "execution_scope_counts":{scope:sum(x.get("execution_scope")==scope for x in results) for scope in sorted({x.get("execution_scope") for x in results if x.get("execution_scope")})},
  "executed_count":sut,"control_observation_count":controls,"source_capture_count":captures,
  "adapter_observation_count":adapter_count,"all_250_have_adapter_observation":adapter_count==250,
  "evidence_persisted_count":evidence_count,"all_250_have_persisted_evidence":evidence_count==250,
  "oracle_evaluated_count":oracle_count,"oracle_registered_count":sum(x.get("oracle_status") not in {"NOT_REGISTERED","DEFERRED_INDEPENDENT_AUDITOR"} for x in results),
  "independently_verified_count":0,"functional_pass_count":sum(x.get("oracle_decision")=="PASS" for x in results),
  "functional_fail_count":failures,"adapter_manifest_revision":adapter_manifest.get("revision") if adapter_manifest else None,
  "adapter_manifest_blob_sha":manifest_blob_sha,"register_blob_sha":register_blob_sha,
  "fixture_authority_manifest_sha256":fixture_authority_digest,
  "source_pin_verification":source_pin_verification,
  "auditor_lifecycle":auditor_lifecycle,
  "auditor_trust_model_status":auditor_lifecycle["auditor_trust_model_status"],
  "independent_oracle_authored_count":auditor_lifecycle["independent_oracle_authored_count"],
  "independent_oracle_executed_count":auditor_lifecycle["independent_oracle_executed_count"],
  "independent_oracle_verified_count":auditor_lifecycle["independent_oracle_verified_count"],
  "independent_verdicts_issued_count":auditor_lifecycle["independent_verdicts_issued_count"],
  "independently_accepted_count":auditor_lifecycle["independently_accepted_count"],
  "owner_acceptance_count":auditor_lifecycle["owner_acceptance_count"],
  "execution_context":run_context,"results":results,
  "non_claims":[
   "SOURCE_CAPTURE_ONLY is not functional execution.",
   "CONTROL_OBSERVED is not SUT functional execution.",
   "SUT_EXECUTED is not a functional PASS without an authorized oracle.",
   "An engineering reference oracle is not independent Auditor verification.",
   "No independent verification is claimed by this report.",
   "The runner never changes the frozen register.",
   "Auditor lifecycle counters come only from the signed external registry and independently pinned trust root; absent or invalid production inputs fail closed to zero."
  ]
 }


def main()->int:
 parser=argparse.ArgumentParser()
 parser.add_argument("--register",required=True); parser.add_argument("--fixture-root",required=True); parser.add_argument("--evidence-root",required=True); parser.add_argument("--adapter-manifest"); parser.add_argument("--fixture-authority-manifest"); parser.add_argument("--readiness-only",action="store_true"); parser.add_argument("--allow-partial",action="store_true"); parser.add_argument("--output",required=True)
 args=parser.parse_args()
 register_path=Path(args.register);register_raw=register_path.read_bytes();register=json.loads(register_raw.decode("utf-8"))
 manifest_raw=None
 manifest=None if args.readiness_only else (json.loads((manifest_raw:=Path(args.adapter_manifest).read_bytes()).decode("utf-8")) if args.adapter_manifest else None)
 fixture_authority_raw=None
 fixture_authority=None if args.readiness_only else (json.loads((fixture_authority_raw:=Path(args.fixture_authority_manifest).read_bytes()).decode("utf-8")) if args.fixture_authority_manifest else None)
 context={"repository":os.environ.get("GITHUB_REPOSITORY"),"ref":os.environ.get("GITHUB_REF"),"ref_name":os.environ.get("GITHUB_REF_NAME"),"commit_sha":os.environ.get("GITHUB_SHA"),"run_id":os.environ.get("GITHUB_RUN_ID"),"run_attempt":os.environ.get("GITHUB_RUN_ATTEMPT")}
 report=run_register(register,Path(args.fixture_root),manifest,Path(args.evidence_root),git_blob_sha(register_raw),git_blob_sha(manifest_raw) if manifest_raw else None,context,fixture_authority,sha256_bytes(fixture_authority_raw) if fixture_authority_raw else None)
 output=Path(args.output);output.parent.mkdir(parents=True,exist_ok=True)
 data=(json.dumps(report,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
 temp=output.with_suffix(output.suffix+".tmp");temp.write_bytes(data);temp.replace(output)
 if output.read_bytes()!=data:raise IOError("execution report read-back mismatch")
 print(json.dumps({"summary":report["summary"],"execution_class_counts":report["execution_class_counts"],"executed_count":report["executed_count"],"adapter_observation_count":report["adapter_observation_count"],"oracle_evaluated_count":report["oracle_evaluated_count"],"independently_verified_count":report["independently_verified_count"],"auditor_trust_model_status":report["auditor_trust_model_status"],"independent_oracle_authored_count":report["independent_oracle_authored_count"],"independent_oracle_executed_count":report["independent_oracle_executed_count"],"independent_oracle_verified_count":report["independent_oracle_verified_count"],"independent_verdicts_issued_count":report["independent_verdicts_issued_count"],"independently_accepted_count":report["independently_accepted_count"],"owner_acceptance_count":report["owner_acceptance_count"]},ensure_ascii=False,indent=2))
 if args.readiness_only:
  return 0 if report["test_count"]==250 and report["summary"]=={"BLOCKED":250} and report["adapter_observation_count"]==0 else 2
 if args.allow_partial:
  return 0 if report["all_250_have_adapter_observation"] and report["all_250_have_persisted_evidence"] and report["functional_fail_count"]==0 else 2
 return 0 if report["executed_count"]==250 and report["oracle_evaluated_count"]==250 and report["functional_fail_count"]==0 else 2


if __name__=="__main__": raise SystemExit(main())
