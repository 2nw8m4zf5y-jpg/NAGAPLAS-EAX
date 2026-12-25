from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ncves.uits.core import UITSStore, validate_bundle

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ROOT / "candidates" / "contract-elements"
BUNDLE_PATH = CANDIDATES / "NCVES_CONTRACT_ELEMENT_UITS_CANDIDATE_Rev0.1.2.json"
CATALOGUE_PATH = CANDIDATES / "NCVES_CONTRACT_ELEMENT_CATALOGUE_Rev0.1.2_CANDIDATE.json"


class ContractElementCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))
        cls.catalogue = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))
        cls.records = cls.bundle["records"]

    def test_candidate_bundle_passes_schema_and_semantic_validation(self):
        self.assertEqual(validate_bundle(self.bundle), [])
        self.assertEqual(len(self.records["native_identities"]), 656)
        self.assertEqual(len(self.records["uits_identities"]), 656)
        self.assertEqual(len(self.records["mappings"]), 656)
        self.assertEqual(len(self.records["relationships"]), 655)
        self.assertEqual(len(self.records["revision_bindings"]), 656)
        self.assertEqual(len(self.records["events"]), 656)
        self.assertTrue(all(x["allocation_mode"] == "TEST" for x in self.records["uits_identities"]))
        self.assertTrue(all(x["mapping_status"] == "NOT_REVIEWED" for x in self.records["mappings"]))
        self.assertTrue(all(x["review"]["status"] == "PENDING_INDEPENDENT_REVIEW" for x in self.records["mappings"]))
        self.assertTrue(all(x["review"]["auto_promoted"] is False for x in self.records["mappings"]))
        requirement_ids = {x["native_requirement_id"] for x in self.catalogue["elements"] if x.get("native_requirement_id")}
        self.assertEqual(requirement_ids, {f"NCVES-SYS-{i:03d}" for i in range(1, 246)})
        self.assertEqual(self.catalogue["counts"]["total_elements"], 656)
        self.assertEqual(self.catalogue["source"]["blob_sha"], "120407d9cd749348f0de242bd045beba831f4d7b")

    def test_all_656_candidates_round_trip_through_sqlite_test_allocator(self):
        context = {key: self.records[key] for key in ("authorities", "namespaces", "snapshots")}
        mapping_by_uits = {x["candidate_uits_identity"]: x for x in self.records["mappings"]}
        native_by_ref = {x["native_identity_ref"]: x for x in self.records["native_identities"]}
        allocation_order = sorted(self.records["uits_identities"], key=lambda x: int(x["uits_id"].rsplit("-", 1)[1]))
        with tempfile.TemporaryDirectory(prefix="ncves-contract-elements-uits-") as tmp:
            db_path = Path(tmp) / "contract-elements.sqlite"
            with UITSStore(db_path, validation_context=context) as store:
                with store.atomic_batch():
                    for candidate in allocation_order:
                        mapping = mapping_by_uits[candidate["uits_id"]]
                        native = native_by_ref[mapping["native_identity_ref"]]
                        store.register_native(native)
                        actual = store.allocate(native, namespace="CONTRACT", enabled=True)
                        self.assertEqual(actual, candidate["uits_id"])
                    for mapping in self.records["mappings"]:
                        store.append_mapping(mapping)
                    for relationship in self.records["relationships"]:
                        store.append_relationship(relationship)
                    for binding in self.records["revision_bindings"]:
                        store.append_revision_binding(binding)
                self.assertEqual(store.validate_current_state(), [])
                self.assertEqual(store.verify_events(), [])
                self.assertEqual(store.counts(), {
                    "native_identities": 656,
                    "uits_identities": 656,
                    "mappings": 656,
                    "relationships": 655,
                    "revision_bindings": 656,
                    "events": 656,
                })
            with UITSStore(db_path, validation_context=context) as reopened:
                self.assertEqual(reopened.validate_current_state(), [])
                self.assertEqual(reopened.verify_events(), [])
                self.assertEqual(reopened.counts()["native_identities"], 656)
                self.assertEqual(reopened.counts()["uits_identities"], 656)


if __name__ == "__main__":
    unittest.main()
