import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ROADMAP=Path(__file__).resolve().parent
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
if str(ROADMAP) not in sys.path:sys.path.insert(0,str(ROADMAP))
import functional_runner as runner
from materialize_dep_blocker_fixtures import build_fixtures

class DependencyOwnerBlockerFixtureTests(unittest.TestCase):
 def test_materializes_only_source_proven_blocker_fixtures(self):
  with tempfile.TemporaryDirectory() as directory:
   fixture_root=Path(directory)/"fixtures"
   paths=build_fixtures(ROOT,fixture_root)
   self.assertEqual(len(paths),2)
   register=json.loads((ROADMAP/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
   manifest=json.loads((ROADMAP/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v0.4.json").read_text(encoding="utf-8"))
   bound={x["test_id"] for x in manifest["bindings"]}
   for tid in ("NCVES-RM-DEP-02","NCVES-RM-DEP-03"):
    record=next(x for x in register["tests"] if x["test_id"]==tid)
    fixture=json.loads((fixture_root/Path(record["fixture"])).read_text(encoding="utf-8"))
    runner.validate_fixture(record,fixture)
    self.assertEqual(fixture["expected_observation"]["execution_status"],"BLOCKED")
    self.assertEqual(fixture["payload"]["matching_owner_decision_ids"],[])
    self.assertFalse(fixture["payload"]["synthetic_edges_created"])
    self.assertNotIn(tid,bound)
    result=runner.execute_case(record,fixture_root,None,Path(directory)/"evidence")
    self.assertEqual(result["functional_execution"],"NOT EXECUTED")
    self.assertEqual(result["disposition"],"BLOCKED")
    self.assertIn("adapter",result["reason"])

if __name__=="__main__":unittest.main()
