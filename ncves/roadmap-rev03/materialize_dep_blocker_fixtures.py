"""Materialize source-pinned owner-decision evidence for DEP-02/03; preserve execution and audit gates."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any

ROOT=Path("ncves/roadmap-rev03")
REGISTER=ROOT/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
NCGS=ROOT/"sources/SRC-NCGS-REV0.3.2.md"
OWNER=ROOT/"NCVES-REV033-OWNER-DECISION-RECORD-002.md"
MATRIX=ROOT/"NCVES_REV03_OWNER_DECISION_EVIDENCE_MATRIX_v0.4.json"
PINS={"register":"d741c5604ab8c32c03fa821eda8a22b6624bafe9","ncgs":"2eab2b84e087d60aba96e736aa000d7ae119d95d","owner":"a2d29fe985b9d06b502cf9aeb9a525a51e307961","matrix":"02e7af0f4790ffe1a4f417e76cca64a4c85026bd"}

def git_blob_sha(data:bytes)->str:
 return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()
def canonical(value:Any)->bytes:
 return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")

def build_fixtures(repo_root:Path,fixture_root:Path)->list[Path]:
 repo_root=repo_root.resolve()
 raw={k:(repo_root/p).read_bytes() for k,p in {"register":REGISTER,"ncgs":NCGS,"owner":OWNER,"matrix":MATRIX}.items()}
 actual={k:git_blob_sha(v) for k,v in raw.items()}
 if actual!=PINS: raise ValueError(f"pinned owner-decision evidence mismatch: {actual}")
 register=json.loads(raw["register"].decode("utf-8"))
 matrix=json.loads(raw["matrix"].decode("utf-8"))
 owner_text=raw["owner"].decode("utf-8")
 tests={x["test_id"]:x for x in register["tests"]}
 rows={x["test_id"]:x for x in matrix["items"]}
 output=fixture_root.resolve();paths=[]
 for tid,decision_id in (("NCVES-RM-DEP-02","NCVES-DEP02-OWNER-DECISION-001"),("NCVES-RM-DEP-03","NCVES-DEP03-OWNER-DECISION-001")):
  record=tests[tid];row=rows[tid]
  if decision_id not in owner_text or decision_id not in row.get("owner_decision_refs",[]): raise ValueError(f"{tid}: exact owner decision not found in record and matrix")
  if row.get("owner_decision_record_blob_sha")!=actual["owner"]: raise ValueError(f"{tid}: matrix does not bind exact owner record")
  if "ACCEPT" not in row.get("status",""): raise ValueError(f"{tid}: owner decision is not recorded as ACCEPT")
  payload={
   "test_id":tid,"owner_decision_id":decision_id,"owner_decision_record_path":str(OWNER),
   "owner_decision_record_blob_sha":actual["owner"],"owner_decision_record_text":owner_text,
   "owner_decision_matrix_path":str(MATRIX),"owner_decision_matrix_blob_sha":actual["matrix"],
   "ncgs_source_blob_sha":actual["ncgs"],"decision_scope":"SYNTHETIC TEST FIXTURE ONLY",
   "production_dependency_assertion":False,"functional_verdict":"NOT_ISSUED",
   "independent_verification":"PENDING_INDEPENDENT_AUDITOR"
  }
  fixture={
   "fixture_id":f"FIXTURE-{tid}-OWNER-DECISION-EVIDENCE-002","test_id":tid,
   "source_revision":record["source_revision"],
   "purpose":"Exact owner decision and source-pin evidence. This fixture does not execute the graph or issue a functional/auditor verdict.",
   "preconditions":["Frozen register, NCGS source, owner record and matrix blobs verified","Owner decision scope is limited to this synthetic test fixture"],
   "expected_observation":{"owner_decision_status":"ACCEPTED","execution_status":"NOT EXECUTED","functional_verdict":"NOT_ISSUED","independent_verification":"PENDING_INDEPENDENT_AUDITOR"},
   "oracle_id":"NCVES-INDEPENDENT-AUDITOR-DEPENDENCY-REVIEW","payload":payload,
   "payload_sha256":hashlib.sha256(canonical(payload)).hexdigest()
  }
  path=output/Path(record["fixture"]);path.parent.mkdir(parents=True,exist_ok=True)
  data=(json.dumps(fixture,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
  path.write_bytes(data)
  if path.read_bytes()!=data: raise IOError(f"decision fixture read-back mismatch: {tid}")
  paths.append(path)
 return paths

def main()->int:
 parser=argparse.ArgumentParser()
 parser.add_argument("--repo-root",default=".")
 parser.add_argument("--fixture-root",default="ncves/roadmap-rev03")
 args=parser.parse_args()
 paths=build_fixtures(Path(args.repo_root),Path(args.fixture_root))
 print(json.dumps({"owner_decision_fixtures":len(paths),"test_ids":["NCVES-RM-DEP-02","NCVES-RM-DEP-03"],"decision_status":"ACCEPTED","functional_execution":"NOT EXECUTED","independent_verification":"PENDING"},ensure_ascii=False,indent=2))
 return 0
if __name__=="__main__": raise SystemExit(main())
