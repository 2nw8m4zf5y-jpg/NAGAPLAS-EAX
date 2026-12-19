import importlib.util
import json
import os
import pathlib
import tempfile
import unittest
from unittest.mock import patch

MODULE_PATH = pathlib.Path(__file__).with_name("gigachat_issue_runner.py")
SPEC = importlib.util.spec_from_file_location("gigachat_issue_runner", MODULE_PATH)
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)


class UnsupportedRangeIntersectionNormalizationTests(unittest.TestCase):
    def test_overwide_review_range_is_narrowed_to_original_citation_intersection(self):
        source = "\n".join(
            f"{number:04d} | Part sixteen line {number}." for number in range(1, 99)
        )
        files = [("PART-016.md", source)]
        original = "\n".join([
            "## FINDINGS",
            "### MAJOR FINDINGS",
            "1. **ID: C02-M03**",
            "Описание: IntervalAdd composition may exceed the single-call input bound.",
            "Ссылка: PART-016.md:0072-0097"
        ])
        raw = ["\n".join([
            "### C02-M03",
            "UNSUPPORTED: The reviewed source does not establish a general composition guarantee.",
            "REVIEWED SOURCE RANGE: PART-016.md:0066-0097"
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(raw, files, original)
        self.assertIn("REVIEWED SOURCE RANGE: PART-016.md:72-97", normalized[0])
        self.assertIn("narrowed to its intersection with the original Finding citation", normalized[0])
        issues = runner.contract_finding_addendum_validation_issues(
            original, normalized, ["C02-M03"], files
        )
        self.assertEqual([], issues)


class OriginalQuoteRecoveryTests(unittest.TestCase):
    def test_exact_original_quote_overrides_contradictory_unsupported_multi_range_retry(self):
        files = [
            ("PART-014.md", "0039 | - FENV/compiler compatibility: UNKNOWN / NOT VERIFIED."),
            ("PART-015.md", "0013 | - Source conformance: UNKNOWN; production tests: NOT EXECUTED; independent source verification: NOT EXECUTED.")
        ]
        original = "\n".join([
            "## FINDINGS",
            "### OBSERVATION FINDINGS",
            "1. **ID: C02-O02**",
            "Описание: Production tests are not executed, leaving implementation verification incomplete.",
            "Ссылка: PART-014.md:0039-0039, PART-015.md:0013-0013",
            "ЦИТАТА: «Production tests: NOT EXECUTED.»"
        ])
        raw = ["\n".join([
            "### C02-O02",
            "UNSUPPORTED: Production tests are not executed, leaving implementation verification incomplete.",
            "REVIEWED SOURCE RANGE: PART-014.md:0039-0039; PART-015.md:0013-0013"
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(raw, files, original)
        self.assertEqual(
            ["### C02-O02\nPART-015.md:13-13\nЦИТАТА: «- Source conformance: UNKNOWN; production tests: NOT EXECUTED; independent source verification: NOT EXECUTED.»"],
            normalized
        )
        issues = runner.contract_finding_addendum_validation_issues(
            original, normalized, ["C02-O02"], files
        )
        self.assertEqual([], issues)


class MarkdownQuotePresentationNormalizationTests(unittest.TestCase):
    def test_bold_and_inline_code_markup_do_not_change_exact_source_matching(self):
        files = [("PART-012.md", "0016 | - " + chr(96) + "E_proj" + chr(96) + " operation-level binary64 proof: " + chr(96) + "UNDERSPECIFIED / NOT PROVEN" + chr(96) + ".")]
        quote = "**E_proj** operation-level binary64 proof: **UNDERSPECIFIED / NOT PROVEN**."
        self.assertEqual(
            ("PART-012.md", 16, 16),
            runner.contract_resolve_quote_to_source(quote, files)
        )

    def test_bold_quote_repair_supersedes_overwide_original_locator(self):
        source = "\n".join(
            f"{number:04d} | source line {number}" for number in range(1, 66)
        )
        source_lines = source.splitlines()
        source_lines[15] = "0016 | - " + chr(96) + "E_proj" + chr(96) + " operation-level binary64 proof: " + chr(96) + "UNDERSPECIFIED / NOT PROVEN" + chr(96) + "."
        files = [("PART-012.md", "\n".join(source_lines))]
        original = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01**",
            "Описание: E_proj operation-level binary64 proof remains unresolved.",
            "Ссылка: PART-012.md:0001-0065",
            "ЦИТАТА: «**E_proj** operation-level binary64 proof: **UNDERSPECIFIED / NOT PROVEN**.»"
        ])
        raw_entries = ["\n".join([
            "### C02-B01",
            "PART-012.md:16-16",
            "ЦИТАТА: «**E_proj** operation-level binary64 proof: **UNDERSPECIFIED / NOT PROVEN**.»"
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(raw_entries, files, original)
        self.assertIn("PART-012.md:16-16", normalized[0])
        self.assertIn("ЦИТАТА: «- " + chr(96) + "E_proj" + chr(96), normalized[0])
        issues = runner.contract_finding_addendum_validation_issues(
            original, normalized, ["C02-B01"], files
        )
        self.assertEqual([], issues)

    def test_markdown_quote_normalization_does_not_remove_words_or_operators(self):
        files = [("PART-001.md", "0001 | alpha + beta = gamma")]
        self.assertEqual(
            ("PART-001.md", 1, 1),
            runner.contract_resolve_quote_to_source("**alpha** + beta = gamma", files)
        )
        with self.assertRaises(ValueError):
            runner.contract_resolve_quote_to_source("alpha - beta = gamma", files)


class LocalCitationManifestTests(unittest.TestCase):
    def test_manifest_reports_independent_local_bounds_for_each_file(self):
        files = [
            ("docs/source/PART-009.md", "0001 | first\n0002 | second\n0003 | third"),
            ("docs/source/PART-011.md", "0001 | alpha\n0002 | beta"),
        ]
        manifest = runner.format_local_file_manifest(files)
        self.assertIn("PART-009.md: local numbered lines 0001-0003", manifest)
        self.assertIn("PART-011.md: local numbered lines 0001-0002", manifest)
        self.assertNotIn("0004", manifest)

    def test_manifest_marks_files_without_numbered_lines_as_not_citable(self):
        manifest = runner.format_local_file_manifest([("docs/empty.md", "plain text\nno prefixes")])
        self.assertIn("no numbered lines; do not cite this file", manifest)

    def test_contract_system_forbids_cross_file_line_offsets(self):
        self.assertIn("никогда не используй сквозную нумерацию", runner.CONTRACT_SYSTEM)
        self.assertIn("LOCAL LINE MANIFEST", runner.CONTRACT_SYSTEM)


class UnsupportedReviewRangePartAffinityTests(unittest.TestCase):
    def test_invalid_original_locator_keeps_unsupported_review_range_in_same_part(self):
        files = [
            ("PART-009.md", "\\n".join(
                f"{number:04d} | Part nine line {number}." for number in range(1, 96)
            )),
            ("PART-012.md", "\\n".join(
                f"{number:04d} | Part twelve line {number}." for number in range(1, 66)
            ))
        ]
        original_prompt = "\\n".join([
            "===== ORIGINAL FINDING: C02-M03 =====",
            "The finding concerns unresolved physical clearance semantics.",
            "Ссылка: PART-012.md:66-71",
            "EXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:",
            "===== SOURCE FILE: PART-012.md ====="
        ])
        prompt = runner.contract_finding_evidence_retry_prompt(
            original_prompt,
            "rejected answer",
            ["C02-M03"],
            ["Finding C02-M03 contains an invalid local reviewed source range."],
            files
        )
        self.assertIn("REVIEWED SOURCE RANGE обязан оставаться в исходном PART-файле PART-012.md", prompt)
        self.assertIn("фактическую границу из LOCAL LINE MANIFEST", prompt)
        self.assertIn("не длиннее тридцати строк", prompt)

    def test_explicit_owner_clarification_is_evidence_of_an_open_rule(self):
        self.assertIn(
            "OWNER CONTRACT CLARIFICATION REQUIRED, это подтверждает Finding о незакрытом правиле",
            runner.CONTRACT_SYSTEM
        )


class ContractOutputBudgetTests(unittest.TestCase):
    def test_contract_review_has_safe_output_headroom_and_compact_report_budget(self):
        self.assertEqual(8000, runner.MAX_CONTRACT_OUTPUT_TOKENS)
        self.assertIn("не более 5 500 токенов", runner.CONTRACT_SYSTEM)
        self.assertIn("не более 12 уникальных тестов", runner.CONTRACT_SYSTEM)
        self.assertIn("каждый исходный ID без пропусков", runner.CONTRACT_SYSTEM)

class FindingIdNormalizationTests(unittest.TestCase):
    def test_duplicate_finding_ids_are_renamed_deterministically_and_traceably(self):
        report = "\n".join([
            "FINDINGS",
            "- **BLOCKER C02-B03:** first defect",
            "PART-003.md:1-1",
            "- **MAJOR C02-B03:** second defect",
            "PART-003.md:2-2"
        ])
        normalized, changes = runner.contract_normalize_duplicate_finding_ids(report)
        self.assertIn("BLOCKER C02-B03:**", normalized)
        self.assertIn("MAJOR C02-B03-DUP-02:**", normalized)
        self.assertEqual(
            [{
                "original_id": "C02-B03",
                "normalized_id": "C02-B03-DUP-02",
                "occurrence": 2,
                "reason": "duplicate model-generated Finding ID; marker renamed deterministically"
            }],
            changes
        )
        self.assertEqual(
            ["C02-B03", "C02-B03-DUP-02"],
            list(runner.contract_finding_blocks(normalized))
        )

    def test_unique_finding_ids_are_left_byte_identical(self):
        report = "\n".join([
            "FINDINGS",
            "- **BLOCKER C02-B01:** first defect",
            "- **MAJOR C02-B02:** second defect"
        ])
        normalized, changes = runner.contract_normalize_duplicate_finding_ids(report)
        self.assertEqual(report, normalized)
        self.assertEqual([], changes)

    def test_duplicate_normalization_avoids_existing_suffix_collision(self):
        report = "\n".join([
            "- **BLOCKER C02-B03:** first",
            "- **MAJOR C02-B03:** second",
            "- **MINOR C02-B03-DUP-02:** already used"
        ])
        normalized, changes = runner.contract_normalize_duplicate_finding_ids(report)
        self.assertIn("C02-B03-DUP-02-2:**", normalized)
        self.assertEqual("C02-B03-DUP-02-2", changes[0]["normalized_id"])
        self.assertEqual(
            ["C02-B03", "C02-B03-DUP-02-2", "C02-B03-DUP-02"],
            list(runner.contract_finding_blocks(normalized))
        )

    def test_duplicate_normalization_does_not_change_existing_addenda(self):
        report = "\n".join([
            "- **BLOCKER C02-B03:** first",
            "- **MAJOR C02-B03:** second",
            "## FINDING EVIDENCE ADDENDUM",
            "### C02-B03",
            "C02-B03:2-2"
        ])
        normalized, changes = runner.contract_normalize_duplicate_finding_ids(report)
        self.assertEqual(1, len(changes))
        self.assertTrue(normalized.endswith("### C02-B03\nC02-B03:2-2"))


class FindingEvidenceRepairTests(unittest.TestCase):
    def test_extract_addendum_accepts_section_id_and_severity_suffix_but_normalizes_header(self):
        response = "\n".join([
            "## FINDING EVIDENCE ADDENDUM: C02-B01",
            "### C02-B01 (BLOCKER)",
            "PART-003.md:26-26",
            "**ЦИТАТА:** «Значит, пересечение находится позади первого луча, хотя сектор выпуклый и θ=170°.»"
        ])
        entries = runner.contract_extract_addendum_entries(
            response, "## FINDING EVIDENCE ADDENDUM", ["C02-B01"]
        )
        self.assertEqual(
            ["### C02-B01\nPART-003.md:26-26\n**ЦИТАТА:** «Значит, пересечение находится позади первого луча, хотя сектор выпуклый и θ=170°.»"],
            entries
        )

    def test_extract_addendum_accepts_one_matching_finding_heading_before_section(self):
        response = "\n".join([
            "### ID-FIND-001",
            "## FINDING EVIDENCE ADDENDUM",
            "### ID-FIND-001",
            "PART-003.md:9-11",
            "ЦИТАТА: «An exact source quote that supports this finding.»"
        ])
        entries = runner.contract_extract_addendum_entries(
            response, "## FINDING EVIDENCE ADDENDUM", ["ID-FIND-001"]
        )
        self.assertEqual(
            ["### ID-FIND-001\nPART-003.md:9-11\nЦИТАТА: «An exact source quote that supports this finding.»"],
            entries
        )

    def test_extract_addendum_rejects_mismatched_finding_heading_before_section(self):
        response = "\n".join([
            "### C02-B01",
            "## FINDING EVIDENCE ADDENDUM",
            "### ID-FIND-001",
            "PART-003.md:9-11"
        ])
        with self.assertRaisesRegex(ValueError, "Перед разделом addendum"):
            runner.contract_extract_addendum_entries(
                response, "## FINDING EVIDENCE ADDENDUM", ["ID-FIND-001"]
            )

    def test_evidence_repair_prompt_uses_requested_id_instead_of_fixed_example(self):
        files = [("PART-003.md", "0009 | An exact source sentence supporting this finding.")]
        original = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "1. **ID-FIND-001: C02-B01 — finding title**",
            "- Severity: BLOCKER",
            "PART-003.md:9-9"
        ])
        prompt = runner.contract_evidence_repair_prompt(
            ["ID-FIND-001"], [], files, original
        )
        self.assertIn("Пример заголовка для текущего пакета: `### ID-FIND-001`", prompt)
        self.assertNotIn("Пример заголовка: `### C02-B01`", prompt)

    def test_extract_addendum_accepts_sectionless_single_finding_retry(self):
        response = "\n".join([
            "### C02-B01",
            "PART-003.md:30-39"
        ])
        entries = runner.contract_extract_addendum_entries(
            response, "## FINDING EVIDENCE ADDENDUM", ["C02-B01"]
        )
        self.assertEqual(["### C02-B01\nPART-003.md:30-39"], entries)

    def test_extract_addendum_rejects_sectionless_multi_finding_response(self):
        response = "\n".join([
            "### C02-B01",
            "PART-003.md:30-39",
            "### C02-B02",
            "PART-003.md:40-42"
        ])
        with self.assertRaises(ValueError):
            runner.contract_extract_addendum_entries(
                response, "## FINDING EVIDENCE ADDENDUM", ["C02-B01", "C02-B02"]
            )

    def test_extract_addendum_normalizes_one_redundant_markdown_heading_prefix(self):
        response = "\n".join([
            "## FINDING EVIDENCE ADDENDUM",
            "### ### C02-B01",
            "PART-003.md:26-26",
            "ЦИТАТА: «Значит, пересечение находится позади первого луча, хотя сектор выпуклый и θ=170°.»"
        ])
        entries = runner.contract_extract_addendum_entries(
            response, "## FINDING EVIDENCE ADDENDUM", ["C02-B01"]
        )
        self.assertEqual(
            ["### C02-B01\nPART-003.md:26-26\nЦИТАТА: «Значит, пересечение находится позади первого луча, хотя сектор выпуклый и θ=170°.»"],
            entries
        )

    def test_extract_addendum_rejects_multiple_redundant_heading_prefixes(self):
        response = "\n".join([
            "## FINDING EVIDENCE ADDENDUM",
            "### ### ### C02-B01",
            "PART-003.md:26-26",
            "ЦИТАТА: «quote»"
        ])
        with self.assertRaises(ValueError):
            runner.contract_extract_addendum_entries(
                response, "## FINDING EVIDENCE ADDENDUM", ["C02-B01"]
            )

    def test_extract_addendum_rejects_section_suffix_for_wrong_finding_id(self):
        response = "\n".join([
            "## FINDING EVIDENCE ADDENDUM: C02-B03",
            "### C02-B01 (BLOCKER)",
            "PART-003.md:26-26",
            "ЦИТАТА: «quote»"
        ])
        with self.assertRaises(ValueError):
            runner.contract_extract_addendum_entries(
                response, "## FINDING EVIDENCE ADDENDUM", ["C02-B01"]
            )

    def test_extract_addendum_still_rejects_missing_or_reordered_finding_ids(self):
        response = "\n".join([
            "## FINDING EVIDENCE ADDENDUM",
            "### ID: C02-B03",
            "PART-003.md:32-43",
            "ЦИТАТА: «quote»"
        ])
        with self.assertRaises(ValueError):
            runner.contract_extract_addendum_entries(
                response, "## FINDING EVIDENCE ADDENDUM",
                ["C02-B01", "C02-B03"]
            )

    def test_retry_source_context_expands_cited_ranges_from_exact_numbered_sources(self):
        previous = "C02-B01: PART-003.md:26-28\nЦИТАТА: «invented paraphrase»"
        files = [("PART-003.md", "\n".join([
            "0026 | Exact source line twenty-six",
            "0027 | Exact source line twenty-seven",
            "0028 | Exact source line twenty-eight"
        ]))]
        context = runner.contract_retry_source_context(previous, files)
        self.assertIn("EXACT SOURCE RANGE: PART-003.md:26-28", context)
        self.assertIn("0026 | Exact source line twenty-six", context)
        self.assertIn("0028 | Exact source line twenty-eight", context)

    def test_retry_source_context_falls_back_to_full_file_for_invalid_ranges(self):
        previous = "PART-003.md:28-26\nPART-999.md:1-1\nPART-003.md:1-99"
        files = [("PART-003.md", "0026 | Exact source line")]
        context = runner.contract_retry_source_context(previous, files)
        self.assertIn("FULL NUMBERED SOURCE FILE: PART-003.md:26-26", context)
        self.assertIn("0026 | Exact source line", context)
        self.assertNotIn("PART-999.md", context)

    def test_initial_finding_evidence_prompt_includes_all_parts_when_original_range_is_invalid(self):
        files = [
            ("PART-004.md", "\n".join(f"{number:04d} | Part four line {number}." for number in range(1, 38))),
            ("PART-003.md", "\n".join(f"{number:04d} | Part three line {number}." for number in range(1, 115)))
        ]
        original = "\n".join([
            "### MAJOR FINDINGS",
            "**ID: C02-B06**",
            "The required test coverage is missing.",
            "PART-004.md:100-101"
        ])
        prompt = runner.contract_evidence_repair_prompt(["C02-B06"], [], files, original)
        self.assertIn("0091 | Part three line 91.", prompt)
        self.assertIn("0001 | Part four line 1.", prompt)
        self.assertIn("исходная ссылка отсутствует в локальной нумерации или превышает десять строк", prompt)
        self.assertIn("любого переданного PART-файла", prompt)

    def test_finding_retry_prompt_allows_source_remap_only_when_original_range_is_invalid(self):
        files = [
            ("PART-004.md", "\n".join(f"{number:04d} | Part four line {number}." for number in range(1, 38))),
            ("PART-003.md", "\n".join(f"{number:04d} | Part three line {number}." for number in range(1, 115)))
        ]
        original_prompt = "\n".join([
            "===== ORIGINAL FINDING: C02-B06 =====",
            "**ID: C02-B06**",
            "PART-004.md:100-101",
            "EXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:",
            "===== SOURCE FILE: PART-004.md ====="
        ])
        prompt = runner.contract_finding_evidence_retry_prompt(
            original_prompt,
            "rejected answer",
            ["C02-B06"],
            ["Finding C02-B06 contains an invalid local source range."],
            files
        )
        self.assertIn("Исходная ссылка этого Finding недопустима", prompt)
        self.assertIn("Доступные PART-файлы: PART-003.md, PART-004.md", prompt)
        self.assertIn("любого переданного PART-файла", prompt)
        self.assertIn("UNSUPPORTED: <содержательная причина не короче 15 символов>", prompt)
        self.assertNotIn("rejected answer", prompt)

    def test_finding_retry_prompt_removes_invalid_original_locator_before_resubmission(self):
        files = [
            ("PART-001.md", "\n".join(
                f"{number:04d} | Part one local source line {number}."
                for number in range(1, 101)
            )),
            ("PART-002.md", "\n".join(
                f"{number:04d} | Part two local source line {number}."
                for number in range(1, 150)
            ))
        ]
        original_prompt = "\n".join([
            "===== ORIGINAL FINDING: UNDERSPECIFIED-01 =====",
            "The finding concerns Double.compare signed-zero and NaN semantics.",
            "PART-001.md:103-104",
            "EXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:",
            "===== SOURCE FILE: PART-001.md ====="
        ])
        prompt = runner.contract_finding_evidence_retry_prompt(
            original_prompt,
            "rejected retry is not reused",
            ["UNDERSPECIFIED-01"],
            ["The original range is outside the local PART-001 file."],
            files
        )
        self.assertIn("The finding concerns Double.compare", prompt)
        self.assertIn("[INVALID ORIGINAL LOCATOR REMOVED]", prompt)
        self.assertNotIn("PART-001.md:103-104", prompt)
        self.assertIn("PART-002.md", prompt)
        self.assertIn("Исходная ссылка этого Finding недопустима", prompt)

    def test_finding_entry_normalizer_collapses_only_identical_duplicate_locators(self):
        original = "\n".join([
            "## FINDINGS",
            "1. **ID-FINDING-01**",
            "A claim with a valid local evidence range.",
            "PART-001.md:5-5"
        ])
        files = [("PART-001.md", "\n".join(
            f"{number:04d} | Exact local source line {number}."
            for number in range(1, 10)
        ))]
        raw = ["\n".join([
            "### ID-FINDING-01",
            "Ссылка: PART-001.md:5-5",
            "Подтверждающий диапазон: PART-001.md:5-5"
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(raw, files, original)
        self.assertEqual(
            ["### ID-FINDING-01\nPART-001.md:5-5\nЦИТАТА: «Exact local source line 5.»"],
            normalized
        )
        competing = ["\n".join([
            "### ID-FINDING-01",
            "Ссылка: PART-001.md:5-5",
            "Подтверждающий диапазон: PART-001.md:6-6"
        ])]
        with self.assertRaisesRegex(ValueError, "ровно одну ссылку"):
            runner.contract_normalize_finding_addendum_entries(competing, files, original)

    def test_initial_finding_evidence_prompt_requests_range_not_model_authored_quote(self):
        files = [("PART-003.md", "0007 | Exact source line supporting the finding.")]
        original = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01 — example finding**",
            "PART-003.md:7-7"
        ])
        prompt = runner.contract_evidence_repair_prompt(
            ["C02-B01"], [], files, original
        )
        self.assertIn("ровно одну локальную ссылку вида PART-NNN.md:ПЕРВАЯ-ПОСЛЕДНЯЯ", prompt)
        self.assertIn("одну–десять последовательных строк", prompt)
        self.assertIn("Не возвращай поле PART:, ЦИТАТА или пересказ", prompt)
        self.assertIn("runner проверит диапазон", prompt)
        self.assertNotIn("одну строку ЦИТАТА: «...» длиной 20–500", prompt)

    def test_finding_retry_prompt_includes_exact_source_lines_for_model_citations(self):
        files = [("PART-003.md", "0026 | Exact source line twenty-six")]
        original_prompt = (
            "EXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:\n"
            "===== EXACT SOURCE RANGE: PART-003.md:26-26 =====\n"
        )
        prompt = runner.contract_finding_evidence_retry_prompt(
            original_prompt,
            "C02-B01: PART-003.md:26-26\nЦИТАТА: «invented paraphrase»",
            ["C02-B01"],
            ["quote is not verbatim"],
            files
        )
        self.assertIn("ТОЧНЫЕ НУМЕРОВАННЫЕ СТРОКИ ДЛЯ ВЫБОРА ДИАПАЗОНА", prompt)
        self.assertIn("0026 | Exact source line twenty-six", prompt)
        self.assertIn("Выбери один короткий диапазон из этих строк", prompt)
        self.assertIn("Не возвращай ЦИТАТА", prompt)
        self.assertIn("runner проверит единственную ссылку", prompt)
        self.assertIn("одну–десять последовательных локальных строк", prompt)
        self.assertNotIn("invented paraphrase", prompt)
        self.assertNotIn("посимвольно", prompt)
    def test_finding_retry_prompt_contains_exact_errors_and_one_attempt_constraint(self):
        prompt = runner.contract_finding_evidence_retry_prompt(
            "original bounded prompt",
            "### ID: C02-B01\nЦИТАТА: «duplicate quote»",
            ["C02-B01", "C02-B03"],
            ["C02-B01 has two quote lines"]
        )
        self.assertIn("ОДНА ПОВТОРНАЯ ПОПЫТКА", prompt)
        self.assertIn("### C02-B01", prompt)
        self.assertIn("Не пиши ID: перед ID.", prompt)
        self.assertIn("C02-B01, C02-B03", prompt)
        self.assertIn("C02-B01 has two quote lines", prompt)
        self.assertNotIn("duplicate quote", prompt)

    def test_finding_retry_prompt_requires_one_contiguous_source_excerpt(self):
        source = "\n".join(
            f"{number:04d} | Exact local source line {number}." for number in range(7, 29)
        )
        original_prompt = "\n".join([
            "===== ORIGINAL FINDING: C02-B05 =====",
            "PART-003.md:7-16",
            "EXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:",
            "===== EXACT SOURCE RANGE: PART-003.md:7-16 ====="
        ])
        prompt = runner.contract_finding_evidence_retry_prompt(
            original_prompt,
            "previous rejected quote",
            ["C02-B05"],
            ["quote is not a continuous source excerpt"],
            [("PART-003.md", source)]
        )
        self.assertIn("одну–десять последовательных локальных строк", prompt)
        self.assertIn("внутри исходного диапазона этого Finding", prompt)
        self.assertIn("runner проверит единственную ссылку", prompt)
        self.assertIn("Отклонённый ответ модели не передаётся повторно", prompt)
        self.assertNotIn("previous rejected quote", prompt)

    def test_finding_addendum_validator_rejects_multiple_quotes(self):
        original = "\n".join([
            "FINDINGS",
            "- **BLOCKER C02-B01:** defect"
        ])
        entries = [
            "\n".join([
                "### C02-B01", "PART-003.md:1-1",
                "ЦИТАТА: «source line one»",
                "ЦИТАТА: «source line one repeated»"
            ])
        ]
        files = [("PART-003.md", "0001 | source line one")]
        issues = runner.contract_finding_addendum_validation_issues(
            original, entries, ["C02-B01"], files
        )
        self.assertTrue(any("одну однострочную цитату" in issue for issue in issues))

    def test_finding_addendum_validator_rejects_quote_not_in_cited_range(self):
        original = "\n".join(["FINDINGS", "- **BLOCKER C02-B01:** defect"])
        entries = ["\n".join([
            "### C02-B01", "PART-003.md:26-26",
            "ЦИТАТА: «invented quote»"
        ])]
        files = [("PART-003.md", "0026 | Значит, пересечение находится позади первого луча.")]
        issues = runner.contract_finding_addendum_validation_issues(
            original, entries, ["C02-B01"], files
        )
        self.assertTrue(any("цитату, отсутствующую в указанном диапазоне" in issue for issue in issues))

    def test_finding_addendum_validator_accepts_exact_single_quote(self):
        original = "\n".join([
            "FINDINGS",
            "- **BLOCKER C02-B01:** defect"
        ])
        entries = ["\n".join([
            "### C02-B01", "PART-003.md:1-1",
            "ЦИТАТА: «source line one»"
        ])]
        files = [("PART-003.md", "0001 | source line one")]
        self.assertEqual(
            [],
            runner.contract_finding_addendum_validation_issues(
                original, entries, ["C02-B01"], files
            )
        )

    def test_repair_batches_default_to_one_finding_per_request(self):
        self.assertEqual(
            [["C02-B01"], ["C02-B02"], ["C02-B03"]],
            runner.contract_repair_batches(["C02-B01", "C02-B02", "C02-B03"])
        )

    def test_repair_batches_can_be_bounded_to_two_findings(self):
        self.assertEqual(
            [["F01", "F02"], ["F03", "F04"], ["F05"]],
            runner.contract_repair_batches(["F01", "F02", "F03", "F04", "F05"], 2)
        )


class SeverityListFindingTests(unittest.TestCase):
    def test_output_gate_extracts_ids_from_numbered_items_inside_severity_sections(self):
        report = "\n".join([
            "## FINDINGS",
            "### BLOCKER",
            "1. **C02-B01 (R-08):** defect",
            "PART-003.md:26-26",
            "ЦИТАТА: «source sentence»",
            "### MAJOR",
            "1. **C02-M01 (R-28):** another defect",
            "PART-003.md:26-26",
            "ЦИТАТА: «source sentence»"
        ])
        files = [("PART-003.md", "0026 | source sentence")]
        issues = runner.contract_output_issues(report, files)
        self.assertFalse(any("не имеет уникального ID finding" in issue for issue in issues))
        self.assertFalse(any("Finding C02-B01" in issue for issue in issues))
        self.assertFalse(any("Finding C02-M01" in issue for issue in issues))

    def test_finding_blocks_extracts_numbered_ids_only_within_severity_sections(self):
        report = "\n".join([
            "### BLOCKER",
            "1. **C02-B01 (R-08):** defect",
            "### MAJOR",
            "1. **C02-M01 (R-28):** another defect",
            "## TEST ORACLE PROPOSALS",
            "1. **R08-09:** test proposal"
        ])
        blocks = runner.contract_finding_blocks(report)
        self.assertEqual(["C02-B01", "C02-M01"], list(blocks))
        self.assertNotIn("R08-09", blocks)

    def test_severity_prefix_and_requirement_reference_are_not_misread_as_finding_id(self):
        report = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "1. **BLOCKER C02-B01: R-08 — first defect**",
            "- ID: R-08",
            "2. **BLOCKER C02-B03: R-08 — second defect**",
            "- ID: R-08"
        ])
        blocks = runner.contract_finding_blocks(report)
        self.assertEqual(["C02-B01", "C02-B03"], list(blocks))
        normalized, changes = runner.contract_normalize_duplicate_finding_ids(report)
        self.assertEqual([], changes)
        self.assertIn("- ID: R-08", normalized)
        self.assertNotIn("R-08-DUP", normalized)

    def test_output_gate_targets_actual_finding_ids_not_requirement_references(self):
        report = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "1. **BLOCKER C02-B01: R-08 — first defect**",
            "- ID: R-08",
            "2. **BLOCKER C02-B03: R-08 — second defect**",
            "- ID: R-08"
        ])
        issues = runner.contract_output_issues(report, [])
        self.assertTrue(any("Finding C02-B01" in issue for issue in issues))
        self.assertTrue(any("Finding C02-B03" in issue for issue in issues))
        self.assertFalse(any("Finding R-08" in issue for issue in issues))
        ids, _ = runner.contract_repair_targets(issues)
        self.assertEqual(["C02-B01", "C02-B03"], ids)

    def test_duplicate_finding_ids_in_severity_lists_are_normalized(self):
        report = "\n".join([
            "### BLOCKER",
            "1. **C02-B01 (R-08):** first defect",
            "2. **C02-B01 (R-09):** second defect"
        ])
        normalized, changes = runner.contract_normalize_duplicate_finding_ids(report)
        self.assertIn("C02-B01-DUP-02", normalized)
        self.assertEqual("C02-B01-DUP-02", changes[0]["normalized_id"])
        self.assertEqual(
            ["C02-B01", "C02-B01-DUP-02"],
            list(runner.contract_finding_blocks(normalized))
        )


class ScopeCoverageNormalizationTests(unittest.TestCase):
    def test_scope_coverage_replaces_global_ranges_with_exact_transmitted_parts(self):
        report = "\n".join([
            "## SCOPE / SOURCE COVERAGE",
            "- PART-001.md: 1–99",
            "- PART-002.md: 100–248",
            "## CLAUSE REGISTER",
            "| R-07 | Requirement |"
        ])
        files = [
            ("docs/PART-001.md", "0001 | first"),
            ("docs/PART-002.md", "0001 | second")
        ]
        normalized, changed = runner.contract_normalize_scope_coverage(report, files)
        self.assertTrue(changed)
        self.assertIn("- PART-001.md", normalized)
        self.assertIn("- PART-002.md", normalized)
        self.assertNotIn("100–248", normalized)
        self.assertIn("## CLAUSE REGISTER", normalized)
        self.assertIn("каждая часть имеет собственную локальную нумерацию строк", normalized)

    def test_scope_coverage_normalization_does_not_change_other_report_citations(self):
        report = "\n".join([
            "## SCOPE / SOURCE COVERAGE",
            "- PART-001.md: 1–99",
            "## FINDINGS",
            "C02-B01: PART-001.md:26-26"
        ])
        files = [("PART-001.md", "0001 | source")]
        normalized, changed = runner.contract_normalize_scope_coverage(report, files)
        self.assertTrue(changed)
        self.assertIn("C02-B01: PART-001.md:26-26", normalized)


class FindingReferenceTagTests(unittest.TestCase):
    def test_output_gate_extracts_id_with_requirement_reference_parenthesis(self):
        report = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01 (R-08)**",
            "- **Severity:** BLOCKER",
            "PART-003.md:26-26",
            "ЦИТАТА: «source sentence»"
        ])
        files = [("PART-003.md", "0026 | source sentence")]
        issues = runner.contract_output_issues(report, files)
        self.assertFalse(any("Finding C02-B01" in issue for issue in issues))
        self.assertFalse(any("не имеет уникального ID finding" in issue for issue in issues))
        self.assertEqual(["C02-B01"], list(runner.contract_finding_blocks(report)))

    def test_invalid_local_range_with_requirement_tag_targets_the_finding_for_repair(self):
        report = "\n".join([
            "### MINOR FINDINGS",
            "1. **ID: C02-B08 (R-08)**",
            "- **Severity:** MINOR",
            "PART-003.md:113-119",
            "ЦИТАТА: «source sentence»"
        ])
        files = [("PART-003.md", "0026 | source sentence")]
        issues = runner.contract_output_issues(report, files)
        finding_ids, missing_parts = runner.contract_repair_targets(issues)
        self.assertIn("C02-B08", finding_ids)
        self.assertEqual(["PART-003.md"], missing_parts)

    def test_duplicate_normalization_recognizes_requirement_reference_tags(self):
        report = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01 (R-08)**",
            "2. **ID: C02-B01 (R-09)**"
        ])
        normalized, changes = runner.contract_normalize_duplicate_finding_ids(report)
        self.assertIn("ID: C02-B01-DUP-02 (R-09)", normalized)
        self.assertEqual("C02-B01-DUP-02", changes[0]["normalized_id"])
        self.assertEqual(
            ["C02-B01", "C02-B01-DUP-02"],
            list(runner.contract_finding_blocks(normalized))
        )

    def test_repair_addendum_header_normalizes_requirement_reference_suffix(self):
        response = "\n".join([
            "## FINDING EVIDENCE ADDENDUM",
            "### ID: C02-B01 (R-08)",
            "PART-003.md:26-26",
            "ЦИТАТА: «source sentence»"
        ])
        entries = runner.contract_extract_addendum_entries(
            response, "## FINDING EVIDENCE ADDENDUM", ["C02-B01"]
        )
        self.assertEqual(
            ["### C02-B01\nPART-003.md:26-26\nЦИТАТА: «source sentence»"],
            entries
        )


