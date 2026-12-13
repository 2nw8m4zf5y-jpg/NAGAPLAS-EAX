"""Integrity tests for the canonical NAGAPLAS A–Z operational completion ledger."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "docs/engineering/a-z-program.md"
SNAPSHOT = ROOT / "docs/engineering/source/COMPLETION-STATUS_v0.3.8_snapshot.md"
LEDGER = ROOT / "docs/engineering/assistant-completion-status.md"
VALID_STATES = {"DONE", "IMPLEMENTED_NOT_VERIFIED", "BLOCKED", "NOT_STARTED", "NOT_APPLICABLE"}

def registry_rows(text):
    return re.findall(r"^\s*-\s+\*\*([A-Z]\d{2})\*\*\s+(.+?)\s*$", text, re.M)

def ledger_rows(text):
    return re.findall(
        r"^\| `([A-Z]\d{2})` \| `(DONE|IMPLEMENTED_NOT_VERIFIED|BLOCKED|NOT_STARTED|NOT_APPLICABLE)` \| (.*?) \|",
        text, re.M
    )

def snapshot_rows(text):
    return re.findall(
        r"^\| `([A-Z]\d{2})` \| `(DONE|IMPLEMENTED_NOT_VERIFIED|BLOCKED|NOT_STARTED)` \| (.*?) \|$",
        text, re.M
    )

def normalize(text):
    return re.sub(r"\s+", " ", text.replace("`", "")).strip().removesuffix(".")

class CompletionLedgerIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry_text = REGISTRY.read_text(encoding="utf-8")
        cls.snapshot_text = SNAPSHOT.read_text(encoding="utf-8")
        cls.ledger_text = LEDGER.read_text(encoding="utf-8")
        cls.registry = registry_rows(cls.registry_text)
        cls.snapshot = snapshot_rows(cls.snapshot_text)
        cls.ledger = ledger_rows(cls.ledger_text)

    def test_canonical_registry_has_306_unique_ids(self):
        ids = [item_id for item_id, _ in self.registry]
        self.assertEqual(len(ids), 306)
        self.assertEqual(len(set(ids)), 306)

    def test_snapshot_has_306_unique_ids(self):
        ids = [item_id for item_id, _, _ in self.snapshot]
        self.assertEqual(len(ids), 306)
        self.assertEqual(len(set(ids)), 306)

    def test_operational_ledger_has_exactly_the_canonical_ids(self):
        registry_ids = {item_id for item_id, _ in self.registry}
        ledger_ids = [item_id for item_id, _, _ in self.ledger]
        self.assertEqual(len(ledger_ids), 306)
        self.assertEqual(len(set(ledger_ids)), 306)
        self.assertEqual(set(ledger_ids), registry_ids)

    def test_all_306_wordings_match_the_canonical_registry(self):
        canonical = {item_id: normalize(wording) for item_id, wording in self.registry}
        operational = {item_id: normalize(wording) for item_id, _, wording in self.ledger}
        self.assertEqual(operational, canonical)

    def test_imported_states_match_the_historical_baseline_exactly(self):
        snapshot = {item_id: state for item_id, state, _ in self.snapshot}
        operational = {item_id: state for item_id, state, _ in self.ledger}
        self.assertEqual(operational, snapshot)

    def test_state_counts_match_the_declared_baseline_totals(self):
        counts = {}
        for _, state, _ in self.ledger:
            counts[state] = counts.get(state, 0) + 1
        self.assertEqual(counts, {
            "DONE": 24,
            "IMPLEMENTED_NOT_VERIFIED": 2,
            "BLOCKED": 1,
            "NOT_STARTED": 279,
        })
        self.assertIn("**Total** | **306**", self.ledger_text)

    def test_snapshot_provenance_and_no_transition_bootstrap_are_present(self):
        self.assertIn("v0.3.8", self.snapshot_text)
        self.assertIn("pluginrel_6b1b88faf76c8191a377e208c49537b1", self.ledger_text)
        self.assertIn("All 306 states preserved exactly as found in the baseline", self.ledger_text)
        self.assertIn("**None.** All 306 states preserved", self.ledger_text)

if __name__ == "__main__":
    unittest.main()
