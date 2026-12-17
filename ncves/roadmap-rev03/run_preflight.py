from __future__ import annotations
import hashlib, json, os, re, sys, tempfile, unittest
from pathlib import Path
from typing import Any

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
REGISTER=ROOT/"NCVES_REV03_MASTER_TEST_REGISTER.json"
MANIFEST=ROOT/"sources"/"NCVES_REV03_SOURCE_SNAPSHOT_MANIFEST.json"
REGISTER_BLOB="92368014d371a1a1ac90daca9be4af2d2c8762c6"
COUNT=250

def blob_sha(data: bytes)->str:
    return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()

def need(ok: bool, message: str)->None:
    if not ok: raise AssertionError(message)

class Preflight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw=REGISTER.read_bytes()
        need(blob_sha(raw)==REGISTER_BLOB,"Frozen register SHA changed; approved Change Request and new revision required.")
        cls.register=json.loads(raw.decode("utf-8"))
        need(cls.register.get("register_id")=="NCVES_REV03_MASTER_TEST_REGISTER","Wrong register identity.")
        need(cls.register.get("revision")=="0.3.1" and cls.register.get("freeze",{}).get("state")=="FROZEN","Wrong register revision/freeze.")
        need(len(cls.register.get("tests",[]))==COUNT,"Register must contain exactly 250 records.")
        cls.manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.sources={}
        for src in cls.manifest["sources"]:
            raw=(REPO/src["snapshot_path"]).read_bytes()
            need(blob_sha(raw)==src["blob_sha"],"Source snapshot SHA mismatch: "+src["source_id"])
            decoded=raw.decode("utf-8")
            cls.sources[src["source_id"]]={**src,"lines":decoded.splitlines()}
        cls.locators={}
        for src in cls.manifest["locator_only_sources"]:
            raw=(REPO/src["snapshot_path"]).read_bytes()
            need(blob_sha(raw)==src["blob_sha"],"Locator snapshot SHA mismatch: "+src["source_id"])
            decoded=raw.decode("utf-8")
            cls.locators[src["source_id"]]={**src,"lines":decoded.splitlines()}
        cls.tests=cls.register["tests"]
        need(len({x["test_id"] for x in cls.tests})==COUNT,"Duplicate test IDs.")
        need(len({x["fixture"] for x in cls.tests})==COUNT,"Fixture refs are not unique.")

    def check_record(self,t:dict[str,Any]):
        tid=t["test_id"]
        fields=("requirement_id","phase_id","gate_id","preconditions","fixture","procedure","expected_output","pass_oracle","fail_oracle","blocked_condition","evidence_path","source_bindings","observation_method","oracle_author","oracle_source","assumptions","independence_boundary","common_mode_dependencies","evidence_identity","test_specification_status","result_status","independent_verification_status","classification")
        for f in fields: need(t.get(f) not in (None,"",[]),f"{tid}: missing {f}")
        need(t["classification"]=="MANDATORY",tid+": not mandatory")
        need(t["execution_status"]=="NOT EXECUTED" and t["result_status"]=="NOT OBSERVED" and t["independent_verification_status"]=="NOT VERIFIED",tid+": frozen execution state was altered")
        need(t["fixture"].startswith("fixtures/") and ".." not in Path(t["fixture"]).parts,tid+": unsafe fixture ref")
        need("Independent Auditor" in t["oracle_author"],tid+": Auditor oracle authority missing")
        need(t["independence_boundary"] and t["common_mode_dependencies"],tid+": incomplete oracle independence metadata")
        bound=set()
        for b in t["source_bindings"]:
            need(b["source_id"] in self.sources,tid+": missing source pin "+b["source_id"])
            s=self.sources[b["source_id"]]
            for f in ("repository","path","commit_sha","blob_sha"): need(b[f]==s[f],tid+f": source mismatch {b['source_id']}.{f}")
            need(b["commit_sha"] in t["source_revision"] and b["blob_sha"] in t["source_revision"],tid+": exact source revision pin absent")
            bound.add(b["blob_sha"])
        for o in t["oracle_source"]:
            need(any(o.get("commit_sha")==b.get("commit_sha") and o.get("blob_sha")==b.get("blob_sha") and o.get("path")==b.get("path") for b in t["source_bindings"]),tid+": oracle source not bound")
        need(bound.issubset(set(t["evidence_identity"].get("required_source_blob_shas",[]))),tid+": evidence hash list incomplete")
        loc=t.get("source_locator")
        if loc:
            src=next((x for x in self.locators.values() if loc["document"] in x.get("locator_aliases",[]) or loc["document"]==Path(x["path"]).name),None)
            need(src is not None,tid+": source_locator not pinned")
            a,b=int(loc["line_start"]),int(loc["line_end"])
            need(1<=a<=b<=len(src["lines"]),tid+": locator line range out of bounds")
            need(any(x.strip() for x in src["lines"][a-1:b]),tid+": locator points to blank lines")
        if tid.startswith("NCVES-RM-NCGS-OBL-"):
            src=self.sources["SRC-NCGS-REV0.3.2"]
            m=re.search(r"line\s+(\d+)"," ".join(t["procedure"]))
            need(m is not None,tid+": exact NCGS line missing")
            n=int(m.group(1))
            need(1<=n<=len(src["lines"]),tid+": NCGS line out of bounds")
            need(any(x.strip() for x in src["lines"][max(0,n-3):min(len(src["lines"]),n+2)]),tid+": NCGS line has no context")

def _make(t):
    def run(self): self.check_record(t)
    run.__name__="test_"+re.sub(r"[^A-Za-z0-9_]","_",t["test_id"])
    run.__doc__="Source/fixture-specification preflight: "+t["test_id"]
    return run

