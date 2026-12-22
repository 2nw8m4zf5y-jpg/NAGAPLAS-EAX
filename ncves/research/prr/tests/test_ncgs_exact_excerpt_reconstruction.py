from __future__ import annotations

import unittest
from pathlib import Path

from ncves.research.prr.reconstruct_ncgs_exact_excerpts import reconstruct, reconstruct_excerpt

ROOT = Path(__file__).resolve().parents[4]
SOURCE = ROOT / "ncves" / "roadmap-rev03" / "sources" / "SRC-NCGS-REV0.3.2.md"
ATOMIZATION = ROOT / "ncves" / "roadmap-rev03" / "NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION_v0.4.json"


class NCGSExactExcerptReconstructionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = reconstruct(SOURCE.read_bytes(), ATOMIZATION.read_bytes())
        cls.records = {item["atom_id"]: item for item in cls.result["records"]}

    def test_all_281_atom_excerpts_are_uniquely_restored_from_pinned_source(self):
        summary = self.result["summary"]
        self.assertEqual(summary["candidate_count"], 138)
        self.assertEqual(summary["candidate_source_lines_exact"], 138)
        self.assertEqual(summary["normative_keyword_source_lines"], 113)
        self.assertEqual(summary["uncovered_normative_keyword_source_lines"], 0)
        self.assertEqual(summary["atom_count"], 281)
        self.assertEqual(summary["unique_atom_ids"], 281)
        self.assertEqual(summary["unique_normalized_matches"], 281)
        self.assertEqual(summary["unresolved_excerpt_count"], 0)
        self.assertEqual(summary["changed_excerpt_count"], 64)

    def test_machine_readable_identifiers_are_restored_exactly(self):
        self.assertIn("AT_RISK", self.records["NCGS-REQ-0096"]["exact_source_excerpt"])
        self.assertIn("spec_hash", self.records["NCGS-REQ-0134"]["exact_source_excerpt"])
        self.assertIn("DERIVES_FROM", self.records["NCGS-REQ-0137"]["exact_source_excerpt"])
        self.assertIn("submit_for_review", self.records["NCGS-REQ-0154"]["exact_source_excerpt"])
        self.assertIn("meta_hash", self.records["NCGS-REQ-0171"]["exact_source_excerpt"])

    def test_every_restored_excerpt_is_a_contiguous_exact_source_substring(self):
        lines = SOURCE.read_text(encoding="utf-8").splitlines()
        for item in self.records.values():
            source_line = lines[item["source_line"] - 1]
            self.assertIn(item["exact_source_excerpt"], source_line)
            self.assertEqual(item["normalized_match_count"], 1)

    def test_ambiguous_or_missing_excerpt_alignment_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "NORMALIZED_MATCH_COUNT:2"):
            reconstruct_excerpt("alpha", "alpha alpha")
        with self.assertRaisesRegex(ValueError, "NORMALIZED_MATCH_COUNT:0"):
            reconstruct_excerpt("missing", "present")

    def test_source_revision_mismatch_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "NCGS_SOURCE_BLOB_MISMATCH"):
            reconstruct(SOURCE.read_bytes() + b" ", ATOMIZATION.read_bytes())


if __name__ == "__main__":
    unittest.main()
