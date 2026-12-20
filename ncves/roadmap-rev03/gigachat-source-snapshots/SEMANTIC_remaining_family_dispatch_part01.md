# Exact adapter source snapshot

Original source: `ncves/roadmap-rev03/adapters/remaining.py`
Original Git blob SHA: `27309802ac7c790ec12e0bb12ff084e840b63f44`
Original source commit: `19b39fd1e3d59d0bab3c359022913c0bb638b75a`
Original source line ranges: 380-450

Original source line numbers are preserved. Read-only transport snapshot; no runtime source was changed.

```text
--- ORIGINAL SOURCE LINES 380-450 ---
0380 | def observe_remaining(record:dict[str,Any],fixture:dict[str,Any],execution_context:dict[str,Any]|None=None)->dict[str,Any]:
0381 |     p=fixture.get("payload",{});family=p.get("family")
0382 |     if fixture.get("test_id")!=record.get("test_id"):raise ValueError("fixture/test ID mismatch")
0383 |     if p.get("register_blob_sha")!="d741c5604ab8c32c03fa821eda8a22b6624bafe9":raise ValueError("register blob mismatch")
0384 |     pins=verify_source_pins(p)
0385 |     base={"execution_class":"SUT_EXECUTED","observation_type":"SUT_EXECUTION","test_id":record["test_id"],"family":family,"source_blob_shas_verified":pins,"semantic_verdict":"NOT_ISSUED","independent_verification":"PENDING_INDEPENDENT_AUDITOR","oracle_result":None}
0386 |     if family in {"PHASE","GATE"}:
0387 |         spec=p["spec_section"]
0388 |         if not spec.get("text") or spec.get("source_blob_sha")!=pins["SRC-NCVES-PHASE-GATE-SPEC-v0.2"]:raise ValueError("phase/Gate specification pin mismatch")
0389 |         if record["test_id"]=="NCVES-RM-PHASE-00":
0390 |             observed=_observe_phase00_recovery(record,p,pins,execution_context)
0391 |             return {**base,**observed,"supplemental_spec_status":"DRAFT_NOT_APPROVED"}
0392 |         results=[]
0393 |         for case in p["scenario_cases"]:
0394 |             actual=evaluate_closure(case["input"])
0395 |             if actual["decision"]!=case["expected_decision"]:raise AssertionError(f"{record['test_id']} {case['case_id']}: {actual}")
0396 |             results.append({"case_id":case["case_id"],"expected_decision":case["expected_decision"],"actual":actual})
0397 |         return {**base,"scope":"PHASE_GATE_POLICY_ENGINE_ONLY_NOT_PHASE_GATE_ACCEPTANCE","supplemental_spec_status":"DRAFT_NOT_APPROVED","scenario_count":len(results),"scenario_results":results}
0398 |     if family=="AC":
0399 |         line=p.get("exact_ncgs_ac_line")
0400 |         if not isinstance(line,str) or not line.startswith("| "+p["requirement_id"]+" |"):raise ValueError("exact NCGS AC source line missing")
0401 |         selectors=p.get("method_selectors",[])
0402 |         if selectors:
0403 |             cross=json.loads((ROADMAP/"NCVES_REV03_AC_ENGINE_TEST_CROSSWALK_v0.5.json").read_text(encoding="utf-8"))
0404 |             mappings=[x for x in cross["mappings"] if x["test_id"]==record["test_id"]]
0405 |             if len(mappings)!=1 or canonical(mappings[0]["method_selectors"])!=canonical(selectors):raise ValueError("AC crosswalk mapping mismatch")
0406 |             for path,sha in {**cross["test_modules"],**cross["engine_modules"]}.items():
0407 |                 if git_blob_sha((REPO_ROOT/path).read_bytes())!=sha:raise ValueError(f"mapped engine/test source changed: {path}")
0408 |             results=[run_method(x) for x in selectors]
0409 |             if not all(x["assertions_passed"] and x["tests_run"]==1 for x in results):raise AssertionError(f"{record['test_id']} mapped engine method failed: {json.dumps(results,ensure_ascii=False,sort_keys=True)}")
0410 |             return {**base,"execution_class":"SUT_EXECUTED","scope":"ONE_EXISTING_ENGINE_REGRESSION_METHOD_REPLAY_NOT_FULL_AC_ACCEPTANCE","exact_ncgs_ac_line":line,"method_results":results,"mapping_review":"PENDING_INDEPENDENT_AUDITOR"}
0411 |         blocker=p.get("blocked_precondition",{})
0412 |         if not blocker.get("reason"):raise ValueError("AC fixture lacks source-grounded blocked precondition")
0413 |         decision_id=blocker.get("owner_decision_id")
0414 |         owner_pin=p.get("control_pins",{}).get("owner003",{})
0415 |         owner_path=REPO_ROOT/owner_pin.get("path","")
0416 |         owner_bytes=owner_path.read_bytes()
0417 |         owner_blob=git_blob_sha(owner_bytes)
0418 |         if owner_blob!=owner_pin.get("blob_sha") or blocker.get("owner_decision_record_blob_sha")!=owner_blob:
0419 |             raise ValueError("AC-018/022 ODR003 exact owner decision blob mismatch")
0420 |         owner_text=owner_bytes.decode("utf-8")
0421 |         boundary=evaluate_blocked_acceptance_boundary(record["test_id"],p.get("requirement_id"),blocker,owner_text,owner_blob)
0422 |         if boundary["validation_errors"]:raise AssertionError("acceptance authority boundary failed: "+str(boundary["validation_errors"]))
0423 |         return {**base,"scope":"OWNER_DECISION_BOUNDARY_SUT_GUARD_NOT_ACCEPTANCE","exact_ncgs_ac_line":line,"current_decision":"BLOCKED","blocked_reason":blocker["reason"],"authority_required":blocker.get("authority_required"),"owner_decision_id":decision_id,"owner_decision_record_verified":True,"owner_decision_record_blob_sha":owner_blob,"functional_analysis":boundary}
0424 |     if family=="FINDING":
0425 |         from ncves.engine.lifecycle import append_finding_event,replay_finding_events
0426 |         excerpt=p.get("roadmap_finding_excerpt")
0427 |         source_status=p.get("source_excerpt_status")
0428 |         roadmap=(REPO_ROOT/"ncves/roadmap-rev03/sources/SRC-NCVES-REV03.md").read_text(encoding="utf-8")
0429 |         if p.get("audit_source_blob_sha")!=pins.get("SRC-NCVES-REV02-AUDIT"):raise ValueError("finding audit-source blob pin mismatch")
0430 |         if excerpt and excerpt not in roadmap:raise ValueError("finding source excerpt mismatch")
0431 |         findings_pin=p.get("control_pins",{}).get("findings",{})
0432 |         findings_path=REPO_ROOT/findings_pin.get("path","")
0433 |         findings_raw=findings_path.read_bytes()
0434 |         if git_blob_sha(findings_raw)!=pins.get("findings"):raise ValueError("finding correction-register blob pin mismatch")
0435 |         correction_register=json.loads(findings_raw.decode("utf-8"))
0436 |         register_matches=[item for item in correction_register.get("findings",[]) if record["test_id"] in item.get("affected_test_ids",[])]
0437 |         mapping_status="EXACT_ONE_REGISTERED_FINDING" if len(register_matches)==1 else "NOT_ESTABLISHED"
0438 |         variants=p.get("scenario_variants",[])
0439 |         if variants!=["corrected","missing-evidence","false-closure"]:raise ValueError("finding lifecycle requires all three exact scenario variants")
0440 |         source_sha=pins["SRC-NCVES-REV03"]
0441 |         scenarios=[]
0442 |         if source_status!="EXACT_ROADMAP_EXCERPT_FOUND" or not excerpt:
0443 |             for variant in variants:
0444 |                 scenarios.append({"variant":variant,"decision":"BLOCKED","reason":"exact pinned roadmap finding excerpt is missing","event_count":0,"readback_verified":False,"actual_finding_closed":False})
0445 |         else:
0446 |             if not isinstance(execution_context,dict) or not execution_context.get("evidence_root") or not execution_context.get("execution_id"):
0447 |                 raise ValueError("finding lifecycle requires runner-provided persistent evidence context")
0448 |             evidence_root=Path(execution_context["evidence_root"]).resolve()
0449 |             safe_tid=re.sub(r"[^A-Za-z0-9_.-]","_",record["test_id"])
0450 |             safe_execution=re.sub(r"[^A-Za-z0-9_.-]","_",str(execution_context["execution_id"]))
```
