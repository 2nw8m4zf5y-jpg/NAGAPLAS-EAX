"""Append-only finding lifecycle event store with exact evidence binding and read-back."""
from __future__ import annotations
import hashlib, json, os, re
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

@contextmanager
def _exclusive_store_lock(store: Path) -> Iterator[None]:
 """Serialize lifecycle read/validate/write across threads and processes.

 AUDIT-025 regression: the entire transition is guarded, not merely the final append.

 The lock file is deliberately stable and is never unlinked: unlinking a lock
 inode while another process has it open can split writers across inodes.
 OS locks are released automatically when a process exits or crashes.
 """
 store.parent.mkdir(parents=True, exist_ok=True)
 lock_path = store.with_name(store.name + ".lock")
 with lock_path.open("a+b") as lock_file:
  if os.name == "nt":
   import msvcrt
   lock_file.seek(0, os.SEEK_END)
   if lock_file.tell() == 0:
    lock_file.write(b"\0")
    lock_file.flush()
   lock_file.seek(0)
   msvcrt.locking(lock_file.fileno(), msvcrt.LK_LOCK, 1)
   try:
    yield
   finally:
    lock_file.seek(0)
    msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
  else:
   import fcntl
   fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
   try:
    yield
   finally:
    fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

ALLOWED = {
 "NEW":{"ACKNOWLEDGED":{"ENGINEERING","AUDITOR"}},
 "ACKNOWLEDGED":{"UNDER_INVESTIGATION":{"ENGINEERING","AUDITOR"}},
 "UNDER_INVESTIGATION":{"CONFIRMED":{"ENGINEERING","AUDITOR"},"DISPUTED":{"ENGINEERING","AUDITOR"},"NEEDS_CLARIFICATION":{"ENGINEERING","AUDITOR"}},
 "CONFIRMED":{"PROPOSED_CORRECTION":{"ENGINEERING"}},
 "PROPOSED_CORRECTION":{"CORRECTED":{"ENGINEERING"}},
 "CORRECTED":{"TESTED":{"VERIFICATION"}},
 "TESTED":{"INDEPENDENTLY_VERIFIED":{"AUDITOR"}},
 "INDEPENDENTLY_VERIFIED":{"OWNER_DECISION_REQUIRED":{"ENGINEERING","AUDITOR"}},
 "OWNER_DECISION_REQUIRED":{"OWNER_ACCEPTED":{"OWNER"},"OWNER_REJECTED":{"OWNER"}},
 "OWNER_ACCEPTED":{"CLOSED":{"OWNER"}},
 "OWNER_REJECTED":{"CLOSED":{"OWNER"}},
}
EVIDENCE_REQUIRED={"CORRECTED","TESTED","INDEPENDENTLY_VERIFIED","OWNER_ACCEPTED","OWNER_REJECTED","CLOSED"}
PRODUCTION_EVIDENCE_CLASS={"CORRECTED":"REAL_CORRECTION_EVIDENCE","TESTED":"TEST_EXECUTION_EVIDENCE","INDEPENDENTLY_VERIFIED":"INDEPENDENT_AUDITOR_EVIDENCE","OWNER_ACCEPTED":"OWNER_DECISION_EVIDENCE","OWNER_REJECTED":"OWNER_DECISION_EVIDENCE","CLOSED":"OWNER_DECISION_EVIDENCE"}
SHA256_RE=re.compile(r"^[0-9a-f]{64}$")
GIT_SHA1_RE=re.compile(r"^[0-9a-f]{40}$")

def _canonical(value:Any)->bytes:
 return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")

def _sha256(data:bytes)->str:
 return hashlib.sha256(data).hexdigest()

def _safe_evidence_path(root:Path,relative:str)->Path:
 rel=Path(relative)
 if rel.is_absolute() or ".." in rel.parts: raise ValueError("unsafe finding evidence path")
 resolved=(root/rel).resolve()
 if not resolved.is_relative_to(root.resolve()): raise ValueError("finding evidence path escapes event store")
 return resolved