class FindingSeverityHeaderTests(unittest.TestCase):
    def test_severity_findings_heading_and_inline_id_severity_are_parsed(self):
        report = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01 (R-08)** - **Severity: BLOCKER**",
            "PART-003.md:26-26",
            "ЦИТАТА: «source sentence»"
        ])
        files = [("PART-003.md", "0026 | source sentence")]
        issues = runner.contract_output_issues(report, files)
        self.assertEqual([], issues)
        self.assertEqual(["C02-B01"], list(runner.contract_finding_blocks(report)))

    def test_missing_citation_in_inline_id_severity_format_targets_finding(self):
        report = "\n".join([
            "### MINOR FINDINGS",
            "1. **ID: C02-B08 (R-08)** - **Severity: MINOR**",
            "ЦИТАТА: «source sentence»"
        ])
        files = [("PART-003.md", "0026 | source sentence")]
        issues = runner.contract_output_issues(report, files)
        finding_ids, _ = runner.contract_repair_targets(issues)
        self.assertIn("C02-B08", finding_ids)

    def test_severity_bullet_is_not_misclassified_as_a_finding_id(self):
        report = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01 (R-08)** - **Severity: BLOCKER**",
            "- **Severity:** BLOCKER",
            "PART-003.md:26-26",
            "ЦИТАТА: «source sentence»"
        ])
        blocks = runner.contract_finding_blocks(report)
        self.assertEqual(["C02-B01"], list(blocks))
        self.assertNotIn("Severity", blocks)

    def test_severity_mismatch_is_rejected(self):
        report = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01 (R-08)** - **Severity: MAJOR**",
            "PART-003.md:26-26",
            "ЦИТАТА: «source sentence»"
        ])
        files = [("PART-003.md", "0026 | source sentence")]
        issues = runner.contract_output_issues(report, files)
        self.assertTrue(any("Severity, не совпадающий" in issue for issue in issues))


class DeterministicFindingCitationTests(unittest.TestCase):
    def test_quote_resolver_finds_exact_single_line_quote(self):
        files = [("PART-003.md", "0026 | Exact source sentence here")]
        self.assertEqual(
            ("PART-003.md", 26, 26),
            runner.contract_resolve_quote_to_source("Exact source sentence here", files)
        )

    def test_quote_resolver_maps_multiline_quote_to_local_line_span(self):
        files = [("PART-003.md", "0026 | First exact sentence\n0027 | second exact sentence")]
        self.assertEqual(
            ("PART-003.md", 26, 27),
            runner.contract_resolve_quote_to_source(
                "First exact sentence second exact sentence", files
            )
        )

    def test_quote_resolver_ignores_inline_code_delimiters_and_missing_terminal_period(self):
        files = [("PART-003.md", "0026 | It is \x60θ=170°\x60 and the formula \x60s_i,s_{i+1}>0\x60 is false.")]
        self.assertEqual(
            ("PART-003.md", 26, 26),
            runner.contract_resolve_quote_to_source(
                "It is θ=170° and the formula s_i,s_{i+1}>0 is false", files
            )
        )

    def test_quote_resolver_does_not_normalize_internal_words_or_operators(self):
        files = [("PART-003.md", "0026 | The exact result is \x60θ=170°\x60 and \x60s_i>0\x60.")]
        with self.assertRaises(ValueError):
            runner.contract_resolve_quote_to_source(
                "The exact result is θ=171° and s_i>0", files
            )

    def test_quote_resolver_rejects_non_verbatim_or_unavailable_quote(self):
        files = [("PART-003.md", "0026 | Exact source sentence here")]
        with self.assertRaises(ValueError):
            runner.contract_resolve_quote_to_source("Paraphrased source sentence", files)

    def test_quote_resolver_chooses_first_deterministic_source_match(self):
        files = [
            ("PART-004.md", "0004 | repeated exact phrase"),
            ("PART-003.md", "0008 | repeated exact phrase")
        ]
        self.assertEqual(
            ("PART-003.md", 8, 8),
            runner.contract_resolve_quote_to_source("repeated exact phrase", files)
        )

    def test_finding_entry_normalizer_derives_quote_from_valid_short_source_range(self):
        raw_entries = ["\n".join([
            "### C02-B01",
            "ЦИТАТА: «model paraphrase ignored»",
            "Источник: PART-003.md:26-27"
        ])]
        files = [("PART-003.md", "\n".join([
            "0026 | Exact source sentence here.",
            "0027 | Additional exact source line."
        ]))]
        normalized = runner.contract_normalize_finding_addendum_entries(raw_entries, files)
        self.assertEqual(
            ["### C02-B01\nPART-003.md:26-27\nЦИТАТА: «Exact source sentence here. Additional exact source line.»"],
            normalized
        )

    def test_finding_entry_normalizer_allows_corrected_part_when_original_range_is_invalid(self):
        original = "\n".join([
            "### MAJOR FINDINGS",
            "**ID: C02-B06**",
            "The test coverage recommendation is in the source.",
            "PART-004.md:100-101"
        ])
        part_three_lines = [
            f"{number:04d} | Part three context line {number}."
            for number in range(1, 115)
        ]
        part_three_lines[90:98] = [
            f"{number:04d} | R08-{number - 90:02d}: Add a regression test for the specified geometry case."
            for number in range(91, 99)
        ]
        files = [
            ("PART-003.md", "\n".join(part_three_lines)),
            ("PART-004.md", "\n".join(
                f"{number:04d} | Part four context line {number}."
                for number in range(1, 38)
            ))
        ]
        normalized = runner.contract_normalize_finding_addendum_entries(
            ["### C02-B06\nPART-003.md:91-98"], files, original
        )
        self.assertIn("PART-003.md:91-98", normalized[0])
        self.assertIn("R08-01: Add a regression test", normalized[0])
        self.assertNotIn("PART-004.md:100-101", normalized[0])

    def test_finding_entry_normalizer_rejects_part_remap_when_original_range_is_valid(self):
        original = "\n".join([
            "### MAJOR FINDINGS",
            "**ID: C02-B06**",
            "A claim with a valid original range.",
            "PART-004.md:10-15"
        ])
        files = [
            ("PART-003.md", "\n".join(
                f"{number:04d} | Part three line {number}." for number in range(1, 115)
            )),
            ("PART-004.md", "\n".join(
                f"{number:04d} | Part four line {number}." for number in range(1, 38)
            ))
        ]
        with self.assertRaisesRegex(ValueError, "leaves its originally cited PART file"):
            runner.contract_normalize_finding_addendum_entries(
                ["### C02-B06\nPART-003.md:91-98"], files, original
            )

    def test_finding_entry_normalizer_canonicalizes_shorthand_part_single_line_citation(self):
        original = "\n".join([
            "## FINDINGS",
            "### MAJOR FINDINGS",
            "1. **ID: C02-B10 (MAJOR)**",
            "Owner decision remains open.",
            "PART-001.md:16-16"
        ])
        raw_entries = ["\n".join([
            "### C02-B10",
            "ЦИТАТА: «Exact owner decision source sentence.»",
            "PART-001:16"
        ])]
        files = [("PART-001.md", "0016 | Exact owner decision source sentence.")]
        normalized = runner.contract_normalize_finding_addendum_entries(
            raw_entries, files, original
        )
        self.assertEqual(
            ["### C02-B10\nPART-001.md:16-16\nЦИТАТА: «Exact owner decision source sentence.»"],
            normalized
        )

    def test_finding_entry_normalizer_preserves_unsupported_status_even_with_valid_range(self):
        raw_entries = ["\n".join([
            "### C02-B01",
            "UNSUPPORTED: source does not establish this claim",
            "PART-003.md:26-26"
        ])]
        files = [("PART-003.md", "0026 | Exact source sentence here.")]
        normalized = runner.contract_normalize_finding_addendum_entries(raw_entries, files)
        self.assertIn("UNSUPPORTED: source does not establish this claim", normalized[0])
        self.assertIn("REVIEWED SOURCE RANGE: PART-003.md:26-26", normalized[0])

    def test_unsupported_duplicate_identical_citations_are_collapsed_safely(self):
        original = "\n".join([
            "## FINDINGS",
            "### MAJOR FINDINGS",
            "1. **ID: C02-B08 (MAJOR)**",
            "Owner-controlled thresholds remain unresolved.",
            "PART-003.md:89-100"
        ])
        files = [("PART-003.md", "\n".join(
            f"{number:04d} | Source line {number}." for number in range(89, 101)
        ))]
        raw_entries = ["\n".join([
            "### C02-B08",
            "UNSUPPORTED: The reviewed source does not establish a numeric threshold value.",
            "The reviewed instruction appears in PART-003.md:99.",
            "ЦИТАТА: «Source line 99.»",
            "Ссылка: PART-003.md:99"
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(
            raw_entries, files, original
        )
        self.assertEqual(
            ["### C02-B08\nUNSUPPORTED: The reviewed source does not establish a numeric threshold value.\n"
             "REVIEWED SOURCE RANGE: PART-003.md:99-99"],
            normalized
        )
        issues = runner.contract_finding_addendum_validation_issues(
            original, normalized, ["C02-B08"], files
        )
        self.assertEqual([], issues)

    def test_unsupported_distinct_citations_are_not_silently_collapsed(self):
        original = "\n".join([
            "## FINDINGS",
            "### MAJOR FINDINGS",
            "1. **ID: C02-B08 (MAJOR)**",
            "Owner-controlled thresholds remain unresolved.",
            "PART-003.md:89-100"
        ])
        files = [("PART-003.md", "\n".join(
            f"{number:04d} | Source line {number}." for number in range(89, 101)
        ))]
        raw_entries = ["\n".join([
            "### C02-B08",
            "UNSUPPORTED: The reviewed source does not establish a numeric threshold value.",
            "PART-003.md:90",
            "REVIEWED SOURCE RANGE: PART-003.md:99-99"
        ])]
        with self.assertRaisesRegex(ValueError, "должен содержать ровно одну ссылку"):
            runner.contract_normalize_finding_addendum_entries(
                raw_entries, files, original
            )

    def test_unsupported_addendum_discards_quoted_sentence_with_terminal_period(self):
        original = "\n".join([
            "## FINDINGS",
            "### OBSERVATION FINDINGS",
            "1. **ID: C02-B12 (OBSERVATION)**",
            "A source passage was reviewed but does not establish the asserted rule."
        ])
        files = [("PART-002.md", "\n".join(
            f"{number:04d} | Exact source line {number}." for number in range(63, 73)
        ))]
        raw = "\n".join([
            "## FINDING EVIDENCE ADDENDUM",
            "### C02-B12",
            "**ID: C02-B12 (OBSERVATION)**",
            "**Описание:** Недостающие уточнения по bevel endpoints.",
            "**Ссылка:** PART-002.md:63-72",
            "**ЦИТАТА:** «Отчёт предлагает пересечение offset supporting lines с bevel cutoff line, но это предложение не утверждено».",
            "UNSUPPORTED: The reviewed passage describes a proposal, not an accepted normative rule."
        ])
        entries = runner.contract_extract_addendum_entries(
            raw, "## FINDING EVIDENCE ADDENDUM", ["C02-B12"]
        )
        normalized = runner.contract_normalize_finding_addendum_entries(entries, files, original)
        self.assertIn("UNSUPPORTED: The reviewed passage describes a proposal", normalized[0])
        self.assertIn("REVIEWED SOURCE RANGE: PART-002.md:63-72", normalized[0])
        self.assertNotIn("ЦИТАТА:", normalized[0])
        issues = runner.contract_finding_addendum_validation_issues(
            original, normalized, ["C02-B12"], files
        )
        self.assertEqual([], issues)

    def test_finding_entry_normalizer_preserves_unsupported_reason_and_reviewed_range(self):
        original = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **BLOCKER C02-B01: R-08 — first**",
            "PART-003.md:7-16"
        ])
        files = [("PART-003.md", "\n".join(
            [f"{number:04d} | source line {number}" for number in range(7, 17)]
        ))]
        raw = ["\n".join([
            "### C02-B01",
            "**UNSUPPORTED**",
            "Ссылка: PART-003.md:13-16",
            "The cited counterexample does not establish the universal claim."
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(raw, files, original)
        self.assertIn("UNSUPPORTED: The cited counterexample does not establish the universal claim.", normalized[0])
        self.assertIn("REVIEWED SOURCE RANGE: PART-003.md:13-16", normalized[0])
        self.assertNotIn("ЦИТАТА:", normalized[0])

    def test_finding_entry_normalizer_accepts_inline_unsupported_reason(self):
        original = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **BLOCKER C02-B01: R-08 — first**",
            "PART-003.md:7-16"
        ])
        files = [("PART-003.md", "\n".join(
            [f"{number:04d} | source line {number}" for number in range(7, 17)]
        ))]
        raw = ["### C02-B01\nUNSUPPORTED: This source does not establish the asserted universal condition.\nPART-003.md:13-16"]
        normalized = runner.contract_normalize_finding_addendum_entries(raw, files, original)
        self.assertIn("UNSUPPORTED: This source does not establish the asserted universal condition.", normalized[0])

    def test_finding_entry_normalizer_rejects_unsupported_without_reason(self):
        original = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **BLOCKER C02-B01: R-08 — first**",
            "PART-003.md:7-16"
        ])
        files = [("PART-003.md", "\n".join(
            [f"{number:04d} | source line {number}" for number in range(7, 17)]
        ))]
        raw = ["### C02-B01\nUNSUPPORTED\nPART-003.md:13-16"]
        with self.assertRaisesRegex(ValueError, "substantive reason"):
            runner.contract_normalize_finding_addendum_entries(raw, files, original)

    def test_finding_entry_normalizer_rejects_unsupported_range_outside_original(self):
        original = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **BLOCKER C02-B01: R-08 — first**",
            "PART-003.md:7-16"
        ])
        files = [("PART-003.md", "\n".join(
            [f"{number:04d} | source line {number}" for number in range(7, 41)]
        ))]
        raw = ["### C02-B01\nUNSUPPORTED: reason is sufficiently detailed here.\nPART-003.md:30-35"]
        with self.assertRaisesRegex(ValueError, "outside its original Finding source range"):
            runner.contract_normalize_finding_addendum_entries(raw, files, original)

    def test_output_gate_accepts_unsupported_disposition_without_supporting_quote(self):
        original = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **BLOCKER C02-B01: R-08 — first**",
            "PART-003.md:7-16"
        ])
        files = [("PART-003.md", "\n".join(
            [f"{number:04d} | source line {number}" for number in range(7, 17)]
        ))]
        addendum = "\n".join([
            "## FINDING EVIDENCE ADDENDUM",
            "### C02-B01",
            "UNSUPPORTED: The cited counterexample does not establish the universal claim.",
            "REVIEWED SOURCE RANGE: PART-003.md:13-16"
        ])
        issues = runner.contract_output_issues(original + "\n\n" + addendum, files)
        self.assertEqual([], [issue for issue in issues if "C02-B01" in issue or "FINDING EVIDENCE ADDENDUM" in issue])

    def test_finding_entry_normalizer_rejects_missing_citation_even_with_quote(self):
        raw_entries = ["\n".join([
            "### C02-B01",
            "ЦИТАТА: «Exact source sentence here.»"
        ])]
        files = [("PART-003.md", "0026 | Exact source sentence here.")]
        with self.assertRaisesRegex(ValueError, "PART: PART-NNN.md"):
            runner.contract_normalize_finding_addendum_entries(raw_entries, files)

    def test_finding_source_ranges_are_extracted_per_original_finding(self):
        original = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **BLOCKER C02-B01: R-08 — first**",
            "PART-003.md:7-16",
            "2. **BLOCKER C02-B03: R-09 — second**",
            "PART-003.md:30-39"
        ])
        self.assertEqual(
            {"C02-B01": [("PART-003.md", 7, 16)],
             "C02-B03": [("PART-003.md", 30, 39)]},
            runner.contract_finding_source_ranges(original)
        )

    def test_finding_normalizer_rejects_range_outside_original_finding_reference(self):
        original = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **BLOCKER C02-B01: R-08 — first**",
            "PART-003.md:7-16"
        ])
        files = [("PART-003.md", "\n".join(
            [f"{number:04d} | Original valid source line {number}." for number in range(7, 17)]
            + [
                "0030 | Valid source line but outside the original Finding range.",
                "0031 | Another line."
            ]
        ))]
        with self.assertRaisesRegex(ValueError, "outside its original Finding source range"):
            runner.contract_normalize_finding_addendum_entries(
                ["### C02-B01\nPART-003.md:30-31"], files, original
            )

    def test_finding_normalizer_accepts_subrange_inside_original_finding_reference(self):
        original = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **BLOCKER C02-B01: R-08 — first**",
            "PART-003.md:7-16"
        ])
        files = [("PART-003.md", "\n".join(
            f"{number:04d} | Exact source line {number}." for number in range(7, 17)
        ))]
        normalized = runner.contract_normalize_finding_addendum_entries(
            ["### C02-B01\nPART-003.md:10-10"], files, original
        )
        self.assertIn("PART-003.md:10-10", normalized[0])
        self.assertIn("Exact source line 10.", normalized[0])

    def test_retry_prompt_uses_original_finding_ranges_not_invalid_model_range(self):
        original_prompt = (
            "===== ORIGINAL FINDING: C02-B01 =====\n"
            "PART-003.md:7-16\n"
            "EXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:\n"
            "===== EXACT SOURCE RANGE: PART-003.md:7-16 =====\n"
        )
        previous_answer = "PART-003.md:30-39"
        files = [("PART-003.md", "\n".join(
            [f"{number:04d} | source line {number}" for number in range(7, 17)]
            + ["0030 | Invalid model-selected range"]
        ))]
        prompt = runner.contract_finding_evidence_retry_prompt(
            original_prompt, previous_answer, ["C02-B01"],
            ["range outside original Finding source range"], files
        )
        self.assertIn("0007 | source line 7", prompt)
        self.assertNotIn("0030 | Invalid model-selected range", prompt)
        self.assertIn("внутри исходного диапазона этого Finding", prompt)
        self.assertNotIn("PART-003.md:30-39", prompt)
    def test_finding_entry_normalizer_rejects_invalid_or_too_wide_source_range(self):
        files = [("PART-003.md", "\n".join(
            f"{number:04d} | Source line {number}." for number in range(26, 37)
        ))]
        for citation in ("PART-003.md:29-26", "PART-003.md:26-36", "PART-003.md:37-37"):
            with self.subTest(citation=citation):
                with self.assertRaises(ValueError):
                    runner.contract_normalize_finding_addendum_entries(
                        ["### C02-B01\n" + citation], files
                    )

    def test_finding_entry_normalizer_accepts_ten_consecutive_source_lines(self):
        files = [("PART-003.md", "\n".join(
            f"{number:04d} | Source line {number}." for number in range(26, 36)
        ))]
        normalized = runner.contract_normalize_finding_addendum_entries(
            ["### C02-B01\nPART-003.md:26-35"], files
        )
        self.assertIn("PART-003.md:26-35", normalized[0])
        self.assertIn("Source line 35.", normalized[0])

    def test_finding_entry_normalizer_rejects_multiple_source_ranges(self):
        raw = ["### C02-B01\nPART-003.md:26-26\nPART-003.md:27-27"]
        files = [("PART-003.md", "0026 | First.\n0027 | Second.")]
        with self.assertRaisesRegex(ValueError, "ровно одну ссылку"):
            runner.contract_normalize_finding_addendum_entries(raw, files)

    def test_retry_prompt_forbids_duplicate_source_citation_labels(self):
        prompt = runner.contract_finding_evidence_retry_prompt(
            "original bounded prompt", "previous answer", ["C02-B01"],
            ["range must be no more than ten lines"], []
        )
        self.assertIn("ровно одна occurrence PART-NNN.md:range total", prompt)
        self.assertIn("не пиши поле Ссылка:", prompt)
        self.assertIn("runner проверит единственную ссылку", prompt)

    def test_retry_prompt_requests_short_source_range_not_model_quote(self):
        prompt = runner.contract_finding_evidence_retry_prompt(
            "original bounded prompt", "previous answer", ["C02-B01"],
            ["range must be no more than ten lines"], []
        )
        self.assertIn("одну–десять последовательных локальных строк", prompt)
        self.assertIn("Не возвращай поле PART:, ЦИТАТА", prompt)
        self.assertIn("runner проверит единственную ссылку", prompt)
        self.assertNotIn("20–500 символов", prompt)
        self.assertNotIn("runner разрешит цитату в локальный диапазон", prompt)
    def test_retry_prompt_includes_exact_source_lines_and_requests_only_a_range(self):
        files = [("PART-003.md", "\n".join([
            "0026 | Exact source line one.",
            "0027 | Exact source line two."
        ]))]
        original_prompt = (
            "EXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:\n"
            "===== EXACT SOURCE RANGE: PART-003.md:26-27 =====\n"
        )
        prompt = runner.contract_finding_evidence_retry_prompt(
            original_prompt,
            "C02-B01: PART-003.md:26-27",
            ["C02-B01"],
            ["range must be no more than ten lines"],
            files
        )
        self.assertIn("0026 | Exact source line one.", prompt)
        self.assertIn("Выбери один короткий диапазон из этих строк", prompt)
        self.assertIn("Не возвращай поле PART:, ЦИТАТА", prompt)
        self.assertIn("runner проверит единственную ссылку", prompt)
        self.assertNotIn("Верни PART: PART-NNN.md", prompt)
        self.assertNotIn("runner сам вычислит локальный диапазон", prompt)



