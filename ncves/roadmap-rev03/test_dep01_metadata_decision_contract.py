import json,sys,unittest
from pathlib import Path
ROADMAP=Path(__file__).resolve().parent
REPO=ROADMAP.parents[1]
if str(REPO) not in sys.path:sys.path.insert(0,str(REPO))
if str(ROADMAP) not in sys.path:sys.path.insert(0,str(ROADMAP))
from adapters.dep01 import observe_dep01

class DependencyMetadataDecisionSeparationTests(unittest.TestCase):
 def test_metadata_schema_pass_does_not_promote_blocked_cycle(self):
  register=json.loads((ROADMAP/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_text(encoding="utf-8"))
  record=next(x for x in register["tests"] if x["test_id"]=="NCVES-RM-DEP-01")
  fixture=json.loads((ROADMAP/Path(record["fixture"])).read_text(encoding="utf-8"))
  observation=observe_dep01(record,fixture)
  self.assertEqual(observation["metadata_validation"]["decision"],"PASS")
  self.assertEqual(observation["metadata_validation"]["schema_status"],"PASS")
  self.assertEqual(observation["case_decision"],"BLOCKED")
  self.assertTrue(observation["original_edges_preserved"])
  self.assertFalse(observation["edge_deletion_permitted"])
  self.assertFalse(observation["edge_relabeling_permitted"])

if __name__=="__main__":unittest.main()
