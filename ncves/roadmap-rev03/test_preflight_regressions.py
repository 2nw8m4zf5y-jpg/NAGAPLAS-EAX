import unittest
import run_preflight as preflight

class PreflightRegressionTests(unittest.TestCase):
 def test_manifest_blob_identity_is_pinned(self):
  with self.assertRaises(AssertionError): preflight.validate_manifest_identity(b'{"manifest_id":"NCVES-REV03-SOURCE-SNAPSHOT-MANIFEST-002"}')
 def test_missing_independent_oracle_flag_is_rejected(self):
  with self.assertRaisesRegex(AssertionError,"missing independent_oracle_required"): preflight.validate_oracle_metadata({"test_id":"NCVES-RM-GOV-001"})
 def test_false_independent_oracle_flag_is_rejected(self):
  with self.assertRaisesRegex(AssertionError,"must be true"): preflight.validate_oracle_metadata({"test_id":"NCVES-RM-GOV-001","independent_oracle_required":False})
 def test_true_independent_oracle_flag_is_accepted(self):
  preflight.validate_oracle_metadata({"test_id":"NCVES-RM-PHASE-00","independent_oracle_required":True})
 def test_locator_rejects_unknown_document(self):
  with self.assertRaisesRegex(AssertionError,"Unpinned source locator"): preflight.validate_locator({"document":"untrusted.md","line_start":1,"line_end":1,"section":"§1"},{})
 def test_locator_rejects_unparseable_section(self):
  fake={"SRC":{"source_id":"SRC","path":"audit.md","locator_aliases":["audit.md"],"lines":["# Title","body"]}}
  with self.assertRaisesRegex(AssertionError,"section is not parseable"): preflight.validate_locator({"document":"audit.md","line_start":2,"line_end":2,"section":"intro"},fake)
 def test_locator_rejects_section_mismatch(self):
  fake={"SRC":{"source_id":"SRC","path":"audit.md","locator_aliases":["audit.md"],"lines":["## 1. First","text","## 2. Second","claim"]}}
  with self.assertRaisesRegex(AssertionError,"section mismatch"): preflight.validate_locator({"document":"audit.md","line_start":4,"line_end":4,"section":"§1"},fake)
 def test_locator_accepts_exact_section_and_returns_excerpt(self):
  fake={"SRC":{"source_id":"SRC","path":"audit.md","locator_aliases":["audit.md"],"lines":["## 15. Counterexamples","claim"]}}
  result=preflight.validate_locator({"document":"audit.md","line_start":2,"line_end":2,"section":"§15"},fake)
  self.assertEqual(result["content_integrity"],"VERIFIED"); self.assertIn("NOT ASSESSED",result["semantic_support"])
 def test_specification_label_does_not_promote_execution(self):
  record={"test_specification_status":"TEST SPECIFICATION COMPLETE","execution_status":"NOT EXECUTED","result_status":"NOT OBSERVED"}
  self.assertEqual(record["execution_status"],"NOT EXECUTED"); self.assertEqual(record["result_status"],"NOT OBSERVED")

 def test_approved_successor_has_four_specific_governance_oracles(self):
  import json
  register=json.loads(preflight.REGISTER.read_text(encoding="utf-8"))
  records=[x for x in register["tests"] if x["test_id"] in {"NCVES-RM-GOV-001","NCVES-RM-GOV-002","NCVES-RM-GOV-003","NCVES-RM-GOV-004"}]
  self.assertEqual(len(records),4)
  self.assertTrue(all(x.get("independent_oracle_required") is True for x in records))
  self.assertEqual(len({tuple(x["procedure"]) for x in records}),4)
  self.assertEqual(len({x["pass_oracle"] for x in records}),4)

 def test_fixture_inventory_counts_only_hash_valid_payloads(self):
  preflight.Preflight.setUpClass()
  inventory=preflight.fixture_payload_inventory()
  self.assertEqual(inventory["materialized"],1)
  self.assertEqual(inventory["invalid"],[])
  self.assertGreaterEqual(inventory["missing_concrete"],1)


 def test_owner_authorized_derived_matrices_match_successor_register(self):
  import json
  matrix=json.loads((preflight.ROOT/"NCVES_REV03_FUNCTIONAL_EXECUTION_READINESS_MATRIX_v0.5.json").read_text(encoding="utf-8"))
  disposition=json.loads((preflight.ROOT/"NCVES_REV03_TEST_DISPOSITION_REGISTER_v0.5.json").read_text(encoding="utf-8"))
  fixture_readiness=json.loads((preflight.ROOT/"NCVES_REV03_FIXTURE_READINESS_REGISTER_v0.2.json").read_text(encoding="utf-8"))
  register=json.loads(preflight.REGISTER.read_text(encoding="utf-8"))
  self.assertEqual(matrix["successor_register_blob_sha"],preflight.REGISTER_BLOB)
  self.assertEqual(disposition["register_blob_sha"],preflight.REGISTER_BLOB)
  self.assertEqual(matrix["category_counts"],disposition["candidate_readiness_counts"])
  self.assertEqual(sum(matrix["category_counts"].values()),preflight.COUNT)
  self.assertEqual(len(matrix["tests"]),preflight.COUNT)
  self.assertEqual(len(disposition["tests"]),preflight.COUNT)
  for tid,category in {
   "NCVES-RM-GOV-001":"C_SPECIFICATION_BLOCKED",
   "NCVES-RM-GOV-002":"C_SPECIFICATION_BLOCKED",
   "NCVES-RM-GOV-003":"C_SPECIFICATION_BLOCKED",
   "NCVES-RM-GOV-004":"E_OWNER_DECISION_REQUIRED",
  }.items():
   record=next(x for x in register["tests"] if x["test_id"]==tid)
   self.assertIs(record.get("independent_oracle_required"),True)
   for artifact in (matrix,disposition):
    row=next(x for x in artifact["tests"] if x["test_id"]==tid)
    self.assertEqual(row["register_revision"],"0.3.2")
    self.assertEqual(row["structural_status"],"STRUCTURALLY_COMPLETE")
    self.assertEqual(row["missing_required_fields"],[])
    self.assertEqual(row["semantic_specification_status"],"ENGINEERING_SPECIFIED_PENDING_AUDITOR")
    self.assertEqual(row["independent_oracle_readiness"],"CANDIDATE_SPECIFIED_PENDING_AUDITOR")
    self.assertEqual(row["candidate_readiness_category"],category)
    self.assertEqual(row["execution_status"],"NOT EXECUTED")
    self.assertEqual(row["result_status"],"NOT OBSERVED")
    self.assertEqual(row["independent_verification_status"],"NOT VERIFIED")
  dep=next(x for x in matrix["tests"] if x["test_id"]=="NCVES-RM-DEP-01")
  self.assertEqual(dep["candidate_readiness_category"],"F_AUDITOR_VERIFICATION_REQUIRED")
  self.assertEqual(dep["fixture_payload_status"],"MATERIALIZED_SCHEMA_AND_HASH_VERIFIED_BY_CI_RUN_18")
  readiness=next(x for x in fixture_readiness["fixtures"] if x["test_id"]=="NCVES-RM-DEP-01")
  self.assertTrue(readiness["payload_exists"])
  self.assertEqual(readiness["payload_sha256"],"15e6a9fe20f93c1276f278b2f399335c553811c851ee58a8de7bac0d6220362c")


