import json
import unittest
from pathlib import Path

from ncgs_adoption_inventory import classify_paths

ROOT = Path(__file__).resolve().parents[2]
INVENTORY = ROOT / "docs" / "ncgs" / "evidence" / "DOCUMENTS_TREE_INVENTORY_2026-12-14.json"


class DocumentsAdoptionInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
        cls.classified = classify_paths(cls.inventory["paths"])

    def test_inventory_is_complete_nontruncated_recursive_tree(self):
        self.assertTrue(self.inventory["recursive"])
        self.assertFalse(self.inventory["truncated"])
        self.assertEqual(self.inventory["total_path_count"], len(self.inventory["paths"]))
        self.assertEqual(self.inventory["total_path_count"], 35)

    def test_no_contract_metadata_sidecars_exist_in_snapshot(self):
        self.assertEqual(self.classified["metadata_sidecars"], [])
        self.assertEqual(self.inventory["metadata_sidecar_paths"], [])

    def test_transition_event_schema_is_not_an_event_record(self):
        self.assertEqual(
            self.classified["event_schemas"],
            ["contracts/NCGS/schemas/contract-transition-event.schema.json"]
        )
        self.assertEqual(self.classified["event_catalogues_or_records"], [])
        self.assertEqual(self.inventory["lifecycle_event_record_or_catalogue_paths"], [])

    def test_no_generated_baseline_manifest_or_pilot_validation_artifact_exists(self):
        self.assertEqual(self.classified["baseline_manifests"], [])
        self.assertEqual(self.classified["pilot_validation_artifacts"], [])

    def test_seven_schema_definitions_exist_but_are_not_sidecar_instances(self):
        self.assertEqual(len(self.inventory["lifecycle_schema_paths"]), 7)
        self.assertEqual(
            set(self.inventory["lifecycle_schema_paths"]),
            set(p for p in self.inventory["paths"]
                if p.startswith("contracts/NCGS/schemas/") and p.endswith(".json"))
        )

    def test_two_non_schema_json_files_are_not_metadata_or_event_records(self):
        checks = self.inventory["non_schema_json_content_checks"]
        self.assertEqual(len(checks), 2)
        for path, result in checks.items():
            with self.subTest(path=path):
                self.assertFalse(result["event_id"])
                self.assertFalse(result["event_hash"])
                self.assertFalse(result["owner_decision_ref"])
                self.assertFalse(result["meta_hash"])

    def test_inventory_is_bound_to_exact_documents_source_revision(self):
        self.assertEqual(self.inventory["repository"], "2nw8m4zf5y-jpg/Documents")
        self.assertEqual(self.inventory["ref"], "contracts/120-functions-and-ai-copilot-20261213")
        self.assertEqual(self.inventory["commit_sha"], "3250d017b83ae67d3f2e97bdfa0fb4641f070054")
        self.assertEqual(self.inventory["tree_sha"], "356d7835cbc0df355b7704f298cb66ee988f12b3")


if __name__ == "__main__":
    unittest.main(verbosity=2)
