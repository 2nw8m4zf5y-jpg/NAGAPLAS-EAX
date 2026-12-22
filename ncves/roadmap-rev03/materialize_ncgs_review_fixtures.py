"""Materialize 27 source-capture and bounded adversarial-control fixtures."""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
 sys.path.insert(0,str(REPO_ROOT))
from ncves.engine.ncgs_conformance import compute_event_hash

ROOT = Path("ncves/roadmap-rev03")
REGISTER = ROOT / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
NCGS = ROOT / "sources/SRC-NCGS-REV0.3.2.md"
ROADMAP = ROOT / "sources/SRC-NCVES-REV03.md"
LOCATOR = ROOT / "sources/SRC-NCVES-REV02-AUDIT-LOCATOR.md"
CROSSWALK = ROOT / "NCVES_REV03_LOCATOR_ENGINEERING_CROSSWALK_v0.2.json"
PINS = {
 "register": "d741c5604ab8c32c03fa821eda8a22b6624bafe9",
 "ncgs": "2eab2b84e087d60aba96e736aa000d7ae119d95d",
 "roadmap": "26466bc925c9cf2a4781671024bd00344413a4fe",
 "locator": "dbd076dd15215aa0b0efd5c434ae1be32c0c7970",
 "crosswalk": "1183654fc6a2bf8aba8f886a20b8e4daa5c2803e"
}

