"""Exercise the Level-4 authority boundary against all 250 frozen cases."""
from __future__ import annotations

import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from auditor_provenance import (
    COUNTER_KEYS,
    EXPECTED_ORACLE_AUTHOR,
    lifecycle_from_environment,
)

REGISTER_PATH = Path(__file__).resolve().parent / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"


class Level4All250AuthorityGateTests(unittest.TestCase):
    def test_all_250_frozen_cases_require_independent_auditor_and_fail_closed_without_trust(self):
        register = json.loads(REGISTER_PATH.read_text(encoding="utf-8"))
        cases = register["tests"]

        self.assertEqual(len(cases), 250)
        self.assertEqual(len({case["test_id"] for case in cases}), 250)
        self.assertTrue(all(case.get("independent_oracle_required") is True for case in cases))
        self.assertTrue(all(case.get("oracle_author") == EXPECTED_ORACLE_AUTHOR for case in cases))

        # This is an Engineering-side negative control. It deliberately supplies
        # no production trust root or registry and must never manufacture Auditor
        # events, semantic verdicts, or acceptance for any of the 250 cases.
        with patch.dict(
            os.environ,
            {
                "NCVES_AUDITOR_TRUST_ROOT_JSON": "",
                "NCVES_AUDITOR_TRUST_ROOT_SHA256": "",
                "NCVES_AUDITOR_EVIDENCE_REGISTRY_PATH": "",
            },
            clear=False,
        ):
            result = lifecycle_from_environment(
                cases,
                Path(__file__).resolve().parents[2],
                source_commit_sha="a" * 40,
                manifest_revision="3.0",
                manifest_blob_sha="b" * 40,
                register_blob_sha="d741c5604ab8c32c03fa821eda8a22b6624bafe9",
            )

        self.assertEqual(
            result["cases_assigned_to_auditor_oracle_authority_count"], 250
        )
        self.assertEqual(result["auditor_trust_model_status"], "UNAVAILABLE_FAIL_CLOSED")
        self.assertIn("protected Auditor trust root is not provisioned", result["auditor_evidence_errors"])
        for key in COUNTER_KEYS:
            self.assertEqual(result[key], 0, key)
        self.assertEqual(result["owner_acceptance_count"], 0)
        self.assertEqual(result["auditor_evidence_record_count"], 0)


if __name__ == "__main__":
    unittest.main()
