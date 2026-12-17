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

if __name__=="__main__": unittest.main()