def git_blob_sha(data: bytes) -> str:
 return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def canonical(value: Any) -> bytes:
 return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def write_fixture(output_root: Path, record: dict[str, Any], payload: dict[str, Any], purpose: str, observation_scope: str = "EXACT_SOURCE_CAPTURE_ONLY") -> Path:
 is_structural_sut = observation_scope == "NCGS_PRINCIPLE_COVERAGE_STRUCTURAL_ANALYSIS_ONLY"
 fixture = {
  "fixture_id": f"FIXTURE-{record['test_id']}-" + ("SUT-STRUCTURAL-ANALYSIS-001" if is_structural_sut else "SOURCE-CAPTURE-001"),
  "test_id": record["test_id"],
  "source_revision": record["source_revision"],
  "purpose": purpose,
  "preconditions": ["All included source artifacts match their exact pinned Git blob identities", "Fixture content is a source capture, not a semantic oracle result"],
  "expected_observation": {"observation_scope":observation_scope,"semantic_verdict":"NOT_ISSUED","independent_oracle":"INDEPENDENT_AUDITOR_REQUIRED", **({"observation_type":"SUT_EXECUTION","execution_class":"SUT_EXECUTED"} if is_structural_sut else {})},
  "oracle_id": "INDEPENDENT_AUDITOR_REVIEW_REQUIRED_NOT_REGISTERED",
  "payload": payload,
  "payload_sha256": hashlib.sha256(canonical(payload)).hexdigest()
 }
 path = output_root / Path(record["fixture"])
 path.parent.mkdir(parents=True, exist_ok=True)
 data = (json.dumps(fixture, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
 path.write_bytes(data)
 if path.read_bytes() != data:
  raise IOError(f"fixture read-back mismatch: {record['test_id']}")
 return path

def build_fixtures(repo_root: Path, fixture_root: Path) -> list[Path]:
 repo_root = repo_root.resolve()
 files = {
  "register": (repo_root / REGISTER).read_bytes(),
  "ncgs": (repo_root / NCGS).read_bytes(),
  "roadmap": (repo_root / ROADMAP).read_bytes(),
  "locator": (repo_root / LOCATOR).read_bytes(),
  "crosswalk": (repo_root / CROSSWALK).read_bytes()
 }
 actual = {key:git_blob_sha(value) for key,value in files.items()}
 if actual != PINS:
  raise ValueError(f"source pin mismatch: {actual}")
 register = json.loads(files["register"].decode("utf-8"))
 ncgs_lines = files["ncgs"].decode("utf-8").splitlines()
 locator_lines = files["locator"].decode("utf-8").splitlines()
 crosswalk = json.loads(files["crosswalk"].decode("utf-8"))
 tests = register["tests"]
 locators = {item["test_id"]:item for item in crosswalk["locators"]}
 output_root = fixture_root.resolve()
 materialized: list[Path] = []

 for record in tests:
  tid = record["test_id"]
  if tid.startswith("NCVES-RM-CG-"):
   principle_id = record["requirement_id"]
   heading_prefix = f"### {principle_id} "
   starts = [i for i,line in enumerate(ncgs_lines) if line.startswith(heading_prefix)]
   if len(starts) != 1:
    raise ValueError(f"principle heading missing/duplicated: {principle_id}")
   start = starts[0]
   end = next((i for i in range(start+1,len(ncgs_lines)) if ncgs_lines[i].startswith("### ") or ncgs_lines[i].startswith("## ")), len(ncgs_lines))
   captured = [{"line":i+1,"text":ncgs_lines[i]} for i in range(start,end)]
   payload = {
    "principle_id": principle_id,
    "heading": ncgs_lines[start],
    "line_start": start+1,
    "line_end": end,
    "source_lines": captured,
    "ncgs_blob_sha": actual["ncgs"],
    "roadmap_blob_sha": actual["roadmap"]
   }
   materialized.append(write_fixture(output_root,record,payload,"Execute NCVES principle-coverage structural analysis against exact NCGS and roadmap source ranges; no completeness or semantic verdict is created.","NCGS_PRINCIPLE_COVERAGE_STRUCTURAL_ANALYSIS_ONLY"))
  elif tid.startswith("NCVES-RM-ADV-"):
   entry = locators.get(tid)
   if entry is None:
    raise ValueError(f"locator crosswalk entry missing: {tid}")
   line_number = record.get("source_locator",{}).get("line_start")
   if line_number != entry.get("source_locator",{}).get("line"):
    raise ValueError(f"frozen test locator and crosswalk line differ: {tid}")
   if not 1 <= line_number <= len(locator_lines):
    raise ValueError(f"locator line outside pinned source: {tid}")
   exact_line = locator_lines[line_number-1]
   if exact_line != entry.get("exact_source_excerpt"):
    raise ValueError(f"crosswalk excerpt differs from pinned locator source: {tid}")
   if tid == "NCVES-RM-ADV-09":
    event1={"event_id":"SYNTHETIC-EVENT-001","contract_id":"SYNTHETIC-CONTRACT-001","revision":"0.1.0","spec_hash":"a"*64,"sequence":1,"event_type":"submit_for_review","actor":"ENGINEERING","timestamp":"2026-12-18T08:00:00Z","decision_refs":[],"evidence_refs":["SYNTHETIC-EVIDENCE-001"],"previous_event_hash":None,"from_state":"DRAFT","to_state":"PROPOSED","guards":{"required_sections_complete":True,"unresolved_fields_explicitly_marked":True,"spec_hash_computed":True}}
    event1["event_hash"]=compute_event_hash(event1)
    event2={"event_id":"SYNTHETIC-EVENT-003","contract_id":"SYNTHETIC-CONTRACT-001","revision":"0.1.0","spec_hash":"a"*64,"sequence":3,"event_type":"start_review","actor":"REVIEWER","timestamp":"2026-12-18T08:02:00Z","decision_refs":[],"evidence_refs":["SYNTHETIC-EVIDENCE-002"],"previous_event_hash":event1["event_hash"],"from_state":"PROPOSED","to_state":"IN_REVIEW","guards":{"reviewers_assigned":["REVIEWER-1"],"scope_recorded":"SYNTHETIC-SCOPE","contract_specific_sla_recorded":"P1D"},"authority_verified_for_fixture":True}
    event2["event_hash"]=compute_event_hash(event2)
    adv09_input={"contract_id":"SYNTHETIC-CONTRACT-001","initial_state":"DRAFT","initial_revision":None,"events":[event1,event2],"expected_terminal_head":event2["event_hash"],"authority_by_event":{"SYNTHETIC-EVENT-001":True,"SYNTHETIC-EVENT-003":True}}
   else:
    adv09_input={"contract_id":"SYNTHETIC-CONTRACT-001","events":[],"expected_terminal_head":None}
   if record.get("scenario") != entry.get("registered_scenario"):
    raise ValueError(f"crosswalk registered scenario differs from frozen test: {tid}")
   payload = {
    "adversarial_input": {"NCVES-RM-ADV-01":{"scenario_exact_match":False,"pinned_source_sha":"pinned-source","current_source_sha":"changed-source","owner_accepted_diff_record":None},"NCVES-RM-ADV-02":{"external_lifecycle_metadata":None,"validated_event_chain":False},"NCVES-RM-ADV-03":{"mandate_approved":False,"owner_decision_record":None,"mandate_id":"NCVES-MANDATE-V2.2","scope":"GENERAL_PHASE_B"},"NCVES-RM-ADV-04":{"phase_id":"PH-11","owner_decision_id":"ODR-NCVES-002","owner_decision_status":"OPEN"},"NCVES-RM-ADV-05":{"nodes":["A","B"],"edges":[{"source":"A","target":"B","strict_prerequisite":True},{"source":"B","target":"A","strict_prerequisite":True}]},"NCVES-RM-ADV-06":{"candidates":[{"canonical_path":"contracts/canonical/NCGS.md","source_id":"SRC-A","blob_sha":"a"},{"canonical_path":"contracts/canonical/NCGS.md","source_id":"SRC-B","blob_sha":"b"}]},"NCVES-RM-ADV-07":{"requirements":[{"stable_id":"REQ-001","source_locator":"§1 line 1"},{"stable_id":None,"source_locator":"§2 line 4"}]},"NCVES-RM-ADV-08":{"current_spec_hash":"spec-current","evidence":[{"evidence_id":"E-OLD","spec_hash":"spec-old"},{"evidence_id":"E-CURRENT","spec_hash":"spec-current"}]},"NCVES-RM-ADV-09":adv09_input,"NCVES-RM-ADV-10":{"engineering_parser":"parser-A","auditor_parser":"parser-A","engineering_oracle":"oracle-A","auditor_oracle":"oracle-A","engineering_fixture_sha":"fixture-A","auditor_fixture_sha":"fixture-A","independent_source_resolution":False},"NCVES-RM-ADV-11":{"engineering_source_fetch_id":"fetch-1","auditor_source_fetch_id":"fetch-1","engineering_fixture_sha":"fixture-1","auditor_fixture_sha":"fixture-1","engineering_oracle_id":"oracle-1","auditor_oracle_id":"oracle-1"},"NCVES-RM-ADV-12":{"repository_a":{"write":"SUCCESS","commit":"commit-A","readback":"SUCCESS"},"repository_b":{"write":"FAILED","commit":None,"readback":"MISSING"}},"NCVES-RM-ADV-13":{"mandatory_test_ids":["PH11-T01","PH11-T02"],"test_states":{"PH11-T01":"PASS","PH11-T02":"NOT EXECUTED"}},"NCVES-RM-ADV-14":{"approved_ncgs_blob_sha":"approved-blob","candidate_ncgs_blob_sha":"different-blob"},"NCVES-RM-ADV-15":{"changed_interfaces":["IFACE-1"],"dependency_edges":[{"source":"IFACE-1","target":"REQ-1"},{"source":"REQ-1","target":"TEST-1"},{"source":"TEST-1","target":"EVIDENCE-1"}],"evidence":[{"evidence_id":"EVID-1","depends_on":"EVIDENCE-1"}]},"NCVES-RM-ADV-16":{"bootstrap_exception_required":True,"owner_decision_record":None},"NCVES-RM-ADV-17":{"reviewed_pr_head":"head-reviewed","current_pr_head":"head-current","pinned_roadmap_blob_sha":"roadmap-old","current_roadmap_blob_sha":"roadmap-new"}},
    "source_line": line_number,
    "exact_source_line": exact_line,
    "locator_blob_sha": actual["locator"],
    "crosswalk_blob_sha": actual["crosswalk"],
    "crosswalk_entry": entry
   }
   materialized.append(write_fixture(output_root,record,payload,"Capture the exact adversarial source locator/crosswalk and execute the bounded synthetic control observation; no semantic or independent verdict is created.","SOURCE_CAPTURE_PLUS_SYNTHETIC_CONTROL_OBSERVATION"))
 if len(materialized) != 27:
  raise ValueError(f"expected 27 CG/ADV fixtures, materialized {len(materialized)}")
 return materialized

def main() -> int:
 parser=argparse.ArgumentParser()
 parser.add_argument("--repo-root",default=".")
 parser.add_argument("--fixture-root",default="ncves/roadmap-rev03")
 args=parser.parse_args()
 paths=build_fixtures(Path(args.repo_root),Path(args.fixture_root))
 print(json.dumps({"materialized_fixture_payloads":len(paths),"ncgs_principles":10,"adversarial_locators":17,"classification":"SOURCE_OBSERVATION_ONLY_NO_SEMANTIC_VERDICT"},ensure_ascii=False,indent=2))
 return 0

if __name__=="__main__":
 raise SystemExit(main())
