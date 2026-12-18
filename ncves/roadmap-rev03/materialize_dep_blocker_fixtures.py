"""Create factual blocker fixtures for DEP-02/03 without inventing owner decisions or edges."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path("ncves/roadmap-rev03")
REGISTER = ROOT / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
NCGS = ROOT / "sources/SRC-NCGS-REV0.3.2.md"
OWNER = ROOT / "NCVES-REV033-OWNER-DECISION-RECORD-001.md"
PINS = {
 "register":"d741c5604ab8c32c03fa821eda8a22b6624bafe9",
 "ncgs":"2eab2b84e087d60aba96e736aa000d7ae119d95d",
 "owner":"a6771548737126a3d2919cd195610a3bb2870f7c"
}

def git_blob_sha(data: bytes) -> str:
 return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def canonical(value: Any) -> bytes:
 return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")

def build_fixtures(repo_root: Path, fixture_root: Path) -> list[Path]:
 repo_root=repo_root.resolve()
 raw={"register":(repo_root/REGISTER).read_bytes(),"ncgs":(repo_root/NCGS).read_bytes(),"owner":(repo_root/OWNER).read_bytes()}
 actual={k:git_blob_sha(v) for k,v in raw.items()}
 if actual!=PINS: raise ValueError(f"pinned blocker evidence mismatch: {actual}")
 register=json.loads(raw["register"].decode("utf-8"))
 source_lines=raw["ncgs"].decode("utf-8").splitlines()
 owner_text=raw["owner"].decode("utf-8")
 owner_lines=owner_text.splitlines()
 # The exact normative dependency rules are in NCGS §6, lines 217-225.
 dependency_lines=[{"line":n,"text":source_lines[n-1]} for n in range(217,226)]
 if not dependency_lines[0]["text"].startswith("The generic word"):
  raise ValueError("NCGS §6 dependency semantics locator drifted")
 if not any("valid staged/bootstrap strategy" in x["text"] for x in dependency_lines):
  raise ValueError("NCGS §6 staged/bootstrap requirement missing")
 if "NCVES-DEP-02" in owner_text or "NCVES-DEP-03" in owner_text:
  raise ValueError("owner record now contains a DEP-02/03 decision; refresh and review before materializing blocker")
 if "NCVES-DEP-01" not in owner_text:
  raise ValueError("expected recorded DEP-01-only decision is not present")
 tests={x["test_id"]:x for x in register["tests"]}
 output=fixture_root.resolve()
 paths=[]
 for tid in ("NCVES-RM-DEP-02","NCVES-RM-DEP-03"):
  record=tests[tid]
  binding=next((x for x in record.get("source_bindings",[]) if x.get("source_id")=="SRC-NCGS-REV0.3.2"),None)
  if not binding or binding.get("blob_sha")!=PINS["ncgs"]:
   raise ValueError(f"{tid} does not bind exact NCGS source")
  payload={
   "test_id":tid,
   "ncgs_source_blob_sha":actual["ncgs"],
   "ncgs_dependency_semantics_lines":dependency_lines,
   "owner_decision_record_path":str(OWNER),
   "owner_decision_record_blob_sha":actual["owner"],
   "owner_decision_record_text":owner_text,
   "matching_owner_decision_ids":[],
   "existing_dep01_decision_is_not_reused":True,
   "synthetic_edges_created":False,
   "owner_decision_status":"NOT_FOUND_FOR_THIS_TEST"
  }
  fixture={
   "fixture_id":f"FIXTURE-{tid}-OWNER-DECISION-BLOCKER-001",
   "test_id":tid,
   "source_revision":record["source_revision"],
   "purpose":"Record the exact source and owner-decision state. DEP-02/03 require distinct owner-approved inputs; no graph edges, stage order or rationale are fabricated.",
   "preconditions":["Exact frozen register, NCGS source and owner-decision record blobs verified","The existing DEP-01-only decision is not transferable to DEP-02 or DEP-03"],
   "expected_observation":{"observation_scope":"OWNER_DECISION_AVAILABILITY_ONLY","execution_status":"BLOCKED","blocker":"NO_OWNER_DECISION_FOR_THIS_TEST","functional_verdict":"NOT_ISSUED"},
   "oracle_id":"NCVES-INDEPENDENT-AUDITOR-DEPENDENCY-REVIEW",
   "payload":payload,
   "payload_sha256":hashlib.sha256(canonical(payload)).hexdigest()
  }
  path=output/Path(record["fixture"])
  path.parent.mkdir(parents=True,exist_ok=True)
  data=(json.dumps(fixture,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
  path.write_bytes(data)
  if path.read_bytes()!=data: raise IOError(f"fixture read-back mismatch: {tid}")
  paths.append(path)
 return paths

def main()->int:
 parser=argparse.ArgumentParser()
 parser.add_argument("--repo-root",default=".")
 parser.add_argument("--fixture-root",default="ncves/roadmap-rev03")
 args=parser.parse_args()
 paths=build_fixtures(Path(args.repo_root),Path(args.fixture_root))
 print(json.dumps({"materialized_blocker_fixtures":len(paths),"test_ids":["NCVES-RM-DEP-02","NCVES-RM-DEP-03"],"functional_execution":"BLOCKED_OWNER_DECISION_MISSING","synthetic_inputs_created":False},ensure_ascii=False,indent=2))
 return 0

if __name__=="__main__": raise SystemExit(main())
