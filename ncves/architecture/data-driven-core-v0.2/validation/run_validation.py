#!/usr/bin/env python3
"""NCVES DDC v0.2 schema/semantic fixture validator; not an SUT test runner."""
from __future__ import annotations
import json
from pathlib import Path
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT=Path(__file__).resolve().parents[1]
def no_duplicates(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError("duplicate JSON object key: "+k)
        out[k]=v
    return out
def load(path): return json.loads(path.read_text(encoding="utf-8"),object_pairs_hook=no_duplicates)
def main():
    schemas={p.name:load(p) for p in (ROOT/"schemas").glob("*.schema.json")}
    resources=Registry().with_resources((s["$id"],Resource.from_contents(s)) for s in schemas.values())
    for s in schemas.values():
        Draft202012Validator.check_schema(s)
        Draft202012Validator(s,registry=resources)
    f=load(ROOT/"validation"/"fixtures.json"); failed=[]
    for x in f["positive"]:
        r=x["rule"]
        ok={"V-01":x["execution_class"]!="SOURCE_CAPTURE_ONLY" or all(z["scope_kind"]!="FUNCTIONAL" for z in x["execution_scope"]),
            "V-02":(x["sequence"]==0 and x["previous_event_sha256"] is None) or (x["sequence"]>=1 and isinstance(x["previous_event_sha256"],str) and len(x["previous_event_sha256"])==64),
            "V-03":x["key"]==x["test"]["id"],
            "V-04":"content_sha256" not in x["source_pin"] and "uri" not in x["artifact_ref"],
            "V-05":x["source_pin_content_sha256"]==x["expected_source_pin_content_sha256"] and x["fixture_sha256"]==x["expected_fixture_sha256"] and x["observation_sha256"]==x["expected_observation_sha256"]}.get(r,False)
        if not ok: failed.append(x["id"])
    for x in f["negative"]:
        r=x["rule"]
        if r=="V-03" and "raw_json" in x:
            try: json.loads(x["raw_json"],object_pairs_hook=no_duplicates); ok=False
            except ValueError: ok=True
        else:
            ok={"V-01":x["execution_class"]=="SOURCE_CAPTURE_ONLY" and any(z["scope_kind"]=="FUNCTIONAL" for z in x["execution_scope"]),
                "V-02":not ((x["sequence"]==0 and x["previous_event_sha256"] is None) or (x["sequence"]>=1 and isinstance(x["previous_event_sha256"],str) and len(x["previous_event_sha256"])==64)),
                "V-03":x["key"]!=x["test"]["id"],
                "V-04":len(x["source_pin"].get("content_sha256",""))!=64,
                "V-05":x["source_pin_content_sha256"]!=x["expected_source_pin_content_sha256"] or x["fixture_sha256"]!=x["expected_fixture_sha256"] or x["observation_sha256"]!=x["expected_observation_sha256"]}.get(r,False)
        if not ok: failed.append(x["id"])
    suite=load(ROOT/"acceptance"/"acceptance-tests.json")
    if set(suite["tests"])!={v["id"] for v in suite["tests"].values()}: failed.append("SUITE_KEY_ID")
    if failed: print("FAIL",failed); return 1
    print(f"PASS: {len(schemas)} Draft 2020-12 schemas; {len(f['positive'])} positive + {len(f['negative'])} negative fixtures; {len(suite['tests'])} unique acceptance IDs")
    return 0
if __name__=="__main__": raise SystemExit(main())
