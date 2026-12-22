from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ncves.uits.build_l4_test_identity_candidate import build_candidate
from ncves.uits.core import validate_bundle

ROOT = Path(__file__).resolve().parents[2]


class Level4IdentityCandidateTests(unittest.TestCase):
    def test_all_250_frozen_cases_receive_unique_test_namespace_ids(self):
        register = ROOT / "roadmap-rev03" / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
        before = register.read_bytes()
        with tempfile.TemporaryDirectory(prefix="ncves-uits-id-candidate-test-") as directory:
            output = Path(directory) / "l4-250-identities.json"
            summary = build_candidate(ROOT.parents[1], output)
            bundle = json.loads(output.read_text(encoding="utf-8"))
            records = bundle["records"]

            self.assertEqual(summary["status"], "PASS")
            self.assertEqual(summary["case_count"], 250)
            self.assertEqual(len(records["native_identities"]), 250)
            self.assertEqual(len(records["uits_identities"]), 250)
            self.assertEqual(len(records["mappings"]), 250)
            self.assertEqual(len(records["relationships"]), 250)
            self.assertEqual(len(records["events"]), 1000)
            self.assertEqual(len({x["native_id"] for x in records["native_identities"]}), 250)
            self.assertEqual(len({x["uits_id"] for x in records["uits_identities"]}), 250)
            self.assertTrue(all(x["uits_id"].startswith("UITS-TEST-") for x in records["uits_identities"]))
            self.assertTrue(all(x["allocation_mode"] == "TEST" for x in records["uits_identities"]))
            self.assertTrue(all(x["mapping_status"] == "NOT_REVIEWED" for x in records["mappings"]))
            self.assertTrue(all(x["review"]["auto_promoted"] is False for x in records["mappings"]))
            self.assertEqual(validate_bundle(bundle), [])
            self.assertTrue(output.with_suffix(output.suffix + ".sha256").is_file())
        self.assertEqual(register.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