class FindingIdFindingFormatTests(unittest.TestCase):
    def test_finding_blocks_recognize_bold_id_labels_without_capturing_requirement_ids(self):
        original = "\n".join([
            "### BLOCKER FINDINGS",
            "**ID: C02-B01**",
            "**Тип:** BLOCKER",
            "The convex miter claim is contradicted.",
            "**ID: R-08**",
            "This is a requirement identifier, not a Finding.",
            "### MAJOR FINDINGS",
            "**ID: M01**",
            "**Тип:** MAJOR",
            "The bevel construction needs correction."
        ])
        blocks = runner.contract_finding_blocks(original)
        self.assertEqual(["C02-B01", "M01"], list(blocks))
        self.assertIn("The convex miter claim is contradicted.", blocks["C02-B01"])
        self.assertIn("The bevel construction needs correction.", blocks["M01"])
        self.assertNotIn("R-08", blocks)

    def test_finding_blocks_recognize_numbered_id_finding_markers(self):
        original = "\n".join([
            "## FINDINGS",
            "1. **ID-FINDING-01**",
            "**Severity:** BLOCKER",
            "Evidence PART-003.md:999-1000.",
            "2. **ID-FINDING-02**",
            "**Severity:** MAJOR",
            "Evidence PART-004.md:888-900."
        ])
        blocks = runner.contract_finding_blocks(original)
        self.assertEqual(["ID-FINDING-01", "ID-FINDING-02"], list(blocks))
        self.assertIn("PART-003.md:999-1000", blocks["ID-FINDING-01"])

    def test_invalid_citation_is_attributed_to_finding_and_becomes_repair_target(self):
        report = "\n".join([
            "## FINDINGS",
            "1. **ID-FINDING-01**",
            "**Severity:** BLOCKER",
            "Evidence PART-003.md:999-1000."
        ])
        issues = runner.contract_output_issues(
            report,
            [("PART-003.md", "0001 | Exact source line.")]
        )
        self.assertTrue(any("Finding ID-FINDING-01" in issue for issue in issues))
        self.assertEqual((["ID-FINDING-01"], ["PART-003.md"]), runner.contract_repair_targets(issues))

    def test_finding_quote_resolves_when_original_local_range_is_invalid(self):
        original = "\n".join([
            "## FINDINGS",
            "1. **ID-FINDING-01**",
            "**Severity:** BLOCKER",
            "Evidence PART-003.md:999-1000."
        ])
        files = [("PART-003.md", "0026 | Exact source sentence used to support the finding.")]
        raw = ["\n".join([
            "### ID-FINDING-01",
            "PART: PART-003.md",
            "ЦИТАТА: «Exact source sentence used to support the finding.»"
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(raw, files, original)
        self.assertEqual(
            ["### ID-FINDING-01\nPART-003.md:26-26\nЦИТАТА: «Exact source sentence used to support the finding.»"],
            normalized
        )

    def test_finding_quote_accepts_bold_part_label_and_long_exact_excerpt(self):
        original = "\n".join([
            "## FINDINGS",
            "1. **ID-FINDING-01**",
            "Evidence PART-003.md:999-1000."
        ])
        quote = (
            "The source states that the geometric construction must preserve the specified supporting-line "
            "conditions for every permitted positive offset, and that the resulting intersection must remain "
            "within the required sector."
        )
        self.assertGreater(len(quote), 120)
        files = [("PART-003.md", "0026 | " + quote)]
        raw = ["\n".join([
            "### ID-FINDING-01",
            "**PART:** PART-003.md",
            "**ЦИТАТА:** «" + quote + "»"
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(raw, files, original)
        self.assertEqual(
            ["### ID-FINDING-01\nPART-003.md:26-26\nЦИТАТА: «" + quote + "»"],
            normalized
        )

    def test_finding_quote_is_resolved_inside_original_part_even_if_model_range_is_wrong(self):
        original = "\n".join([
            "## FINDINGS",
            "1. **ID-FINDING-01**",
            "Evidence PART-003.md:26-26."
        ])
        files = [("PART-003.md", "0026 | Original source line.\n0027 | Another exact sentence supporting the finding.")]
        raw = ["\n".join([
            "### ID-FINDING-01",
            "PART: PART-003.md",
            "ЦИТАТА: «Another exact sentence supporting the finding.»"
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(raw, files, original)
        self.assertEqual(
            ["### ID-FINDING-01\nPART-003.md:27-27\nЦИТАТА: «Another exact sentence supporting the finding.»"],
            normalized
        )

    def test_separate_quote_and_model_citation_are_resolved_from_exact_source_text(self):
        original = "\n".join([
            "## FINDINGS",
            "1. **ID-FINDING-01**",
            "Evidence PART-003:28-30."
        ])
        files = [("PART-003.md", "\n".join([
            "0009 | Exact source evidence sentence for this finding.",
            "0010 |",
            "0011 | Another supporting source sentence."
        ]))]
        raw = ["\n".join([
            "### ID-FINDING-01",
            "**VERIFIED**",
            "ЦИТАТА: «Exact source evidence sentence for this finding.»",
            "ССЫЛКА: PART-003.md:10-12"
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(raw, files, original)
        self.assertEqual(
            ["### ID-FINDING-01\nPART-003.md:9-9\nЦИТАТА: «Exact source evidence sentence for this finding.»"],
            normalized
        )


class MultilineExactQuoteResolutionTests(unittest.TestCase):
    def test_exact_quote_with_blank_source_line_normalizes_whitespace(self):
        original = "\n".join([
            "## FINDINGS",
            "1. **ID-FINDING-01**",
            "Evidence PART-003:28-30."
        ])
        files = [("PART-003.md", "\n".join([
            "0009 | First exact source sentence.",
            "0010 |",
            "0011 | Second exact source sentence."
        ]))]
        raw = ["\n".join([
            "### ID-FINDING-01",
            "ЦИТАТА: «First exact source sentence. Second exact source sentence.»",
            "ССЫЛКА: PART-003.md:10-12"
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(raw, files, original)
        self.assertEqual(
            ["### ID-FINDING-01\nPART-003.md:9-11\nЦИТАТА: «First exact source sentence.  Second exact source sentence.»"],
            normalized
        )


class NestedEvidenceCitationTests(unittest.TestCase):
    def test_quote_line_citation_is_selected_from_nested_enclosing_range(self):
        original = "\n".join([
            "## FINDINGS",
            "### BLOCKER (ID: C02-B01)",
            "Evidence PART-003:9-26."
        ])
        numbered = "\n".join(
            f"{line:04d} | source line {line} is part of the original bounded evidence range."
            for line in range(9, 27)
        )
        files = [("PART-003.md", numbered)]
        raw = ["\n".join([
            "### C02-B01",
            "PART-003.md:9-26",
            "- **ЦИТАТА:** «Model quote is not trusted as source text.» (PART-003.md:13-13)"
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(raw, files, original)
        self.assertEqual(
            ["### C02-B01\nPART-003.md:13-13\nЦИТАТА: «source line 13 is part of the original bounded evidence range.»"],
            normalized
        )

    def test_quote_line_citation_outside_enclosing_range_is_rejected(self):
        original = "\n".join([
            "## FINDINGS",
            "### BLOCKER (ID: C02-B01)",
            "Evidence PART-003:9-12."
        ])
        numbered = "\n".join(
            f"{line:04d} | source line {line} exists in the file."
            for line in range(9, 27)
        )
        files = [("PART-003.md", numbered)]
        raw = ["\n".join([
            "### C02-B01",
            "PART-003.md:9-12",
            "- **ЦИТАТА:** «Model quote.» (PART-003.md:13-13)"
        ])]
        with self.assertRaisesRegex(ValueError, "nested inside the enclosing source range"):
            runner.contract_normalize_finding_addendum_entries(raw, files, original)


class SingleLineEvidenceCitationTests(unittest.TestCase):
    def test_single_line_citation_is_normalized_to_exact_local_source_quote(self):
        original = "\n".join([
            "## FINDINGS",
            "### BLOCKER (ID: C02-B01)",
            "Evidence PART-003:28-30."
        ])
        files = [("PART-003.md", "0028 | Exact source evidence line copied from the original PART file.")]
        raw = ["\n".join([
            "### C02-B01",
            "**VERIFIED**",
            "PART-003.md:28",
            "«Model-authored explanation that is not the source quote.»"
        ])]
        normalized = runner.contract_normalize_finding_addendum_entries(raw, files, original)
        self.assertEqual(
            ["### C02-B01\nPART-003.md:28-28\nЦИТАТА: «Exact source evidence line copied from the original PART file.»"],
            normalized
        )

    def test_retry_source_context_accepts_part_reference_without_md(self):
        files = [("PART-003.md", "0028 | exact source line 28\n0029 | exact source line 29")]
        context = runner.contract_retry_source_context("Evidence PART-003:28-29.", files)
        self.assertIn("EXACT SOURCE RANGE: PART-003.md:28-29", context)
        self.assertIn("0028 | exact source line 28", context)
        self.assertIn("0029 | exact source line 29", context)


class GigaChatBoldFindingTitleTests(unittest.TestCase):
    def test_bold_finding_titles_are_parsed_without_misclassifying_requirement_ids(self):
        report = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "**C02-B01: first blocker finding**",
            "- **ID:** C02-B01",
            "ЦИТАТА: «An exact source quote that supports this finding.»",
            "ССЫЛКА: PART-003.md:28-28",
            "**R-08: requirement reference, not a finding**",
            "### MAJOR FINDINGS",
            "**C02-M01: first major finding**",
            "- **ID:** C02-M01",
            "ЦИТАТА: «A second exact source quote that supports this finding.»",
            "ССЫЛКА: PART-003.md:29-29"
        ])
        blocks = runner.contract_finding_blocks(report)
        self.assertEqual(["C02-B01", "C02-M01"], list(blocks))
        files = [("PART-003.md", "\n".join([
            "0028 | An exact source quote that supports this finding.",
            "0029 | A second exact source quote that supports this finding."
        ]))]
        issues = runner.contract_output_issues(report, files)
        self.assertEqual([], issues)

    def test_bold_title_parser_does_not_capture_requirement_ids(self):
        markers = runner.contract_group_finding_markers("\n".join([
            "**R-08: requirement reference**",
            "**C02-B01: actual finding**"
        ]))
        self.assertEqual(["C02-B01"], [item[1] for item in markers])

class GigaChatSeverityGroupFindingTests(unittest.TestCase):
    def test_severity_headers_with_parenthetical_labels_parse_all_top_level_finding_ids(self):
        report = "\n".join([
            "## FINDINGS",
            "### BLOCKER (CRITICAL)",
            "1. **ID: C02-B01 (BLOCKER)** - First blocker.",
            "   - ID: R-08",
            "### MAJOR",
            "6. **ID: C02-B06 (MAJOR)** - Major finding.",
            "   - ID: R-08",
            "### MINOR",
            "9. **ID: M01 (MINOR)** - Minor finding.",
            "   - ID: R-08",
            "### OBSERVATION",
            "11. **ID: UNDERSPECIFIED (OBSERVATION)** - Observation."
        ])
        blocks = runner.contract_finding_blocks(report)
        self.assertEqual(
            ["C02-B01", "C02-B06", "M01", "UNDERSPECIFIED"],
            list(blocks)
        )

    def test_numbered_verified_findings_with_dash_titles_ignore_nested_requirement_ids(self):
        report = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "1. **C02-B01 (VERIFIED)** - First finding title.",
            "   - ID: R-08",
            "   - Ссылка: PART-003.md:7-7",
            "   - ЦИТАТА: «Exact evidence one.»",
            "2. **C02-B02 (VERIFIED)** - Second finding title.",
            "   - ID: R-08",
            "   - Ссылка: PART-003.md:8-8",
            "   - ЦИТАТА: «Exact evidence two.»"
        ])
        source = "\n".join([
            "0007 | Exact evidence one.",
            "0008 | Exact evidence two."
        ])
        files = [("PART-003.md", source)]
        blocks = runner.contract_finding_blocks(report)
        self.assertEqual(["C02-B01", "C02-B02"], list(blocks))
        issues = runner.contract_output_issues(report, files)
        self.assertEqual([], issues)

    def report(self):
        return "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS (ID: BXX)",
            "1. **B01: first blocker finding**",
            "- ID: R-10",
            "Evidence PART-003:28-30.",
            "2. **B02: second blocker finding**",
            "- ID: R-08",
            "Evidence PART-003:31-33.",
            "### MAJOR FINDINGS (ID: MXX)",
            "1. **M01: first major finding**",
            "- ID: R-10",
            "Evidence PART-003:34-36."
        ])

    def test_group_placeholders_are_not_findings_and_requirement_ids_are_not_renamed(self):
        report = self.report()
        blocks = runner.contract_finding_blocks(report)
        self.assertEqual(["B01", "B02", "M01"], list(blocks))
        normalized, changes = runner.contract_normalize_duplicate_finding_ids(report)
        self.assertEqual([], changes)
        self.assertEqual(report, normalized)

    def test_group_finding_ids_become_repair_targets(self):
        report = self.report()
        issues = runner.contract_output_issues(
            report,
            [("PART-003.md", "0028 | First evidence line.\n0029 | Second evidence line.\n0030 | Third evidence line.")]
        )
        targets, missing = runner.contract_repair_targets(issues)
        self.assertEqual(["B01", "B02", "M01"], targets)
        self.assertIn("PART-003.md", missing)

    def test_source_ranges_accept_part_reference_without_md_suffix(self):
        allowed = runner.contract_finding_source_ranges(self.report())
        self.assertEqual(
            [("PART-003.md", 28, 30)],
            allowed["B01"]
        )

    def test_bold_id_prefix_before_parenthesized_citation_is_parsed(self):
        report = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B07** (PART-003.md:114-118)",
            "Описание первого Finding.",
            "### MAJOR FINDINGS",
            "1. **ID: C02-B08** (PART-003.md:119-127)",
            "Описание второго Finding."
        ])
        source = "\n".join(
            f"{number:04d} | Source line {number}."
            for number in range(1, 116)
        )
        files = [("PART-003.md", source)]
        blocks = runner.contract_finding_blocks(report)
        self.assertEqual(["C02-B07", "C02-B08"], list(blocks))
        issues = runner.contract_output_issues(report, files)
        self.assertTrue(any("Finding C02-B07" in issue for issue in issues))
        self.assertTrue(any("Finding C02-B08" in issue for issue in issues))
        finding_ids, _ = runner.contract_repair_targets(issues)
        self.assertEqual(["C02-B07", "C02-B08"], finding_ids)

    def test_repair_prompt_supplies_original_part_for_invalid_finding_ranges(self):
        report = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B07** (PART-003.md:114-118)",
            "Description of first Finding.",
            "### MAJOR FINDINGS",
            "1. **ID: C02-B08** (PART-003.md:119-127)",
            "Description of second Finding."
        ])
        source = "\n".join(
            f"{number:04d} | Source line {number}."
            for number in range(1, 116)
        )
        prompt = runner.contract_evidence_repair_prompt(
            ["C02-B07", "C02-B08"], [], [("PART-003.md", source)], report
        )
        self.assertIn("===== SOURCE FILE: PART-003.md =====", prompt)
        self.assertIn("0001 | Source line 1.", prompt)
        self.assertIn("0115 | Source line 115.", prompt)


class SourceCoverageCaseNormalizationTests(unittest.TestCase):
    def test_case_only_model_quote_difference_is_canonicalized_to_exact_source(self):
        files = [("PART-001.md", "0001 | NAGAPLAS / BIMOB — INDEPENDENT ENGINEERING AUDIT REPORT (V2).")]
        raw = ["\n".join([
            "### PART-001.md",
            "ЦИТАТА: «NAGAPLAS / Bimob — INDEPENDENT ENGINEERING AUDIT REPORT (V2)»"
        ])]
        normalized = runner.contract_normalize_source_coverage_entries(raw, files)
        self.assertEqual(
            ["### PART-001.md\nPART-001.md:1-1\nЦИТАТА: «NAGAPLAS / BIMOB — INDEPENDENT ENGINEERING AUDIT REPORT (V2).»"],
            normalized
        )

    def test_quote_resolver_remains_case_sensitive_by_default(self):
        files = [("PART-001.md", "0001 | NAGAPLAS / BIMOB — INDEPENDENT ENGINEERING AUDIT REPORT (V2).")]
        with self.assertRaises(ValueError):
            runner.contract_resolve_quote_to_source(
                "NAGAPLAS / Bimob — INDEPENDENT ENGINEERING AUDIT REPORT (V2)", files
            )

class OverwideFindingRangeTests(unittest.TestCase):
    def test_contract_output_rejects_finding_citation_over_ten_lines(self):
        report = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01**",
            "Описание: A claim that requires source support.",
            "Ссылка: PART-005.md:0001-0011",
            "ЦИТАТА: «Source line one.»"
        ])
        source = "\n".join(
            f"{number:04d} | " + ("Source line one." if number == 1 else f"Source line {number}.")
            for number in range(1, 20)
        )
        issues = runner.contract_output_issues(report, [("PART-005.md", source)])
        self.assertTrue(any("C02-B01" in issue and "десять локальных строк" in issue for issue in issues))

    def test_overwide_original_finding_range_is_invalid_for_repair_routing(self):
        files = [
            ("PART-005.md", "\n".join(
                f"{number:04d} | Part five line {number}." for number in range(1, 150)
            )),
            ("PART-006.md", "\n".join(
                f"{number:04d} | Part six line {number}." for number in range(1, 120)
            ))
        ]
        original = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01**",
            "Описание: Missing physical boundary definition.",
            "Ссылка: PART-005.md:0001-0110",
            "ЦИТАТА: «unverified quote»"
        ])
        prompt = runner.contract_evidence_repair_prompt(["C02-B01"], [], files, original)
        self.assertIn("исходная ссылка отсутствует в локальной нумерации или превышает десять строк", prompt)
        self.assertIn("===== SOURCE FILE: PART-005.md =====", prompt)
        self.assertIn("===== SOURCE FILE: PART-006.md =====", prompt)
        self.assertIn("[INVALID ORIGINAL LOCATOR REMOVED]", prompt)
        self.assertNotIn("Ссылка: PART-005.md:0001-0110", prompt)

    def test_retry_removes_overwide_original_range_and_explains_unsupported_limit(self):
        files = [
            ("PART-005.md", "\n".join(
                f"{number:04d} | Part five line {number}." for number in range(1, 150)
            )),
            ("PART-006.md", "\n".join(
                f"{number:04d} | Part six line {number}." for number in range(1, 120)
            ))
        ]
        original_prompt = "\n".join([
            "===== ORIGINAL FINDING: C02-B01 =====",
            "C02-B01",
            "Ссылка: PART-005.md:0001-0110",
            "EXACT NUMBERED SOURCE LINES REFERENCED BY THE ORIGINAL FINDINGS:",
            "===== SOURCE FILE: PART-005.md ====="
        ])
        prompt = runner.contract_finding_evidence_retry_prompt(
            original_prompt,
            "rejected answer",
            ["C02-B01"],
            ["Finding C02-B01 contains an invalid local source range."],
            files
        )
        self.assertIn("Исходная ссылка этого Finding недопустима", prompt)
        self.assertIn("PART-005.md:0001-0110 недопустим", prompt)
        self.assertNotIn("Ссылка: PART-005.md:0001-0110", prompt)
        self.assertNotIn("EXACT SOURCE RANGE: PART-005.md:0001-0110", prompt)
        self.assertIn("[INVALID ORIGINAL SOURCE CONTEXT REMOVED]", prompt)


class InvalidCitationRepairTargetTests(unittest.TestCase):
    def test_missing_local_source_range_is_attributed_to_owning_finding(self):
        report = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "1. **B01: finding with invalid source range**",
            "ЦИТАТА: «An exact source quote that supports this finding.»",
            "ССЫЛКА: PART-003.md:114-116"
        ])
        files = [("PART-003.md", "0114 | Available source line one.\n0115 | Available source line two.")]
        issues = runner.contract_output_issues(report, files)
        targets, missing = runner.contract_repair_targets(issues)
        self.assertIn("B01", targets)
        self.assertEqual(["PART-003.md"], missing)

class SourceDerivedClauseRegisterTests(unittest.TestCase):
    def source(self):
        rows = [
            "0001 | ## 3. Реестр требований R-07…R-29",
            "0002 |",
            "0003 | **Важно:** таблица фиксирует только явно присутствующее в аудиторском отчёте.",
            "0004 |",
            "0005 | | ID | Название | Статус |",
            "0006 | |---|---|---|"
        ]
        rows.extend(
            f"{number + 7:04d} | | R-{number:02d} | Requirement {number} | UNKNOWN |"
            for number in range(7, 30)
        )
        rows.append("0031 | ## 4. Следующий раздел")
        return "\n".join(rows)

    def test_clause_register_is_copied_verbatim_from_part_001(self):
        register = runner.contract_build_clause_register([("PART-001.md", self.source())])
        self.assertIn("## CLAUSE REGISTER", register)
        self.assertIn("**Важно:** таблица фиксирует только явно присутствующее в аудиторском отчёте.", register)
        for number in range(7, 30):
            self.assertIn(f"| R-{number:02d} | Requirement {number} | UNKNOWN |", register)

    def test_clause_register_is_inserted_before_findings(self):
        answer = "## SCOPE\nCoverage.\n\n## FINDINGS\nNo findings."
        updated, changed = runner.contract_apply_clause_register(answer, [("PART-001.md", self.source())])
        self.assertTrue(changed)
        self.assertLess(updated.index("## CLAUSE REGISTER"), updated.index("## FINDINGS"))
        self.assertIn("| R-29 | Requirement 29 | UNKNOWN |", updated)

    def test_incomplete_clause_register_is_replaced_with_source_register(self):
        answer = "## CLAUSE REGISTER\n| R-07 | incomplete |\n\n## FINDINGS\nNo findings."
        updated, changed = runner.contract_apply_clause_register(answer, [("PART-001.md", self.source())])
        self.assertTrue(changed)
        self.assertIn("| R-29 | Requirement 29 | UNKNOWN |", updated)
        self.assertNotIn("| R-07 | incomplete |", updated)

    def test_non_adr_part_without_source_register_does_not_require_r07_r29(self):
        packet = "0001 | # NCGS semantic review packet\n0002 | ## 3. Proposed atoms\n0003 | NCGS-REQ-0002"
        self.assertEqual("", runner.contract_build_clause_register([("PART-001.md", packet)]))
        answer = "## CLAUSE REGISTER\nNo source register supplied.\n\n## FINDINGS\n"
        updated, changed = runner.contract_apply_clause_register(answer, [("PART-001.md", packet)])
        self.assertFalse(changed)
        self.assertEqual(answer, updated)


class ContractCitationIntegrityTests(unittest.TestCase):
    def test_rejects_malformed_and_header_only_part_citations(self):
        answer = (
            "Finding C02-M01 cites PART-001.md:0001-0001 and PART-002.md:0001-0010. "
            "It also contains malformed references PART-0084 and PART-0074."
        )
        files = {
            "PART-001.md": "0001 | Source excerpt.",
            "PART-002.md": "0001 | Header.\n0002 | Provenance.\n0003 | SOURCE 7 | Applies to all contracts."
        }
        issues = runner.contract_citation_integrity_issues(answer, files)
        self.assertTrue(any("PART-0084" in issue for issue in issues))
        self.assertTrue(any("PART-0074" in issue for issue in issues))
        self.assertTrue(any("PART-002.md do not reach" in issue for issue in issues))

    def test_integrated_integrity_scan_leaves_bad_legacy_range_for_addendum_reconciliation(self):
        answer = "Finding C02-M01 cites PART-001.md:9-1."
        files = {"PART-001.md": "0001 | Source excerpt."}
        self.assertEqual(
            [],
            runner.contract_citation_integrity_issues(answer, files, validate_bounds=False)
        )

    def test_accepts_sparse_local_line_number_citation_not_physical_line_index(self):
        answer = "Finding C02-M01 cites PART-003.md:0026-0026."
        files = {"PART-003.md": "0026 | Exact source evidence."}
        self.assertEqual([], runner.contract_citation_integrity_issues(answer, files))

    def test_rejects_missing_local_line_number_even_when_within_physical_file_length(self):
        answer = "Finding C02-M01 cites PART-003.md:0002-0002."
        files = {"PART-003.md": "0026 | Exact source evidence."}
        issues = runner.contract_citation_integrity_issues(answer, files)
        self.assertTrue(any("local line manifest" in issue for issue in issues))

    def test_accepts_valid_numbered_canonical_source_excerpt_citation(self):
        answer = "Finding C02-M01 cites PART-002.md:0003-0003."
        files = {
            "PART-002.md": "0001 | Header.\n0002 | Provenance.\n0003 | SOURCE 7 | Applies to all contracts."
        }
        self.assertEqual([], runner.contract_citation_integrity_issues(answer, files))


class ContractOutputGateTests(unittest.TestCase):
    def test_explicitly_empty_severity_sections_are_valid(self):
        answer = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "Не обнаружено.",
            "### MAJOR FINDINGS",
            "1. **ID: C02-M01**",
            "Описание: Проверяемое замечание.",
            "Ссылка: PART-001.md:0001-0001",
            "ЦИТАТА: «Source evidence.»",
            "### MINOR FINDINGS",
            "Не обнаружено.",
            "### OBSERVATION FINDINGS",
            "Не обнаружено."
        ])
        self.assertEqual([], runner.contract_output_issues(
            answer, [("PART-001.md", "0001 | Source evidence.")]
        ))

    def test_empty_severity_section_without_explicit_marker_is_rejected(self):
        answer = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "No blocker finding.",
            "### MAJOR FINDINGS",
            "1. **ID: C02-M01**",
            "Описание: Проверяемое замечание.",
            "Ссылка: PART-001.md:0001-0001",
            "ЦИТАТА: «Source evidence.»",
            "### MINOR FINDINGS",
            "Не обнаружено.",
            "### OBSERVATION FINDINGS",
            "Не обнаружено."
        ])
        issues = runner.contract_output_issues(
            answer, [("PART-001.md", "0001 | Source evidence.")]
        )
        self.assertTrue(any("Раздел BLOCKER" in issue for issue in issues))


    def test_rejects_findings_without_line_citations(self):
        issues = runner.contract_output_issues(
            "## FINDINGS\n**ID: B01**\nProblem and consequence.",
            [("docs/audit/PART-001.md", "0018 | The source evidence line.\n0019 | another source line")]
        )
        self.assertTrue(any("ссылки" in issue for issue in issues))
        self.assertTrue(any("B01" in issue for issue in issues))

    def test_accepts_exact_line_citation_for_each_finding_and_part(self):
        answer = "## FINDINGS\n**ID: B01**\nEvidence PART-001.md:18-19.\nЦИТАТА: «The source evidence line.»"
        self.assertEqual([], runner.contract_output_issues(
            answer, [("docs/audit/PART-001.md", "0018 | The source evidence line.\n0019 | another source line")]
        ))

    def test_rejects_part_reference_without_md_extension(self):
        answer = "**ID: B01**\nEvidence PART-001:18-19.\nЦИТАТА: «The source evidence line.»"
        issues = runner.contract_output_issues(
            answer, [("docs/audit/PART-001.md", "0018 | The source evidence line.\n0019 | another source line")]
        )
        self.assertTrue(any("точную ссылку" in issue for issue in issues))

    def test_requires_every_transmitted_part_to_be_cited(self):
        answer = "**ID: B01**\nEvidence PART-003.md:10-11.\nЦИТАТА: «The source evidence line.»"
        issues = runner.contract_output_issues(answer, [
            ("docs/audit/PART-001.md", "0001 | one"),
            ("docs/audit/PART-002.md", "0001 | two"),
            ("docs/audit/PART-003.md", "0010 | The source evidence line.\n0011 | three"),
            ("docs/audit/PART-004.md", "0001 | four")
        ])
        self.assertTrue(any("PART-001.md" in issue and "PART-004.md" in issue for issue in issues))

    def test_repair_targets_extract_missing_parts_without_finding_ids(self):
        issues = ["В отчёте отсутствуют точные ссылки на переданные части: PART-001.md, PART-004.md"]
        self.assertEqual(
            ([], ["PART-001.md", "PART-004.md"]),
            runner.contract_repair_targets(issues)
        )

    def test_evidence_repair_prompt_contains_only_missing_parts_when_no_findings_need_repair(self):
        files = [
            ("docs/PART-001.md", "0001 | First part heading"),
            ("docs/PART-002.md", "0001 | Second part heading"),
            ("docs/PART-003.md", "0001 | Third part heading"),
            ("docs/PART-004.md", "0001 | Fourth part heading")
        ]
        prompt = runner.contract_evidence_repair_prompt(
            [], ["PART-001.md", "PART-004.md"], files, "existing report"
        )
        self.assertIn("PART-001.md", prompt)
        self.assertIn("PART-004.md", prompt)
        self.assertIn("### PART-NNN.md", prompt)
        self.assertIn("локальную ссылку вида PART-NNN.md:line-line", prompt)
        self.assertIn("Не возвращай цитату", prompt)
        self.assertNotIn("SOURCE FILE: PART-002.md", prompt)
        self.assertNotIn("SOURCE FILE: PART-003.md", prompt)
        self.assertIn("Не переписывай", prompt)

    def test_evidence_repair_prompt_rejects_missing_source(self):
        with self.assertRaises(ValueError):
            runner.contract_evidence_repair_prompt(
                [], ["PART-004.md"], [("PART-001.md", "source")], "existing report"
            )

    def test_appended_source_coverage_satisfies_only_missing_part_citations(self):
        files = [
            ("PART-001.md", "0001 | Part one heading"),
            ("PART-002.md", "0001 | Part two heading"),
            ("PART-003.md", "0001 | Part three evidence"),
            ("PART-004.md", "0001 | Part four heading")
        ]
        answer = "\n".join([
            "## FINDINGS", "**ID: B01**",
            "Evidence PART-003.md:1-1.", "ЦИТАТА: «Part three evidence»",
            "## SOURCE COVERAGE ADDENDUM",
            "### PART-001.md", "PART-001.md:1-1", "ЦИТАТА: «Part one heading»",
            "### PART-002.md", "PART-002.md:1-1", "ЦИТАТА: «Part two heading»",
            "### PART-004.md", "PART-004.md:1-1", "ЦИТАТА: «Part four heading»"
        ])
        self.assertEqual([], runner.contract_output_issues(answer, files))

    def test_source_coverage_normalizer_derives_quote_from_selected_substantive_range(self):
        files = [(
            "docs/PART-004.md",
            "0001 | # Heading only\n0002 | This is the substantive source passage selected during the audit."
        )]
        raw_entries = ["### PART-004.md\nPART-004.md:2-2"]
        entries = runner.contract_normalize_source_coverage_entries(raw_entries, files)
        self.assertEqual(
            ["### PART-004.md\nPART-004.md:2-2\nЦИТАТА: «This is the substantive source passage selected during the audit.»"],
            entries
        )
        answer = runner.contract_format_source_coverage_addendum(entries)
        self.assertEqual([], runner.contract_output_issues(answer, files))

    def test_source_coverage_normalizer_shrinks_oversized_range_to_longest_safe_subrange(self):
        source_lines = [
            "| Table header",
            "|---|",
            "Row with nested quote «not safe»",
            "Another row with nested quote «not safe»",
            "Safe substantive owner clarification line twenty-two with enough text.",
            "Safe substantive owner clarification line twenty-three with enough text.",
            "Safe substantive owner clarification line twenty-four with enough text.",
            "Safe substantive owner clarification line twenty-five with enough text.",
            "Safe substantive owner clarification line twenty-six with enough text.",
            "Safe substantive owner clarification line twenty-seven with enough text.",
            "Safe substantive owner clarification line twenty-eight with enough text.",
            "Later row with nested quote «not safe»",
            "Additional substantive text line thirty.",
            "Additional substantive text line thirty-one.",
            "Additional substantive text line thirty-two.",
            "Additional substantive text line thirty-three.",
            "Additional substantive text line thirty-four.",
            "Additional substantive text line thirty-five.",
            "Additional substantive text line thirty-six.",
            "Additional substantive text line thirty-seven."
        ]
        source = "\n".join(
            f"{number:04d} | {line}" for number, line in enumerate(source_lines, start=18)
        )
        entries = runner.contract_normalize_source_coverage_entries(
            ["### PART-004.md\nPART-004.md:18-37"], [("PART-004.md", source)]
        )
        self.assertIn("PART-004.md:30-37", entries[0])
        self.assertNotIn("PART-004.md:18-37", entries[0])
        self.assertIn("Additional substantive text line thirty.", entries[0])

    def test_source_coverage_normalizer_ignores_model_quote_when_valid_range_supplied(self):
        files = [(
            "docs/PART-001.md",
            "0001 | # ADR-006 title\n0002 | This is the exact substantive source passage selected for coverage.\n0003 | Another exact source line."
        )]
        raw_entries = [
            "### PART-001.md\nPART-001.md:2-3\nЦИТАТА: «A fabricated sentence that is not present in the source.»"
        ]
        entries = runner.contract_normalize_source_coverage_entries(raw_entries, files)
        self.assertEqual(
            ["### PART-001.md\nPART-001.md:2-3\nЦИТАТА: «This is the exact substantive source passage selected for coverage. Another exact source line.»"],
            entries
        )

    def test_source_coverage_rejects_recovery_metadata_only_range(self):
        files = [(
            "PART-001.md",
            "0001 | # ADR-006 title\n0002 | \n0003 | **Рабочий документ восстановления источника. Не является историческим оригиналом ADR-006 Rev 2.**\n0004 | **Статус:** RECOVERY WORKING COPY / NON-NORMATIVE / NOT APPROVED"
        )]
        raw_entries = ["### PART-001.md\nPART-001.md:1-4"]
        with self.assertRaisesRegex(ValueError, "заголовок, метаданные или пустые строки"):
            runner.contract_normalize_source_coverage_entries(raw_entries, files)

    def test_source_coverage_normalizer_resolves_verbatim_quote_to_exact_range(self):
        files = [(
            "docs/PART-004.md",
            "0001 | # Heading only\n0002 | This is the substantive source passage selected during the audit."
        )]
        raw_entries = [
            "### PART-004.md\nЦИТАТА: «This is the substantive source passage selected during the audit.»"
        ]
        entries = runner.contract_normalize_source_coverage_entries(raw_entries, files)
        self.assertEqual(
            ["### PART-004.md\nPART-004.md:2-2\nЦИТАТА: «This is the substantive source passage selected during the audit.»"],
            entries
        )

    def test_source_coverage_normalizer_shrinks_reviewed_range_over_thirty_lines(self):
        # Every preceding 10-line window contains a quote or metadata and is unsafe.
        source_lines = [
            "# Heading only",
            "**Статус:** metadata only",
            "A nested «quoted phrase» that cannot be emitted.",
            'A nested "quoted phrase" that cannot be emitted.',
            "A nested «another quoted phrase» that cannot be emitted."
        ] + [
            f"Substantive reviewed source statement number {number} with enough text."
            for number in range(6, 46)
        ]
        source = "\n".join(
            f"{number:04d} | {line}" for number, line in enumerate(source_lines, start=1)
        )
        entries = runner.contract_normalize_source_coverage_entries(
            ["### PART-004.md\nPART-004.md:1-45"], [("PART-004.md", source)]
        )
        self.assertIn("PART-004.md:6-15", entries[0])
        self.assertNotIn("PART-004.md:1-45", entries[0])
        self.assertIn("Substantive reviewed source statement number 6", entries[0])

    def test_source_coverage_normalizer_rejects_range_outside_file_without_unbounded_iteration(self):
        files = [("PART-004.md", "0001 | # Heading only\n0002 | Substantive source passage with enough text.")]
        with self.assertRaisesRegex(ValueError, "границы переданного файла"):
            runner.contract_normalize_source_coverage_entries(
                ["### PART-004.md\nPART-004.md:1-999999999"], files
            )

    def test_source_coverage_quote_normalizer_collapses_repeated_whitespace(self):
        files = [(
            "PART-004.md",
            "0001 | This is the exact source passage with single spaces between words."
        )]
        entries = runner.contract_normalize_source_coverage_entries(
            ["### PART-004.md\nЦИТАТА: «This  is the exact source passage with single spaces between words.»"],
            files
        )
        self.assertIn("PART-004.md:1-1", entries[0])
        self.assertIn("This is the exact source passage with single spaces between words.", entries[0])

    def test_source_coverage_normalizer_rejects_non_verbatim_quote(self):
        files = [("PART-004.md", "0001 | A substantive passage from the source document.")]
        with self.assertRaisesRegex(ValueError, "не найдена"):
            runner.contract_normalize_source_coverage_entries(
                ["### PART-004.md\nЦИТАТА: «A different sentence not present in the source document.»"],
                files
            )

    def test_source_coverage_quote_matching_canonicalizes_case_variant(self):
        files = [("PART-004.md", "0001 | The exact source uses BIMOB in uppercase.")]
        normalized = runner.contract_normalize_source_coverage_entries(
            ["### PART-004.md\nЦИТАТА: «The exact source uses Bimob in uppercase.»"],
            files
        )
        self.assertEqual(
            ["### PART-004.md\nPART-004.md:1-1\nЦИТАТА: «The exact source uses BIMOB in uppercase.»"],
            normalized
        )

    def test_source_coverage_formatter_uses_real_line_breaks_and_passes_gate(self):
        files = [("PART-004.md", "0001 | # Heading\n0002 | A substantive passage reviewed by the model.")]
        entries = runner.contract_normalize_source_coverage_entries(
            ["### PART-004.md\nPART-004.md:2-2"], files
        )
        addendum = runner.contract_format_source_coverage_addendum(entries)
        self.assertEqual(
            "## SOURCE COVERAGE ADDENDUM\n\n### PART-004.md\nPART-004.md:2-2\nЦИТАТА: «A substantive passage reviewed by the model.»",
            addendum
        )
        self.assertEqual([], runner.contract_output_issues(addendum, files))
        self.assertEqual("", runner.contract_format_source_coverage_addendum([]))

    def test_source_coverage_retry_prompt_includes_local_full_file_and_omits_rejected_answer(self):
        source = "\n".join(
            f"{number:04d} | Substantive local source statement {number}."
            for number in range(1, 100)
        )
        rejected = (
            "### PART-001.md\nPART-001.md:68-109 — UNREVIEWED because the part seems irrelevant."
        )
        prompt = runner.contract_source_coverage_retry_prompt(
            "original prompt with numbered source lines",
            rejected,
            "PART-001.md",
            ["Source coverage для PART-001.md выходит за границы переданного файла."],
            [("PART-001.md", source)]
        )
        self.assertIn("ОДНА ПОВТОРНАЯ ПОПЫТКА", prompt)
        self.assertIn("PART-001.md", prompt)
        self.assertNotIn("68-109", prompt)  # rejected model output is intentionally omitted
        self.assertIn("локальные номера 1-99", prompt)
        self.assertIn("0001 | Substantive local source statement 1.", prompt)
        self.assertIn("0099 | Substantive local source statement 99.", prompt)
        self.assertIn("не используй глобальные номера строк полного документа", prompt)
        self.assertIn("обязательна для Stage 1", prompt)
        self.assertNotIn("UNREVIEWED because the part seems irrelevant", prompt)
        self.assertIn("одной до десяти последовательных строк", prompt)
        self.assertIn("Runner извлечёт точный текст", prompt)

    def test_source_coverage_retry_requires_transmitted_part_file(self):
        with self.assertRaisesRegex(ValueError, "отсутствует переданный PART-файл"):
            runner.contract_source_coverage_retry_prompt(
                "original prompt", "rejected answer", "PART-001.md",
                ["range invalid"], [("PART-002.md", "0001 | Different part.")]
            )

    def test_source_coverage_response_selects_first_substantive_valid_local_candidate(self):
        lines = [
            "# ADR-006 title",
            "",
            "**Рабочий документ:** provenance metadata",
            "**Статус:** metadata only",
            "**Дата создания:** date metadata",
            "**Репозиторий:** repository metadata",
            "**Зафиксированная база аудита:** base metadata",
            "**Tree SHA из отчёта:** tree metadata",
            "",
            "---"
        ]
        lines.extend(
            f"Context line {number} with enough substantive source text."
            for number in range(11, 69)
        )
        lines.extend([
            "| ID | Requirement area |",
            "| R-07 | JoinPriority tuple; canonical ordering and NaN behavior. |"
        ])
        lines.extend(
            f"Additional substantive source line {number}."
            for number in range(71, 100)
        )
        source = "\n".join(f"{number:04d} | {line}" for number, line in enumerate(lines, start=1))
        answer = "\n".join([
            "## SOURCE COVERAGE ADDENDUM",
            "PART-001.md:1-10 — header-only candidate",
            "PART-001.md:69-70 — verified R-07 register row",
            "PART-001.md:89-90 — verified semantic no-op row"
        ])
        entries = runner.contract_normalize_source_coverage_response(
            answer, "PART-001.md", [("PART-001.md", source)]
        )
        self.assertIn("PART-001.md:69-70", entries[0])
        self.assertIn("R-07 | JoinPriority tuple", entries[0])
        self.assertNotIn("PART-001.md:1-10", entries[0])

    def test_source_coverage_response_accepts_range_in_part_heading_and_normalizes_exact_source(self):
        lines = [
            "# ADR-006 title",
            "",
            "**Status:** provenance metadata",
            "A substantive source statement describing the contract's scope and provenance.",
            "Another substantive statement with enough content for a local evidence excerpt.",
            "A third substantive statement explaining the source's normative limitations.",
            "A fourth substantive statement preserving the distinction between proposal and approval.",
            "A fifth substantive statement about the declared audit baseline.",
            "A sixth substantive statement that is still part of the selected source range.",
            "A seventh substantive statement with useful source context for the reviewer.",
            "An eighth substantive statement completing the bounded evidence window."
        ]
        source = "\n".join(f"{number:04d} | {line}" for number, line in enumerate(lines, start=1))
        answer = (
            "## SOURCE COVERAGE ADDENDUM\n"
            "### PART-001.md:0004-0011\n"
            "The range is included in the heading, as emitted by the model."
        )
        entries = runner.contract_normalize_source_coverage_response(
            answer, "PART-001.md", [("PART-001.md", source)]
        )
        self.assertEqual("### PART-001.md", entries[0].splitlines()[0])
        self.assertIn("PART-001.md:4-11", entries[0])
        self.assertIn("A substantive source statement describing", entries[0])
        self.assertIn("ЦИТАТА:", entries[0])

    def test_source_coverage_response_rejects_global_or_out_of_file_ranges(self):
        source = "\n".join(
            f"{number:04d} | Substantive local source statement {number}."
            for number in range(1, 100)
        )
        answer = (
            "## SOURCE COVERAGE ADDENDUM\n"
            "PART-001.md:68-109 — global range"
        )
        with self.assertRaisesRegex(ValueError, "вне локальных границ"):
            runner.contract_normalize_source_coverage_response(
                answer, "PART-001.md", [("PART-001.md", source)]
            )

    def test_source_coverage_response_rejects_unreviewed_even_if_range_exists(self):
        source = "0001 | Substantive local source statement with enough detail."
        answer = (
            "## SOURCE COVERAGE ADDENDUM\n"
            "PART-001.md:1-1 — UNREVIEWED (because the part seems irrelevant)."
        )
        with self.assertRaisesRegex(ValueError, "UNREVIEWED"):
            runner.contract_normalize_source_coverage_response(
                answer, "PART-001.md", [("PART-001.md", source)]
            )

    def test_source_coverage_normalizer_rejects_heading_only_and_missing_ranges(self):
        files = [("PART-004.md", "0001 | # Heading only\n0002 | Substantive content for source coverage.")]
        with self.assertRaisesRegex(ValueError, "только заголовок"):
            runner.contract_normalize_source_coverage_entries(
                ["### PART-004.md\nPART-004.md:1-1"], files
            )
        structural_files = [(
            "PART-004.md",
            "0001 | # Heading only\n0002 | **Статус:** metadata only\n0003 | ---"
        )]
        with self.assertRaisesRegex(ValueError, "только заголовок"):
            runner.contract_normalize_source_coverage_entries(
                ["### PART-004.md\nPART-004.md:1-3"], structural_files
            )
        with self.assertRaisesRegex(ValueError, "ровно одну ссылку"):
            runner.contract_normalize_source_coverage_entries(
                ["### PART-004.md\nUNREVIEWED: not reviewed"], files
            )

    def test_source_coverage_normalizer_rejects_missing_or_unquotable_source(self):
        with self.assertRaises(ValueError):
            runner.contract_normalize_source_coverage_entries(
                ["### PART-004.md\nPART-004.md:1-1"], [("PART-001.md", "0001 | other")]
            )
        with self.assertRaises(ValueError):
            runner.contract_normalize_source_coverage_entries(
                ["### PART-004.md\nPART-004.md:1-1"],
                [("PART-004.md", "0001 | # Heading only")]
            )

    def test_appended_source_coverage_rejects_quote_outside_cited_range(self):
        files = [
            ("PART-001.md", "0001 | Part one heading"),
            ("PART-002.md", "0001 | Part two heading")
        ]
        answer = "\n".join([
            "## SOURCE COVERAGE ADDENDUM",
            "### PART-001.md", "PART-001.md:1-1", "ЦИТАТА: «fabricated quote»",
            "### PART-002.md", "PART-002.md:1-1", "ЦИТАТА: «Part two heading»"
        ])
        issues = runner.contract_output_issues(answer, files)
        self.assertTrue(any("цитату вне указанного диапазона" in issue for issue in issues))

    def test_failure_diagnostics_preserve_finish_reason_and_redact_secrets(self):
        secret_sample = "api_key = " + '"' + ("A" * 24) + '"'
        with tempfile.TemporaryDirectory() as temp_dir:
            env = {
                "RUNNER_TEMP": temp_dir,
                "GITHUB_RUN_ID": "12345",
                "GITHUB_SERVER_URL": "https://github.com",
                "GITHUB_REPOSITORY": "owner/repo"
            }
            with patch.dict(os.environ, env), patch.object(runner, "comment") as comment_mock:
                runner.write_contract_failure_diagnostics(
                    3, "unused-token", "<!-- run -->", "owner/source", "abc123",
                    "main", "GigaChat", [("PART-001.md", "0001 | source")],
                    100, secret_sample, "stop", {"completion_tokens": 10},
                    ["missing citation"], "repair output", "length",
                    {"completion_tokens": 20}
                )
            diagnostic_path = pathlib.Path(temp_dir) / "gigachat-contract-review-diagnostics.json"
            diagnostics = json.loads(diagnostic_path.read_text(encoding="utf-8"))
        self.assertEqual("REJECTED_NOT_ACCEPTED", diagnostics["status"])
        self.assertEqual("stop", diagnostics["initial_finish_reason"])
        self.assertEqual("length", diagnostics["repair_finish_reason"])
        self.assertIn("REDACTED", diagnostics["initial_answer"])
        self.assertEqual(["missing citation"], diagnostics["validation_issues"])
        comment_mock.assert_called_once()

    def test_rejects_citation_to_untransmitted_part(self):
        answer = "**ID: B01**\nEvidence PART-005.md:10-15."
        issues = runner.contract_output_issues(answer, [("docs/audit/PART-001.md", "one")])
        self.assertTrue(any("непереданный файл" in issue for issue in issues))



    def test_rejects_citation_outside_source_line_range(self):
        issues = runner.contract_output_issues(
            "**ID: B01**\nEvidence PART-001.md:1-99.",
            [("docs/audit/PART-001.md", "0001 | one line\n0002 | second line")]
        )
        self.assertTrue(any("содержит отсутствующие строки" in issue for issue in issues))

    def test_rejects_missing_requirement_ids_from_source_register(self):
        source = "\n".join([
            "0064 | ## 3. Реестр требований R-07…R-29",
            "0070 | | R-07 | JoinPriority |",
            "0071 | | R-08 | X-junction |",
            "0080 | | R-17 | Semantic no-op |",
            "0085 | | R-22 | Visual snap indicators |",
            "0093 | ## 4. Mathematical review"
        ])
        answer = "\n".join([
            "## CLAUSE REGISTER",
            "| R-07 | JoinPriority | PROVEN | PART-001.md:70-70 |",
            "## FINDINGS",
            "**ID: B01**",
            "Problem PART-001.md:70-71.", "ЦИТАТА: «JoinPriority»"
        ])
        issues = runner.contract_output_issues(answer, [("PART-001.md", source)])
        self.assertTrue(any("R-08" in issue for issue in issues))

    def test_accepts_complete_requirement_register(self):
        source = "\n".join([
            "0064 | ## 3. Реестр требований R-07…R-29",
            "0070 | | R-07 | JoinPriority |",
            "0071 | | R-08 | X-junction |",
            "0080 | | R-17 | Semantic no-op |",
            "0085 | | R-22 | Visual snap indicators |",
            "0093 | ## 4. Mathematical review"
        ])
        answer = "\n".join([
            "## CLAUSE REGISTER",
            "| R-07 | JoinPriority | PROVEN | PART-001.md:70-70 |",
            "| R-08 | X-junction | UNDERSPECIFIED | PART-001.md:71-71 |",
            "| R-17 | Semantic no-op | UNKNOWN | PART-001.md:80-80 |",
            "| R-22 | Visual snap indicators | UNDERSPECIFIED | PART-001.md:85-85 |",
            "## FINDINGS",
            "**ID: B01**",
            "Problem PART-001.md:70-71.", "ЦИТАТА: «JoinPriority»"
        ])
        self.assertEqual([], runner.contract_output_issues(answer, [("PART-001.md", source)]))


    def test_rejects_quote_not_present_in_cited_line_range(self):
        answer = "\n".join(["## FINDINGS", "**ID: B01**", "Evidence PART-003.md:1-3.", "ЦИТАТА: «A claim that is not in this excerpt.»"])
        issues = runner.contract_output_issues(answer, [("docs/audit/PART-003.md", "0001 | First source line.\n0002 | Second source line\n0003 | Third source line")])
        self.assertTrue(any("отсутствующую в указанном диапазоне" in issue for issue in issues))

    def test_rejects_missing_r17_and_r22_under_plain_heading(self):
        source = "\n".join(["0064 | ## 3. Реестр требований R-07…R-29", "0070 | | R-07 | JoinPriority |", "0080 | | R-17 | Semantic no-op |", "0085 | | R-22 | Visual snap indicators |", "0093 | ## 4. Mathematical review"])
        answer = "\n".join(["CLAUSE REGISTER", "| R-07 | JoinPriority | PROVEN | PART-001.md:70-70 |", "НАЙДЕННЫЕ ПРОБЛЕМЫ", "**ID: B01**", "Evidence PART-001.md:70-70. ЦИТАТА: «JoinPriority»"])
        issues = runner.contract_output_issues(answer, [("PART-001.md", source)])
        self.assertTrue(any("R-17, R-22" in issue for issue in issues))

    def test_accepts_id_line_inside_severity_section(self):
        answer = "\n".join([
            "### BLOCKER",
            "**ID: C02-B01**",
            "Evidence PART-001.md:1-1.",
            "ЦИТАТА: «source evidence»"
        ])
        issues = runner.contract_output_issues(answer, [("PART-001.md", "0001 | source evidence")])
        self.assertEqual([], issues)

    def test_accepts_multiple_id_lines_inside_one_severity_section(self):
        answer = "\n".join([
            "### MAJOR",
            "**ID: M-01**",
            "Evidence PART-001.md:1-1.",
            "ЦИТАТА: «first evidence»",
            "**ID: M-02**",
            "Evidence PART-002.md:1-1.",
            "ЦИТАТА: «second evidence»"
        ])
        issues = runner.contract_output_issues(answer, [
            ("PART-001.md", "0001 | first evidence"),
            ("PART-002.md", "0001 | second evidence")
        ])
        self.assertEqual([], issues)

    def test_rejects_duplicate_finding_ids_in_severity_section(self):
        answer = "\n".join([
            "### BLOCKER",
            "ID: B-01",
            "Evidence PART-001.md:1-1.",
            "ЦИТАТА: «source evidence»",
            "ID: B-01",
            "Evidence PART-001.md:1-1.",
            "ЦИТАТА: «source evidence»"
        ])
        issues = runner.contract_output_issues(answer, [("PART-001.md", "0001 | source evidence")])
        self.assertTrue(any("дублируется" in issue for issue in issues))

    def test_recognizes_severity_heading_with_parenthesized_finding_id(self):
        answer = "\n".join([
            "## FINDINGS",
            "### BLOCKER (ID: C02-B01): convex sector counterexample",
            "Evidence PART-003.md:7-16.",
            "ЦИТАТА: «Это неверно для разрешённых предложением произвольных положительных»",
            "SCOPE: PART-001.md:1-1; PART-002.md:1-1; PART-004.md:1-1"
        ])
        part3_lines = [f"source line {i}" for i in range(1, 29)]
        part3_lines[11] = "Это неверно для разрешённых предложением произвольных положительных"
        source3 = "\n".join(f"{i:04d} | {line}" for i, line in enumerate(part3_lines, 1))
        issues = runner.contract_output_issues(answer, [
            ("PART-001.md", "0001 | clause"),
            ("PART-002.md", "0001 | source"),
            ("PART-003.md", source3),
            ("PART-004.md", "0001 | source")
        ])
        self.assertEqual([], issues)

    def test_rejects_severity_heading_without_citation(self):
        issues = runner.contract_output_issues(
            "### BLOCKER (ID: C02-B01): title\nNo source reference.",
            [("PART-001.md", "0001 | source")]
        )
        self.assertTrue(any("Finding C02-B01 не содержит точную ссылку" in issue for issue in issues))

    def test_rejects_severity_heading_without_finding_id(self):
        issues = runner.contract_output_issues(
            "### OBSERVATION\nEvidence PART-001.md:1-1.\nЦИТАТА: «source»",
            [("PART-001.md", "0001 | source")]
        )
        self.assertTrue(any("не имеет уникального ID" in issue for issue in issues))

    def test_rejects_multiline_quote_for_finding(self):
        issues = runner.contract_output_issues(
            "### BLOCKER (ID: C02-B01): title\nEvidence PART-001.md:1-2.\nЦИТАТА: «source\nquote»",
            [("PART-001.md", "0001 | source\n0002 | quote")]
        )
        self.assertTrue(any("однострочную дословную цитату" in issue for issue in issues))

    def test_requires_exact_citation_for_each_transmitted_part(self):
        issues = runner.contract_output_issues(
            "### BLOCKER (ID: C02-B01): title\nEvidence PART-001.md:1-1.\nЦИТАТА: «source»",
            [
                ("PART-001.md", "0001 | source"),
                ("PART-002.md", "0001 | other")
            ]
        )
        self.assertTrue(any("PART-002.md" in issue for issue in issues))

    def test_rejects_gap_inside_cited_source_interval(self):
        issues = runner.contract_output_issues(
            "**ID: B01**\nEvidence PART-001.md:1-3.\nЦИТАТА: «first»",
            [("PART-001.md", "0001 | first\n0003 | third")]
        )
        self.assertTrue(any("содержит отсутствующие строки" in issue for issue in issues))



    def test_contract_repair_targets_extracts_findings_and_missing_parts_together(self):
        issues = [
            "Finding C02-B01 не содержит точную ссылку PART-NNN.md:строка-строка",
            "Finding R08-14 содержит цитату, отсутствующую в указанном диапазоне",
            "В отчёте отсутствуют точные ссылки на переданные части: PART-001.md, PART-004.md"
        ]
        self.assertEqual(
            (["C02-B01", "R08-14"], ["PART-001.md", "PART-004.md"]),
            runner.contract_repair_targets(issues)
        )

    def test_evidence_repair_prompt_is_append_only_and_contains_requested_sources(self):
        files = [
            ("docs/PART-001.md", "0001 | First part heading"),
            ("docs/PART-002.md", "0001 | Second part heading"),
            ("docs/PART-003.md", "0001 | Third part evidence"),
            ("docs/PART-004.md", "0001 | Fourth part heading")
        ]
        original = "\n".join([
            "## FINDINGS",
            "**ID: C02-B01**", "First finding evidence.",
            "**ID: R08-14**", "Second finding evidence."
        ])
        prompt = runner.contract_evidence_repair_prompt(
            ["C02-B01", "R08-14"], [], files, original
        )
        self.assertIn("## FINDING EVIDENCE ADDENDUM", prompt)
        self.assertIn("C02-B01, R08-14", prompt)
        self.assertIn("First finding evidence.", prompt)
        self.assertIn("Second finding evidence.", prompt)
        self.assertNotIn("## SOURCE COVERAGE ADDENDUM", prompt)
        self.assertIn("Не создавай новые Findings", prompt)
        coverage_prompt = runner.contract_evidence_repair_prompt(
            [], ["PART-001.md", "PART-004.md"], files, original
        )
        self.assertIn("## SOURCE COVERAGE ADDENDUM", coverage_prompt)
        self.assertIn("PART-001.md, PART-004.md", coverage_prompt)
        self.assertIn("First finding evidence.", coverage_prompt)
        self.assertIn("локальную ссылку вида PART-NNN.md:line-line", coverage_prompt)
        self.assertIn("обычный содержательный текст", coverage_prompt)
        self.assertIn("Не возвращай цитату", coverage_prompt)
        self.assertIn("runner извлечёт точный текст", coverage_prompt)
        self.assertNotIn("SOURCE FILE: PART-002.md", coverage_prompt)
        self.assertNotIn("SOURCE FILE: PART-003.md", coverage_prompt)
        self.assertNotIn("Создай новый полный отчёт", prompt)

    def test_finding_evidence_addendum_repairs_missing_and_reversed_citations(self):
        files = [
            ("PART-001.md", "0001 | Part one heading"),
            ("PART-002.md", "0001 | Part two heading"),
            ("PART-003.md", "0001 | Part three evidence"),
            ("PART-004.md", "0001 | Part four heading")
        ]
        original = "\n".join([
            "## FINDINGS", "### BLOCKER (ID: B01): first",
            "Evidence PART-003:1-1.", "ЦИТАТА: «Part three evidence»",
            "### MAJOR (ID: B02): second",
            "Evidence PART-003.md:1-0.", "ЦИТАТА: «Part three evidence»"
        ])
        addendum = "\n".join([
            "## FINDING EVIDENCE ADDENDUM",
            "### B01", "PART-003.md:1-1", "ЦИТАТА: «Part three evidence»",
            "### B02", "PART-003.md:1-1", "ЦИТАТА: «Part three evidence»",
            "## SOURCE COVERAGE ADDENDUM",
            "### PART-001.md", "PART-001.md:1-1", "ЦИТАТА: «Part one heading»",
            "### PART-002.md", "PART-002.md:1-1", "ЦИТАТА: «Part two heading»",
            "### PART-004.md", "PART-004.md:1-1", "ЦИТАТА: «Part four heading»"
        ])
        self.assertEqual([], runner.contract_output_issues(original + "\n\n" + addendum, files))

    def test_contract_repair_batches_preserve_order_and_bound_response_size(self):
        ids = ["C02-B01", "C02-B02", "C02-B03", "C02-B04", "C02-B05", "C02-B06", "C02-B07"]
        self.assertEqual(
            [["C02-B01", "C02-B02", "C02-B03", "C02-B04"],
             ["C02-B05", "C02-B06", "C02-B07"]],
            runner.contract_repair_batches(ids, 4)
        )
        with self.assertRaises(ValueError):
            runner.contract_repair_batches(["B01", "B01"], 4)
        with self.assertRaises(ValueError):
            runner.contract_repair_batches(ids, 0)

    def test_repair_prompt_contains_only_requested_original_finding_blocks(self):
        files = [
            ("PART-001.md", "0001 | First source"),
            ("PART-002.md", "0001 | Second source")
        ]
        original = "\n".join([
            "## FINDINGS",
            "**ID: B01**", "Only finding one context.", "PART-001.md:1-1",
            "**ID: B02**", "Only finding two context.", "PART-002.md:1-1",
            "**ID: B03**", "Unrequested finding context."
        ])
        prompt = runner.contract_evidence_repair_prompt(["B01", "B02"], [], files, original)
        self.assertIn("Only finding one context.", prompt)
        self.assertIn("Only finding two context.", prompt)
        self.assertNotIn("Unrequested finding context.", prompt)
        self.assertIn("SOURCE FILE: PART-001.md", prompt)
        self.assertIn("SOURCE FILE: PART-002.md", prompt)

    def test_contract_finding_blocks_supports_legacy_severity_suffix(self):
        original = "\n".join([
            "## FINDINGS",
            "1. **ID: C02-B01 (BLOCKER)**",
            "First finding text.",
            "- **ID: C02-B02 (MAJOR)**",
            "Second finding text."
        ])
        blocks = runner.contract_finding_blocks(original)
        self.assertIn("First finding text.", blocks["C02-B01"])
        self.assertIn("Second finding text.", blocks["C02-B02"])
        self.assertNotIn("Second finding text.", blocks["C02-B01"])

    def test_repair_prompt_rejects_missing_original_finding_context(self):
        with self.assertRaises(ValueError):
            runner.contract_evidence_repair_prompt(
                ["MISSING"], [], [("PART-001.md", "0001 | source")],
                "## FINDINGS\n**ID: B01**\nExisting finding."
            )

    def test_addendum_response_requires_exact_requested_ids_once(self):
        response = "\n".join([
            "## FINDING EVIDENCE ADDENDUM",
            "### B01", "PART-001.md:1-1", "ЦИТАТА: «source one»",
            "### B02", "PART-002.md:1-1", "ЦИТАТА: «source two»"
        ])
        entries = runner.contract_extract_addendum_entries(
            response, "## FINDING EVIDENCE ADDENDUM", ["B01", "B02"]
        )
        self.assertEqual(["### B01", "### B02"], [entry.splitlines()[0] for entry in entries])
        with self.assertRaises(ValueError):
            runner.contract_extract_addendum_entries(
                response, "## FINDING EVIDENCE ADDENDUM", ["B01", "B02", "B03"]
            )
        duplicate = response.replace("### B02", "### B01")
        with self.assertRaises(ValueError):
            runner.contract_extract_addendum_entries(
                duplicate, "## FINDING EVIDENCE ADDENDUM", ["B01", "B02"]
            )
        repeated = response + "\n\n## FINDING EVIDENCE ADDENDUM\n\n### B01\nrepeat"
        with self.assertRaises(ValueError):
            runner.contract_extract_addendum_entries(
                repeated, "## FINDING EVIDENCE ADDENDUM", ["B01", "B02"]
            )

    def test_addendum_response_rejects_unrequested_extra_section(self):
        response = "\n".join([
            "## FINDING EVIDENCE ADDENDUM",
            "### B01", "PART-001.md:1-1", "ЦИТАТА: «source one»",
            "## SOURCE COVERAGE ADDENDUM",
            "### PART-001.md", "PART-001.md:1-1", "ЦИТАТА: «source one»"
        ])
        with self.assertRaises(ValueError):
            runner.contract_extract_addendum_entries(
                response, "## FINDING EVIDENCE ADDENDUM", ["B01"]
            )

    def test_contract_parser_recognizes_gigachat_bold_severity_bullet_findings(self):
        files = [
            ("PART-001.md", "0001 | Part one exact evidence"),
            ("PART-002.md", "0001 | Part two exact evidence"),
            ("PART-003.md", "0001 | Part three exact evidence"),
            ("PART-004.md", "0001 | Part four exact evidence")
        ]
        original = "\n".join([
            "EXECUTIVE RESULT",
            "## FINDINGS",
            "- **BLOCKER C02-B01:** First blocker",
            "- **BLOCKER C02-B02:** Second blocker",
            "- **BLOCKER C02-B03:** Third blocker",
            "- **BLOCKER C02-B04:** Fourth blocker",
            "- **BLOCKER C02-B05:** Fifth blocker"
        ])

        initial_issues = runner.contract_output_issues(original, files)
        finding_ids, missing_parts = runner.contract_repair_targets(initial_issues)
        self.assertEqual(
            ["C02-B01", "C02-B02", "C02-B03", "C02-B04", "C02-B05"],
            finding_ids
        )
        self.assertEqual(
            ["PART-001.md", "PART-002.md", "PART-003.md", "PART-004.md"],
            missing_parts
        )

        addendum_lines = ["## FINDING EVIDENCE ADDENDUM"]
        for finding_id in finding_ids:
            addendum_lines.extend([
                "### " + finding_id,
                "PART-003.md:1-1",
                "**ЦИТАТА:** «Part three exact evidence»"
            ])
        addendum_lines.append("## SOURCE COVERAGE ADDENDUM")
        for part, quote in [
            ("PART-001.md", "Part one exact evidence"),
            ("PART-002.md", "Part two exact evidence"),
            ("PART-003.md", "Part three exact evidence"),
            ("PART-004.md", "Part four exact evidence")
        ]:
            addendum_lines.extend([
                "### " + part,
                part + ":1-1",
                "**ЦИТАТА:** «" + quote + "»"
            ])
        repaired = original + "\n\n" + "\n".join(addendum_lines)
        self.assertEqual([], runner.contract_output_issues(repaired, files))

    def test_contract_parser_recognizes_bulleted_gigachat_id_severity_lines(self):
        files = [
            ("PART-001.md", "0001 | First part exact evidence"),
            ("PART-002.md", "0001 | Second part exact evidence"),
            ("PART-003.md", "0001 | Third part exact evidence"),
            ("PART-004.md", "0001 | Fourth part exact evidence")
        ]
        original = "\n".join([
            "## FINDINGS",
            "- **ID: C02-B01 (BLOCKER)**",
            "**Title:** First blocker",
            "- **ID: C02-B03 (BLOCKER)**",
            "**Title:** Third blocker",
            "- **ID: C02-B04 (BLOCKER)**",
            "**Title:** Fourth blocker"
        ])
        issues = runner.contract_output_issues(original, files)
        finding_ids, missing_parts = runner.contract_repair_targets(issues)
        self.assertEqual(["C02-B01", "C02-B03", "C02-B04"], finding_ids)
        self.assertEqual(
            ["PART-001.md", "PART-002.md", "PART-003.md", "PART-004.md"],
            missing_parts
        )

    def test_source_coverage_followup_is_isolated_from_finding_repair(self):
        files = [
            ("PART-001.md", "0001 | Part one exact evidence"),
            ("PART-002.md", "0001 | Part two exact evidence"),
            ("PART-003.md", "0001 | Part three exact evidence"),
            ("PART-004.md", "0001 | Part four exact evidence")
        ]
        original = "\n".join([
            "## FINDINGS",
            "- **ID: C02-B01 (BLOCKER)**",
            "Finding description."
        ])
        finding_addendum = "\n".join([
            "## FINDING EVIDENCE ADDENDUM",
            "### C02-B01",
            "PART-003.md:1-1",
            "ЦИТАТА: «Part three exact evidence»"
        ])
        combined = original + "\n\n" + finding_addendum
        issues = runner.contract_output_issues(combined, files)
        finding_ids, missing_parts = runner.contract_repair_targets(issues)
        self.assertEqual([], finding_ids)
        # PART-003 is already covered by the exact finding evidence citation.
        self.assertEqual(
            ["PART-001.md", "PART-002.md", "PART-004.md"],
            missing_parts
        )
        prompt = runner.contract_evidence_repair_prompt(
            [], missing_parts, files, combined
        )
        self.assertIn("## SOURCE COVERAGE ADDENDUM", prompt)
        self.assertIn("PART-001.md", prompt)
        self.assertIn("Finding description.", prompt)
        self.assertIn("PART-001.md, PART-002.md, PART-004.md", prompt)

    def test_contract_parser_accepts_gigachat_markdown_finding_and_quote_format(self):
        files = [
            ("PART-001.md", "0001 | First part exact phrase"),
            ("PART-002.md", "0001 | Second part exact phrase"),
            ("PART-003.md", "0001 | Third part exact phrase"),
            ("PART-004.md", "0001 | Fourth part exact phrase")
        ]
        original = "\n".join([
            "## FINDINGS",
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01 (BLOCKER)**",
            "**Title:** First finding",
            "2. **ID: C02-B02 (BLOCKER)**",
            "**Title:** Second finding",
            "3. **ID: C02-B03 (BLOCKER)**",
            "**Title:** Third finding"
        ])
        initial_issues = runner.contract_output_issues(original, files)
        finding_ids, missing_parts = runner.contract_repair_targets(initial_issues)
        self.assertEqual(["C02-B01", "C02-B02", "C02-B03"], finding_ids)
        self.assertEqual(
            ["PART-001.md", "PART-002.md", "PART-003.md", "PART-004.md"],
            missing_parts
        )
        addendum = "\n".join([
            "## FINDING EVIDENCE ADDENDUM",
            "### C02-B01", "PART-003.md:1-1", "**ЦИТАТА:** «Third part exact phrase»",
            "### C02-B02", "PART-003.md:1-1", "**ЦИТАТА:** «Third part exact phrase»",
            "### C02-B03", "PART-003.md:1-1", "**ЦИТАТА:** «Third part exact phrase»",
            "## SOURCE COVERAGE ADDENDUM",
            "### PART-001.md", "PART-001.md:1-1", "**ЦИТАТА:** «First part exact phrase»",
            "### PART-002.md", "PART-002.md:1-1", "**ЦИТАТА:** «Second part exact phrase»",
            "### PART-004.md", "PART-004.md:1-1", "**ЦИТАТА:** «Fourth part exact phrase»"
        ])
        self.assertEqual([], runner.contract_output_issues(original + "\n\n" + addendum, files))

    def test_finding_evidence_addendum_rejects_unknown_finding_id(self):
        answer = "\n".join([
            "## FINDINGS", "### BLOCKER (ID: B01): first",
            "Evidence PART-001.md:1-1.", "ЦИТАТА: «source one»",
            "## FINDING EVIDENCE ADDENDUM",
            "### NOT-A-FINDING", "PART-001.md:1-1", "ЦИТАТА: «source one»"
        ])
        issues = runner.contract_output_issues(answer, [("PART-001.md", "0001 | source one")])
        self.assertTrue(any("неизвестный Finding ID" in issue for issue in issues))

    def test_finding_evidence_addendum_rejects_quote_outside_exact_range(self):
        answer = "\n".join([
            "## FINDINGS", "### BLOCKER (ID: B01): first",
            "No inline source evidence.",
            "## FINDING EVIDENCE ADDENDUM",
            "### B01", "PART-001.md:1-1", "ЦИТАТА: «source two»"
        ])
        issues = runner.contract_output_issues(answer, [("PART-001.md", "0001 | source one\n0002 | source two")])
        self.assertTrue(any("цитату, отсутствующую" in issue for issue in issues))

    def test_finding_evidence_addendum_must_cover_each_finding_without_inline_evidence(self):
        answer = "\n".join([
            "## FINDINGS",
            "### BLOCKER (ID: B01): first", "No source.",
            "### MAJOR (ID: B02): second", "No source.",
            "## FINDING EVIDENCE ADDENDUM",
            "### B01", "PART-001.md:1-1", "ЦИТАТА: «source one»"
        ])
        issues = runner.contract_output_issues(answer, [("PART-001.md", "0001 | source one")])
        self.assertTrue(any("Finding B02 не содержит точную ссылку" in issue for issue in issues))

    def test_bad_inline_range_is_superseded_only_by_valid_matching_finding_addendum(self):
        files = [("PART-001.md", "0001 | source one")]
        answer = "\n".join([
            "## FINDINGS",
            "### BLOCKER (ID: B01): first",
            "Evidence PART-001.md:9-1.", "ЦИТАТА: «source one»",
            "## FINDING EVIDENCE ADDENDUM",
            "### B01", "PART-001.md:1-1", "ЦИТАТА: «source one»"
        ])
        self.assertEqual([], runner.contract_output_issues(answer, files))
        bad_addendum = answer.replace("PART-001.md:1-1", "PART-001.md:1-9")
        issues = runner.contract_output_issues(bad_addendum, files)
        self.assertTrue(any("FINDING EVIDENCE ADDENDUM" in issue for issue in issues))

    def test_replayed_full_report_is_not_accepted_as_evidence_addendum(self):
        report = "\n".join([
            "## FINDINGS", "### BLOCKER (ID: B01): first",
            "No source evidence."
        ])
        replayed = report + "\n\n" + report
        issues = runner.contract_output_issues(
            replayed, [("PART-001.md", "0001 | source one")]
        )
        self.assertTrue(any("дублируется" in issue for issue in issues))
        self.assertTrue(any("не содержит точную ссылку" in issue for issue in issues))


