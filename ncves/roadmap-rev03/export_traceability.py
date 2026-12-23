from __future__ import annotations
import argparse, csv, hashlib, io, json
from pathlib import Path
from typing import Any

REGISTER_BLOB_SHA="d741c5604ab8c32c03fa821eda8a22b6624bafe9"
MANIFEST_BLOB_SHA="99fed84ff081f12b9b76d1109e96160dff60a6dd"
EXPECTED_CASE_COUNT=250

def git_blob_sha(data:bytes)->str:
 return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()

def build_export(register_raw:bytes,manifest_raw:bytes)->dict[str,Any]:
 register_sha=git_blob_sha(register_raw); manifest_sha=git_blob_sha(manifest_raw)
 if register_sha!=REGISTER_BLOB_SHA: raise ValueError(f"Frozen Register blob mismatch: {register_sha}")
 if manifest_sha!=MANIFEST_BLOB_SHA: raise ValueError(f"Adapter manifest blob mismatch: {manifest_sha}")
 register=json.loads(register_raw.decode("utf-8")); manifest=json.loads(manifest_raw.decode("utf-8"))
 records=register.get("tests"); bindings=manifest.get("bindings")
 if not isinstance(records,list) or len(records)!=EXPECTED_CASE_COUNT: raise ValueError("Frozen Register must contain exactly 250 test records")
 if not isinstance(bindings,list) or len(bindings)!=EXPECTED_CASE_COUNT: raise ValueError("Manifest must contain exactly 250 bindings")
 ids=[x.get("test_id") for x in records]; binding_ids=[x.get("test_id") for x in bindings]
 if len(set(ids))!=EXPECTED_CASE_COUNT or any(not isinstance(x,str) or not x for x in ids): raise ValueError("Frozen Register test IDs are missing or duplicated")
 if len(set(binding_ids))!=EXPECTED_CASE_COUNT or set(ids)!=set(binding_ids): raise ValueError("Manifest binding IDs are missing, duplicated or do not match Register")
 binding_map={x["test_id"]:x for x in bindings}
 cases=[{"test_id":x["test_id"],"register_record":x,"manifest_binding":binding_map[x["test_id"]]} for x in records]
 field_sets=[set(x) for x in records]; union_fields=set().union(*field_sets); common_fields=set.intersection(*field_sets)
 return {"schema_version":"1.0","classification":"NON_NORMATIVE_LOSSLESS_TRACEABILITY_EXPORT",
  "source":{"register_blob_sha":register_sha,"manifest_blob_sha":manifest_sha,"register_revision":register.get("revision"),"manifest_id":manifest.get("manifest_id")},
  "summary":{"case_count":len(cases),"unique_test_ids":len(set(ids)),"register_field_union_count":len(union_fields),
   "register_field_common_count":len(common_fields),"source_bindings_total":sum(len(x.get("source_bindings",[])) for x in records),
   "source_locators_present":sum(x.get("source_locator") is not None for x in records),
   "manifest_execution_class_counts":manifest.get("execution_class_counts",{})},"cases":cases}

def render_json(export:dict[str,Any])->str:
 return json.dumps(export,ensure_ascii=False,sort_keys=True,indent=2)+"\n"

def render_csv(export:dict[str,Any])->str:
 stream=io.StringIO(newline=""); writer=csv.DictWriter(stream,fieldnames=["test_id","register_record_json","manifest_binding_json"],lineterminator="\n")
 writer.writeheader()
 for case in export["cases"]:
  writer.writerow({"test_id":case["test_id"],"register_record_json":json.dumps(case["register_record"],ensure_ascii=False,sort_keys=True,separators=(",",":")),
   "manifest_binding_json":json.dumps(case["manifest_binding"],ensure_ascii=False,sort_keys=True,separators=(",",":"))})
 return stream.getvalue()

def parse_csv_round_trip(csv_text:str)->list[dict[str,Any]]:
 rows=[]
 for row in csv.DictReader(io.StringIO(csv_text)):
  record=json.loads(row["register_record_json"]); binding=json.loads(row["manifest_binding_json"])
  if row["test_id"]!=record.get("test_id") or row["test_id"]!=binding.get("test_id"): raise ValueError("CSV row test_id does not match embedded Register/Manifest objects")
  rows.append({"test_id":row["test_id"],"register_record":record,"manifest_binding":binding})
 return rows

def write_exports(export:dict[str,Any],json_output:str|Path,csv_output:str|Path)->dict[str,str]:
 jp=Path(json_output); cp=Path(csv_output)
 jp.parent.mkdir(parents=True,exist_ok=True); cp.parent.mkdir(parents=True,exist_ok=True)
 jd=render_json(export).encode("utf-8"); cd=render_csv(export).encode("utf-8")
 jp.write_bytes(jd); cp.write_bytes(cd)
 if jp.read_bytes()!=jd or cp.read_bytes()!=cd: raise IOError("Traceability export read-back mismatch")
 restored=parse_csv_round_trip(cp.read_text(encoding="utf-8"))
 if restored!=export["cases"]: raise AssertionError("CSV round-trip differs from full source objects")
 if json.loads(jp.read_text(encoding="utf-8"))!=export: raise AssertionError("JSON read-back differs from full source object")
 return {"json_sha256":hashlib.sha256(jd).hexdigest(),"csv_sha256":hashlib.sha256(cd).hexdigest()}


def main()->int:
 parser=argparse.ArgumentParser(description="Create a lossless, SHA-pinned NCVES 250-case traceability export.")
 parser.add_argument("--register",required=True); parser.add_argument("--manifest",required=True)
 parser.add_argument("--json-output",required=True); parser.add_argument("--csv-output",required=True)
 args=parser.parse_args(); export=build_export(Path(args.register).read_bytes(),Path(args.manifest).read_bytes())
 hashes=write_exports(export,args.json_output,args.csv_output)
 print(json.dumps({"case_count":len(export["cases"]),"source_bindings_total":export["summary"]["source_bindings_total"],
  "source_locators_present":export["summary"]["source_locators_present"],**hashes},indent=2))
 return 0

if __name__=="__main__": raise SystemExit(main())
