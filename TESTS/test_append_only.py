import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ORCHESTRATOR"))
from check_append_only import exchange_violations


class AppendOnlyTests(unittest.TestCase):
    def test_new_exchange_document_is_allowed(self):
        self.assertEqual(exchange_violations(b"A\0EXCHANGE/ENGINEERING/EAX-DOC-1.md\0"), [])

    def test_modified_exchange_document_is_rejected(self):
        errors = exchange_violations(b"M\0EXCHANGE/ENGINEERING/EAX-DOC-1.md\0")
        self.assertTrue(any("append-only" in item for item in errors))

    def test_deleted_exchange_metadata_is_rejected(self):
        errors = exchange_violations(b"D\0EXCHANGE/AUDIT/EAX-DOC-2.meta.json\0")
        self.assertTrue(any("append-only" in item for item in errors))

    def test_non_exchange_changes_are_ignored(self):
        self.assertEqual(exchange_violations(b"M\0CORE/CORE_RULES.md\0"), [])

    def test_malformed_diff_fails_closed(self):
        self.assertTrue(exchange_violations(b"M\0"))


if __name__ == "__main__":
    unittest.main()