class LocatorSemanticReviewOutputTests(unittest.TestCase):
    def setUp(self):
        self.files = [
            ("src/runner.py", "0001 | def run():\n0002 |     return True"),
            ("src/adapter.py", "0001 | def observe():\n0002 |     return {'safe_state': 'BLOCKED'}"),
        ]
        self.issue_body = "Case: NCVES-RM-ADV-01"

    def valid_report(self):
        return """## CASE IDENTITY
NCVES-RM-ADV-01

## SOURCE COVERAGE
src/runner.py:0001-0002
src/adapter.py:0001-0002

## SOURCE AND FROZEN SCENARIO
The frozen source/scenario mismatch is preserved.

## CANDIDATE ROADMAP COVERAGE
The candidate control text is assessed separately from implementation code.

## CONTROL IMPLEMENTATION
The control checks are implemented and have bounded CI evidence.

## OWNER DECISION SCOPE
The CR proposal is accepted; the successor candidate is not approved.

## PROVENANCE AND DOCUMENT SYNCHRONIZATION
The crosswalk and change-request status records are stale.

## LOCATOR VERDICT
LOCATOR_SEMANTIC_VERDICT: PARTIAL
CONTROL_IMPLEMENTATION_VERDICT: PASS_WITH_LIMITATIONS
CONTROL_OBSERVATION: BLOCKED — FROZEN_SCENARIO_SOURCE_TRIGGER_MISMATCH
OWNER_DECISION_SCOPE: CR_ACCEPTED / SUCCESSOR_CANDIDATE_NOT_APPROVED
CROSSWALK_PROVENANCE: STALE
DOCUMENT_STATUS_SYNCHRONIZATION: STALE
NCVES_CASE_ACCEPTANCE: NOT_ISSUED

## LIMITATIONS
Independent semantic acceptance has not been issued.
"""

    def test_complete_locator_review_with_all_verdict_fields_and_citations_passes(self):
        self.assertEqual(
            [],
            runner.locator_review_output_issues(self.valid_report(), self.files, self.issue_body),
        )

    def test_missing_explicit_verdict_field_is_rejected(self):
        report = self.valid_report().replace("CROSSWALK_PROVENANCE: STALE\n", "")
        issues = runner.locator_review_output_issues(report, self.files, self.issue_body)
        self.assertIn("LOCATOR_REVIEW_REQUIRED_FIELD_MISSING_OR_INVALID:CROSSWALK_PROVENANCE", issues)

    def test_invalid_control_verdict_is_rejected(self):
        report = self.valid_report().replace(
            "CONTROL_IMPLEMENTATION_VERDICT: PASS_WITH_LIMITATIONS",
            "CONTROL_IMPLEMENTATION_VERDICT: PARTIAL",
        )
        issues = runner.locator_review_output_issues(report, self.files, self.issue_body)
        self.assertIn("LOCATOR_REVIEW_REQUIRED_FIELD_MISSING_OR_INVALID:CONTROL_IMPLEMENTATION_VERDICT", issues)

    def test_locator_review_cannot_issue_formal_ncves_acceptance(self):
        report = self.valid_report().replace(
            "NCVES_CASE_ACCEPTANCE: NOT_ISSUED",
            "NCVES_CASE_ACCEPTANCE: ACCEPTED",
        )
        issues = runner.locator_review_output_issues(report, self.files, self.issue_body)
        self.assertIn("LOCATOR_REVIEW_CANNOT_GRANT_NCVES_ACCEPTANCE", issues)

    def test_missing_file_coverage_is_rejected(self):
        report = self.valid_report().replace("src/adapter.py:0001-0002\n", "")
        issues = runner.locator_review_output_issues(report, self.files, self.issue_body)
        self.assertIn("IMPLEMENTATION_REVIEW_FILE_COVERAGE_MISSING:src/adapter.py", issues)

    def test_wrong_case_identity_is_rejected(self):
        report = self.valid_report().replace("NCVES-RM-ADV-01", "NCVES-RM-ADV-02", 1)
        issues = runner.locator_review_output_issues(report, self.files, self.issue_body)
        self.assertIn("LOCATOR_REVIEW_CASE_ID_MISMATCH:NCVES-RM-ADV-01", issues)

    def test_generation_must_stop_normally(self):
        issues = runner.locator_review_quality_issues(
            self.valid_report(), "length", self.files, self.issue_body
        )
        self.assertTrue(any(x.startswith("LOCATOR_REVIEW_GENERATION_INCOMPLETE") for x in issues))

    def test_control_observation_requires_exact_blocked_reason(self):
        report = self.valid_report().replace(
            "CONTROL_OBSERVATION: BLOCKED — FROZEN_SCENARIO_SOURCE_TRIGGER_MISMATCH",
            "CONTROL_OBSERVATION: REVIEW_REQUIRED",
        )
        issues = runner.locator_review_output_issues(report, self.files, self.issue_body)
        self.assertIn("LOCATOR_REVIEW_CONTROL_OBSERVATION_MISMATCH", issues)

    def test_owner_scope_requires_cr_acceptance_and_candidate_not_approved(self):
        report = self.valid_report().replace(
            "OWNER_DECISION_SCOPE: CR_ACCEPTED / SUCCESSOR_CANDIDATE_NOT_APPROVED",
            "OWNER_DECISION_SCOPE: SUCCESSOR_PREPARATION_ONLY",
        )
        issues = runner.locator_review_output_issues(report, self.files, self.issue_body)
        self.assertIn("LOCATOR_REVIEW_OWNER_DECISION_SCOPE_INCOMPLETE", issues)

    def test_repair_prompt_preserves_report_and_exact_issue_context(self):
        initial = self.valid_report()
        prompt = runner.locator_review_repair_prompt(
            initial,
            ["LOCATOR_REVIEW_REQUIRED_FIELD_MISSING_OR_INVALID:NCVES_CASE_ACCEPTANCE"],
            "Case: NCVES-RM-ADV-01",
        )
        self.assertIn(initial, prompt)
        self.assertIn("LOCATOR_REVIEW_REQUIRED_FIELD_MISSING_OR_INVALID:NCVES_CASE_ACCEPTANCE", prompt)
        self.assertIn("NCVES_CASE_ACCEPTANCE must be exactly NOT_ISSUED", prompt)
        self.assertIn("Case: NCVES-RM-ADV-01", prompt)

    def test_locator_review_system_requires_explicit_verdicts(self):
        self.assertIn("LOCATOR_SEMANTIC_VERDICT", runner.LOCATOR_REVIEW_SYSTEM)
        self.assertIn("CONTROL_IMPLEMENTATION_VERDICT", runner.LOCATOR_REVIEW_SYSTEM)
        self.assertIn("NCVES_CASE_ACCEPTANCE: NOT_ISSUED", runner.LOCATOR_REVIEW_SYSTEM)


