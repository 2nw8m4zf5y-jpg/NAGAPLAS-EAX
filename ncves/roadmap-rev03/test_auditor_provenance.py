import hashlib
import unittest

from auditor_provenance import (
    SCHEMA_REVISION, COUNTER_KEYS, validate_auditor_records,
)

AUTH = "Independent Auditor for independent verification; Engineering Assistant is specification author only."
TESTS = [
    {"test_id": "CASE-001", "oracle_author": AUTH, "independent_oracle_required": True},
    {"test_id": "CASE-002", "oracle_author": "Engineering", "independent_oracle_required": False},
]
CONTEXT = dict(
    expected_register_blob_sha="regsha",
    expected_source_commit_sha="commitsha",
    expected_manifest_revision="2.28",
    expected_manifest_blob_sha="manifestsha",
)
ARTIFACT = b"immutable auditor attestation bytes"

def valid_record(**changes):
    record = {
        "record_id": "AUD-REC-001", "test_id": "CASE-001",
        "register_blob_sha": "regsha", "source_commit_sha": "commitsha",
        "manifest_revision": "2.28", "manifest_blob_sha": "manifestsha",
        "schema_revision": SCHEMA_REVISION, "artifact_locator": "auditor://AUD-REC-001",
        "artifact_sha256": hashlib.sha256(ARTIFACT).hexdigest(),
        "signer_key_id": "externally-provisioned-key-1", "signature": "detached-signature",
        "payload": {"test_id": "CASE-001", "lifecycle": {
            "authored": True, "executed": True, "verified": True,
            "verdict_issued": True, "independently_accepted": True,
        }},
    }
    for key, value in changes.items():
        record[key] = value
    return record

def verify_signature(_record):
    return True  # Explicit test double; production never installs this callback.

def run_validation(records, verifier=verify_signature, artifacts=None):
    return validate_auditor_records(
        TESTS, records, **CONTEXT,
        artifact_bytes_by_locator=({"auditor://AUD-REC-001": ARTIFACT} if artifacts is None else artifacts),
        trust_verifier=verifier,
    )

class AuditorProvenanceTests(unittest.TestCase):
    def assert_rejected_zero(self, records, **kwargs):
        result = run_validation(records, **kwargs)
        self.assertEqual(result["auditor_trust_model_status"], "REJECTED_FAIL_CLOSED")
        for key in COUNTER_KEYS:
            self.assertEqual(result[key], 0)
        self.assertEqual(result["owner_acceptance_count"], 0)
        self.assertTrue(result["auditor_evidence_errors"])
        return result

    def test_01_forged_engineering_role_and_booleans(self):
        record = valid_record(payload={"test_id":"CASE-001","author_role":"Independent Auditor","lifecycle":{
            "authored":True,"executed":True,"verified":True,"verdict_issued":True,"independently_accepted":True}})
        self.assert_rejected_zero([record])

    def test_02_unregistered_case_id(self):
        self.assert_rejected_zero([valid_record(test_id="CASE-999", payload={"test_id":"CASE-999","lifecycle":valid_record()["payload"]["lifecycle"]})])

    def test_03_case_not_assigned_to_auditor(self):
        self.assert_rejected_zero([valid_record(test_id="CASE-002", payload={"test_id":"CASE-002","lifecycle":valid_record()["payload"]["lifecycle"]})])

    def test_04_nested_test_id_override(self):
        self.assert_rejected_zero([valid_record(payload={"test_id":"CASE-002","lifecycle":valid_record()["payload"]["lifecycle"]})])

    def test_05_duplicate_identical_record(self):
        self.assert_rejected_zero([valid_record(), valid_record(record_id="AUD-REC-002")])

    def test_06_duplicate_conflicting_records(self):
        other=valid_record(record_id="AUD-REC-002")
        other["payload"]["lifecycle"]["executed"]=False
        self.assert_rejected_zero([valid_record(), other])

    def test_07_missing_auditor_artifact(self):
        self.assert_rejected_zero([valid_record()], artifacts={})

    def test_08_fabricated_or_mismatched_digest(self):
        self.assert_rejected_zero([valid_record(artifact_sha256="0"*64)])

    def test_09_source_commit_mismatch(self):
        self.assert_rejected_zero([valid_record(source_commit_sha="other")])

    def test_10_manifest_identity_mismatch(self):
        self.assert_rejected_zero([valid_record(manifest_revision="2.27")])

    def test_11_frozen_register_blob_mismatch(self):
        self.assert_rejected_zero([valid_record(register_blob_sha="other")])

    def test_12_invalid_signature_or_unavailable_root(self):
        self.assert_rejected_zero([valid_record()], verifier=lambda _r: False)
        result=run_validation([valid_record()], verifier=None)
        self.assertTrue(all(result[k] == 0 for k in COUNTER_KEYS))

    def test_13_unsigned_or_unauthorized_record(self):
        self.assert_rejected_zero([valid_record()], verifier=lambda _r: False)

    def test_14_acceptance_without_valid_verdict(self):
        record=valid_record()
        record["payload"]["lifecycle"]["verdict_issued"]=False
        self.assert_rejected_zero([record])

    def test_15_owner_acceptance_forged(self):
        record=valid_record()
        record["payload"]["owner_accepted"]=True
        self.assert_rejected_zero([record])

    def test_16_valid_record_counts_exactly_one_case(self):
        result=run_validation([valid_record()])
        self.assertEqual(result["auditor_trust_model_status"], "VERIFIED_EXTERNAL_ATTESTATION")
        self.assertEqual(result["independent_oracle_authored_count"],1)
        self.assertEqual(result["independent_oracle_executed_count"],1)
        self.assertEqual(result["independent_oracle_verified_count"],1)
        self.assertEqual(result["independent_verdicts_issued_count"],1)
        self.assertEqual(result["independently_accepted_count"],1)
        self.assertEqual(result["owner_acceptance_count"],0)

    def test_17_supersession_is_not_supported_and_duplicates_fail(self):
        self.assert_rejected_zero([valid_record(), valid_record(record_id="AUD-REC-003")])

if __name__ == "__main__":
    unittest.main()
