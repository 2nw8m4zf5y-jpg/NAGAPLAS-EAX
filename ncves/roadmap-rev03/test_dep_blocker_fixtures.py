import json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ROADMAP=Path(__file__).resolve().parent
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
if str(ROADMAP) not in sys.path:sys.path.insert(0,str(ROADMAP))
import functional_runner as runner
from materialize_dep_blocker_fixtures import build_fixtures

class DependencyOwnerDecisionFixtureTests(unittest.TestCase):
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