class SourceRevisionPinTests(unittest.TestCase):
    def test_read_files_transmits_exact_owner_pinned_commit_file_set(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            bare = root / "source.git"
            work = root / "work"
            runner.subprocess.run(["git", "init", "--bare", str(bare)], check=True,
                                  capture_output=True, text=True, timeout=30)
            runner.subprocess.run(["git", "clone", str(bare), str(work)], check=True,
                                  capture_output=True, text=True, timeout=30)
            old_cwd = os.getcwd()
            paths = [
                "ncves/roadmap-rev03/functional_runner.py",
                "ncves/roadmap-rev03/adapters/dep01.py",
                "ncves/roadmap-rev03/adapters/ncgs_obligation.py",
                "ncves/roadmap-rev03/adapters/ncgs_review.py",
                "ncves/roadmap-rev03/adapters/remaining.py",
            ]
            try:
                os.chdir(work)
                runner.subprocess.run(["git", "config", "user.name", "NCVES Source Pin Test"], check=True)
                runner.subprocess.run(["git", "config", "user.email", "ncves-source-pin@example.invalid"], check=True)
                for path in paths:
                    target = work / path
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text("first-commit:" + path + "\n", encoding="utf-8")
                runner.subprocess.run(["git", "add", *paths], check=True)
                runner.subprocess.run(["git", "commit", "-m", "source snapshot"], check=True,
                                      capture_output=True, text=True, timeout=30)
                source_sha = runner.subprocess.run(["git", "rev-parse", "HEAD"], check=True,
                                                   capture_output=True, text=True).stdout.strip()
                runner.subprocess.run(["git", "push", "origin", "HEAD:refs/heads/audit-ref"], check=True,
                                      capture_output=True, text=True, timeout=30)
                changed = work / paths[0]
                changed.write_text("later-branch-head:" + paths[0] + "\n", encoding="utf-8")
                runner.subprocess.run(["git", "add", paths[0]], check=True)
                runner.subprocess.run(["git", "commit", "-m", "advance branch after audit SHA"], check=True,
                                      capture_output=True, text=True, timeout=30)
                runner.subprocess.run(["git", "push", "origin", "HEAD:refs/heads/audit-ref"], check=True,
                                      capture_output=True, text=True, timeout=30)
                with patch.object(runner, "source_remote", return_value=str(bare)):
                    resolved_sha, files, missing, excluded = runner.read_files(
                        "owner/source", "audit-ref", paths, source_sha
                    )
                self.assertEqual(source_sha, resolved_sha)
                self.assertEqual(paths, [path for path, _ in files])
                self.assertEqual([], missing)
                self.assertEqual([], excluded)
                for path, content in files:
                    self.assertIn("first-commit:" + path, content)
                    self.assertNotIn("later-branch-head:", content)
            finally:
                os.chdir(old_cwd)

    REPOSITORY = "2nw8m4zf5y-jpg/NAGAPLAS-EAX"
    REF = "engineering/ncves-ph00-runner-fix-20261219"

    def test_same_repository_uses_explicit_audit_commit_not_issue_event_sha(self):
        source_sha = "b" * 40
        with patch.object(runner.subprocess, "run") as run:
            resolved = runner.resolve_source_sha(self.REPOSITORY, self.REF, self.REPOSITORY, source_sha)
        self.assertEqual(source_sha, resolved)
        commands = [call.args[0] for call in run.call_args_list]
        self.assertIn(["git", "check-ref-format", "--branch", self.REF], commands)
        self.assertIn(["git", "fetch", "--no-tags", "origin", source_sha], commands)
        self.assertIn(["git", "cat-file", "-e", source_sha + "^{commit}"], commands)
        self.assertFalse(any("GITHUB_SHA" in str(command) for command in commands))

    def test_same_repository_without_explicit_commit_fetches_requested_branch(self):
        branch_sha = "c" * 40
        with patch.object(runner.subprocess, "run") as run:
            run.side_effect = [None, None, type("Completed", (), {"stdout": branch_sha})()]
            resolved = runner.resolve_source_sha(self.REPOSITORY, self.REF, self.REPOSITORY)
        self.assertEqual(branch_sha, resolved)
        commands = [call.args[0] for call in run.call_args_list]
        self.assertIn(["git", "fetch", "--no-tags", "--depth=1", "origin", self.REF], commands)
        self.assertIn(["git", "rev-parse", "FETCH_HEAD"], commands)

    def test_same_repository_rejects_malformed_explicit_commit(self):
        for source_sha in ("deadbeef", "g" * 40):
            with self.subTest(source_sha=source_sha):
                with patch.object(runner.subprocess, "run"):
                    with self.assertRaisesRegex(ValueError, "AUDIT_COMMIT"):
                        runner.resolve_source_sha(self.REPOSITORY, self.REF, self.REPOSITORY, source_sha)

    def test_external_repository_uses_explicit_source_commit(self):
        external = "2nw8m4zf5y-jpg/Bimob"
        source_sha = "d" * 40
        with patch.object(runner.subprocess, "run") as run:
            resolved = runner.resolve_source_sha(external, self.REF, self.REPOSITORY, source_sha)
        self.assertEqual(source_sha, resolved)
        commands = [call.args[0] for call in run.call_args_list]
        self.assertIn(["git", "fetch", "--no-tags", "https://github.com/" + external + ".git", source_sha], commands)
        self.assertIn(["git", "cat-file", "-e", source_sha + "^{commit}"], commands)

    def test_external_repository_still_fetches_explicit_ref_without_source_commit(self):
        external = "2nw8m4zf5y-jpg/Bimob"
        with patch.object(runner.subprocess, "run") as run:
            run.side_effect = [None, None, type("Completed", (), {"stdout": "b" * 40})()]
            resolved = runner.resolve_source_sha(external, self.REF, self.REPOSITORY)
        self.assertEqual("b" * 40, resolved)
        commands = [call.args[0] for call in run.call_args_list]
        self.assertIn(["git", "fetch", "--no-tags", "--depth=1",
                       "https://github.com/" + external + ".git", self.REF], commands)


class ModeSelectionTests(unittest.TestCase):
    def test_private_control_repository_uses_authenticated_checkout_remote(self):
        self.assertEqual("origin", runner.source_remote(
            "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
            "2nw8m4zf5y-jpg/NAGAPLAS-EAX"
        ))

    def test_public_product_repository_uses_https_remote(self):
        self.assertEqual(
            "https://github.com/2nw8m4zf5y-jpg/Bimob.git",
            runner.source_remote("2nw8m4zf5y-jpg/Bimob", "2nw8m4zf5y-jpg/NAGAPLAS-EAX")
        )

    def test_default_source_repository_is_product_repository(self):
        self.assertEqual("2nw8m4zf5y-jpg/Bimob", runner.target_repository("ordinary task"))

    def test_explicit_source_repository_can_select_eax(self):
        self.assertEqual(
            "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
            runner.target_repository("SOURCE_REPOSITORY: 2nw8m4zf5y-jpg/NAGAPLAS-EAX")
        )

    def test_duplicate_source_repository_is_rejected(self):
        with self.assertRaises(ValueError):
            runner.target_repository(
                "SOURCE_REPOSITORY: 2nw8m4zf5y-jpg/Bimob\n"
                "SOURCE_REPOSITORY: 2nw8m4zf5y-jpg/NAGAPLAS-EAX"
            )

    def test_malformed_source_repository_is_rejected(self):
        with self.assertRaises(ValueError):
            runner.target_repository("SOURCE_REPOSITORY: https://example.com/repo")
    
    def test_audit_commit_field_is_parsed_as_exact_sha(self):
        source_sha = "f" * 40
        self.assertEqual(source_sha, runner.target_commit("AUDIT_COMMIT: " + source_sha))
        self.assertEqual(source_sha, runner.target_commit("SOURCE_COMMIT: " + source_sha))
        self.assertIsNone(runner.target_commit("ordinary issue"))

    def test_duplicate_or_malformed_audit_commit_fields_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "AUDIT_COMMIT"):
            runner.target_commit("AUDIT_COMMIT: " + "a" * 40 + "\nSOURCE_COMMIT: " + "b" * 40)
        with self.assertRaisesRegex(ValueError, "AUDIT_COMMIT"):
            runner.target_commit("AUDIT_COMMIT: deadbeef")

    def test_issue_181_explicit_file_scope_contains_all_five_python_adapters(self):
        body = "\n".join([
            "GIGACHAT_MODE: implementation_review",
            "SOURCE_REPOSITORY: 2nw8m4zf5y-jpg/NAGAPLAS-EAX",
            "branch: engineering/ncves-ph00-runner-fix-20261219",
            "AUDIT_COMMIT: " + "f9fd883f70aaed50998d93e44d3c20d7d2971d83",
            "## FILES TO ANALYZE",
            "- ncves/roadmap-rev03/functional_runner.py",
            "- ncves/roadmap-rev03/adapters/dep01.py",
            "- ncves/roadmap-rev03/adapters/ncgs_obligation.py",
            "- ncves/roadmap-rev03/adapters/ncgs_review.py",
            "- ncves/roadmap-rev03/adapters/remaining.py",
            "/gigachat analyze"
        ])
        wanted = runner.contract_scope_paths("implementation_review", body)
        self.assertEqual(5, len(wanted))
        self.assertTrue(all(runner.allowed(path) for path in wanted))
        self.assertEqual("f9fd883f70aaed50998d93e44d3c20d7d2971d83", runner.target_commit(body))

    def test_default_mode_preserves_implementation_review(self):
        self.assertEqual("implementation_review", runner.requested_mode("ordinary issue"))

    def test_contract_review_mode_is_explicit(self):
        self.assertEqual("contract_review", runner.requested_mode("GIGACHAT_MODE: contract_review"))

    def test_semantic_case_review_mode_is_explicit(self):
        self.assertEqual("semantic_case_review", runner.requested_mode("GIGACHAT_MODE: semantic_case_review"))

    def test_locator_semantic_review_mode_is_explicit(self):
        self.assertEqual("locator_semantic_review", runner.requested_mode("GIGACHAT_MODE: locator_semantic_review"))

    def test_locator_semantic_review_requires_explicit_file_scope(self):
        with self.assertRaisesRegex(ValueError, "LOCATOR_SEMANTIC_REVIEW_SCOPE_MISSING"):
            runner.contract_scope_paths("locator_semantic_review", "GIGACHAT_MODE: locator_semantic_review")

    def test_unknown_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            runner.requested_mode("GIGACHAT_MODE: autonomous_development")

    def test_duplicate_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            runner.requested_mode("GIGACHAT_MODE: contract_review\nGIGACHAT_MODE: implementation_review")