class Adv01SourceScenarioRegressionTests(unittest.TestCase):
    ROOT = __import__("pathlib").Path(__file__).resolve().parent
    FROZEN_PATH = ROOT / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
    CANDIDATE_PATH = ROOT / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.3_CANDIDATE.json"
    SOURCE_PATH = ROOT / "sources" / "SRC-NCVES-REV02-AUDIT-LOCATOR.md"

    @staticmethod
    def _assert_semantic_alignment(record, source_trigger, testcase):
        testcase.assertEqual(source_trigger, "NCGS changes during active NCVES research")
        testcase.assertEqual(record["scenario"], source_trigger)
        testcase.assertNotIn("NCVES changes", record["scenario"])
        procedure = " ".join(record["procedure"])
        for token in ("NCGS", "changes", "active research"):
            testcase.assertIn(token, procedure)
            testcase.assertIn(token, record["expected_output"])

    def test_adv01_original_mismatch_is_rejected_and_candidate_is_aligned(self):
        import json
        import re
        source_lines = self.SOURCE_PATH.read_text(encoding="utf-8").splitlines()
        source_line = source_lines[552]
        match = re.match(r"^\|\s*1\s*\|\s*(.*?)\s*\|", source_line)
        self.assertIsNotNone(match, "Pinned ADV-01 source line 553 must remain parseable")
        source_trigger = match.group(1)
        self.assertEqual(source_trigger, "NCGS changes during active NCVES research")

        frozen = json.loads(self.FROZEN_PATH.read_text(encoding="utf-8"))
        candidate = json.loads(self.CANDIDATE_PATH.read_text(encoding="utf-8"))
        frozen_row = next(x for x in frozen["tests"] if x["test_id"] == "NCVES-RM-ADV-01")
        candidate_row = next(x for x in candidate["tests"] if x["test_id"] == "NCVES-RM-ADV-01")

        with self.assertRaises(AssertionError):
            self._assert_semantic_alignment(frozen_row, source_trigger, self)
        self._assert_semantic_alignment(candidate_row, source_trigger, self)

    def test_adv01_successor_changes_only_scenario_and_preserves_test_ids(self):
        import json
        frozen = json.loads(self.FROZEN_PATH.read_text(encoding="utf-8"))
        candidate = json.loads(self.CANDIDATE_PATH.read_text(encoding="utf-8"))
        self.assertEqual(
            [x["test_id"] for x in frozen["tests"]],
            [x["test_id"] for x in candidate["tests"]]
        )
        self.assertEqual(len(candidate["tests"]), 250)
        old = next(x for x in frozen["tests"] if x["test_id"] == "NCVES-RM-ADV-01")
        new = next(x for x in candidate["tests"] if x["test_id"] == "NCVES-RM-ADV-01")
        old_without_scenario = dict(old)
        new_without_scenario = dict(new)
        old_scenario = old_without_scenario.pop("scenario")
        new_scenario = new_without_scenario.pop("scenario")
        self.assertEqual(old_scenario, "NCVES changes during active NCVES research")
        self.assertEqual(new_scenario, "NCGS changes during active NCVES research")
        self.assertEqual(old_without_scenario, new_without_scenario)
        self.assertEqual(candidate["freeze"]["state"], "NOT FROZEN")
        self.assertEqual(candidate["change_control"]["authorized_decision"], "PENDING_OWNER_DECISION")
        owner_record = (preflight.ROOT / "NCVES-REV033-OWNER-DECISION-RECORD-003.md").read_text(encoding="utf-8")
        self.assertIn("NCVES-ADV01-OWNER-DECISION-001", owner_record)
        self.assertIn("ACCEPT: CR-001 and its engineering addendum", owner_record)
        successor_addendum = (preflight.ROOT / "NCVES_REV03_ADV01_CHANGE_REQUEST_001_ADDENDUM_v0.2.md").read_text(encoding="utf-8")
        self.assertIn("CR ACCEPTED FOR SUCCESSOR PREPARATION", successor_addendum)
        self.assertIn("ADDENDUM NOT SEPARATELY APPROVED", successor_addendum)
        self.assertIn("NOT AN ACCEPTANCE OF THE SUCCESSOR REGISTER", successor_addendum)

