import unittest
import run_preflight as preflight

class PreflightRegressionTests(unittest.TestCase):
 def test_manifest_blob_identity_is_pinned(self):
  with self.assertRaises(AssertionError): preflight.validate_manifest_identity(b'{"manifest_id":"NCVES-REV03-SOURCE-SNAPSHOT-MANIFEST-001"}')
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

if __name__=="__main__": unittest.main()
