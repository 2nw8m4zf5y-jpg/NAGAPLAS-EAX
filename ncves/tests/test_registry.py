from __future__ import annotations
import copy
import unittest
from jsonschema import Draft202012Validator, FormatChecker
from pathlib import Path
from ncves.engine.lifecycle import check_finding_transition
from ncves.engine.registry import load_json, validate_registry
from ncves.engine.test_gate import has_nonempty_suite

FIXTURE=Path(__file__).resolve().parents[1]/"fixtures"/"valid"/"registry.json"

class RegistryVerificationTests(unittest.TestCase):
 def setUp(self): self.registry=load_json(FIXTURE)
 def test_synthetic_registry_passes(self): self.assertEqual(validate_registry(self.registry),[])
 def test_unknown_property_is_rejected(self):
  c=copy.deepcopy(self.registry); c["records"]["sources"][0]["unexpected"]=True
  self.assertTrue(any(x.startswith("SCHEMA ") for x in validate_registry(c)))
 def test_record_id_prefix_must_match_entity_type(self):
  c=copy.deepcopy(self.registry); c["records"]["requirements"][0]["id"]="SRC-WRONG-001"
  self.assertTrue(any(x.startswith("SCHEMA ") for x in validate_registry(c)))
 def test_global_duplicate_id_is_rejected(self):
  c=copy.deepcopy(self.registry); c["records"]["requirements"].append(copy.deepcopy(c["records"]["requirements"][0]))
  self.assertTrue(any("DUPLICATE_ID" in x for x in validate_registry(c)))
 def test_dangling_source_reference_is_rejected(self):
  c=copy.deepcopy(self.registry); c["records"]["requirements"][0]["source_id"]="SRC-MISSING-001"
  self.assertTrue(any("DANGLING_REFERENCE" in x for x in validate_registry(c)))
 def test_source_revision_binding_must_match_exact_source(self):
  c=copy.deepcopy(self.registry); c["records"]["tests"][0]["source_revision_bindings"][0]["revision"]["value"]="synthetic-other-revision"
  self.assertTrue(any("SOURCE_REVISION_MISMATCH" in x for x in validate_registry(c)))
 def test_source_blob_binding_must_match_exact_source(self):
  c=copy.deepcopy(self.registry); c["records"]["evidence"][0]["source_bindings"][0]["blob_identity"]["value"]="synthetic-other-blob"
  self.assertTrue(any("SOURCE_BLOB_MISMATCH" in x for x in validate_registry(c)))
 def test_prohibited_cycle_is_rejected(self):
  c=copy.deepcopy(self.registry); edge=copy.deepcopy(c["records"]["dependencies"][0])
  edge.update(id="DEP-SYNTHETIC-002",source_node="REQ-SYNTHETIC-002",target_node="REQ-SYNTHETIC-001")
  c["records"]["dependencies"].append(edge); c["records"]["requirements"][1]["dependency_refs"]=["DEP-SYNTHETIC-002"]
  self.assertTrue(any("PROHIBITED_CYCLE" in x for x in validate_registry(c)))
 def test_overlapping_cycle_cannot_hide_prohibited_edge(self):
  c=copy.deepcopy(self.registry)
  req3=copy.deepcopy(c["records"]["requirements"][1])
  req3.update(id="REQ-SYNTHETIC-003",exact_source_location={"path":"sample.md","line_start":3,"line_end":3},source_text_reference="SYNTHETIC-EXCERPT-003",dependency_refs=[])
  c["records"]["requirements"].append(req3)
  c["records"]["dependencies"][0]["cycle_policy"]="PERMITTED"
  edges=[
   ("DEP-SYNTHETIC-002","REQ-SYNTHETIC-002","REQ-SYNTHETIC-003","PERMITTED"),
   ("DEP-SYNTHETIC-003","REQ-SYNTHETIC-003","REQ-SYNTHETIC-001","PERMITTED"),
   ("DEP-SYNTHETIC-004","REQ-SYNTHETIC-001","REQ-SYNTHETIC-003","PROHIBITED")
  ]
  for did,source,target,policy in edges:
   edge=copy.deepcopy(c["records"]["dependencies"][0])
   edge.update(id=did,source_node=source,target_node=target,cycle_policy=policy)
   c["records"]["dependencies"].append(edge)
  self.assertTrue(any("PROHIBITED_CYCLE" in x and "DEP-SYNTHETIC-004" in x for x in validate_registry(c)))
 def test_mixed_permitted_and_prohibited_cycle_is_rejected(self):
  c=copy.deepcopy(self.registry); c["records"]["dependencies"][0]["cycle_policy"]="PERMITTED"
  edge=copy.deepcopy(c["records"]["dependencies"][0])
  edge.update(id="DEP-SYNTHETIC-002",source_node="REQ-SYNTHETIC-002",target_node="REQ-SYNTHETIC-001",cycle_policy="PROHIBITED")
  c["records"]["dependencies"].append(edge); c["records"]["requirements"][1]["dependency_refs"]=["DEP-SYNTHETIC-002"]
  self.assertTrue(any("PROHIBITED_CYCLE" in x for x in validate_registry(c)))
 def test_permitted_cycle_is_allowed(self):
  c=copy.deepcopy(self.registry); c["records"]["dependencies"][0]["cycle_policy"]="PERMITTED"
  edge=copy.deepcopy(c["records"]["dependencies"][0])
  edge.update(id="DEP-SYNTHETIC-002",source_node="REQ-SYNTHETIC-002",target_node="REQ-SYNTHETIC-001")
  c["records"]["dependencies"].append(edge); c["records"]["requirements"][1]["dependency_refs"]=["DEP-SYNTHETIC-002"]
  self.assertEqual(validate_registry(c),[])
 def test_justified_cycle_is_allowed(self):
  c=copy.deepcopy(self.registry); e1=c["records"]["dependencies"][0]
  evidence=c["records"]["evidence"][0]
  evidence.update(maturity_status="SUPPORTED_BY_EVIDENCE",execution_status="PASS",freshness_status="CURRENT")
  justification={"rationale":"This bounded synthetic cycle is required to represent mutually constrained test fixtures.",
                 "scope":"Synthetic bootstrap fixture only","consequence":"Rejecting this cycle would remove a deliberately cyclic test model.",
                 "evidence_refs":["EVD-SYNTHETIC-001"]}
  e1.update(cycle_policy="JUSTIFICATION_REQUIRED",cycle_justification=justification)
  e2=copy.deepcopy(e1); e2.update(id="DEP-SYNTHETIC-002",source_node="REQ-SYNTHETIC-002",target_node="REQ-SYNTHETIC-001")
  c["records"]["dependencies"].append(e2); c["records"]["requirements"][1]["dependency_refs"]=["DEP-SYNTHETIC-002"]
  self.assertEqual(validate_registry(c),[])
 def test_empty_suite_is_not_success(self): self.assertFalse(has_nonempty_suite(0)); self.assertTrue(has_nonempty_suite(1))
 def test_exact_source_path_binding_is_required(self):
  c=copy.deepcopy(self.registry); c["records"]["requirements"][0]["exact_source_location"]["path"]="different.md"
  self.assertTrue(any("SOURCE_LOCATION_MISMATCH" in x for x in validate_registry(c)))
 def test_artifact_integrity_digest_must_match_artifact(self):
  c=copy.deepcopy(self.registry); c["records"]["evidence"][0]["integrity_digest"]="b"*64
  self.assertTrue(any("ARTIFACT_DIGEST_METADATA_MISMATCH" in x for x in validate_registry(c)))
 def test_cycle_justification_is_required_when_policy_demands_it(self):
  c=copy.deepcopy(self.registry); first=c["records"]["dependencies"][0]
  first["cycle_policy"]="JUSTIFICATION_REQUIRED"
  edge=copy.deepcopy(first); edge.update(id="DEP-SYNTHETIC-002",source_node="REQ-SYNTHETIC-002",target_node="REQ-SYNTHETIC-001",cycle_justification="Sufficient synthetic justification.")
  c["records"]["dependencies"].append(edge); c["records"]["requirements"][1]["dependency_refs"]=["DEP-SYNTHETIC-002"]
  self.assertTrue(any("UNJUSTIFIED_CYCLE" in x for x in validate_registry(c)))
 def test_owner_decision_is_owner_only(self):
  c=copy.deepcopy(self.registry); c["records"]["decisions"][0].update(status="OWNER_ACCEPTED",decision_actor="ENGINEERING")
  self.assertTrue(any(x.startswith("SCHEMA ") for x in validate_registry(c)))
 def test_owner_decision_status_requires_owner_event(self):
  c=copy.deepcopy(self.registry); c["records"]["findings"][0]["owner_decision_status"]="OWNER_ACCEPTED"
  self.assertTrue(any("OWNER_AUTHORITY" in x for x in validate_registry(c)))
 def test_owner_approved_status_needs_owner_event(self):
  c=copy.deepcopy(self.registry); c["records"]["requirements"][0]["maturity_status"]="OWNER_APPROVED"
  self.assertTrue(any("OWNER_AUTHORITY" in x for x in validate_registry(c)))
 def test_verified_status_needs_verification_evidence_event(self):
  c=copy.deepcopy(self.registry); c["records"]["requirements"][0]["maturity_status"]="VERIFIED"
  self.assertTrue(any("VERIFICATION_AUTHORITY" in x for x in validate_registry(c)))
 def test_independent_status_needs_auditor_evidence_event(self):
  c=copy.deepcopy(self.registry); c["records"]["findings"][0]["maturity_status"]="INDEPENDENTLY_VERIFIED"
  self.assertTrue(any("AUDITOR_AUTHORITY" in x for x in validate_registry(c)))
 def test_artifact_digest_uses_sha256_width(self):
  c=copy.deepcopy(self.registry); c["records"]["evidence"][0]["artifact_identity"]["sha256"]="a"*40
  self.assertTrue(any(x.startswith("SCHEMA ") for x in validate_registry(c)))

 def test_audit_record_requires_auditor_creator(self):
  c=copy.deepcopy(self.registry); c["records"]["audits"][0]["created_by"]="ENGINEERING"
  self.assertTrue(any(x.startswith("SCHEMA ") for x in validate_registry(c)))

