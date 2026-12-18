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

   binding={"adapter":{"module":"adapters.ncgs_review","callable":"observe_adversarial_locator"},"oracle":None}
   result=runner.execute_case(adv,fixture_root,binding,Path(directory)/"evidence")
   self.assertEqual(result["functional_execution"],"EXECUTED")
   self.assertEqual(result["disposition"],"EXECUTED_PENDING_INDEPENDENT_ORACLE")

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


if __name__=="__main__":
 unittest.main()