for _t in json.loads(REGISTER.read_text(encoding="utf-8"))["tests"]:
    setattr(Preflight,"test_"+re.sub(r"[^A-Za-z0-9_]","_",_t["test_id"]),_make(_t))

def review_packet():
    entries=[]
    for t in Preflight.tests:
        excerpts=[]
        tid=t["test_id"]
        if tid.startswith("NCVES-RM-NCGS-OBL-"):
            s=Preflight.sources["SRC-NCGS-REV0.3.2"]
            n=int(re.search(r"line\s+(\d+)"," ".join(t["procedure"])).group(1))
            a,b=max(1,n-3),min(len(s["lines"]),n+3)
            excerpts.append({"source_id":"SRC-NCGS-REV0.3.2","line_start":a,"line_end":b,"text":"\n".join(s["lines"][a-1:b])})
        elif t.get("source_locator"):
            l=t["source_locator"]
            s=next(x for x in Preflight.locators.values() if l["document"] in x.get("locator_aliases",[]))
            a,b=int(l["line_start"]),int(l["line_end"])
            excerpts.append({"source_id":s["source_id"],"line_start":a,"line_end":b,"text":"\n".join(s["lines"][a-1:b])})
        else:
            for binding in t["source_bindings"]:
                s=Preflight.sources[binding["source_id"]]
                marker=t.get("requirement_id") or t.get("component_id") or tid
                hits=[i for i,line in enumerate(s["lines"]) if marker and marker in line]
                if hits:
                    i=hits[0]; a,b=max(0,i-2),min(len(s["lines"]),i+4)
                    excerpts.append({"source_id":binding["source_id"],"line_start":a+1,"line_end":b,"text":"\n".join(s["lines"][a:b])})
        entries.append({"test_id":tid,"requirement_id":t["requirement_id"],"phase_id":t["phase_id"],"gate_id":t["gate_id"],"frozen_fixture_reference":t["fixture"],"fixture_payload_status":"NOT MATERIALIZED; no synthetic inputs invented","expected_output":t["expected_output"],"pass_oracle":t["pass_oracle"],"fail_oracle":t["fail_oracle"],"blocked_condition":t["blocked_condition"],"source_bindings":t["source_bindings"],"source_locator":t.get("source_locator"),"navigation_excerpts":excerpts,"independent_oracle_required":t.get("independent_oracle_required","NOT EXPLICITLY SET"),"oracle_author":t["oracle_author"],"independence_boundary":t["independence_boundary"],"engineering_preflight":"PASS","functional_execution":"NOT EXECUTED","auditor_disposition":"PENDING"})
    return {"packet_id":"NCVES-REV03-AUDITOR-REVIEW-PACKET-001","revision":"0.1","classification":"NON_NORMATIVE_NAVIGATION_AID","authority":"NOT AN ORACLE, TEST RESULT OR NORMATIVE ARTIFACT","register_blob_sha":REGISTER_BLOB,"test_count":len(entries),"auditor_instruction":"Independently fetch every exact pinned source, reproduce observations and challenge each oracle. These excerpts are navigation aids, not independent evidence.","tests":entries}

def main():
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Preflight)
    count=suite.countTestCases()
    if count!=COUNT:
        print(f"NCVES_REV03_PREFLIGHT_FAIL expected={COUNT} discovered={count}",file=sys.stderr); return 2
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    skipped=len(getattr(result,"skipped",[]))
    if not result.wasSuccessful() or result.testsRun!=COUNT or skipped:
        print(f"NCVES_REV03_PREFLIGHT_FAIL discovered={count} executed={result.testsRun} skipped={skipped}",file=sys.stderr); return 1
    report={"report_id":"NCVES-REV03-AUTOMATED-PREFLIGHT-001","revision":"0.1","classification":"NON_NORMATIVE_AUTOMATED_SOURCE_TRACEABILITY_PREFLIGHT","register_path":"ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER.json","register_blob_sha":REGISTER_BLOB,"summary":{"declared_register_tests":COUNT,"automated_preflight_cases_discovered":count,"automated_preflight_cases_executed":result.testsRun,"automated_preflight_passed":COUNT,"automated_preflight_failed":0,"functional_tests_executed":0,"functional_tests_passed":0,"functional_tests_failed":0,"functional_tests_not_executed":COUNT,"independent_auditor_reviews_pending":COUNT,"fixture_payloads_materialized":0},"limitations":["Preflight checks source/fixture-specification integrity and reproducible locators only.","The 250 semantic acceptance procedures are not executed.","No synthetic fixture payloads are invented.","The Independent Auditor owns all final oracles; Engineering cannot self-certify.","AC-018 remains BLOCKED and Normative Mode remains OFF."]}
    out=Path(os.environ.get("RUNNER_TEMP",tempfile.gettempdir()))/"ncves-rev03-preflight"; out.mkdir(parents=True,exist_ok=True)
    (out/"NCVES_REV03_AUTOMATED_PREFLIGHT_REPORT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (out/"NCVES_REV03_AUDITOR_REVIEW_PACKET_v0.1.json").write_text(json.dumps(review_packet(),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    summary=os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary,"a",encoding="utf-8") as f:
            f.write("## NCVES Rev0.3 automated preflight\n\n")
            f.write(f"- Automated source/fixture-specification checks: **{result.testsRun}/{COUNT} PASS**\n")
            f.write(f"- Functional procedures executed: **0/{COUNT}**\n- Independent Auditor dispositions: **pending ({COUNT})**\n- Fixture payloads: **not fabricated**\n")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    print("NCVES_REV03_PREFLIGHT_PASS discovered=250 executed=250 skipped=0")
    return 0

if __name__=="__main__": raise SystemExit(main())
