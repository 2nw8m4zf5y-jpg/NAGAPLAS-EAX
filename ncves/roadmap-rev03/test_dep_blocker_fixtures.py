import json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ROADMAP=Path(__file__).resolve().parent
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
if str(ROADMAP) not in sys.path:sys.path.insert(0,str(ROADMAP))
import functional_runner as runner
from materialize_dep_blocker_fixtures import build_fixtures
from adapters.dep01 import observe_dep01
from dep01_independent_oracle import evaluate_dep01_graph, verify_dep01

class DependencyOwnerDecisionFixtureTests(unittest.TestCase):
 def test_dep01_pairwise_reachability_verifies_sut_scc_but_blocks_unauthenticated_authority(self):
  register=json.loads((ROADMAP/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
  record=next(x for x in register["tests"] if x["test_id"]=="NCVES-RM-DEP-01")
  fixture=json.loads((ROADMAP/Path(record["fixture"])).read_text(encoding="utf-8"))
  graph=evaluate_dep01_graph(fixture["payload"])
  sut=observe_dep01(record,fixture)
  oracle=verify_dep01(record,fixture,sut)
  self.assertEqual(graph["verdict"],"PASS")
  self.assertEqual(oracle["decision"],"BLOCKED")
  self.assertEqual(oracle["graph_verdict"],"PASS")
  self.assertTrue(oracle["owner_decision_content_verified"])
  self.assertFalse(oracle["owner_authority_authenticated"])
  self.assertEqual(oracle["authority_gaps"],["OWNER_AUTHORITY_NOT_AUTHENTICATED"])
  self.assertEqual(graph["actual_scc"],[["A","B"]])
  self.assertEqual(sut["sut_outputs"]["strongly_connected_components"],oracle["independent_scc"])
  self.assertEqual(sut.get("case_decision"),None)
  self.assertEqual(sut["adapter_assessment"]["adapter_derived"]["original_edge_preservation_status"],"SUT_RETURNED_FULL_CYCLIC_EDGE_RECORDS")
  self.assertTrue(oracle["original_edges_verified"])
  self.assertTrue(oracle["observed_edge_ids_verified"])
  self.assertEqual(sut["sut_outputs"]["original_edge_records"],fixture["payload"]["edges"])
  optional=json.loads(json.dumps(fixture["payload"]))
  optional["edges"].append({"relation_id":"OPTIONAL-C-D","source":{"node_id":"C"},"target":{"node_id":"D"},"relation_type":"INFORMS","dependency_class":"OPTIONAL_RELATIONSHIP","strict_prerequisite":False})
  optional_result=evaluate_dep01_graph(optional)
  self.assertEqual(optional_result["verdict"],"PASS")
  self.assertEqual(optional_result["actual_scc"],[["A","B"]])
  missing_reverse=json.loads(json.dumps(fixture["payload"]))
  missing_reverse["edges"].pop()
  self.assertEqual(evaluate_dep01_graph(missing_reverse)["verdict"],"FAIL")
  weakened=json.loads(json.dumps(fixture["payload"]))
  weakened["edges"][1]["strict_prerequisite"]=False
  self.assertEqual(evaluate_dep01_graph(weakened)["verdict"],"FAIL")
  relabelled=json.loads(json.dumps(fixture["payload"]))
  relabelled["edges"][1]["relation_type"]="INFORMS"
  self.assertEqual(evaluate_dep01_graph(relabelled)["verdict"],"FAIL")
 def test_materializes_exact_owner_decision_evidence_without_claiming_execution(self):
  with tempfile.TemporaryDirectory() as directory:
   fixture_root=Path(directory)/"fixtures"
   paths=build_fixtures(ROOT,fixture_root)
   self.assertEqual(len(paths),2)
   register=json.loads((ROADMAP/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
   records={x["test_id"]:x for x in register["tests"]}
   for tid,decision_id in (("NCVES-RM-DEP-02","NCVES-DEP02-OWNER-DECISION-001"),("NCVES-RM-DEP-03","NCVES-DEP03-OWNER-DECISION-001")):
    fixture=json.loads((fixture_root/Path(records[tid]["fixture"])).read_text(encoding="utf-8"))
    runner.validate_fixture(records[tid],fixture)
    self.assertEqual(fixture["payload"]["owner_decision_id"],decision_id)
    self.assertEqual(fixture["expected_observation"]["owner_decision_status"],"ACCEPTED")
    self.assertEqual(fixture["expected_observation"]["execution_status"],"NOT EXECUTED")
    self.assertEqual(fixture["expected_observation"]["functional_verdict"],"NOT_ISSUED")
    self.assertFalse(fixture["payload"]["production_dependency_assertion"])
    self.assertEqual(fixture["payload"]["independent_verification"],"PENDING_INDEPENDENT_AUDITOR")

if __name__=="__main__":unittest.main()
