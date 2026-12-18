"""Materialize 27 exact source-capture fixtures for NCGS principles and ADV locators."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path("ncves/roadmap-rev03")
REGISTER = ROOT / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
NCGS = ROOT / "sources/SRC-NCGS-REV0.3.2.md"
ROADMAP = ROOT / "sources/SRC-NCVES-REV03.md"
LOCATOR = ROOT / "sources/SRC-NCVES-REV02-AUDIT-LOCATOR.md"
CROSSWALK = ROOT / "NCVES_REV03_LOCATOR_ENGINEERING_CROSSWALK_v0.1.json"
PINS = {
 "register": "d741c5604ab8c32c03fa821eda8a22b6624bafe9",
 "ncgs": "2eab2b84e087d60aba96e736aa000d7ae119d95d",
 "roadmap": "26466bc925c9cf2a4781671024bd00344413a4fe",
 "locator": "dbd076dd15215aa0b0efd5c434ae1be32c0c7970",
 "crosswalk": "43c5670bc2d4b051dd22879cb85f5e1919e17c1c"
}

def git_blob_sha(data: bytes) -> str:
 return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def canonical(value: Any) -> bytes:
 return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def write_fixture(output_root: Path, record: dict[str, Any], payload: dict[str, Any], purpose: str) -> Path:
 fixture = {
  "fixture_id": f"FIXTURE-{record['test_id']}-SOURCE-CAPTURE-001",
  "test_id": record["test_id"],
  "source_revision": record["source_revision"],
  "purpose": purpose,
  "preconditions": ["All included source artifacts match their exact pinned Git blob identities", "Fixture content is a source capture, not a semantic oracle result"],
  "expected_observation": {"observation_scope":"EXACT_SOURCE_CAPTURE_ONLY","semantic_verdict":"NOT_ISSUED","independent_oracle":"INDEPENDENT_AUDITOR_REQUIRED"},
  "oracle_id": "NCVES-INDEPENDENT-AUDITOR-SOURCE-REVIEW",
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
   materialized.append(write_fixture(output_root,record,payload,"Capture the exact NCGS principle text and roadmap source identity for independent coverage review; no completeness or semantic verdict is created."))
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
   if record.get("scenario") != entry.get("registered_scenario"):
    raise ValueError(f"crosswalk registered scenario differs from frozen test: {tid}")
   payload = {
    "source_line": line_number,
    "exact_source_line": exact_line,
    "locator_blob_sha": actual["locator"],
    "crosswalk_blob_sha": actual["crosswalk"],
    "crosswalk_entry": entry
   }
   materialized.append(write_fixture(output_root,record,payload,"Capture the exact adversarial source locator and engineering crosswalk for independent semantic-support review; no test verdict is created."))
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
