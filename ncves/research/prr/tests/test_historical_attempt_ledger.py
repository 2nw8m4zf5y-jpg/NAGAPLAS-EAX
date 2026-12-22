from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from ncves.uits.core import native_identity_ref
from ncves.research.prr.core import build_uits_identity

ROOT = Path(__file__).resolve().parents[1]


class HistoricalAttemptLedgerTests(unittest.TestCase):
    def test_schema_and_source_pinned_import(self):
        schema = json.loads((ROOT / "PRR_HISTORICAL_ATTEMPT_SCHEMA.json").read_text(encoding="utf-8"))
        ledger = json.loads((ROOT / "PRR_HISTORICAL_ATTEMPT_LEDGER.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER).validate(ledger)

        self.assertEqual(ledger["ledger_id"], build_uits_identity(
            "HISTORICAL_ATTEMPT_LEDGER", "NCVES-PRR-HISTORY-001"
        )["native_identity_ref"])
        ids = []
        for record in ledger["records"]:
            self.assertEqual(record["attempt_id"], record["identity"]["native_identity_ref"])
            self.assertEqual(record["attempt_id"], native_identity_ref(record["identity"]))
            self.assertEqual(record["identity"]["registration_status"], "PENDING_UITS_NAMESPACE_APPROVAL")
            ids.append(record["attempt_id"])
            source = record["source_ref"]
            self.assertRegex(source["commit_sha"], r"^[0-9a-f]{40}$")
            self.assertRegex(source["blob_sha"], r"^[0-9a-f]{40}$")
            self.assertTrue(source["path"])
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(ledger["import_summary"]["records_imported"], len(ledger["records"]))
        self.assertEqual(ledger["import_summary"]["hypotheses_created"], 0)
        self.assertEqual(ledger["import_summary"]["experiments_created"], 0)
        self.assertEqual(ledger["import_summary"]["independent_verdicts"], 0)


if __name__ == "__main__":
    unittest.main()