def check_finding_transition(current:str,target:str,actor:str,evidence_refs=())->tuple[bool,str]:
 """Pure authorization guard. It does not persist, verify or accept evidence."""
 actors=ALLOWED.get(current,{}).get(target)
 if actors is None: return False,f"Forbidden transition: {current} -> {target}"
 if actor not in actors: return False,f"Actor {actor} is not authorized for {target}"
 if target in EVIDENCE_REQUIRED and not evidence_refs: return False,f"{target} requires evidence"
 return True,"Transition permitted; persistence must still be verified"

def replay_finding_events(store_path:str|Path,expected_test_id:str,expected_source_blob_sha:str,initial_state:str|None=None)->dict[str,Any]:
 """Replay append-only JSONL and verify every event hash and persisted evidence byte."""
 path=Path(store_path)
 if not path.exists():
  if initial_state is None: return {"decision":"BLOCKED","reason":"initial state is required for an empty event store","event_count":0,"readback_verified":False}
  return {"decision":"PASS","event_count":0,"current_state":initial_state,"last_event_hash":None,"readback_verified":True,"store_sha256":_sha256(b""),"events":[]}
 raw=path.read_bytes()
 if not raw or not raw.endswith(b"\n"): return {"decision":"FAIL","reason":"event log is empty or lacks a complete newline-terminated record","event_count":0,"readback_verified":False}
 state=initial_state; first_state=None; previous_hash=None; events=[]
 for index,line in enumerate(raw.splitlines(),start=1):
  try: record=json.loads(line.decode("utf-8"))
  except Exception as exc: return {"decision":"FAIL","reason":f"event {index} is not valid JSON: {exc}","event_count":len(events),"readback_verified":False}
  event_hash=record.get("event_hash"); core={k:v for k,v in record.items() if k!="event_hash"}
  if not isinstance(event_hash,str) or _sha256(_canonical(core))!=event_hash: return {"decision":"FAIL","reason":f"event {index} hash mismatch","event_count":len(events),"readback_verified":False}
  if index==1:
   first_state=record.get("initial_state")
   if not first_state or (initial_state is not None and first_state!=initial_state): return {"decision":"FAIL","reason":"event initial state mismatch","event_count":len(events),"readback_verified":False}
   state=first_state
  if record.get("initial_state")!=first_state: return {"decision":"FAIL","reason":f"event {index} initial-state chain mismatch","event_count":len(events),"readback_verified":False}
  if record.get("sequence")!=index or record.get("previous_event_hash")!=previous_hash: return {"decision":"FAIL","reason":f"event {index} sequence or predecessor hash mismatch","event_count":len(events),"readback_verified":False}
  if record.get("test_id")!=expected_test_id or record.get("source_blob_sha")!=expected_source_blob_sha: return {"decision":"FAIL","reason":f"event {index} test/source identity mismatch","event_count":len(events),"readback_verified":False}
  if record.get("from_state")!=state: return {"decision":"FAIL","reason":f"event {index} state chain mismatch","event_count":len(events),"readback_verified":False}
  if not GIT_SHA1_RE.fullmatch(str(record.get("source_blob_sha",""))): return {"decision":"FAIL","reason":f"event {index} source blob SHA is malformed","event_count":len(events),"readback_verified":False}
  try:
   evidence_path=_safe_evidence_path(path.parent,record["evidence_path"]); evidence_bytes=evidence_path.read_bytes()
  except Exception as exc: return {"decision":"FAIL","reason":f"event {index} evidence read-back failed: {exc}","event_count":len(events),"readback_verified":False}
  evidence_sha=record.get("evidence_sha256")
  if not isinstance(evidence_sha,str) or not SHA256_RE.fullmatch(evidence_sha) or _sha256(evidence_bytes)!=evidence_sha: return {"decision":"FAIL","reason":f"event {index} evidence SHA-256 mismatch","event_count":len(events),"readback_verified":False}
  try: evidence_record=json.loads(evidence_bytes.decode("utf-8"))
  except Exception as exc: return {"decision":"FAIL","reason":f"event {index} evidence is not structured JSON: {exc}","event_count":len(events),"readback_verified":False}
  if evidence_record.get("test_id")!=expected_test_id or evidence_record.get("source_blob_sha")!=expected_source_blob_sha or evidence_record.get("finding_id")!=record.get("finding_id") or evidence_record.get("evidence_class")!=record.get("evidence_class") or evidence_record.get("scenario_variant")!=record.get("scenario_variant"):
   return {"decision":"FAIL","reason":f"event {index} evidence payload identity mismatch","event_count":len(events),"readback_verified":False}
  if record.get("test_harness") is True and record.get("evidence_class")!="SYNTHETIC_TEST_HARNESS_ONLY": return {"decision":"FAIL","reason":f"event {index} synthetic harness evidence class mismatch","event_count":len(events),"readback_verified":False}
  if record.get("test_harness") is not True:
   if record.get("evidence_class")=="SYNTHETIC_TEST_HARNESS_ONLY": return {"decision":"FAIL","reason":f"event {index} synthetic evidence entered a production event stream","event_count":len(events),"readback_verified":False}
   required_class=PRODUCTION_EVIDENCE_CLASS.get(record.get("to_state"))
   if required_class and record.get("evidence_class")!=required_class: return {"decision":"FAIL","reason":f"event {index} production evidence class is invalid","event_count":len(events),"readback_verified":False}
  allowed,transition_reason=check_finding_transition(record.get("from_state"),record.get("to_state"),record.get("actor"),[record.get("evidence_path")])
  if not allowed: return {"decision":"FAIL","reason":f"event {index} transition authorization failed: {transition_reason}","event_count":len(events),"readback_verified":False}
  state=record.get("to_state"); previous_hash=event_hash; events.append(record)
 return {"decision":"PASS","event_count":len(events),"current_state":state,"last_event_hash":previous_hash,"readback_verified":True,"store_sha256":_sha256(raw),"events":events}

