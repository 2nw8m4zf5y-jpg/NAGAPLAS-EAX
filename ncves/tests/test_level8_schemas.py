from __future__ import annotations

import copy
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from ncves.level8.validate_schemas import (
    BUNDLE_SCHEMA_MAP,
    load_json,
    load_schemas,
    validate_all,
    validate_instance,
    validate_bundle,
)

ROOT = Path(__file__).resolve().parents[1] / "level8"
BUNDLE = load_json(ROOT / "fixtures" / "valid_bundle.json")
CANONICAL = load_json(Path(__file__).resolve().parents[1] / "fixtures" / "valid" / "registry.json")


class Level8SchemaDefinitionTests(unittest.TestCase):
    def test_all_registered_schemas_are_valid_draft_2020_12(self):
        schemas = load_schemas()
        self.assertEqual(set(schemas), set(BUNDLE_SCHEMA_MAP.values()))
        for schema in schemas.values():
            Draft202012Validator.check_schema(schema)

    def test_valid_synthetic_bundle_passes_schema_and_cross_reference_validation(self):
        self.assertEqual(validate_all(), [])

    def test_schema_registry_has_twelve_unique_file_and_schema_ids(self):
        registry = load_json(ROOT / "L8_SCHEMA_REGISTRY_v0.1.json")
        files = [item["schema_file"] for item in registry["schemas"]]
        ids = [item["schema_id"] for item in registry["schemas"]]
        self.assertEqual(len(files), 12)
        self.assertEqual(len(files), len(set(files)))
        self.assertEqual(len(ids), len(set(ids)))


class Level8SchemaNegativeTests(unittest.TestCase):
    def test_source_hash_must_be_sha256_width(self):
        item = copy.deepcopy(BUNDLE["sources"][0])
        item["raw_sha256"] = "a" * 40
        self.assertTrue(validate_instance("source_document.schema.json", item))

    def test_source_path_traversal_is_rejected(self):
        item = copy.deepcopy(BUNDLE["sources"][0])
        item["source_path"] = "../outside.md"
        self.assertTrue(validate_instance("source_document.schema.json", item))

    def test_complete_source_cannot_have_unprocessed_content(self):
        item = copy.deepcopy(BUNDLE["sources"][0])
        item["unprocessed_content"] = [{"content_type": "DIAGRAM", "reason": "Not parsed"}]
        self.assertTrue(validate_instance("source_document.schema.json", item))

    def test_owner_approved_source_requires_owner_decision_reference(self):
        item = copy.deepcopy(BUNDLE["sources"][0])
        item["source_origin"] = "OWNER_APPROVED"
        self.assertTrue(validate_instance("source_document.schema.json", item))

    def test_unapproved_source_cannot_be_complete(self):
        item = copy.deepcopy(BUNDLE["sources"][0])
        item["source_origin"] = "UNAPPROVED"
        self.assertTrue(validate_instance("source_document.schema.json", item))

    def test_compound_requirement_requires_children(self):
        item = copy.deepcopy(BUNDLE["extractions"][0])
        item["atomicity_status"] = "COMPOUND"
        self.assertTrue(validate_instance("requirement_extraction.schema.json", item))

    def test_confidence_cannot_exceed_one(self):
        item = copy.deepcopy(BUNDLE["extractions"][0])
        item["confidence"] = 1.01
        self.assertTrue(validate_instance("requirement_extraction.schema.json", item))

    def test_research_worker_cannot_claim_independent_verification(self):
        item = copy.deepcopy(BUNDLE["research_results"][0])
        item["research_state"] = "INDEPENDENTLY_VERIFIED"
        item["producer_role"] = "ENGINEERING"
        self.assertTrue(validate_instance("research_result.schema.json", item))

    def test_claimed_work_package_requires_lease(self):
        item = copy.deepcopy(BUNDLE["work_packages"][0])
        item["status"] = "CLAIMED"
        self.assertTrue(validate_instance("work_package.schema.json", item))

    def test_independent_work_package_requires_auditor_and_verdict(self):
        item = copy.deepcopy(BUNDLE["work_packages"][0])
        item["status"] = "INDEPENDENTLY_VERIFIED"
        item["verification_actor"] = "ENGINEERING"
        item["verification_evidence_refs"] = ["EVD-SYNTHETIC-001"]
        self.assertTrue(validate_instance("work_package.schema.json", item))

    def test_owner_acceptance_event_requires_owner_actor(self):
        item = copy.deepcopy(BUNDLE["lifecycle_events"][0])
        item["new_state"] = "OWNER_ACCEPTED"
        item["actor"] = "ENGINEERING"
        self.assertTrue(validate_instance("lifecycle_event.schema.json", item))

    def test_independent_evidence_requires_auditor_and_external_attestation(self):
        item = copy.deepcopy(BUNDLE["evidence_extensions"][0])
        item["trust_state"] = "INDEPENDENTLY_VERIFIED"
        item["independent"] = True
        item["verifier_role"] = "ENGINEERING"
        self.assertTrue(validate_instance("evidence_extension.schema.json", item))

    def test_independently_closed_defect_requires_auditor_verdict(self):
        item = copy.deepcopy(BUNDLE["defect_extensions"][0])
        item["status"] = "INDEPENDENTLY_VERIFIED_CLOSED"
        item["verification_evidence_refs"] = ["EVD-SYNTHETIC-001"]
        item["closure_verification_role"] = "ENGINEERING"
        item["closed_at"] = "2026-12-20T08:00:00Z"
        self.assertTrue(validate_instance("defect_extension.schema.json", item))

    def test_checkpoint_commit_must_be_exact_sha1_width(self):
        item = copy.deepcopy(BUNDLE["checkpoints"][0])
        item["commit_sha"] = "b" * 64
        self.assertTrue(validate_instance("checkpoint.schema.json", item))

    def test_accepted_worker_result_requires_coordinator_commit(self):
        item = copy.deepcopy(BUNDLE["worker_results"][0])
        item["accepted_by_coordinator"] = True
        self.assertTrue(validate_instance("worker_result.schema.json", item))

    def test_complete_extraction_requires_zero_unprocessed_content(self):
        item = copy.deepcopy(BUNDLE["extraction_summaries"][0])
        item["unprocessed_content_count"] = 1
        self.assertTrue(validate_instance("extraction_summary.schema.json", item))

    def test_source_hash_mismatch_invalidates_extraction_bundle(self):
        bundle = copy.deepcopy(BUNDLE)
        bundle["extractions"][0]["source_sha256"] = "b" * 64
        self.assertTrue(validate_bundle(bundle, CANONICAL))

    def test_event_hash_tampering_is_rejected(self):
        bundle = copy.deepcopy(BUNDLE)
        bundle["lifecycle_events"][0]["event_hash"] = "0" * 64
        self.assertTrue(validate_bundle(bundle, CANONICAL))


if __name__ == "__main__":
    unittest.main()