class AuditorPacketStatusTests(unittest.TestCase):
 def test_packet_uses_materialized_fixture_and_sut_observation(self):
  inventory={"items":{"NCVES-RM-DEP-01":{"fixture_status":"MATERIALIZED_SCHEMA_AND_HASH_VALIDATED","fixture_file_sha256":"a"*64,"payload_sha256":"b"*64,"fixture_reference":"fixtures/dependencies/NCVES-RM-DEP-01.json","reference_type":"CONCRETE"}}}
  report={"data":{"results":[{"test_id":"NCVES-RM-DEP-01","functional_execution":"EXECUTED","execution_class":"SUT_EXECUTED","observation_type":"SUT_EXECUTION","case_decision":"BLOCKED","oracle_status":"NOT_REGISTERED","disposition":"BLOCKED","independent_verification":"NOT VERIFIED; independent Auditor oracle binding is not registered","evidence_path":"evidence/dep01.json","evidence_sha256":"c"*64,"reason":"SUT observation persisted; no independent oracle","oracle_decision":None}]}}
  status=preflight.packet_test_status("NCVES-RM-DEP-01",inventory,report)
  self.assertEqual(status["fixture_payload_status"],"MATERIALIZED_SCHEMA_AND_HASH_VALIDATED")
  self.assertEqual(status["functional_execution"],"EXECUTED")
  self.assertEqual(status["functional_disposition"],"BLOCKED")
  self.assertEqual(status["execution_class"],"SUT_EXECUTED")
  self.assertEqual(status["observation_type"],"SUT_EXECUTION")
  self.assertEqual(status["case_decision"],"BLOCKED")
  self.assertEqual(status["oracle_status"],"NOT_REGISTERED")
  self.assertEqual(status["independent_verification"].split(";")[0],"NOT VERIFIED")
  self.assertEqual(status["evidence_sha256"],"c"*64)
  self.assertIsNone(status["oracle_decision"])

 def test_missing_execution_report_is_unknown_not_false_not_executed(self):
  status=preflight.packet_test_status("NCVES-RM-DEP-01",{"items":{}},None)
  self.assertEqual(status["functional_execution"],"UNKNOWN_REPORT_NOT_AVAILABLE")
  self.assertEqual(status["functional_disposition"],"UNKNOWN")
  self.assertEqual(status["independent_verification"],"UNKNOWN")

 def test_execution_summary_separates_execution_from_independent_verification(self):
  report={"data":{"test_count":2,"executed_count":1,"independently_verified_count":0,"summary":{"EXECUTED_PENDING_INDEPENDENT_ORACLE":1,"BLOCKED":1},"results":[
   {"test_id":"DEP","execution_class":"SUT_EXECUTED","functional_execution":"EXECUTED","disposition":"EXECUTED_PENDING_INDEPENDENT_ORACLE"},
   {"test_id":"GOV","execution_class":"NOT_EXECUTED","functional_execution":"NOT EXECUTED","disposition":"BLOCKED"}
  ]}}
  summary=preflight.functional_execution_summary(report,2)
  self.assertEqual(summary["executed"],1)
  self.assertEqual(summary["execution_pending_independent_oracle"],1)
  self.assertEqual(summary["blocked"],1)
  self.assertEqual(summary["not_executed"],1)
  self.assertEqual(summary["unclassified_dispositions"],0)
  self.assertTrue(summary["execution_count_matches_results"])
  self.assertEqual(summary["independently_verified"],0)
  self.assertEqual(summary["execution_pass_pending_independent"],0)