def append_finding_event(store_path:str|Path,event:dict[str,Any],evidence_bytes:bytes|None,expected_test_id:str,expected_source_blob_sha:str,initial_state:str,test_harness:bool=False)->dict[str,Any]:
 """Append one authorized event; production transitions require typed, byte-verified evidence."""
 if not isinstance(evidence_bytes,bytes) or not evidence_bytes: return {"decision":"BLOCKED","reason":"evidence bytes are required; non-empty labels are not evidence"}
 if event.get("test_id")!=expected_test_id or event.get("source_blob_sha")!=expected_source_blob_sha: return {"decision":"FAIL","reason":"event test/source identity mismatch"}
 if not GIT_SHA1_RE.fullmatch(expected_source_blob_sha): return {"decision":"FAIL","reason":"expected source blob SHA is malformed"}
 if not isinstance(event.get("event_id"),str) or not event["event_id"]: return {"decision":"BLOCKED","reason":"event_id is required"}
 evidence_class=event.get("evidence_class")
 if test_harness:
  if evidence_class!="SYNTHETIC_TEST_HARNESS_ONLY": return {"decision":"BLOCKED","reason":"isolated test harness requires an explicit synthetic-only evidence class"}
 else:
  if evidence_class=="SYNTHETIC_TEST_HARNESS_ONLY": return {"decision":"BLOCKED","reason":"synthetic test evidence cannot authorize a production finding transition"}
  required_class=PRODUCTION_EVIDENCE_CLASS.get(event.get("to_state"))
  if required_class and evidence_class!=required_class: return {"decision":"BLOCKED","reason":f"{event.get('to_state')} requires evidence class {required_class}"}
 evidence_sha=_sha256(evidence_bytes)
 if event.get("evidence_sha256") not in (None,evidence_sha): return {"decision":"FAIL","reason":"supplied evidence SHA-256 does not match exact evidence bytes"}
 try: evidence_record=json.loads(evidence_bytes.decode("utf-8"))
 except Exception as exc: return {"decision":"FAIL","reason":f"evidence payload is not structured JSON: {exc}"}
 if evidence_record.get("test_id")!=expected_test_id or evidence_record.get("source_blob_sha")!=expected_source_blob_sha or evidence_record.get("finding_id")!=event.get("finding_id") or evidence_record.get("evidence_class")!=evidence_class or evidence_record.get("scenario_variant")!=event.get("scenario_variant"):
  return {"decision":"FAIL","reason":"evidence payload test/finding/source/class/scenario identity mismatch"}
 store=Path(store_path); store.parent.mkdir(parents=True,exist_ok=True)
 from_state=event.get("from_state"); to_state=event.get("to_state"); actor=event.get("actor")
 evidence_path_text=event.get("evidence_path")
 if not isinstance(evidence_path_text,str) or not evidence_path_text.strip(): return {"decision":"BLOCKED","reason":"event evidence_path is required"}
 try: evidence_path=_safe_evidence_path(store.parent,evidence_path_text)
 except Exception as exc: return {"decision":"FAIL","reason":str(exc)}
 allowed,reason=check_finding_transition(from_state,to_state,actor,[evidence_path_text])
 if not allowed: return {"decision":"BLOCKED","reason":reason}
 try:
  # The replay, stale-state check, evidence publication and event append must
  # share one interprocess critical section. Locking only the final append
  # would still permit two writers to reserve the same sequence/head.
  with _exclusive_store_lock(store):
   current=replay_finding_events(store,expected_test_id,expected_source_blob_sha,initial_state)
   if current.get("decision")!="PASS": return {"decision":"FAIL","reason":"existing event chain is invalid: "+str(current.get("reason"))}
   if from_state!=current.get("current_state"): return {"decision":"CONFLICT","reason":"event from_state is stale; lifecycle changed before this append","current_state":current.get("current_state"),"event_count":current.get("event_count")}
   if evidence_path.exists(): return {"decision":"FAIL","reason":"append-only evidence path already exists"}
   evidence_path.parent.mkdir(parents=True,exist_ok=True)
   with evidence_path.open("xb") as handle:
    handle.write(evidence_bytes); handle.flush(); os.fsync(handle.fileno())
   evidence_readback=evidence_path.read_bytes()
   if evidence_readback!=evidence_bytes or _sha256(evidence_readback)!=evidence_sha: return {"decision":"FAIL","reason":"finding evidence write/read-back or digest verification failed"}
   core={"event_id":event["event_id"],"test_id":expected_test_id,"finding_id":event.get("finding_id"),"sequence":current["event_count"]+1,"initial_state":initial_state,"from_state":from_state,"to_state":to_state,"actor":actor,"source_blob_sha":expected_source_blob_sha,"evidence_path":evidence_path_text,"evidence_sha256":evidence_sha,"evidence_class":evidence_class,"test_harness":test_harness,"scenario_variant":event.get("scenario_variant"),"previous_event_hash":current.get("last_event_hash")}
   record={**core,"event_hash":_sha256(_canonical(core))}
   with store.open("ab") as handle:
    handle.write(_canonical(record)+b"\n"); handle.flush(); os.fsync(handle.fileno())
   readback=replay_finding_events(store,expected_test_id,expected_source_blob_sha,initial_state)
   if readback.get("decision")!="PASS" or readback.get("current_state")!=to_state: return {"decision":"FAIL","reason":"append-only event read-back failed","readback":readback}
   return {"decision":"PASS","event_hash":record["event_hash"],"event_count":readback["event_count"],"current_state":readback["current_state"],"readback_verified":True,"store_sha256":readback["store_sha256"],"evidence_sha256":evidence_sha,"evidence_class":evidence_class,"test_harness":test_harness}
 except Exception as exc: return {"decision":"FAIL","reason":f"finding event persistence failed: {exc}"}
