import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from ncgs_delegation_interval_oracle import (
    delegation_time_status,
    validate_delegation_interval,
)


ROOT = Path(__file__).resolve().parents[2]
SOURCE_SCHEMA = ROOT / "docs" / "ncgs" / "source" / "schemas" / "delegation-record.schema.json"


def base_delegation():
    return {
        "delegation_id": "DEL-001",
        "principal_actor_id": "owner-001",
        "delegate_actor_id": "delegate-001",
        "scope": [{
            "contract_id": "NAGAPLAS-CGF-001",
            "requirement_ids": ["NCGS-AC-020"]
        }],
        "capabilities": ["ANALYZE"],
        "constraints": [],
        "issued_at": "2026-12-14T09:00:00Z",
        "valid_from": "2026-12-14T10:00:00Z",
        "expires_at": "2026-12-14T11:00:00Z",
        "issued_by": "owner-001",
        "approval_record_ref": "APR-001",
        "signature": {
            "algorithm": "Ed25519",
            "key_id": "key-001",
            "value": "candidate-signature"
        }
    }


def schema_errors(schema, instance):
    return list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(instance))


class DelegationIntervalOracleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source_schema = json.loads(SOURCE_SCHEMA.read_text(encoding="utf-8"))

    def test_current_schema_accepts_inverted_validity_interval(self):
        record = base_delegation()
        record["valid_from"] = "2026-12-14T12:00:00Z"
        record["expires_at"] = "2026-12-14T11:00:00Z"
        self.assertEqual(schema_errors(self.source_schema, record), [])

    def test_oracle_rejects_inverted_validity_interval(self):
        record = base_delegation()
        record["valid_from"] = "2026-12-14T12:00:00Z"
        record["expires_at"] = "2026-12-14T11:00:00Z"
        self.assertIn("EMPTY_OR_REVERSED_VALIDITY_INTERVAL",
                      validate_delegation_interval(record))

    def test_oracle_rejects_zero_duration_validity_interval(self):
        record = base_delegation()
        record["expires_at"] = record["valid_from"]
        self.assertIn("EMPTY_OR_REVERSED_VALIDITY_INTERVAL",
                      validate_delegation_interval(record))

    def test_oracle_accepts_positive_validity_interval(self):
        self.assertEqual(validate_delegation_interval(base_delegation()), ())

    def test_time_window_is_inclusive_at_valid_from(self):
        record = base_delegation()
        status, errors = delegation_time_status(record, "2026-12-14T10:00:00Z")
        self.assertEqual((status, errors), ("WITHIN_VALIDITY_WINDOW", ()))

    def test_time_window_rejects_instant_before_valid_from(self):
        record = base_delegation()
        status, errors = delegation_time_status(record, "2026-12-14T09:59:59Z")
        self.assertEqual((status, errors), ("NOT_YET_VALID", ()))

    def test_time_window_expires_at_exclusive_endpoint(self):
        record = base_delegation()
        status, errors = delegation_time_status(record, "2026-12-14T11:00:00Z")
        self.assertEqual((status, errors), ("EXPIRED", ()))

    def test_time_window_accepts_instant_immediately_before_expiry(self):
        record = base_delegation()
        status, errors = delegation_time_status(record, "2026-12-14T10:59:59Z")
        self.assertEqual((status, errors), ("WITHIN_VALIDITY_WINDOW", ()))

    def test_oracle_rejects_naive_timestamp(self):
        record = base_delegation()
        record["valid_from"] = "2026-12-14T10:00:00"
        self.assertTrue(validate_delegation_interval(record))

    def test_oracle_rejects_missing_expiry(self):
        record = base_delegation()
        record.pop("expires_at")
        self.assertTrue(validate_delegation_interval(record))

    def test_time_window_fails_closed_for_invalid_interval(self):
        record = base_delegation()
        record["expires_at"] = record["valid_from"]
        status, errors = delegation_time_status(record, "2026-12-14T10:30:00Z")
        self.assertEqual(status, "INVALID_INTERVAL")
        self.assertIn("EMPTY_OR_REVERSED_VALIDITY_INTERVAL", errors)


if __name__ == "__main__":
    unittest.main(verbosity=2)