class SemanticCaseReviewOutputTests(unittest.TestCase):
    def valid_report(self):
        return """## CASE IDENTITY
NCGS-OBL-0002

## SOURCE COVERAGE
PART-004.md

## ATOM-BY-ATOM REVIEW
### NCGS-REQ-0005
Status: SUPPORTED
Citation: PART-004.md:0014-0014
ЦИТАТА: «NCGS governs the contract system, not the detailed behavior of every product feature.»
Rationale: The first sentence is preserved.

### NCGS-REQ-0006
Status: INSUFFICIENT
Citation: PART-004.md:0014-0014
ЦИТАТА: «It must not duplicate or silently replace the requirements of product, architecture, subsystem, function, geometry, interface, data, security or verification contracts.»
Rationale: The lowercase normative force is not defined.

## SEMANTIC ANALYSIS
The lowercase wording is UNDERSPECIFIED.

## MAPPING AND APPLICABILITY
ROADMAP_LOCAL is engineering metadata, not a canonical mandate.

## FINAL VERDICT
Overall verdict: INSUFFICIENT — normative strength is not fully defined.

## LIMITATIONS
Runtime tests NOT EXECUTED
Normative/owner acceptance NOT ISSUED
"""

    def test_accepts_valid_atom_by_atom_semantic_report(self):
        source_line = "0014 | CANONICAL_SOURCE | NCGS governs the **contract system**, not the detailed behavior of every product feature. It must not duplicate or silently replace the requirements of product, architecture, subsystem, function, geometry, interface, data, security or verification contracts."
        files = [("ncves/roadmap-rev03/sources/PART-004.md", "\n".join([
            "0001 | header", "0002 | case", "0003 | source", "0004 | source",
            "0005 | source", "0006 | source", "0007 | source", "0008 | atom",
            "0009 | atom", "0010 | metadata", "0011 | mapping", "0012 | status",
            "0013 | context", source_line,
            "0015 | CANONICAL_SOURCE | The terms MUST and MUST NOT are requirement-strength keywords.",
            "0016 | CANONICAL_SOURCE | MUST / MUST NOT: mandatory for conformance."
        ]))]
        self.assertEqual([], runner.semantic_case_output_issues(self.valid_report(), files))

    def test_normalizes_double_h3_marker(self):
        report = self.valid_report().replace("### NCGS-REQ-0005", "### ### NCGS-REQ-0005")
        normalized = runner.normalize_semantic_case_report(report)
        self.assertIn("### NCGS-REQ-0005", normalized)
        self.assertNotIn("### ### NCGS-REQ-0005", normalized)

    def test_normalizes_missing_source_coverage_manifest(self):
        report = self.valid_report().replace("PART-004.md\n", "")
        files = [("ncves/roadmap-rev03/sources/PART-004.md", "0014 | CANONICAL_SOURCE | source")]
        normalized = runner.normalize_semantic_case_report(report, files)
        self.assertIn("PART-004.md (transmitted source file)", normalized)

    def test_accepts_bullet_status_and_quote_lines(self):
        report = self.valid_report().replace(
            "Status: SUPPORTED", "- **Status:** SUPPORTED"
        ).replace(
            "ЦИТАТА: «NCGS governs the contract system, not the detailed behavior of every product feature.»",
            "- **ЦИТАТА:** «NCGS governs the contract system, not the detailed behavior of every product feature.»"
        )
        source_line = "0014 | CANONICAL_SOURCE | NCGS governs the **contract system**, not the detailed behavior of every product feature. It must not duplicate or silently replace the requirements of product, architecture, subsystem, function, geometry, interface, data, security or verification contracts."
        files = [("PART-004.md", source_line)]
        self.assertEqual([], runner.semantic_case_output_issues(report, files))

    def test_accepts_exact_ncgs_acceptance_criterion_id(self):
        report = """## CASE IDENTITY
NCVES-RM-AC-001
## SOURCE COVERAGE
PART-009.md
## ATOM-BY-ATOM REVIEW
### NCGS-AC-001
Status: INSUFFICIENT
Citation: PART-009.md:0007-0013
ЦИТАТА: «Each contract MUST have exactly one current lifecycle state: The repository MUST maintain a contract index with, at minimum: contract ID and title; subject family and refinement level; current revision and lifecycle state; owner and approver; canonical repository/path and exact revision identity; NCGS-AC-001 | Every contract has a unique stable ID and revision | Contract index/schema validation | NOT EXECUTED | NCGS-AC-002 | Every contract has one current lifecycle state and separate execution/evidence states | Metadata validation | NOT EXECUTED |»
Rationale: The exact source distinguishes unique ID/revision from current lifecycle state; the current-revision invariant remains underspecified.
## SEMANTIC ANALYSIS
The source does not explicitly state that only one current revision may exist.
## MAPPING AND APPLICABILITY
The current-revision rule may be a derived invariant or require a separate criterion.
## FINAL VERDICT
Overall verdict: INSUFFICIENT
## LIMITATIONS
Runtime tests NOT EXECUTED
Normative/owner acceptance NOT ISSUED
"""
        source = "\n".join([
            "0007 | CANONICAL_SOURCE | Each contract MUST have exactly one current lifecycle state:",
            "0008 | CANONICAL_SOURCE | The repository MUST maintain a contract index with, at minimum:",
            "0009 | CANONICAL_SOURCE | contract ID and title;",
            "0010 | CANONICAL_SOURCE | subject family and refinement level; current revision and lifecycle state;",
            "0011 | CANONICAL_SOURCE | owner and approver; canonical repository/path and exact revision identity;",
            "0012 | CANONICAL_SOURCE | NCGS-AC-001 | Every contract has a unique stable ID and revision | Contract index/schema validation | NOT EXECUTED |",
            "0013 | CANONICAL_SOURCE | NCGS-AC-002 | Every contract has one current lifecycle state and separate execution/evidence states | Metadata validation | NOT EXECUTED |"
        ])
        self.assertEqual([], runner.semantic_case_output_issues(report, [("PART-009.md", source)]))

    def test_accepts_exact_cg_principle_id_without_inventing_requirement_id(self):
        source_text = (
            "Each contract MUST have one bounded subject, one accountable owner role "
            "and explicit interfaces to neighboring contracts. Separate folders do "
            "not imply separate authority domains unless the contract index says so."
        )
        report = """## CASE IDENTITY
NCVES-RM-CG-01
## SOURCE COVERAGE
PART-006.md
## ATOM-BY-ATOM REVIEW
### CG-01
Status: SUPPORTED
Citation: PART-006.md:0009-0009
ЦИТАТА: «Each contract MUST have one bounded subject, one accountable owner role and explicit interfaces to neighboring contracts. Separate folders do not imply separate authority domains unless the contract index says so.»
Rationale: Exact source statement is reviewed as one governance principle.
## SEMANTIC ANALYSIS
Normative strength: MUST; subject: Each contract; actor: accountable owner role; action: have; scope: neighboring contracts.
## MAPPING AND APPLICABILITY
CG-01 remains a source principle, not an implementation or acceptance record.
## FINAL VERDICT
Overall verdict: SUPPORTED
## LIMITATIONS
Runtime tests NOT EXECUTED
Normative/owner acceptance NOT ISSUED
"""
        files = [("PART-006.md", "0009 | CANONICAL_SOURCE | " + source_text)]
        self.assertEqual([], runner.semantic_case_output_issues(report, files))

    def test_normalizes_atom_heading_title_for_principle_and_control_ids(self):
        report = self.valid_report().replace(
            "### NCGS-REQ-0005",
            "### NCGS-REQ-0005 — Example title",
            1
        )
        normalized = runner.normalize_semantic_case_report(report)
        self.assertIn("### NCGS-REQ-0005", normalized)
        self.assertNotIn("### NCGS-REQ-0005 — Example title", normalized)

    def test_rejects_exception_scope_leak_from_second_sentence(self):
        report = """## CASE IDENTITY
NCVES-RM-CG-01
## SOURCE COVERAGE
PART-006.md
## ATOM-BY-ATOM REVIEW
### CG-01
Status: SUPPORTED
Citation: PART-006.md:0009-0009
ЦИТАТА: «Each contract MUST have one bounded subject, one accountable owner role and explicit interfaces to neighboring contracts. Separate folders do not imply separate authority domains unless the contract index says so.»
Rationale: Exact source statement.
## SEMANTIC ANALYSIS
Normative strength: MUST. Exception: only if the contract index says so.
## MAPPING AND APPLICABILITY
CG-01 applies to all contracts.
## FINAL VERDICT
Overall verdict: SUPPORTED
## LIMITATIONS
Runtime tests NOT EXECUTED
Normative/owner acceptance NOT ISSUED
"""
        source = "0009 | CANONICAL_SOURCE | Each contract MUST have one bounded subject, one accountable owner role and explicit interfaces to neighboring contracts. Separate folders do not imply separate authority domains unless the contract index says so."
        issues = runner.semantic_case_output_issues(
            report,
            [("PART-006.md", source)],
            "REQUIRE_SECOND_SENTENCE_SCOPE: true"
        )
        self.assertIn("SEMANTIC_CASE_SECOND_SENTENCE_SCOPE_NOT_ISOLATED", issues)

    def test_normalizes_citation_embedded_in_duplicate_quote_line(self):
        quote = "A document's authority comes from its approved status, scope and recorded approval, not its filename, length, commit date, author confidence or presence in Git."
        report = f"""## CASE IDENTITY
NCVES-RM-CG-04
## SOURCE COVERAGE
PART-007.md
## ATOM-BY-ATOM REVIEW
### CG-04
Status: SUPPORTED
ЦИТАТА: «{quote}»
**ЦИТАТА:** «{quote}» (PART-007.md:0009)
Rationale: Exact source statement.
## SEMANTIC ANALYSIS
Normative force: declarative governance principle.
## MAPPING AND APPLICABILITY
The principle is distinct from the actual approval state of any document.
## FINAL VERDICT
Overall verdict: SUPPORTED
## LIMITATIONS
Runtime tests NOT EXECUTED
Normative/owner acceptance NOT ISSUED
"""
        normalized = runner.normalize_semantic_case_report(report)
        source = "0009 | CANONICAL_SOURCE | " + quote
        issues = runner.semantic_case_output_issues(
            normalized,
            [("PART-007.md", source)],
            "REQUIRED_EXACT_CITATION: PART-007.md:0009-0009"
        )
        self.assertEqual([], issues)
        self.assertEqual(1, normalized.count("ЦИТАТА:"))
        self.assertIn("Citation: PART-007.md:0009-0009", normalized)

    def test_normalizes_translated_semantic_labels(self):
        report = self.valid_report()
        report = report.replace("Status: SUPPORTED", "**Статус:** SUPPORTED", 1)
        report = report.replace(
            "Citation: PART-004.md:0014-0014",
            "**Цитата:** PART-004.md:0014-0014",
            1
        )
        report = report.replace(
            "ЦИТАТА: «NCGS governs the contract system, not the detailed behavior of every product feature.»",
            "**Цитата:** «NCGS governs the contract system, not the detailed behavior of every product feature.»",
            1
        )
        normalized = runner.normalize_semantic_case_report(report)
        self.assertIn("Status: SUPPORTED", normalized)
        self.assertIn("Citation: PART-004.md:0014-0014", normalized)
        self.assertIn(
            "ЦИТАТА: «NCGS governs the contract system, not the detailed behavior of every product feature.»",
            normalized
        )
        self.assertNotIn("**Цитата:**", normalized)

    def test_rejects_ambiguous_enumerated_atomization_classification(self):
        report = """## CASE IDENTITY
NCGS-OBL-0003
## SOURCE COVERAGE
PART-005.md
## ATOM-BY-ATOM REVIEW
### NCGS-REQ-0007
Status: SUPPORTED
Citation: PART-005.md:0009-0015
ЦИТАТА: «Every normative NAGAPLAS requirement MUST have: 1. one stable requirement identifier; 2. one authoritative source or an explicitly recorded owner decision; 3. a defined scope and applicability; 4. an identified owning contract; 5. traceability to dependent requirements and, where verifiable, tests or other evidence; 6. a known lifecycle and approval state.»
Rationale: The six items are attributes or sub-obligations.
## SEMANTIC ANALYSIS
The six items are attributes or sub-obligations.
## MAPPING AND APPLICABILITY
No other mapping.
## FINAL VERDICT
Overall verdict: SUPPORTED
## LIMITATIONS
Runtime tests NOT EXECUTED
Normative/owner acceptance NOT ISSUED
"""
        source = "\n".join([
            "0009 | CANONICAL_SOURCE | Every normative NAGAPLAS requirement MUST have:",
            "0010 | CANONICAL_SOURCE | 1. one stable requirement identifier;",
            "0011 | CANONICAL_SOURCE | 2. one authoritative source or an explicitly recorded owner decision;",
            "0012 | CANONICAL_SOURCE | 3. a defined scope and applicability;",
            "0013 | CANONICAL_SOURCE | 4. an identified owning contract;",
            "0014 | CANONICAL_SOURCE | 5. traceability to dependent requirements and, where verifiable, tests or other evidence;",
            "0015 | CANONICAL_SOURCE | 6. a known lifecycle and approval state."
        ])
        issues = runner.semantic_case_output_issues(report, [("PART-005.md", source)])
        self.assertIn("SEMANTIC_CASE_ATOMIZATION_CLASSIFICATION_AMBIGUOUS", issues)

    def test_rejects_supported_when_issue_requires_unresolved_applicability_insufficient(self):
        report = self.valid_report().replace(
            "The lowercase wording is UNDERSPECIFIED.",
            "Applicability: UNRESOLVED_FROM_ISOLATED_CANDIDATE"
        ).replace(
            "Overall verdict: INSUFFICIENT — normative strength is not fully defined.",
            "Overall verdict: SUPPORTED"
        )
        source = "0014 | CANONICAL_SOURCE | It must not duplicate or silently replace the requirements of other contracts."
        issues = runner.semantic_case_output_issues(
            report,
            [("PART-004.md", source)],
            "REQUIRE_INSUFFICIENT_WHEN_APPLICABILITY_UNRESOLVED: true"
        )
        self.assertIn("SEMANTIC_CASE_UNRESOLVED_APPLICABILITY_NOT_INSUFFICIENT", issues)

    def test_rejects_derived_atom_text_as_canonical_source_citation(self):
        report = self.valid_report().replace("PART-004.md:0014-0014", "PART-004.md:0008-0009")
        files = [("PART-004.md", "0008 | Proposed atom text.\n0009 | Proposed atom text.\n0014 | CANONICAL_SOURCE | Source text.")]
        issues = runner.semantic_case_output_issues(report, files)
        self.assertTrue(any("CITATION_NOT_CANONICAL_SOURCE" in item for item in issues))

    def test_rejects_unsupported_case_equivalence_claim(self):
        report = self.valid_report().replace(
            "The lowercase wording is UNDERSPECIFIED.",
            "Lowercase 'must not' is equivalent to uppercase MUST NOT."
        ).replace("Overall verdict: INSUFFICIENT", "Overall verdict: SUPPORTED")
        files = [("PART-004.md", "0014 | CANONICAL_SOURCE | It must not duplicate.\n0015 | CANONICAL_SOURCE | MUST NOT is a mandatory keyword.")]
        issues = runner.semantic_case_output_issues(report, files)
        self.assertIn("SEMANTIC_CASE_UNSUPPORTED_CASE_EQUIVALENCE", issues)
        self.assertIn("SEMANTIC_CASE_VERDICT_OVERRIDES_UNSPECIFIED_CASE_RULE", issues)

    def test_requires_insufficient_for_lowercase_must_not_atom(self):
        report = self.valid_report().replace(
            "Status: INSUFFICIENT\nCitation: PART-004.md:0014-0014",
            "Status: SUPPORTED\nCitation: PART-004.md:0014-0014"
        )
        files = [("PART-004.md", "0014 | CANONICAL_SOURCE | It must not duplicate.\\n0015 | CANONICAL_SOURCE | MUST NOT is a mandatory keyword.")]
        issues = runner.semantic_case_output_issues(report, files)
        self.assertTrue(any("LOWERCASE_MUST_NOT_ATOM_NOT_INSUFFICIENT" in item for item in issues))

    def test_rejects_supported_verdict_when_six_subobligations_are_not_atomized(self):
        report = """## CASE IDENTITY
NCGS-OBL-0003
## SOURCE COVERAGE
PART-005.md
## ATOM-BY-ATOM REVIEW
### NCGS-REQ-0007
Status: SUPPORTED
Citation: PART-005.md:0009-0015
ЦИТАТА: «Every normative NAGAPLAS requirement MUST have: 1. one stable requirement identifier; 2. one authoritative source or an explicitly recorded owner decision; 3. a defined scope and applicability; 4. an identified owning contract; 5. traceability to dependent requirements and, where verifiable, tests or other evidence; 6. a known lifecycle and approval state.»
Rationale: The six separate sub-obligations are present.
## SEMANTIC ANALYSIS
The six separate sub-obligations are complete.
## MAPPING AND APPLICABILITY
No other mapping.
## FINAL VERDICT
Overall verdict: SUPPORTED
## LIMITATIONS
Runtime tests NOT EXECUTED
Normative/owner acceptance NOT ISSUED
"""
        source = "\n".join([
            "0009 | CANONICAL_SOURCE | Every normative NAGAPLAS requirement MUST have:",
            "0010 | CANONICAL_SOURCE | 1. one stable requirement identifier;",
            "0011 | CANONICAL_SOURCE | 2. one authoritative source or an explicitly recorded owner decision;",
            "0012 | CANONICAL_SOURCE | 3. a defined scope and applicability;",
            "0013 | CANONICAL_SOURCE | 4. an identified owning contract;",
            "0014 | CANONICAL_SOURCE | 5. traceability to dependent requirements and, where verifiable, tests or other evidence;",
            "0015 | CANONICAL_SOURCE | 6. a known lifecycle and approval state."
        ])
        issues = runner.semantic_case_output_issues(report, [("PART-005.md", source)])
        self.assertIn("SEMANTIC_CASE_SUBOBLIGATIONS_NOT_ATOMIZED", issues)

    def test_strips_canonical_source_labels_for_multiline_quote(self):
        report = """## CASE IDENTITY
NCGS-OBL-0003
## SOURCE COVERAGE
PART-005.md
## ATOM-BY-ATOM REVIEW
### NCGS-REQ-0007
Status: SUPPORTED
Citation: PART-005.md:0009-0015
ЦИТАТА: «Every normative NAGAPLAS requirement MUST have: 1. one stable requirement identifier; 2. one authoritative source or an explicitly recorded owner decision; 3. a defined scope and applicability; 4. an identified owning contract; 5. traceability to dependent requirements and, where verifiable, tests or other evidence; 6. a known lifecycle and approval state.»
Rationale: All six elements are preserved.
## SEMANTIC ANALYSIS
Normative strength MUST.
## MAPPING AND APPLICABILITY
No additional mapping.
## FINAL VERDICT
Overall verdict: SUPPORTED
## LIMITATIONS
Runtime tests NOT EXECUTED
Normative/owner acceptance NOT ISSUED
"""
        source = "\n".join([
            "0001 | 0009 | CANONICAL_SOURCE | Canonical NCGS line 22: Every normative NAGAPLAS requirement MUST have:",
            "0002 | 0010 | CANONICAL_SOURCE | Canonical NCGS line 23: 1. one stable requirement identifier;",
            "0003 | 0011 | CANONICAL_SOURCE | Canonical NCGS line 24: 2. one authoritative source or an explicitly recorded owner decision;",
            "0004 | 0012 | CANONICAL_SOURCE | Canonical NCGS line 25: 3. a defined scope and applicability;",
            "0005 | 0013 | CANONICAL_SOURCE | Canonical NCGS line 26: 4. an identified owning contract;",
            "0006 | 0014 | CANONICAL_SOURCE | Canonical NCGS line 27: 5. traceability to dependent requirements and, where verifiable, tests or other evidence;",
            "0007 | 0015 | CANONICAL_SOURCE | Canonical NCGS line 28: 6. a known lifecycle and approval state."
        ])
        self.assertEqual([], runner.semantic_case_output_issues(report, [("PART-005.md", source)]))

    def test_enforces_issue_exact_citation_range_and_full_quote(self):
        report = """## CASE IDENTITY
NCVES-RM-NCGS-OBL-0003
## SOURCE COVERAGE
PART-005.md
## ATOM-BY-ATOM REVIEW
### NCGS-REQ-0007
Status: SUPPORTED
Citation: PART-005.md:0009-0015
ЦИТАТА: «Every normative NAGAPLAS requirement MUST have: 1. one stable requirement identifier; 2. one authoritative source or an explicitly recorded owner decision; 3. a defined scope and applicability; 4. an identified owning contract; 5. traceability to dependent requirements and, where verifiable, tests or other evidence; 6. a known lifecycle and approval state.»
Rationale: All six required elements are retained in the parent obligation.
## SEMANTIC ANALYSIS
Normative strength MUST.
## MAPPING AND APPLICABILITY
No additional mapping is inferred.
## FINAL VERDICT
Overall verdict: SUPPORTED
## LIMITATIONS
Runtime tests NOT EXECUTED
Normative/owner acceptance NOT ISSUED
"""
        source = "\n".join([
            "0001 | header", "0002 | case", "0003 | candidate", "0004 | repo",
            "0005 | path", "0006 | revision", "0007 | provenance", "0008 | locator",
            "0009 | CANONICAL_SOURCE | Every normative NAGAPLAS requirement MUST have:",
            "0010 | CANONICAL_SOURCE | 1. one stable requirement identifier;",
            "0011 | CANONICAL_SOURCE | 2. one authoritative source or an explicitly recorded owner decision;",
            "0012 | CANONICAL_SOURCE | 3. a defined scope and applicability;",
            "0013 | CANONICAL_SOURCE | 4. an identified owning contract;",
            "0014 | CANONICAL_SOURCE | 5. traceability to dependent requirements and, where verifiable, tests or other evidence;",
            "0015 | CANONICAL_SOURCE | 6. a known lifecycle and approval state.",
            "0016 | CANONICAL_SOURCE | Additional canonical context.",
            "0017 | DERIVED_ATOMIZATION | Derived metadata.",
            "0018 | REVIEW_SCOPE | Review-only instruction."
        ])
        issue_body = (
            "REQUIRED_EXACT_CITATION: PART-005.md:0009-0015\n"
            "REQUIRE_FULL_RANGE_QUOTE: true"
        )
        self.assertEqual(
            [],
            runner.semantic_case_output_issues(report, [("PART-005.md", source)], issue_body)
        )
        broad_report = report.replace(
            "PART-005.md:0009-0015", "PART-005.md:0009-0017"
        ).replace(
            "state.»", "state. Additional canonical context. Derived metadata.»"
        )
        issues = runner.semantic_case_output_issues(
            broad_report, [("PART-005.md", source)], issue_body
        )
        self.assertIn("SEMANTIC_CASE_CITATION_INCLUDES_NONCANONICAL_SOURCE:NCGS-REQ-0007", issues)
        self.assertIn("SEMANTIC_CASE_CITATION_DOES_NOT_MATCH_ISSUE_REQUIREMENT:NCGS-REQ-0007", issues)

    def test_rejects_missing_atom_quote(self):
        report = self.valid_report().replace(
            "ЦИТАТА: «NCGS governs the contract system, not the detailed behavior of every product feature.»\n",
            ""
        )
        files = [("PART-004.md", "0014 | CANONICAL_SOURCE | NCGS governs the contract system, not the detailed behavior of every product feature.")]
        issues = runner.semantic_case_output_issues(report, files)
        self.assertTrue(any("ATOM_QUOTE_COUNT" in item for item in issues))

    def test_rejects_quote_not_present_in_cited_range(self):
        report = self.valid_report().replace(
            "ЦИТАТА: «NCGS governs the contract system, not the detailed behavior of every product feature.»",
            "ЦИТАТА: «not present in the source»"
        )
        files = [("PART-004.md", "0014 | CANONICAL_SOURCE | NCGS governs the contract system, not the detailed behavior of every product feature.")]
        issues = runner.semantic_case_output_issues(report, files)
        self.assertTrue(any("QUOTE_NOT_IN_CITED_RANGE" in item for item in issues))

    def test_rejects_nonexistent_local_line_range(self):
        report = self.valid_report().replace("PART-004.md:0014-0014", "PART-004.md:0013-0014")
        files = [("PART-004.md", "0014 | CANONICAL_SOURCE | source excerpt")]
        issues = runner.semantic_case_output_issues(report, files)
        self.assertTrue(any("CITATION_OUTSIDE_LOCAL_MANIFEST" in item for item in issues))

    def test_rejects_missing_final_verdict(self):
        report = self.valid_report().replace("Overall verdict: INSUFFICIENT — normative strength is not fully defined.", "No final verdict.")
        files = [("PART-004.md", "0014 | CANONICAL_SOURCE | source excerpt")]
        issues = runner.semantic_case_output_issues(report, files)
        self.assertIn("SEMANTIC_CASE_OVERALL_VERDICT_MISSING_OR_AMBIGUOUS", issues)


