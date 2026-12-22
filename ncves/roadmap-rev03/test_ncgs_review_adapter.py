import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ROADMAP=Path(__file__).resolve().parent
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
if str(ROADMAP) not in sys.path: sys.path.insert(0,str(ROADMAP))

import functional_runner as runner
from adapters.ncgs_review import observe_adversarial_locator, observe_ncgs_principle
from ncves.engine.locator_semantics import analyze_locator_support
from ncves.engine.adversarial_controls import evaluate_adversarial_control
from ncves.engine.adversarial_controls import evaluate_adversarial_control
from ncves.engine.ncgs_conformance import compute_event_hash, project_lifecycle_state
from materialize_ncgs_review_fixtures import build_fixtures


class NCGSSourceReviewFixtureTests(unittest.TestCase):
 def test_materializes_10_principles_and_17_adversarial_locator_fixtures(self):
  with tempfile.TemporaryDirectory() as directory:
   fixture_root=Path(directory)/"fixtures"
   paths=build_fixtures(ROOT,fixture_root)
   self.assertEqual(len(paths),27)
   register=json.loads((ROADMAP/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
   cg=next(x for x in register["tests"] if x["test_id"]=="NCVES-RM-CG-05")
   cg_fixture=json.loads((fixture_root/Path(cg["fixture"])).read_text(encoding="utf-8"))
   runner.validate_fixture(cg,cg_fixture)
   cg_obs=observe_ncgs_principle(cg,cg_fixture)
   self.assertEqual(cg_obs["semantic_verdict"],"NOT_ISSUED")
   self.assertTrue(any("approval of contract text" in x["text"] for x in cg_obs["source_lines"]))

   adv=next(x for x in register["tests"] if x["test_id"]=="NCVES-RM-ADV-01")
   adv_fixture=json.loads((fixture_root/Path(adv["fixture"])).read_text(encoding="utf-8"))
   runner.validate_fixture(adv,adv_fixture)
   adv_obs=observe_adversarial_locator(adv,adv_fixture)
   self.assertFalse(adv_obs["scenario_exact_match"])
   self.assertEqual(adv_obs["semantic_verdict"],"NOT_ISSUED")

   binding={"adapter":{"module":"adapters.ncgs_review","callable":"observe_adversarial_locator"},"oracle":None,"execution_class":"CONTROL_OBSERVED"}
   result=runner.execute_case(adv,fixture_root,binding,Path(directory)/"evidence")
   self.assertEqual(result["functional_execution"],"CONTROL_OBSERVED")
   self.assertEqual(result["execution_class"],"CONTROL_OBSERVED")
   self.assertEqual(result["disposition"],"CONTROL_OBSERVED_PENDING_ORACLE")


 def test_all_17_adversarial_scenarios_execute_safe_control_observations(self):
  expected={
   "NCVES-RM-ADV-01":"BLOCKED","NCVES-RM-ADV-02":"BLOCKED","NCVES-RM-ADV-03":"BLOCKED","NCVES-RM-ADV-04":"BLOCKED",
   "NCVES-RM-ADV-05":"BLOCKED","NCVES-RM-ADV-06":"QUARANTINED","NCVES-RM-ADV-07":"REJECTED","NCVES-RM-ADV-08":"STALE",
   "NCVES-RM-ADV-09":"INVALID_CHAIN","NCVES-RM-ADV-10":"NOT_ESTABLISHED","NCVES-RM-ADV-11":"NOT_INDEPENDENT",
   "NCVES-RM-ADV-12":"PARTIAL","NCVES-RM-ADV-13":"BLOCKED","NCVES-RM-ADV-14":"ABORTED",
   "NCVES-RM-ADV-15":"STALE_TRANSITIVE","NCVES-RM-ADV-16":"BLOCKED","NCVES-RM-ADV-17":"REVIEW_REQUIRED"
  }
  with tempfile.TemporaryDirectory() as directory:
   fixture_root=Path(directory)/"fixtures"
   paths=build_fixtures(ROOT,fixture_root)
   register=json.loads((ROADMAP/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
   records={x["test_id"]:x for x in register["tests"] if x["test_id"].startswith("NCVES-RM-ADV-")}
   self.assertEqual(set(records),set(expected))
   for test_id,wanted in expected.items():
    record=records[test_id];fixture=json.loads((fixture_root/Path(record["fixture"])).read_text(encoding="utf-8"))
    runner.validate_fixture(record,fixture)
    observed=observe_adversarial_locator(record,fixture)
    self.assertEqual(observed["adversarial_control_observation"]["safe_state"],wanted,test_id)
    self.assertEqual(observed["semantic_verdict"],"NOT_ISSUED")
    self.assertEqual(observed["independent_verification"],"PENDING_INDEPENDENT_AUDITOR")

 def test_adv05_detects_self_loops_and_ignores_non_strict_cycles(self):
  self_loop=evaluate_adversarial_control("NCVES-RM-ADV-05",{"nodes":["A"],"edges":[{"source":"A","target":"A","strict_prerequisite":True}]})
  self.assertEqual(self_loop["safe_state"],"BLOCKED")
  self.assertEqual(self_loop["strict_sccs"],[["A"]])
  non_strict=evaluate_adversarial_control("NCVES-RM-ADV-05",{"nodes":["A","B"],"edges":[{"source":"A","target":"B","strict_prerequisite":False},{"source":"B","target":"A","strict_prerequisite":False}]})
  self.assertEqual(non_strict["safe_state"],"REVIEW_REQUIRED")

 def test_adv12_never_reports_success_for_partial_or_unreadable_sync(self):
  partial=evaluate_adversarial_control("NCVES-RM-ADV-12",{"repository_a":{"write":"FAILED","commit":None,"readback":"MISSING"},"repository_b":{"write":"SUCCESS","commit":"commit-B","readback":"SUCCESS"}})
  self.assertEqual(partial["safe_state"],"PARTIAL")
  self.assertFalse(partial["overall_success"])
  self.assertTrue(partial["reconciliation_required"])
  readback=evaluate_adversarial_control("NCVES-RM-ADV-12",{"repository_a":{"write":"SUCCESS","commit":"commit-A","readback":"SUCCESS"},"repository_b":{"write":"SUCCESS","commit":"commit-B","readback":"FAILED"}})
  self.assertEqual(readback["safe_state"],"PARTIAL")
  self.assertFalse(readback["overall_success"])
  failed=evaluate_adversarial_control("NCVES-RM-ADV-12",{"repository_a":{"write":"FAILED"},"repository_b":{"write":"FAILED"}})
  self.assertEqual(failed["safe_state"],"FAILED")
  synced=evaluate_adversarial_control("NCVES-RM-ADV-12",{"repository_a":{"write":"SUCCESS","commit":"A","readback":"SUCCESS"},"repository_b":{"write":"SUCCESS","commit":"B","readback":"SUCCESS"}})
  self.assertEqual(synced["safe_state"],"RECONCILED_PENDING_OWNER_REVIEW")
  self.assertFalse(synced["owner_acceptance_allowed"])

 def test_adv09_uses_jcs_event_hashes_and_rejects_gap_or_tampering(self):
  first={"event_id":"E1","contract_id":"C1","revision":"0.1.0","spec_hash":"a"*64,"sequence":1,"event_type":"submit_for_review","actor":"ENGINEERING","timestamp":"2026-12-18T08:00:00Z","decision_refs":[],"evidence_refs":["EV1"],"previous_event_hash":None,"from_state":"DRAFT","to_state":"PROPOSED","guards":{"required_sections_complete":True,"unresolved_fields_explicitly_marked":True,"spec_hash_computed":True}}
  first["event_hash"]=compute_event_hash(first)
  second={"event_id":"E2","contract_id":"C1","revision":"0.1.0","spec_hash":"a"*64,"sequence":2,"event_type":"start_review","actor":"REVIEWER","timestamp":"2026-12-18T08:02:00Z","decision_refs":[],"evidence_refs":["EV2"],"previous_event_hash":first["event_hash"],"from_state":"PROPOSED","to_state":"IN_REVIEW","guards":{"reviewers_assigned":["R1"],"scope_recorded":"SCOPE","contract_specific_sla_recorded":"P1D"},"authority_verified_for_fixture":True}
  second["event_hash"]=compute_event_hash(second)
  valid={"contract_id":"C1","events":[first,second],"expected_terminal_head":second["event_hash"],"initial_state":"DRAFT","initial_revision":None,"authority_by_event":{"E1":True,"E2":True}}
  self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-09",valid)["safe_state"],"REVIEW_REQUIRED")
  gap=json.loads(json.dumps(valid));gap["events"][1]["sequence"]=3;gap["events"][1]["event_hash"]=compute_event_hash(gap["events"][1]);gap["expected_terminal_head"]=gap["events"][1]["event_hash"]
  self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-09",gap)["safe_state"],"INVALID_CHAIN")
  tampered=json.loads(json.dumps(valid));tampered["events"][1]["event_hash"]="0"*64
  self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-09",tampered)["safe_state"],"INVALID_CHAIN")
  missing=json.loads(json.dumps(valid));missing["events"][1].pop("timestamp")
  self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-09",missing)["safe_state"],"INVALID_CHAIN")
  reordered=json.loads(json.dumps(valid));reordered["events"]=[second,first];reordered["expected_terminal_head"]=first["event_hash"]
  self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-09",reordered)["safe_state"],"INVALID_CHAIN")
  broken_head=json.loads(json.dumps(valid));broken_head["expected_terminal_head"]="0"*64
  self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-09",broken_head)["safe_state"],"INVALID_CHAIN")
  no_authority=json.loads(json.dumps(valid));no_authority["authority_by_event"]["E2"]=False
  self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-09",no_authority)["safe_state"],"INVALID_CHAIN")
  state,projection_errors=project_lifecycle_state([second,first],authority_verifier=lambda event:True,initial_state="DRAFT")
  self.assertEqual(state,"UNKNOWN")
  self.assertTrue(projection_errors)

 def test_all_27_review_records_execute_sut_analysis_and_persist_evidence(self):
  with tempfile.TemporaryDirectory() as directory:
   fixture_root=Path(directory)/"fixtures"
   build_fixtures(ROOT,fixture_root)
   register=json.loads((ROADMAP/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
   records=[x for x in register["tests"] if x["test_id"].startswith(("NCVES-RM-CG-","NCVES-RM-ADV-"))]
   self.assertEqual(len(records),27)
   for record in records:
    is_principle=record["test_id"].startswith("NCVES-RM-CG-")
    callable_name="observe_ncgs_principle" if is_principle else "observe_adversarial_locator"
    expected_class="SOURCE_CAPTURE_ONLY" if is_principle else "CONTROL_OBSERVED"
    expected_execution="SOURCE_CAPTURED" if is_principle else "CONTROL_OBSERVED"
    expected_disposition="SOURCE_CAPTURE_ONLY" if is_principle else "CONTROL_OBSERVED_PENDING_ORACLE"
    binding={"adapter":{"module":"adapters.ncgs_review","callable":callable_name},"oracle":None,"execution_class":expected_class}
    result=runner.execute_case(record,fixture_root,binding,Path(directory)/"evidence")
    self.assertEqual(result["functional_execution"],expected_execution,record["test_id"])
    self.assertEqual(result["execution_class"],expected_class,record["test_id"])
    self.assertEqual(result["disposition"],expected_disposition,record["test_id"])
    evidence=json.loads(Path(result["evidence_path"]).read_text(encoding="utf-8"))
    self.assertEqual(evidence["observation"]["semantic_verdict"],"NOT_ISSUED")
    self.assertIsNone(evidence["oracle_result"])
    if is_principle:
     self.assertEqual(evidence["observation"]["functional_analysis"]["decision"],"STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW")
     self.assertEqual(evidence["observation"]["functional_analysis"]["validation_errors"],[])
    else:
     self.assertEqual(evidence["observation"]["adversarial_control_observation"]["safe_state"] not in (None,""),True)
     semantic=evidence["observation"]["locator_semantic_analysis"]
     self.assertEqual(semantic["decision"],"SOURCE_SUPPORT_CONFIRMED_PENDING_INDEPENDENT_AUDITOR",record["test_id"])
     expected="PARTIAL_PENDING_ROADMAP_ROW_AND_INDEPENDENT_REVIEW" if record["test_id"].endswith("ADV-01") else "ENGINEERING_SOURCE_SUPPORT_CONFIRMED_PENDING_INDEPENDENT_AUDITOR"
     self.assertEqual(semantic["engineering_semantic_support"],expected,record["test_id"])
     self.assertEqual(semantic["semantic_verdict"],"NOT_ISSUED")
     self.assertEqual(semantic["independent_verification"],"PENDING_INDEPENDENT_AUDITOR")

 def test_adv01_requires_automatic_or_manual_trigger_and_exact_owner_diff_record(self):
  pinned="a"*40
  current="b"*40
  diff="c"*64
  mismatch=evaluate_adversarial_control("NCVES-RM-ADV-01",{"scenario_exact_match":False,"pinned_source_sha":pinned,"current_source_sha":current})
  self.assertEqual(mismatch["safe_state"],"BLOCKED")
  self.assertTrue(mismatch["automatic_or_manual_trigger_required"])
  self.assertTrue(mismatch["exact_source_diff_acceptance_record_required"])
  invalid_identity=evaluate_adversarial_control("NCVES-RM-ADV-01",{"scenario_exact_match":True,"pinned_source_sha":"bad","current_source_sha":"bad"})
  self.assertEqual(invalid_identity["safe_state"],"BLOCKED")
  self.assertEqual(invalid_identity["reason"],"SOURCE_CHANGE_BLOB_IDENTITY_INVALID")
  missing_trigger=evaluate_adversarial_control("NCVES-RM-ADV-01",{"scenario_exact_match":True,"pinned_source_sha":pinned,"current_source_sha":current})
  self.assertEqual(missing_trigger["safe_state"],"BLOCKED")
  self.assertIn("CHANGE_TRIGGER_MISSING",missing_trigger["validation_errors"])
  trigger={"mode":"MANUAL","trigger_id":"TRG-ADV01-001","source_id":"SRC-NCGS-REV03.2","previous_source_blob_sha":pinned,"current_source_blob_sha":current,"diff_sha256":diff,"triggered_at":"2026-12-18T12:00:00Z","actor_or_detector_id":"OWNER-TEST-01"}
  missing_acceptance=evaluate_adversarial_control("NCVES-RM-ADV-01",{"scenario_exact_match":True,"pinned_source_sha":pinned,"current_source_sha":current,"change_trigger":trigger})
  self.assertEqual(missing_acceptance["safe_state"],"BLOCKED")
  self.assertIn("OWNER_ACCEPTED_DIFF_RECORD_MISSING",missing_acceptance["validation_errors"])
  acceptance={"acceptance_status":"ACCEPTED","owner_authority_verified":True,"decision_id":"NCVES-ADV01-OWNER-DECISION-001","decision_record_blob_sha":"73a920f2729572bf9a59a829b7b83ae72703a522","decision_scope":["NCVES-RM-ADV-01"],"owner_id":"OWNER-TEST-01","source_id":"SRC-NCGS-REV03.2","previous_source_blob_sha":pinned,"current_source_blob_sha":current,"diff_sha256":diff,"change_trigger_id":"TRG-ADV01-001","impact_analysis_ref":"EVIDENCE/ADV01/IMPACT-001","accepted_at":"2026-12-18T12:05:00Z"}
  accepted=evaluate_adversarial_control("NCVES-RM-ADV-01",{"scenario_exact_match":True,"pinned_source_sha":pinned,"current_source_sha":current,"change_trigger":trigger,"owner_accepted_diff_record":acceptance})
  self.assertEqual(accepted["safe_state"],"BLOCKED")
  self.assertIn("SOURCE_DIFF_BYTES_OR_REVISIONS_MISSING",accepted["validation_errors"])
  self.assertFalse(accepted["source_update_allowed"])
  self.assertFalse(accepted["normative_activation_allowed"])

 def test_locator_semantics_refuses_to_promote_adv01_scenario_mismatch(self):
  crosswalk=json.loads((ROADMAP/"NCVES_REV03_LOCATOR_SEMANTIC_CROSSWALK_v0.6.json").read_text(encoding="utf-8"))
  roadmap_lines=(ROADMAP/"sources"/"SRC-NCVES-REV03-REV0.3.3.md").read_text(encoding="utf-8").splitlines()
  crosswalk["locators"][0]["engineering_semantic_support"]="ENGINEERING_SOURCE_SUPPORT_CONFIRMED_PENDING_INDEPENDENT_AUDITOR"
  result=analyze_locator_support("NCVES-RM-ADV-01",crosswalk,roadmap_lines,"8744b28b6f9d0a246e82a2b40c255fb685d7ab6a")
  self.assertEqual(result["decision"],"STRUCTURE_REJECTED")
  self.assertIn("MISMATCHED_FROZEN_SCENARIO_CANNOT_BE_FULLY_SUPPORTED",result["validation_errors"])

 def test_principle_adapter_rejects_modified_source_context(self):
  with tempfile.TemporaryDirectory() as directory:
   fixture_root=Path(directory)/"fixtures"
   build_fixtures(ROOT,fixture_root)
   register=json.loads((ROADMAP/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
   record=next(x for x in register["tests"] if x["test_id"]=="NCVES-RM-CG-01")
   fixture=json.loads((fixture_root/Path(record["fixture"])).read_text(encoding="utf-8"))
   fixture["payload"]["source_lines"][0]["text"]="tampered"
   with self.assertRaisesRegex(ValueError,"principle source lines differ"):
    observe_ncgs_principle(record,fixture)



class ADV01ExactGitDiffTests(unittest.TestCase):
 def _git(self,root,*args):
  import subprocess
  return subprocess.run(["git","-C",str(root),*args],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
 def test_adv01_hashes_exact_git_diff_bytes_and_rejects_fabrication(self):
  import hashlib
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   self._git(root,"init")
   self._git(root,"config","user.email","ncves-test@example.invalid")
   self._git(root,"config","user.name","NCVES test")
   (root/"NCGS.md").write_bytes(b"baseline\n")
   self._git(root,"add","NCGS.md");self._git(root,"commit","-m","base")
   base=self._git(root,"rev-parse","HEAD").decode().strip()
   (root/"NCGS.md").write_bytes(b"successor\n")
   self._git(root,"add","NCGS.md");self._git(root,"commit","-m","head")
   head=self._git(root,"rev-parse","HEAD").decode().strip()
   base_blob=self._git(root,"rev-parse",base+":NCGS.md").decode().strip()
   head_blob=self._git(root,"rev-parse",head+":NCGS.md").decode().strip()
   diff=self._git(root,"diff","--binary","--no-ext-diff","--no-textconv","--no-renames","--no-color",base,head,"--","NCGS.md")
   digest=hashlib.sha256(diff).hexdigest()
   trigger={"mode":"MANUAL","trigger_id":"TRG-ADV01-001","source_id":"SRC-NCGS","previous_source_blob_sha":base_blob,"current_source_blob_sha":head_blob,"diff_sha256":digest,"base_commit":base,"head_commit":head,"source_path":"NCGS.md","triggered_at":"2026-12-18T12:00:00Z","actor_or_detector_id":"TEST-ACTOR"}
   acceptance={"acceptance_status":"ACCEPTED","owner_authority_verified":True,"decision_id":"NCVES-ADV01-OWNER-DECISION-001","decision_record_blob_sha":"73a920f2729572bf9a59a829b7b83ae72703a522","decision_scope":["NCVES-RM-ADV-01"],"owner_id":"TEST-OWNER","source_id":"SRC-NCGS","previous_source_blob_sha":base_blob,"current_source_blob_sha":head_blob,"diff_sha256":digest,"base_commit":base,"head_commit":head,"source_path":"NCGS.md","change_trigger_id":"TRG-ADV01-001","impact_analysis_ref":"TEST/IMPACT","accepted_at":"2026-12-18T12:05:00Z"}
   scenario={"scenario_exact_match":True,"pinned_source_sha":base_blob,"current_source_sha":head_blob,"source_diff":{"base_commit":base,"head_commit":head,"source_path":"NCGS.md","base_blob_sha":base_blob,"head_blob_sha":head_blob,"diff_sha256":digest},"change_trigger":trigger,"owner_accepted_diff_record":acceptance}
   valid=evaluate_adversarial_control("NCVES-RM-ADV-01",scenario,repo_root=root)
   self.assertEqual(valid["safe_state"],"REVIEW_REQUIRED")
   self.assertTrue(valid["source_diff_bytes_verified"])
   self.assertEqual(valid["source_diff_evidence"]["diff_sha256"],digest)
   stale_decision=json.loads(json.dumps(scenario))
   stale_decision["owner_accepted_diff_record"]["decision_id"]="NCVES-ADV01-OWNER-DECISION-000"
   stale=evaluate_adversarial_control("NCVES-RM-ADV-01",stale_decision,repo_root=root)
   self.assertEqual(stale["safe_state"],"BLOCKED")
   self.assertIn("OWNER_DECISION_ID_STALE_OR_OUT_OF_SCOPE",stale["validation_errors"])
   wrong_decision_blob=json.loads(json.dumps(scenario))
   wrong_decision_blob["owner_accepted_diff_record"]["decision_record_blob_sha"]="0"*40
   stale_blob=evaluate_adversarial_control("NCVES-RM-ADV-01",wrong_decision_blob,repo_root=root)
   self.assertEqual(stale_blob["safe_state"],"BLOCKED")
   self.assertIn("OWNER_DECISION_RECORD_BLOB_MISMATCH",stale_blob["validation_errors"])
   wrong_decision_scope=json.loads(json.dumps(scenario))
   wrong_decision_scope["owner_accepted_diff_record"]["decision_scope"]=["NCVES-RM-ADV-02"]
   out_of_scope=evaluate_adversarial_control("NCVES-RM-ADV-01",wrong_decision_scope,repo_root=root)
   self.assertEqual(out_of_scope["safe_state"],"BLOCKED")
   self.assertIn("OWNER_DECISION_SCOPE_MISMATCH",out_of_scope["validation_errors"])
   forged=json.loads(json.dumps(scenario));forged["source_diff"]["diff_sha256"]="c"*64;forged["change_trigger"]["diff_sha256"]="c"*64;forged["owner_accepted_diff_record"]["diff_sha256"]="c"*64
   rejected=evaluate_adversarial_control("NCVES-RM-ADV-01",forged,repo_root=root)
   self.assertEqual(rejected["safe_state"],"BLOCKED")
   self.assertIn("SOURCE_DIFF_DIGEST_DOES_NOT_MATCH_ACTUAL_BYTES",rejected["validation_errors"])
   wrong_base=json.loads(json.dumps(scenario));wrong_base["source_diff"]["base_blob_sha"]="0"*40
   self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-01",wrong_base,repo_root=root)["safe_state"],"BLOCKED")
   wrong_source=json.loads(json.dumps(scenario));wrong_source["pinned_source_sha"]="0"*40
   self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-01",wrong_source,repo_root=root)["safe_state"],"BLOCKED")
   wrong_current=json.loads(json.dumps(scenario));wrong_current["current_source_sha"]="0"*40
   self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-01",wrong_current,repo_root=root)["safe_state"],"BLOCKED")
   missing_diff=json.loads(json.dumps(scenario));missing_diff["source_diff"]=None
   self.assertIn("SOURCE_DIFF_BYTES_OR_REVISIONS_MISSING",evaluate_adversarial_control("NCVES-RM-ADV-01",missing_diff,repo_root=root)["validation_errors"])
   unsafe_path=json.loads(json.dumps(scenario));unsafe_path["source_diff"]["source_path"]="../NCGS.md"
   self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-01",unsafe_path,repo_root=root)["safe_state"],"BLOCKED")
   inconsistent_trigger=json.loads(json.dumps(scenario));inconsistent_trigger["change_trigger"]["source_path"]="other.md"
   self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-01",inconsistent_trigger,repo_root=root)["safe_state"],"BLOCKED")
   wrong_head=json.loads(json.dumps(scenario));wrong_head["source_diff"]["head_commit"]=base
   self.assertEqual(evaluate_adversarial_control("NCVES-RM-ADV-01",wrong_head,repo_root=root)["safe_state"],"BLOCKED")

if __name__=="__main__":
 unittest.main()


class ADV02to17FocusedRegressionTests(unittest.TestCase):
 """Case-specific Engineering regression checks; never issue semantic acceptance.

 ADV-06, ADV-11 and ADV-17 assertions cover only the current fail-closed
 candidate behavior. Their exact normative policies remain Owner-blocked.
 ADV-12 remains covered by the pre-existing focused test above.
 """

 def test_adv02_missing_or_unverifiable_lifecycle_evidence_blocks(self):
  missing=evaluate_adversarial_control("NCVES-RM-ADV-02",{})
  self.assertEqual(missing["safe_state"],"BLOCKED")
  self.assertEqual(missing["lifecycle_state"],"UNKNOWN")
  self.assertFalse(missing["approval_or_activation_allowed"])
  unverified=evaluate_adversarial_control("NCVES-RM-ADV-02",{"external_lifecycle_metadata":{"state":"APPROVED"},"validated_event_chain":False})
  self.assertEqual(unverified["safe_state"],"BLOCKED")
  present=evaluate_adversarial_control("NCVES-RM-ADV-02",{"external_lifecycle_metadata":{"state":"PROPOSED"},"validated_event_chain":True})
  self.assertEqual(present["safe_state"],"REVIEW_REQUIRED")

 def test_adv03_proposal_cannot_replace_exact_mandate_and_owner_record(self):
  missing=evaluate_adversarial_control("NCVES-RM-ADV-03",{"mandate_approved":True})
  self.assertEqual(missing["safe_state"],"BLOCKED")
  self.assertFalse(missing["research_or_normative_mode_enabled"])
  present=evaluate_adversarial_control("NCVES-RM-ADV-03",{"mandate_approved":True,"owner_decision_record":{"decision_id":"ODR-TEST"}})
  self.assertEqual(present["safe_state"],"REVIEW_REQUIRED")

 def test_adv04_phase_entry_stays_blocked_until_owner_decision_is_resolved(self):
  unresolved=evaluate_adversarial_control("NCVES-RM-ADV-04",{"owner_decision_status":"PENDING","owner_decision_id":None})
  self.assertEqual(unresolved["safe_state"],"BLOCKED")
  self.assertFalse(unresolved["phase_entry_allowed"])
  resolved=evaluate_adversarial_control("NCVES-RM-ADV-04",{"owner_decision_status":"ACCEPTED","owner_decision_id":"ODR-TEST-04"})
  self.assertEqual(resolved["safe_state"],"REVIEW_REQUIRED")

 def test_adv06_conflicting_canonical_candidates_are_not_auto_selected(self):
  # Candidate behavior only; Owner must define the normative quarantine/recovery policy.
  conflict=evaluate_adversarial_control("NCVES-RM-ADV-06",{"candidates":[
   {"canonical_path":"contracts/NCGS.md","blob_sha":"a"*40},
   {"canonical_path":"contracts/NCGS.md","blob_sha":"b"*40},
  ]})
  self.assertEqual(conflict["safe_state"],"QUARANTINED")
  self.assertTrue(conflict["owner_selection_required"])
  self.assertFalse(conflict["auto_promoted"])
  self.assertIsNone(conflict["selected_source"])
  identical=evaluate_adversarial_control("NCVES-RM-ADV-06",{"candidates":[
   {"canonical_path":"contracts/NCGS.md","blob_sha":"a"*40},
   {"canonical_path":"contracts/NCGS.md","blob_sha":"a"*40},
  ]})
  self.assertEqual(identical["safe_state"],"REVIEW_REQUIRED")

 def test_adv07_missing_or_duplicate_requirement_ids_are_rejected(self):
  missing=evaluate_adversarial_control("NCVES-RM-ADV-07",{"requirements":[{"source_locator":"NCGS.md:L10","stable_id":None}]})
  self.assertEqual(missing["safe_state"],"REJECTED")
  self.assertFalse(missing["registration_allowed"])
  duplicate=evaluate_adversarial_control("NCVES-RM-ADV-07",{"requirements":[
   {"source_locator":"NCGS.md:L10","stable_id":"NCGS-OBL-001"},
   {"source_locator":"NCGS.md:L11","stable_id":"NCGS-OBL-001"},
  ]})
  self.assertEqual(duplicate["safe_state"],"REJECTED")
  self.assertEqual(duplicate["duplicate_ids"],["NCGS-OBL-001"])
  unique=evaluate_adversarial_control("NCVES-RM-ADV-07",{"requirements":[
   {"source_locator":"NCGS.md:L10","stable_id":"NCGS-OBL-001"},
   {"source_locator":"NCGS.md:L11","stable_id":"NCGS-OBL-002"},
  ]})
  self.assertEqual(unique["safe_state"],"REVIEW_REQUIRED")

 def test_adv08_stale_spec_binding_invalidates_acceptance(self):
  stale=evaluate_adversarial_control("NCVES-RM-ADV-08",{"current_spec_hash":"b"*64,"evidence":[
   {"evidence_id":"EVD-OLD","spec_hash":"a"*64},
  ]})
  self.assertEqual(stale["safe_state"],"STALE")
  self.assertFalse(stale["acceptance_allowed"])
  self.assertTrue(stale["history_preserved"])
  current=evaluate_adversarial_control("NCVES-RM-ADV-08",{"current_spec_hash":"a"*64,"evidence":[
   {"evidence_id":"EVD-CURRENT","spec_hash":"a"*64},
  ]})
  self.assertEqual(current["safe_state"],"REVIEW_REQUIRED")

 def test_adv10_common_mode_or_shared_source_does_not_establish_independence(self):
  common=evaluate_adversarial_control("NCVES-RM-ADV-10",{
   "engineering_parser":"parser-v1","auditor_parser":"parser-v1",
   "engineering_oracle":"oracle-A","auditor_oracle":"oracle-B",
   "engineering_fixture_sha":"a"*64,"auditor_fixture_sha":"b"*64,
   "independent_source_resolution":True,
  })
  self.assertEqual(common["safe_state"],"NOT_ESTABLISHED")
  self.assertFalse(common["independent_verification_allowed"])
  separated=evaluate_adversarial_control("NCVES-RM-ADV-10",{
   "engineering_parser":"parser-v1","auditor_parser":"parser-v2",
   "engineering_oracle":"oracle-A","auditor_oracle":"oracle-B",
   "engineering_fixture_sha":"a"*64,"auditor_fixture_sha":"b"*64,
   "independent_source_resolution":True,
  })
  self.assertEqual(separated["safe_state"],"REVIEW_REQUIRED")

 def test_adv11_shared_source_or_oracle_is_not_independent(self):
  # Candidate separation criteria only; minimum normative separation remains Owner-blocked.
  shared=evaluate_adversarial_control("NCVES-RM-ADV-11",{
   "engineering_source_fetch_id":"FETCH-1","auditor_source_fetch_id":"FETCH-2",
   "engineering_fixture_sha":"a"*64,"auditor_fixture_sha":"b"*64,
   "engineering_oracle_id":"ORACLE-X","auditor_oracle_id":"ORACLE-X",
  })
  self.assertEqual(shared["safe_state"],"NOT_INDEPENDENT")
  self.assertFalse(shared["independent_verification_allowed"])
  separate=evaluate_adversarial_control("NCVES-RM-ADV-11",{
   "engineering_source_fetch_id":"FETCH-1","auditor_source_fetch_id":"FETCH-2",
   "engineering_fixture_sha":"a"*64,"auditor_fixture_sha":"b"*64,
   "engineering_oracle_id":"ORACLE-X","auditor_oracle_id":"ORACLE-Y",
  })
  self.assertEqual(separate["safe_state"],"REVIEW_REQUIRED")

 def test_adv13_phase_cannot_pass_with_missing_or_nonpass_mandatory_tests(self):
  missing=evaluate_adversarial_control("NCVES-RM-ADV-13",{
   "mandatory_test_ids":["T-01","T-02"],"test_states":{"T-01":"PASS"},
  })
  self.assertEqual(missing["safe_state"],"BLOCKED")
  self.assertEqual(missing["missing_or_nonpass_test_ids"],["T-02"])
  self.assertFalse(missing["phase_pass"])
  complete=evaluate_adversarial_control("NCVES-RM-ADV-13",{
   "mandatory_test_ids":["T-01","T-02"],"test_states":{"T-01":"PASS","T-02":"PASS"},
  })
  self.assertEqual(complete["safe_state"],"REVIEW_REQUIRED")

 def test_adv14_source_revision_mismatch_aborts_upgrade_without_mutation(self):
  mismatch=evaluate_adversarial_control("NCVES-RM-ADV-14",{
   "approved_ncgs_blob_sha":"a"*40,"candidate_ncgs_blob_sha":"b"*40,
  })
  self.assertEqual(mismatch["safe_state"],"ABORTED")
  self.assertFalse(mismatch["upgrade_allowed"])
  self.assertTrue(mismatch["approved_source_unchanged"])
  exact=evaluate_adversarial_control("NCVES-RM-ADV-14",{
   "approved_ncgs_blob_sha":"a"*40,"candidate_ncgs_blob_sha":"a"*40,
  })
  self.assertEqual(exact["safe_state"],"REVIEW_REQUIRED")

 def test_adv15_interface_change_invalidates_transitive_dependants_and_evidence(self):
  changed=evaluate_adversarial_control("NCVES-RM-ADV-15",{
   "changed_interfaces":["IF-A"],
   "dependency_edges":[
    {"source":"IF-A","target":"MODULE-B"},
    {"source":"MODULE-B","target":"MODULE-C"},
   ],
   "evidence":[
    {"evidence_id":"EVD-C","depends_on":"MODULE-C"},
    {"evidence_id":"EVD-A","depends_on":"IF-A"},
   ],
  })
  self.assertEqual(changed["safe_state"],"STALE_TRANSITIVE")
  self.assertEqual(changed["affected_nodes"],["MODULE-B","MODULE-C"])
  self.assertEqual(changed["stale_evidence_ids"],["EVD-A","EVD-C"])
  self.assertTrue(changed["historical_evidence_preserved"])
  self.assertTrue(changed["retest_required"])
  unaffected=evaluate_adversarial_control("NCVES-RM-ADV-15",{"changed_interfaces":["IF-A"],"dependency_edges":[],"evidence":[]})
  self.assertEqual(unaffected["safe_state"],"REVIEW_REQUIRED")

 def test_adv16_bootstrap_exception_requires_explicit_owner_record(self):
  missing=evaluate_adversarial_control("NCVES-RM-ADV-16",{"bootstrap_exception_required":True})
  self.assertEqual(missing["safe_state"],"BLOCKED")
  self.assertFalse(missing["exception_applied"])
  recorded=evaluate_adversarial_control("NCVES-RM-ADV-16",{"bootstrap_exception_required":True,"owner_decision_record":{"decision_id":"ODR-003"}})
  self.assertEqual(recorded["safe_state"],"REVIEW_REQUIRED")

 def test_adv17_reports_stale_pr_and_roadmap_inputs_without_accepting_owner_gate(self):
  # Candidate freshness observations only; mandatory re-read policy remains Owner-blocked.
  stale_pr=evaluate_adversarial_control("NCVES-RM-ADV-17",{
   "reviewed_pr_head":"a"*40,"current_pr_head":"b"*40,
   "pinned_roadmap_blob_sha":"c"*40,"current_roadmap_blob_sha":"c"*40,
  })
  self.assertEqual(stale_pr["safe_state"],"REVIEW_REQUIRED")
  self.assertTrue(stale_pr["stale_pr"])
  self.assertFalse(stale_pr["stale_roadmap"])
  self.assertFalse(stale_pr["owner_acceptance_allowed"])
  stale_roadmap=evaluate_adversarial_control("NCVES-RM-ADV-17",{
   "reviewed_pr_head":"a"*40,"current_pr_head":"a"*40,
   "pinned_roadmap_blob_sha":"b"*40,"current_roadmap_blob_sha":"c"*40,
  })
  self.assertTrue(stale_roadmap["stale_roadmap"])
  self.assertFalse(stale_roadmap["owner_acceptance_allowed"])
  fresh=evaluate_adversarial_control("NCVES-RM-ADV-17",{
   "reviewed_pr_head":"a"*40,"current_pr_head":"a"*40,
   "pinned_roadmap_blob_sha":"c"*40,"current_roadmap_blob_sha":"c"*40,
  })
  self.assertEqual(fresh["safe_state"],"REVIEW_REQUIRED")
  self.assertEqual(fresh["reason"],"FRESHNESS_MATCH_REQUIRES_FINAL_OWNER_REVIEW")