class FindingLifecycleGuardTests(unittest.TestCase):
 def test_engineering_cannot_independently_verify(self):
  allowed,_=check_finding_transition("TESTED","INDEPENDENTLY_VERIFIED","ENGINEERING",["EVD-SYNTHETIC-001"])
  self.assertFalse(allowed)
 def test_auditor_needs_evidence_to_independently_verify(self):
  denied,_=check_finding_transition("TESTED","INDEPENDENTLY_VERIFIED","AUDITOR")
  allowed,_=check_finding_transition("TESTED","INDEPENDENTLY_VERIFIED","AUDITOR",["EVD-SYNTHETIC-001"],actor_identity={"provider":"test"},authority_resolver=lambda *args: True)
  self.assertFalse(denied); self.assertTrue(allowed)
 def test_only_owner_can_accept(self):
  engineer,_=check_finding_transition("OWNER_DECISION_REQUIRED","OWNER_ACCEPTED","ENGINEERING",["EVD-SYNTHETIC-001"])
  owner,_=check_finding_transition("OWNER_DECISION_REQUIRED","OWNER_ACCEPTED","OWNER",["EVD-SYNTHETIC-001"],actor_identity={"provider":"test"},authority_resolver=lambda *args: True)
  self.assertFalse(engineer); self.assertTrue(owner)
 def test_forbidden_transition_does_not_mutate_input(self):
  state="NEW"; allowed,_=check_finding_transition(state,"OWNER_ACCEPTED","OWNER",["EVD-SYNTHETIC-001"])
  self.assertFalse(allowed); self.assertEqual(state,"NEW")

 def test_bootstrap_requirements_register_is_valid(self):
  root=Path(__file__).resolve().parents[1]
  document=load_json(root/"architecture"/"NCVES_BOOTSTRAP_REQUIREMENTS_v0.1.json")
  schema=load_json(root/"schemas"/"bootstrap-requirements.schema.json")
  Draft202012Validator.check_schema(schema)
  errors=list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(document))
  self.assertEqual(errors,[])
 def test_test_catalog_is_valid_and_traceable(self):
  root=Path(__file__).resolve().parents[1]
  requirements=load_json(root/"architecture"/"NCVES_BOOTSTRAP_REQUIREMENTS_v0.1.json")
  catalog=load_json(root/"tests"/"TEST_CATALOG_v0.1.json")
  schema=load_json(root/"schemas"/"test-catalog.schema.json")
  Draft202012Validator.check_schema(schema)
  errors=list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(catalog))
  self.assertEqual(errors,[])
  requirement_ids={item["id"] for item in requirements["requirements"]}
  test_ids=[item["test_id"] for item in catalog["tests"]]
  test_methods=[item["test_method"] for item in catalog["tests"]]
  self.assertEqual(len(test_ids),len(set(test_ids)))
  self.assertEqual(len({item["test_method"] for item in catalog["tests"]}),len(catalog["tests"]))
  for item in catalog["tests"]:
   self.assertTrue(set(item["requirement_refs"]).issubset(requirement_ids),item["test_id"])
   self.assertEqual(item["source_revision_binding"],"CI_HEAD_SHA")
   self.assertEqual(item["specification_status"],"SPECIFIED")
   self.assertTrue(item["preconditions"] and item["procedure"] and item["evidence_requirements"])
  def flatten(suite):
   for case in suite:
    if isinstance(case,unittest.TestSuite): yield from flatten(case)
    else: yield case._testMethodName
  discovered=set(flatten(unittest.defaultTestLoader.discover(str(root/"tests"),pattern="test*.py")))
  self.assertEqual(set(test_methods),discovered)
 def test_fixture_contains_only_synthetic_sources(self):
  registry=load_json(FIXTURE)
  for source in registry["records"]["sources"]:
   self.assertEqual(source["source_status"],"SYNTHETIC_FIXTURE")
   self.assertEqual(source["provenance"]["kind"],"SYNTHETIC_FIXTURE")
 
 def test_workflow_is_research_only_and_read_only(self):
  root=Path(__file__).resolve().parents[2]
  workflow=(root/".github"/"workflows"/"ncves-bootstrap.yml").read_text(encoding="utf-8")
  self.assertIn("permissions:\n  contents: read",workflow)
  self.assertRegex(workflow,r"uses: actions/checkout@[0-9a-f]{40}")
  self.assertRegex(workflow,r"uses: actions/setup-python@[0-9a-f]{40}")
  self.assertIn("research/ncves-bootstrap",workflow)
  self.assertNotIn("contents: write",workflow)
  self.assertNotIn("pull_request_target",workflow)
  self.assertNotIn("workflow_dispatch",workflow)
  self.assertNotIn("secrets.",workflow)


 def test_test_method_definitions_are_unique(self):
  import ast
  duplicates=[]
  for path in Path(__file__).resolve().parent.glob("test*.py"):
   tree=ast.parse(path.read_text(encoding="utf-8"))
   for node in ast.walk(tree):
    if isinstance(node,ast.ClassDef):
     names=[item.name for item in node.body if isinstance(item,(ast.FunctionDef,ast.AsyncFunctionDef)) and item.name.startswith("test_")]
     duplicates.extend(f"{path.name}:{name}" for name in set(names) if names.count(name)>1)
  self.assertEqual(duplicates,[])

if __name__=="__main__": unittest.main()