class TriggerTests(unittest.TestCase):
    def event(self, event_name, body, sender="2nw8m4zf5y-jpg", pull_request=False):
        issue = {"number": 27, "body": body}
        if pull_request:
            issue["pull_request"] = {"url": "https://api.github.com/repos/example/example/pulls/1"}
        event = {"sender": {"login": sender}, "issue": issue}
        if event_name == "issue_comment":
            event["comment"] = {"body": body, "id": 123}
        return event

    def test_exact_standalone_command_is_accepted_in_issue_body(self):
        event = self.event("issues", "Task description\n/gigachat analyze\nMore details")
        self.assertTrue(runner.is_authorized_trigger(event, "issues", "2nw8m4zf5y-jpg/Bimob"))

    def test_command_mentioned_in_prose_is_rejected(self):
        event = self.event("issue_comment", "Please run /gigachat analyze when ready.")
        self.assertFalse(runner.is_authorized_trigger(event, "issue_comment", "2nw8m4zf5y-jpg/Bimob"))

    def test_command_inside_markdown_fence_is_rejected(self):
        event = self.event("issue_comment", "Example:\n~~~text\n/gigachat analyze\n~~~")
        self.assertFalse(runner.is_authorized_trigger(event, "issue_comment", "2nw8m4zf5y-jpg/Bimob"))

    def test_shorter_fence_does_not_close_longer_fence(self):
        event = self.event("issue_comment", "Example:\n~~~~text\n~~~\n/gigachat analyze")
        self.assertFalse(runner.is_authorized_trigger(event, "issue_comment", "2nw8m4zf5y-jpg/Bimob"))

    def test_command_inside_html_comment_is_rejected(self):
        event = self.event("issue_comment", "Example:\n<!--\n/gigachat analyze\n-->")
        self.assertFalse(runner.is_authorized_trigger(event, "issue_comment", "2nw8m4zf5y-jpg/Bimob"))

    def test_quoted_command_is_rejected(self):
        event = self.event("issue_comment", "> /gigachat analyze")
        self.assertFalse(runner.is_authorized_trigger(event, "issue_comment", "2nw8m4zf5y-jpg/Bimob"))

    def test_non_owner_is_rejected(self):
        event = self.event("issue_comment", "/gigachat analyze", sender="someone-else")
        self.assertFalse(runner.is_authorized_trigger(event, "issue_comment", "2nw8m4zf5y-jpg/Bimob"))

    def test_pull_request_comment_is_rejected(self):
        event = self.event("issue_comment", "/gigachat analyze", pull_request=True)
        self.assertFalse(runner.is_authorized_trigger(event, "issue_comment", "2nw8m4zf5y-jpg/Bimob"))

    def test_unrelated_event_is_rejected(self):
        event = self.event("issue_comment", "/gigachat analyze")
        self.assertFalse(runner.is_authorized_trigger(event, "pull_request", "2nw8m4zf5y-jpg/Bimob"))


