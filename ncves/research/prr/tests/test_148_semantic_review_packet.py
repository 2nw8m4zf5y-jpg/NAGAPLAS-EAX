from __future__ import annotations

import json
import unittest
from pathlib import Path

from ncves.research.prr.build_148_semantic_review_packet import build_packet
from ncves.research.prr.reconstruct_ncgs_exact_excerpts import reconstruct

ROOT = Path(__file__).resolve().parents[4]
SOURCE = ROOT / "ncves" / "roadmap-rev03" / "sources" / "SRC-NCGS-REV0.3.2.md"
ATOMIZATION = ROOT / "ncves" / "roadmap-rev03" / "NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.4.json"
TRIAGE = ROOT / "ncves" / "research" / "prr" / "PRR_148_SEMANTIC_REVIEW_TRIAGE_v0.1.json"


class SemanticReviewPacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source_bytes = SOURCE.read_bytes()
        cls.atomization_bytes = ATOMIZATION.read_bytes()
        cls.triage_bytes = TRIAGE.read_bytes()
        reconstruction = reconstruct(cls.source_bytes, cls.atomization_bytes)
        cls.reconstruction_bytes = (json.dumps(reconstruction, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        cls.packet = build_packet(cls.source_bytes, cls.atomization_bytes, cls.triage_bytes, cls.reconstruction_bytes)

    def test_packet_contains_all_148_frozen_semantic_review_cases(self):
        records = self.packet["records"]
        ids = [item["test_id"] for item in records]
        self.assertEqual(len(records), 148)
        self.assertEqual(len(set(ids)), 148)
        self.assertEqual(self.packet["summary"]["obligation_cases"], 138)
        self.assertEqual(self.packet["summary"]["principle_cases"], 10)

    def test_all_281_atoms_are_included_once_with_corrected_excerpt_overlay(self):
        atoms = [atom for record in self.packet["records"] for atom in record.get("atom_records", [])]
        atom_ids = [atom["atom_id"] for atom in atoms]
        self.assertEqual(len(atoms), 281)
        self.assertEqual(len(set(atom_ids)), 281)
        self.assertEqual(self.packet["summary"]["corrected_excerpt_records"], 64)
        self.assertEqual(self.packet["summary"]["unresolved_excerpt_records"], 0)

    def test_exact_identifiers_are_preserved_for_auditor_review(self):
        atoms = {atom["atom_id"]: atom for record in self.packet["records"] for atom in record.get("atom_records", [])}
        self.assertIn("AT_RISK", atoms["NCGS-REQ-0096"]["engineering_reconstructed_exact_source_excerpt"])
        self.assertIn("spec_hash", atoms["NCGS-REQ-0134"]["engineering_reconstructed_exact_source_excerpt"])
        self.assertIn("DERIVES_FROM", atoms["NCGS-REQ-0137"]["engineering_reconstructed_exact_source_excerpt"])
        self.assertIn("submit_for_review", atoms["NCGS-REQ-0154"]["engineering_reconstructed_exact_source_excerpt"])
        self.assertIn("meta_hash", atoms["NCGS-REQ-0171"]["engineering_reconstructed_exact_source_excerpt"])

    def test_no_case_is_promoted_to_independent_semantic_verdict(self):
        for record in self.packet["records"]:
            self.assertEqual(record["execution_interpretation"], "SEMANTIC_SOURCE_REVIEW_TASK_NOT_A_SOFTWARE_SUT_FUNCTIONAL_TEST")
            self.assertEqual(record["engineering_structural_result"], "STRUCTURE_VALIDATED_PENDING_SEMANTIC_REVIEW")
            self.assertEqual(record["independent_verdict"], "PENDING_INDEPENDENT_AUDITOR")
        self.assertEqual(self.packet["summary"]["independent_semantic_verdicts"], 0)

    def test_every_corrected_atom_excerpt_is_present_in_its_exact_source_line(self):
        lines = SOURCE.read_text(encoding="utf-8").splitlines()
        for record in self.packet["records"]:
            for atom in record.get("atom_records", []):
                self.assertIn(atom["engineering_reconstructed_exact_source_excerpt"], lines[atom["source_line"] - 1])


if __name__ == "__main__":
    unittest.main()
