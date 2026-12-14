import unittest
from pathlib import Path

from ncgs_spec_hash import canonicalize_normative_markdown, compute_spec_hash


ROOT = Path(__file__).resolve().parents[2]
NORMATIVE_SOURCE = (
    ROOT / "docs" / "ncgs" / "source" / "revisions" / "Rev0.3.2-candidate-02"
    / "NCGS_Contract_Governance_Standard_Rev0.3.2.md"
)


class SpecHashCanonicalizationTests(unittest.TestCase):
    def test_crlf_and_bare_cr_normalize_to_lf(self):
        self.assertEqual(
            canonicalize_normative_markdown(b"a\r\nb\rc\n"),
            b"a\nb\nc\n",
        )

    def test_trailing_spaces_tabs_and_blank_lines_are_preserved(self):
        raw = b"line  \t\r\n\r\nnext\t\n"
        self.assertEqual(
            canonicalize_normative_markdown(raw),
            b"line  \t\n\nnext\t\n",
        )

    def test_unicode_normalization_form_is_not_changed(self):
        composed = "é".encode("utf-8")
        decomposed = "e\u0301".encode("utf-8")
        self.assertNotEqual(
            canonicalize_normative_markdown(composed),
            canonicalize_normative_markdown(decomposed),
        )

    def test_utf8_bom_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "UTF8_BOM_FORBIDDEN"):
            canonicalize_normative_markdown(b"\xef\xbb\xbftext")

    def test_invalid_utf8_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "INVALID_UTF8"):
            canonicalize_normative_markdown(b"bad:\xff")

    def test_non_bytes_input_is_rejected(self):
        with self.assertRaisesRegex(TypeError, "NORMATIVE_SOURCE_MUST_BE_BYTES"):
            canonicalize_normative_markdown("not bytes")

    def test_current_normative_mirror_has_stable_spec_hash(self):
        raw = NORMATIVE_SOURCE.read_bytes()
        canonical = canonicalize_normative_markdown(raw)
        digest = compute_spec_hash(raw)
        self.assertEqual(len(digest), 64)
        self.assertTrue(all(c in "0123456789abcdef" for c in digest))
        print("NCGS_SPEC_HASH=" + digest)
        print("NCGS_SOURCE_RAW_SHA256=" + __import__("hashlib").sha256(raw).hexdigest())
        print("NCGS_SOURCE_BYTES=" + str(len(raw)))
        print("NCGS_SOURCE_LINES=" + str(len(raw.splitlines())))
        self.assertEqual(canonical, raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