class SecretScannerTests(unittest.TestCase):
    def test_github_token_is_detected(self):
        sample = "token = 'ghp_" + ("A" * 36) + "'"
        self.assertIn("github_token", runner.secret_findings(sample))

    def test_generic_credential_assignment_is_detected(self):
        sample = "api_key = " + '"' + "AbCdEf" + "0123456789_XYZ" + '"'
        self.assertIn("credential_assignment", runner.secret_findings(sample))

    def test_markdown_heading_underline_is_not_credential_assignment(self):
        sample = "## 18. IMPLEMENTATION BOUNDARIES AND AUTHORIZATION\n" + "=" * 42 + "\n"
        self.assertEqual([], runner.secret_findings(sample))

    def test_authorization_policy_value_is_not_credential(self):
        sample = '"authorization": "OWNER DECISION REQUIRED"'
        self.assertEqual([], runner.secret_findings(sample))

    def test_json_authorization_bearer_token_is_detected(self):
        sample = '"authorization": "Bearer ' + ("a" * 32) + '"'
        self.assertIn("authorization_json_bearer", runner.secret_findings(sample))

    def test_private_key_marker_is_detected(self):
        self.assertIn("private_key", runner.secret_findings("-" * 5 + "BEGIN RSA PRIVATE KEY" + "-" * 5))

    def test_authorization_header_is_detected(self):
        sample = "Authorization: Bearer " + ("a" * 32)
        self.assertIn("authorization_header", runner.secret_findings(sample))

    def test_documented_placeholder_is_not_flagged(self):
        self.assertEqual([], runner.secret_findings('api_key = "YOUR_API_KEY"'))

    def test_github_secret_reference_is_not_flagged(self):
        self.assertEqual([], runner.secret_findings("password: secrets.DATABASE_PASSWORD"))

    def test_environment_lookup_is_not_flagged(self):
        self.assertEqual([], runner.secret_findings('token = os.environ.get("GIGACHAT_AUTH_KEY")'))

    def test_url_credentials_are_detected(self):
        sample = "https://user:" + "Password123456" + "@example.invalid/path"
        self.assertIn("url_credentials", runner.secret_findings(sample))

    def test_bare_token_assignment_is_detected(self):
        sample = "token = " + '"' + ("T" * 32) + '"'
        self.assertIn("credential_assignment", runner.secret_findings(sample))

    def test_runner_and_test_sources_do_not_contain_detectable_secrets(self):
        for path in (MODULE_PATH, pathlib.Path(__file__)):
            self.assertEqual([], runner.secret_findings(path.read_text(encoding="utf-8")), str(path))


class RequestedPathsTests(unittest.TestCase):
    def test_requested_paths_parses_plain_files_to_analyze_label_inside_batch_scope(self):
        body = "\n".join([
            "## Batch scope",
            "Original ADR-006 source lines: 400–785",
            "Files to analyze:",
            "- docs/gigachat/adr006/source/PART-005.md",
            "- docs/gigachat/adr006/source/PART-006.md",
            "- docs/gigachat/adr006/source/PART-007.md",
            "- docs/gigachat/adr006/source/PART-008.md",
            "",
            "## Required response",
            "1. EXECUTIVE RESULT"
        ])
        self.assertEqual(
            [
                "docs/gigachat/adr006/source/PART-005.md",
                "docs/gigachat/adr006/source/PART-006.md",
                "docs/gigachat/adr006/source/PART-007.md",
                "docs/gigachat/adr006/source/PART-008.md"
            ],
            runner.requested_paths(body)
        )

    def test_requested_paths_parses_markdown_heading_variant(self):
        body = "\n".join([
            "## Files to analyze",
            "- docs/gigachat/adr006/source/PART-001.md",
            "- docs/gigachat/adr006/source/PART-002.md",
            "## Required response"
        ])
        self.assertEqual(
            [
                "docs/gigachat/adr006/source/PART-001.md",
                "docs/gigachat/adr006/source/PART-002.md"
            ],
            runner.requested_paths(body)
        )

    def test_contract_review_scope_fails_closed_when_explicit_paths_are_missing(self):
        with self.assertRaisesRegex(ValueError, "CONTRACT_REVIEW_SCOPE_MISSING"):
            runner.contract_scope_paths("contract_review", "## Batch scope\nNo file list.")

    def test_semantic_case_review_scope_fails_closed_when_explicit_paths_are_missing(self):
        with self.assertRaisesRegex(ValueError, "SEMANTIC_CASE_REVIEW_SCOPE_MISSING"):
            runner.contract_scope_paths("semantic_case_review", "## Case scope\nNo file list.")

    def test_non_contract_review_can_keep_default_file_selection(self):
        self.assertEqual([], runner.contract_scope_paths("code_review", "No explicit file list."))


class PathSafetyTests(unittest.TestCase):
    def test_path_traversal_is_rejected(self):
        self.assertFalse(runner.allowed("../.env"))
        self.assertFalse(runner.allowed("/tmp/secret.txt"))
        self.assertFalse(runner.allowed("docs/../secret.md"))

    def test_normal_document_is_allowed(self):
        self.assertTrue(runner.allowed("docs/ADR-006.md"))

    def test_python_source_is_allowed_for_implementation_review(self):
        self.assertTrue(runner.allowed("ncves/roadmap-rev03/functional_runner.py"))

    def test_per_file_context_limit_covers_functional_runner_source(self):
        self.assertGreaterEqual(runner.MAX_FILE_CHARS, 58000)


class ContractContinuationTests(unittest.TestCase):
    @patch.object(runner, "gh")
    def test_gh_all_pages_finds_marker_beyond_first_hundred_comments(self, mock_gh):
        first_page = [{"body": "old-" + str(i)} for i in range(100)]
        second_page = [{"body": "older-" + str(i)} for i in range(100)]
        marker = {"user": {"login": "github-actions[bot]"}, "body": "<!-- stage-success -->"}
        mock_gh.side_effect = [first_page, second_page, [marker]]
        comments = runner.gh_all_pages(
            "2nw8m4zf5y-jpg/NAGAPLAS-EAX", "issues/3/comments", "token"
        )
        self.assertEqual(201, len(comments))
        self.assertIn(marker, comments)
        self.assertEqual(
            [
                "issues/3/comments?per_page=100&page=1",
                "issues/3/comments?per_page=100&page=2",
                "issues/3/comments?per_page=100&page=3"
            ],
            [call.args[1] for call in mock_gh.call_args_list]
        )

    @patch.object(runner, "gh")
    def test_gh_all_pages_rejects_non_list_response(self, mock_gh):
        mock_gh.return_value = {"message": "unexpected"}
        with self.assertRaisesRegex(ValueError, "did not return a list"):
            runner.gh_all_pages("owner/repo", "issues/3/comments", "token")

    def test_batch_chain_is_strictly_sequential_and_finite(self):
        self.assertTrue(runner.contract_is_descendant_issue(3, 5))
        self.assertTrue(runner.contract_is_descendant_issue(5, 6))
        self.assertTrue(runner.contract_is_descendant_issue(5, 9))
        self.assertTrue(runner.contract_is_descendant_issue(8, 9))
        self.assertFalse(runner.contract_is_descendant_issue(5, 3))
        self.assertFalse(runner.contract_is_descendant_issue(4, 5))
        self.assertEqual(5, runner.contract_batch_next_issue(3))
        self.assertEqual(6, runner.contract_batch_next_issue(5))
        self.assertEqual(7, runner.contract_batch_next_issue(6))
        self.assertEqual(8, runner.contract_batch_next_issue(7))
        self.assertEqual(9, runner.contract_batch_next_issue(8))
        self.assertIsNone(runner.contract_batch_next_issue(9))

    def test_dispatch_context_requires_bot_and_exact_predecessor(self):
        event = {"inputs": {
            "issue_number": "6",
            "root_issue_number": "3",
            "root_run_id": "100",
            "parent_run_id": "101",
            "parent_issue_number": "5"
        }}
        self.assertIsNone(runner.contract_dispatch_context(event, "owner"))
        self.assertEqual(
            {
                "issue_number": 6,
                "root_issue_number": 3,
                "root_run_id": 100,
                "parent_run_id": 101,
                "parent_issue_number": 5
            },
            runner.contract_dispatch_context(event, "github-actions[bot]")
        )
        wrong_parent = {"inputs": dict(event["inputs"], parent_issue_number="3")}
        self.assertIsNone(
            runner.contract_dispatch_context(wrong_parent, "github-actions[bot]")
        )

    def test_dispatch_context_rejects_nonpositive_and_unknown_issue_numbers(self):
        for inputs in (
            {"issue_number": "10", "root_issue_number": "3", "root_run_id": "1", "parent_run_id": "2", "parent_issue_number": "9"},
            {"issue_number": "6", "root_issue_number": "3", "root_run_id": "0", "parent_run_id": "2", "parent_issue_number": "5"},
            {"issue_number": "six", "root_issue_number": "3", "root_run_id": "1", "parent_run_id": "2", "parent_issue_number": "5"},
            {"issue_number": "6", "root_issue_number": "4", "root_run_id": "1", "parent_run_id": "2", "parent_issue_number": "5"}
        ):
            self.assertIsNone(
                runner.contract_dispatch_context({"inputs": inputs}, "github-actions[bot]")
            )

    def test_contract_run_success_requires_expected_workflow_main_and_success(self):
        valid = {
            "path": runner.CONTRACT_WORKFLOW_PATH,
            "head_branch": "main",
            "status": "completed",
            "conclusion": "success"
        }
        self.assertTrue(runner.contract_run_succeeded(valid))
        for changed in (
            dict(valid, path=".github/workflows/other.yml"),
            dict(valid, head_branch="feature/branch"),
            dict(valid, status="in_progress"),
            dict(valid, conclusion="failure")
        ):
            self.assertFalse(runner.contract_run_succeeded(changed))

    @patch.object(runner, "gh")
    def test_continuation_requires_owner_root_and_both_success_markers(self, mock_gh):
        event = {"inputs": {
            "issue_number": "6",
            "root_issue_number": "3",
            "root_run_id": "100",
            "parent_run_id": "101",
            "parent_issue_number": "5"
        }}
        root = {
            "path": runner.CONTRACT_WORKFLOW_PATH,
            "head_branch": "main",
            "status": "completed",
            "conclusion": "success",
            "event": "issue_comment",
            "actor": {"login": "2nw8m4zf5y-jpg"}
        }
        parent = {
            "path": runner.CONTRACT_WORKFLOW_PATH,
            "head_branch": "main",
            "status": "completed",
            "conclusion": "success",
            "event": "workflow_dispatch",
            "actor": {"login": "github-actions[bot]"}
        }
        root_marker = "<!-- nagaplas-contract-stage-success:3:100:100 -->"
        parent_marker = "<!-- nagaplas-contract-stage-success:5:100:101 -->"
        mock_gh.side_effect = [
            root,
            parent,
            [{"user": {"login": "github-actions[bot]"}, "body": root_marker}],
            [{"user": {"login": "github-actions[bot]"}, "body": parent_marker}]
        ]
        self.assertTrue(
            runner.is_authorized_workflow_continuation(
                event, "2nw8m4zf5y-jpg/NAGAPLAS-EAX", "token", "github-actions[bot]"
            )
        )

    @patch.object(runner, "gh")
    def test_continuation_accepts_root_marker_on_later_comment_page(self, mock_gh):
        event = {"inputs": {
            "issue_number": "6",
            "root_issue_number": "5",
            "root_run_id": "100",
            "parent_run_id": "100",
            "parent_issue_number": "5"
        }}
        root = {
            "path": runner.CONTRACT_WORKFLOW_PATH,
            "head_branch": "main",
            "status": "completed",
            "conclusion": "success",
            "event": "issue_comment",
            "actor": {"login": "2nw8m4zf5y-jpg"}
        }
        root_marker = "<!-- nagaplas-contract-stage-success:5:100:100 -->"
        page1 = [{"user": {"login": "github-actions[bot]"}, "body": "old-" + str(i)} for i in range(100)]
        page2 = [{"user": {"login": "github-actions[bot]"}, "body": "old2-" + str(i)} for i in range(100)]
        page3 = [{"user": {"login": "github-actions[bot]"}, "body": root_marker}]
        mock_gh.side_effect = [
            root, root,
            page1, page2, page3,
            page1, page2, page3
        ]
        self.assertTrue(
            runner.is_authorized_workflow_continuation(
                event, "2nw8m4zf5y-jpg/NAGAPLAS-EAX", "token", "github-actions[bot]"
            )
        )

    @patch.object(runner, "gh")
    def test_continuation_rejects_missing_parent_success_marker(self, mock_gh):
        event = {"inputs": {
            "issue_number": "6",
            "root_issue_number": "3",
            "root_run_id": "100",
            "parent_run_id": "101",
            "parent_issue_number": "5"
        }}
        root = {
            "path": runner.CONTRACT_WORKFLOW_PATH,
            "head_branch": "main",
            "status": "completed",
            "conclusion": "success",
            "event": "issue_comment",
            "actor": {"login": "2nw8m4zf5y-jpg"}
        }
        parent = {
            "path": runner.CONTRACT_WORKFLOW_PATH,
            "head_branch": "main",
            "status": "completed",
            "conclusion": "success",
            "event": "workflow_dispatch"
        }
        mock_gh.side_effect = [
            root, parent,
            [{"user": {"login": "github-actions[bot]"}, "body": "<!-- nagaplas-contract-stage-success:3:100:100 -->"}],
            [{"user": {"login": "github-actions[bot]"}, "body": "wrong marker"}]
        ]
        self.assertFalse(
            runner.is_authorized_workflow_continuation(
                event, "2nw8m4zf5y-jpg/NAGAPLAS-EAX", "token", "github-actions[bot]"
            )
        )


class InvalidOriginalRangeConsistencyTests(unittest.TestCase):
    def test_overwide_original_range_is_not_an_allowed_source_boundary(self):
        report = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01**",
            "PART-007.md:62-74",
            "### MAJOR FINDINGS",
            "1. **ID: C02-M01**",
            "PART-007.md:80-89"
        ])
        self.assertEqual(
            {
                "C02-B01": [],
                "C02-M01": [("PART-007.md", 80, 89)]
            },
            runner.contract_finding_source_ranges(report)
        )

    def test_mixed_valid_and_overwide_original_citations_invalidate_the_whole_boundary(self):
        report = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01**",
            "PART-007.md:0001-0010",
            "Additional locator PART-007.md:0020-0031"
        ])
        self.assertEqual({"C02-B01": []}, runner.contract_finding_source_ranges(report))

    def test_overwide_original_range_allows_reviewed_range_remap_to_another_part(self):
        original = "\n".join([
            "### BLOCKER FINDINGS",
            "1. **ID: C02-B01**",
            "Описание: physical union model lacks normative support.",
            "Ссылка: PART-007.md:0062-0074"
        ])
        files = [
            ("PART-007.md", "\n".join(
                f"{number:04d} | Part seven line {number}." for number in range(1, 120)
            )),
            ("PART-005.md", "\n".join(
                f"{number:04d} | Part five line {number}." for number in range(1, 150)
            ))
        ]
        normalized = runner.contract_normalize_finding_addendum_entries(
            ["### C02-B01\nUNSUPPORTED: The original locator exceeds the ten-line evidence bound.\nREVIEWED SOURCE RANGE: PART-005.md:1-30"],
            files,
            original
        )
        self.assertIn("UNSUPPORTED:", normalized[0])
        self.assertIn("REVIEWED SOURCE RANGE: PART-005.md:1-30", normalized[0])

class UnsupportedAddendumSupersedesInvalidCitationTests(unittest.TestCase):
    def test_unsupported_addendum_supersedes_missing_local_original_locator(self):
        report = "\n".join([
            "## FINDINGS",
            "### OBSERVATION FINDINGS",
            "1. **ID: C02-O01**",
            "Описание: Numeric rounding guarantees are not established.",
            "Ссылка: PART-006.md:0-4",
            "ЦИТАТА: «unverified original quote»"
        ])
        addendum = "\n".join([
            "## FINDING EVIDENCE ADDENDUM",
            "### C02-O01",
            "UNSUPPORTED: The original locator is invalid and no normative support is established.",
            "REVIEWED SOURCE RANGE: PART-005.md:1-30"
        ])
        files = [
            ("PART-005.md", "\n".join(
                f"{number:04d} | Part five line {number}." for number in range(1, 31)
            )),
            ("PART-006.md", "\n".join(
                f"{number:04d} | Part six line {number}." for number in range(1, 6)
            ))
        ]
        issues = runner.contract_output_issues(report + "\n\n" + addendum, files)
        self.assertFalse(any("C02-O01" in issue for issue in issues))

class InvalidLocalOriginalRangeTests(unittest.TestCase):
    def test_original_range_with_zero_line_is_invalid_against_local_part_manifest(self):
        report = "\n".join([
            "### OBSERVATION FINDINGS",
            "1. **ID: C02-O01**",
            "PART-006.md:0-4"
        ])
        source = "\n".join(
            f"{number:04d} | Part six line {number}." for number in range(1, 6)
        )
        self.assertEqual(
            {"C02-O01": []},
            runner.contract_finding_source_ranges(report, [("PART-006.md", source)])
        )


class FindingSectionBoundaryTests(unittest.TestCase):
    def test_last_finding_block_excludes_following_sections_and_their_citations(self):
        report = "\n".join([
            "## FINDINGS",
            "### OBSERVATION FINDINGS",
            "1. **ID: O02**",
            "Описание: Interior attachment semantics are not defined.",
            "Ссылка: PART-001.md:59-59",
            "## MATHEMATICAL / NUMERICAL REVIEW",
            "1. **ID: N01**",
            "Ссылка: PART-001.md:57-57",
            "## TEST ORACLE PROPOSALS",
            "3. **ID: T03**",
            "Ссылка: PART-003.md:111-120"
        ])
        blocks = runner.contract_finding_blocks(report)
        self.assertIn("PART-001.md:59-59", blocks["O02"])
        self.assertNotIn("PART-001.md:57-57", blocks["O02"])
        self.assertNotIn("PART-003.md:111-120", blocks["O02"])
        self.assertEqual(
            [("PART-001.md", 59, 59)],
            runner.contract_finding_source_ranges(report)["O02"]
        )

    def test_last_finding_section_boundary_is_used_by_output_validator(self):
        report = "\n".join([
            "## FINDINGS",
            "### OBSERVATION FINDINGS",
            "1. **ID: O02**",
            "Описание: Interior attachment semantics are not defined.",
            "Ссылка: PART-001.md:59-59",
            "## TEST ORACLE PROPOSALS",
            "3. **ID: T03**",
            "Ссылка: PART-003.md:111-120"
        ])
        files = [
            ("PART-001.md", "\n".join(
                f"{number:04d} | Part one line {number}." for number in range(1, 101)
            )),
            ("PART-003.md", "\n".join(
                f"{number:04d} | Part three line {number}." for number in range(1, 116)
            ))
        ]
        issues = runner.contract_output_issues(report, files)
        self.assertFalse(any("Finding O02" in issue and "PART-003.md:111-120" in issue for issue in issues))


    def test_contract_prompt_requires_one_verbatim_quote_and_one_citation_per_finding(self):
        self.assertIn("ровно одну ссылку PART-NNN.md:СТРОКА-СТРОКА", runner.CONTRACT_SYSTEM)
        self.assertIn("ЦИТАТА: «дословный непрерывный фрагмент", runner.CONTRACT_SYSTEM)
        self.assertIn("не добавляй дополнительные supporting-range citations", runner.CONTRACT_SYSTEM)
        self.assertIn("Не повторяй ссылку в других полях", runner.CONTRACT_SYSTEM)


    def test_contract_prompt_distinguishes_global_source_map_from_local_part_lines(self):
        self.assertRegex(runner.CONTRACT_SYSTEM, r"(?i)не является локальной нумерацией для цитат")
        self.assertIn("PART-001.md:0106-0109 недопустима", runner.CONTRACT_SYSTEM)


    def test_contract_prompt_limits_line_range_citations_to_findings(self):
        self.assertIn("не добавляй к ним PART-NNN.md:line-line ссылки", runner.CONTRACT_SYSTEM)
        self.assertIn("Точные локальные диапазоны PART-NNN.md:line-line используй только внутри FINDINGS", runner.CONTRACT_SYSTEM)


class ContractSystemPromptTests(unittest.TestCase):
    def test_contract_prompt_requires_unique_numbered_findings_and_four_severity_groups(self):
        for heading in (
            "## EXECUTIVE RESULT",
            "## SCOPE / SOURCE COVERAGE",
            "## CLAUSE REGISTER",
            "## FINDINGS",
            "## MATHEMATICAL / NUMERICAL REVIEW",
            "## DEPENDENCY MAP",
            "## OWNER DECISIONS",
            "## TEST ORACLE PROPOSALS",
            "## STATUS",
            "## NEXT SYNTHESIS INPUT",
            "### BLOCKER FINDINGS",
            "### MAJOR FINDINGS",
            "### MINOR FINDINGS",
            "### OBSERVATION FINDINGS",
        ):
            self.assertIn(heading, runner.CONTRACT_SYSTEM)
        self.assertIn("только нумерованным элементом списка", runner.CONTRACT_SYSTEM)
        self.assertIn("ровно один раз во всём отчёте", runner.CONTRACT_SYSTEM)
        self.assertIn("Не копируй один Finding в несколько severity-разделов", runner.CONTRACT_SYSTEM)
        self.assertIn("Для каждого Finding опиши проблему, контрпример или сценарий", runner.CONTRACT_SYSTEM)


if __name__ == "__main__":
    unittest.main()


class ImplementationReviewCitationCoverageTests(unittest.TestCase):
    def setUp(self):
        self.files = [
            ("src/runner.py", "0001 | def run():\n0002 |     return True"),
            ("src/adapter.py", "0001 | def observe():\n0002 |     return {'status': 'PASS'}"),
        ]

    def test_no_findings_without_citations_is_rejected(self):
        issues = runner.implementation_review_output_issues("NO FINDINGS", self.files)
        self.assertIn("NO_EXACT_SOURCE_CITATIONS", issues)
        self.assertIn("IMPLEMENTATION_REVIEW_FILE_COVERAGE_MISSING:src/runner.py", issues)
        self.assertIn("IMPLEMENTATION_REVIEW_FILE_COVERAGE_MISSING:src/adapter.py", issues)

    def test_no_findings_must_cite_every_transmitted_source_file(self):
        answer = "NO FINDINGS\nReviewed: src/runner.py:1-2"
        issues = runner.implementation_review_output_issues(answer, self.files)
        self.assertIn("IMPLEMENTATION_REVIEW_FILE_COVERAGE_MISSING:src/adapter.py", issues)

    def test_no_findings_with_exact_coverage_for_all_files_is_accepted(self):
        answer = "NO FINDINGS\nReviewed: src/runner.py:1-2; src/adapter.py:1-2"
        self.assertEqual([], runner.implementation_review_output_issues(answer, self.files))

    def test_citation_to_untransmitted_file_is_rejected(self):
        answer = "NO FINDINGS\nReviewed: src/runner.py:1-2; src/missing.py:1-1"
        issues = runner.implementation_review_output_issues(answer, self.files)
        self.assertIn("CITATION_FILE_NOT_TRANSMITTED:src/missing.py", issues)
        self.assertIn("IMPLEMENTATION_REVIEW_FILE_COVERAGE_MISSING:src/adapter.py", issues)

    def test_out_of_range_citation_is_rejected(self):
        answer = "NO FINDINGS\nReviewed: src/runner.py:1-3; src/adapter.py:1-2"
        issues = runner.implementation_review_output_issues(answer, self.files)
        self.assertIn("CITATION_RANGE_OUTSIDE_TRANSMITTED_LINES:src/runner.py:1-3", issues)

    def test_implementation_review_generation_must_stop_normally(self):
        issues = runner.implementation_review_quality_issues(
            "NO FINDINGS\nReviewed: src/runner.py:1-2; src/adapter.py:1-2",
            "length",
            self.files,
        )
        self.assertTrue(any(x.startswith("IMPLEMENTATION_REVIEW_GENERATION_INCOMPLETE") for x in issues))


class ImplementationReviewSystemPromptTests(unittest.TestCase):
    def test_implementation_review_requires_exact_path_range_for_every_file(self):
        self.assertIn("SOURCE COVERAGE", runner.IMPLEMENTATION_REVIEW_SYSTEM)
        self.assertIn("path:line-line", runner.IMPLEMENTATION_REVIEW_SYSTEM)
        self.assertIn("каждого переданного файла", runner.IMPLEMENTATION_REVIEW_SYSTEM)

    def test_expected_observation_subset_semantics_are_explicit(self):
        self.assertIn("subset-контракт", runner.IMPLEMENTATION_REVIEW_SYSTEM)
        self.assertIn("дополнительные поля фактического наблюдения разрешены", runner.IMPLEMENTATION_REVIEW_SYSTEM)


class ImplementationReviewCitationWidthPromptTests(unittest.TestCase):
    def test_implementation_review_limits_each_citation_to_40_local_lines(self):
        self.assertIn("не более 40 локальных строк", runner.IMPLEMENTATION_REVIEW_SYSTEM)
        self.assertIn("не более 40 локальных строк", runner.IMPLEMENTATION_REVIEW_SYSTEM)
