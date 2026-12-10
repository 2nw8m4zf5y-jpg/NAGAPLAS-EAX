from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ORCHESTRATOR"))
from check_append_only import exchange_violations


class ExchangeAppendOnlyTests(unittest.TestCase):
    def test_modification_of_published_issue_event_is_rejected(self):
        diff = b"M\0EXCHANGE/ISSUES/EAX-DOC-TRANS-001.md\0"
        self.assertTrue(exchange_violations(diff))

    def test_deletion_of_published_handoff_event_is_rejected(self):
        diff = b"D\0EXCHANGE/HANDOFFS/EAX-DOC-HANDOFF-001.meta.json\0"
        self.assertTrue(exchange_violations(diff))

    def test_addition_of_new_exchange_event_is_allowed(self):
        diff = b"A\0EXCHANGE/ISSUES/EAX-DOC-TRANS-002.md\0"
        self.assertEqual(exchange_violations(diff), [])


if __name__ == "__main__":
    unittest.main()