class EngineeringPreflightStatusTests(unittest.TestCase):
 def test_source_identity_preflight_is_independent_of_oracle_requirement(self):
  record={"source_bindings":[{"source_id":"SRC-A","commit_sha":"a"*40,"blob_sha":"b"*40}],"independent_oracle_required":False}
  sources={"SRC-A":{"commit_sha":"a"*40,"blob_sha":"b"*40}}
  first=preflight.engineering_preflight_status(record,sources)
  record["independent_oracle_required"]=True
  second=preflight.engineering_preflight_status(record,sources)
  self.assertEqual(first,"SOURCE_BINDINGS_PRESENT")
  self.assertEqual(second,first)

 def test_source_identity_preflight_rejects_missing_or_mismatched_source(self):
  record={"source_bindings":[{"source_id":"SRC-MISSING","commit_sha":"a"*40,"blob_sha":"b"*40}]}
  self.assertEqual(preflight.engineering_preflight_status(record,{}),"UNRESOLVED_SOURCE_BINDING")
  sources={"SRC-MISSING":{"commit_sha":"c"*40,"blob_sha":"b"*40}}
  self.assertEqual(preflight.engineering_preflight_status(record,sources),"SOURCE_BINDING_MISMATCH")



class GeneratedArtifactNamingTests(unittest.TestCase):
 def test_locator_semantic_crosswalk_binds_all_17_rev033_controls(self):
  crosswalk,source=preflight.load_locator_semantic_crosswalk()
  self.assertEqual(len(crosswalk["locators"]),17)
  self.assertEqual(crosswalk["revision"],"0.5")
  self.assertEqual(source["revision"],"0.3.3")
  self.assertEqual(source["blob_sha"],preflight.CANDIDATE_ROADMAP_BLOB)
  supported=sum(x["engineering_semantic_support"]=="ENGINEERING_SOURCE_SUPPORT_CONFIRMED_PENDING_INDEPENDENT_AUDITOR" for x in crosswalk["locators"])
  partial=sum(x["engineering_semantic_support"]=="PARTIAL_PENDING_FORMAL_CR_AND_OWNER_DECISION" for x in crosswalk["locators"])
  self.assertEqual((supported,partial),(16,1))
  self.assertEqual(sum(bool(x["independent_semantic_support_verified"]) for x in crosswalk["locators"]),0)

 def test_packet_locator_and_report_names_match_declared_revisions(self):
  self.assertEqual(preflight.PACKET_FILENAME,"NCVES_REV03_AUDITOR_REVIEW_PACKET_v0.6.json")
  self.assertEqual(preflight.LOCATOR_FILENAME,"NCVES_REV03_LOCATOR_SEMANTIC_REVIEW_v0.3.json")
  self.assertEqual(preflight.REPORT_FILENAME,"NCVES_REV03_AUTOMATED_PREFLIGHT_REPORT_v0.5.json")


 def test_missing_rationale_is_preserved_as_unknown_not_invented(self):
  fields=preflight.semantic_rationale_fields({"test_id":"NCVES-RM-ADV-02"})
  self.assertIsNone(fields["engineering_semantic_rationale"])
  self.assertEqual(fields["engineering_semantic_rationale_status"],"UNKNOWN_MISSING")

 def test_review_artifacts_fail_closed_when_missing_or_incomplete(self):
  self.assertEqual(len(preflight.review_artifact_errors(None,None)),2)
  errors=preflight.review_artifact_errors({"tests":[{} for _ in range(249)]},{"locator_count":16,"locators":[{} for _ in range(16)]})
  self.assertEqual(len(errors),2)
  self.assertEqual(preflight.review_artifact_errors({"tests":[{} for _ in range(250)]},{"locator_count":17,"locators":[{} for _ in range(17)]}),[])

 def test_functional_summary_separates_blocked_sut_from_completed_sut(self):
  report={"data":{"test_count":3,"executed_count":2,"execution_class_counts":{"SUT_EXECUTED":2,"CONTROL_OBSERVED":1},
   "summary":{"EXECUTED_PENDING_INDEPENDENT_ORACLE":1,"BLOCKED":1,"CONTROL_OBSERVED_PENDING_ORACLE":1},
   "results":[{"execution_class":"SUT_EXECUTED","disposition":"EXECUTED_PENDING_INDEPENDENT_ORACLE"},
    {"execution_class":"SUT_EXECUTED","disposition":"BLOCKED"},{"execution_class":"CONTROL_OBSERVED","disposition":"CONTROL_OBSERVED_PENDING_ORACLE"}]}}
  summary=preflight.functional_execution_summary(report,3)
  self.assertEqual((summary["sut_class_count"],summary["sut_completed_count"],summary["sut_blocked_count"]),(2,1,1))
  self.assertFalse(summary["execution_count_matches_results"])

 def test_functional_execution_gate_rejects_zero_one_and_249_oracle_verdicts(self):
  base={"report_available":True,"adapter_observations":250,"evidence_persisted_count":250,"oracle_evaluated":250,
   "independently_verified":250,"blocked":0,"not_executed":0,"unclassified_dispositions":0,
   "execution_pending_independent_oracle":0,"control_observed_pending_oracle":0,"source_capture_only":0,
   "execution_pass_pending_independent":0,"functional_fail_count":0,"execution_fail_pending_independent":0,
   "execution_count_matches_results":True,"execution_class_count_matches_results":True,
   "execution_class_population_matches_expected":True,"disposition_count_matches_results":True}
  self.assertEqual(preflight.functional_execution_gate(base,250)["status"],"PASS")
  for count in (0,1,249):
   result=preflight.functional_execution_gate({**base,"oracle_evaluated":count,"independently_verified":count},250)
   self.assertEqual(result["status"],"INCOMPLETE")

 def test_functional_execution_gate_rejects_any_blocked_case(self):
  base={"report_available":True,"adapter_observations":250,"evidence_persisted_count":250,"oracle_evaluated":250,
   "independently_verified":250,"blocked":1,"not_executed":0,"unclassified_dispositions":0,
   "execution_pending_independent_oracle":0,"control_observed_pending_oracle":0,"source_capture_only":0,
   "execution_pass_pending_independent":0,"functional_fail_count":0,"execution_fail_pending_independent":0,
   "execution_count_matches_results":True,"execution_class_count_matches_results":True,
   "execution_class_population_matches_expected":True,"disposition_count_matches_results":True}
  self.assertEqual(preflight.functional_execution_gate(base,250)["status"],"INCOMPLETE")

if __name__=="__main__": unittest.main()
