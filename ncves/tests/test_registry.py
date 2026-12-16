from __future__ import annotations
import copy
import unittest
from pathlib import Path
from ncves.engine.lifecycle import check_finding_transition
from ncves.engine.registry import load_json, validate_registry

FIXTURE=Path(__file__).resolve().parents[1]/"fixtures"/"valid"/"registry.json"

class RegistryVerificationTests(unittest.TestCase):
 def setUp(self): self.registry=load_json(FIXTURE)
 def test_synthetic_registry_passes(self): self.assertEqual(validate_registry(self.registry),[])
 def test_unknown_property_is_rejected(self):
  candidate=copy.deepcopy(self.registry); candidate["records"]["sources"][0]["unexpected"]=True
  self.assertTrue(any(x.startswith("SCHEMA ") for x in validate_registry(candidate)))
 def test_global_duplicate_id_is_rejected(self):
  candidate=copy.deepcopy(self.registry); duplicate=copy.deepcopy(candidate["records"]["requirements"][0])
  candidate["records"]["requirements"].append(duplicate)
  self.assertTrue(any("DUPLICATE_ID" in x for x in validate_registry(candidate)))
 def test_dangling_source_reference_is_rejected(self):
  candidate=copy.deepcopy(self.registry); candidate["records"]["requirements"][0]["source_id"]="SRC-MISSING-001"
  self.assertTrue(any("DANGLING_REFERENCE" in x for x in validate_registry(candidate)))
 def test_prohibited_cycle_is_rejected(self):
  candidate=copy.deepcopy(self.registry); edge=copy.deepcopy(candidate["records"]["dependencies"][0])
  edge.update(id="DEP-SYNTHETIC-002",source_node="REQ-SYNTHETIC-002",target_node="REQ-SYNTHETIC-001")
  candidate["records"]["dependencies"].append(edge); candidate["records"]["requirements"][1]["dependency_refs"]=["DEP-SYNTHETIC-002"]
  self.assertTrue(any("PROHIBITED_CYCLE" in x for x in validate_registry(candidate)))
 def test_permitted_cycle_is_allowed(self):
  candidate=copy.deepcopy(self.registry); candidate["records"]["dependencies"][0]["cycle_policy"]="PERMITTED"
  edge=copy.deepcopy(candidate["records"]["dependencies"][0])
  edge.update(id="DEP-SYNTHETIC-002",source_node="REQ-SYNTHETIC-002",target_node="REQ-SYNTHETIC-001")
  candidate["records"]["dependencies"].append(edge); candidate["records"]["requirements"][1]["dependency_refs"]=["DEP-SYNTHETIC-002"]
  self.assertEqual(validate_registry(candidate),[])
 def test_owner_decision_is_owner_only(self):
  candidate=copy.deepcopy(self.registry); candidate["records"]["decisions"][0].update(status="OWNER_ACCEPTED",decision_actor="ENGINEERING")
  self.assertTrue(any(x.startswith("SCHEMA ") for x in validate_registry(candidate)))
 def test_owner_approved_status_needs_owner_event(self):
  candidate=copy.deepcopy(self.registry); candidate["records"]["requirements"][0]["maturity_status"]="OWNER_APPROVED"
  self.assertTrue(any("OWNER_AUTHORITY" in x for x in validate_registry(candidate)))
 def test_artifact_digest_uses_sha256_width(self):
  candidate=copy.deepcopy(self.registry); candidate["records"]["evidence"][0]["artifact_identity"]["sha256"]="a"*40
  self.assertTrue(any(x.startswith("SCHEMA ") for x in validate_registry(candidate)))
 def test_audit_record_requires_auditor_creator(self):
  candidate=copy.deepcopy(self.registry); candidate["records"]["audits"][0]["created_by"]="ENGINEERING"
  self.assertTrue(any(x.startswith("SCHEMA ") for x in validate_registry(candidate)))

class FindingLifecycleGuardTests(unittest.TestCase):
 def test_engineering_cannot_independently_verify(self):
  allowed,_=check_finding_transition("TESTED","INDEPENDENTLY_VERIFIED","ENGINEERING",["EVD-SYNTHETIC-001"])
  self.assertFalse(allowed)
 def test_auditor_needs_evidence_to_independently_verify(self):
  denied,_=check_finding_transition("TESTED","INDEPENDENTLY_VERIFIED","AUDITOR")
  allowed,_=check_finding_transition("TESTED","INDEPENDENTLY_VERIFIED","AUDITOR",["EVD-SYNTHETIC-001"])
  self.assertFalse(denied); self.assertTrue(allowed)
 def test_only_owner_can_accept(self):
  engineer,_=check_finding_transition("OWNER_DECISION_REQUIRED","OWNER_ACCEPTED","ENGINEERING",["EVD-SYNTHETIC-001"])
  owner,_=check_finding_transition("OWNER_DECISION_REQUIRED","OWNER_ACCEPTED","OWNER",["EVD-SYNTHETIC-001"])
  self.assertFalse(engineer); self.assertTrue(owner)
 def test_forbidden_transition_does_not_mutate_input(self):
  state="NEW"; allowed,_=check_finding_transition(state,"OWNER_ACCEPTED","OWNER",["EVD-SYNTHETIC-001"])
  self.assertFalse(allowed); self.assertEqual(state,"NEW")

if __name__=="__main__": unittest.main()

