import unittest

import gigachat_contract_synthesis as synthesis


class ContractSynthesisInputTests(unittest.TestCase):
    def test_extract_batch_report_requires_current_root_and_success_markers(self):
        issue = 3
        root = 100
        sha = "a" * 40
        run = 100
        parts = synthesis.BATCH_PARTS[issue]
        manifest = "\n".join("- docs/gigachat/adr006/source/" + p for p in parts)
        body = (
            "## GigaChat: результат инженерного анализа\n"
            "**Режим:** contract_review\n"
            "**Commit:** " + sha + "\n"
            "### Переданные файлы\n" + manifest
            + "\n### Запрошенные, но не найденные файлы\n- Нет\n"
            + "<!-- nagaplas-contract-stage-success:3:100:100 -->\n"
            + "<!-- nagaplas-contract-batch-report:3:100:100:" + sha + " -->"
        )
        comments = [{"id": 1, "user": {"login": "github-actions[bot]"}, "body": body}]
        result = synthesis.extract_batch_report(issue, comments, root)
        self.assertEqual(issue, result["issue"])
        self.assertEqual(run, result["run_id"])
        self.assertEqual(sha, result["source_sha"])

    def test_extract_batch_report_rejects_wrong_root_or_missing_stage_marker(self):
        issue = 5
        sha = "b" * 40
        parts = synthesis.BATCH_PARTS[issue]
        manifest = "\n".join("- " + p for p in parts)
        body = (
            "## GigaChat: результат инженерного анализа\n"
            "**Режим:** contract_review\n**Commit:** " + sha + "\n"
            "### Переданные файлы\n" + manifest
            + "\n### Запрошенные, но не найденные файлы\n"
            + "<!-- nagaplas-contract-batch-report:5:100:101:" + sha + " -->"
        )
        comments = [{"id": 2, "user": {"login": "github-actions[bot]"}, "body": body}]
        with self.assertRaisesRegex(ValueError, "ровно один"):
            synthesis.extract_batch_report(issue, comments, 100)

    def test_validate_batch_reports_requires_all_five_and_one_source_commit(self):
        reports = [
            {
                "issue": n,
                "source_sha": "c" * 40,
                "body": " ".join(synthesis.BATCH_PARTS[n]) + " PART-001.md:1-1",
            }
            for n in (3, 5, 6, 7, 8)
        ]
        sha, citations = synthesis.validate_batch_reports(reports)
        self.assertEqual("c" * 40, sha)
        self.assertIn("PART-001.md:1-1", citations)
        with self.assertRaisesRegex(ValueError, "разным"):
            changed = [dict(x) for x in reports]
            changed[-1]["source_sha"] = "d" * 40
            synthesis.validate_batch_reports(changed)

    def test_validate_batch_reports_rejects_missing_stage_or_wrong_order(self):
        with self.assertRaisesRegex(ValueError, "ровно пять"):
            synthesis.validate_batch_reports([])
        with self.assertRaisesRegex(ValueError, "порядок"):
            synthesis.validate_batch_reports([
                {
                    "issue": n,
                    "source_sha": "c" * 40,
                    "body": " ".join(synthesis.BATCH_PARTS[n]) + " PART-001.md:1-1",
                }
                for n in (5, 3, 6, 7, 8)
            ])


class ContractSynthesisOutputTests(unittest.TestCase):
    def valid_report(self):
        sections = [
            "## " + heading for heading in synthesis.REQUIRED_HEADINGS
        ]
        requirements = " ".join(f"R-{n:02d}" for n in range(7, 30))
        parts = " ".join(f"PART-{n:03d}.md" for n in range(1, 20))
        return (
            "\n".join(sections) + "\n" + requirements + "\n" + parts
            + "\nPART-001.md:1-1\nNOT EXECUTED\nImplementation Gate: NOT AUTHORIZED"
            + "\nINCOMPLETE / BLOCKED"
        )

    def test_output_gate_accepts_complete_structure_and_known_citations(self):
        answer = self.valid_report()
        self.assertEqual([], synthesis.synthesis_output_issues(
            answer, {"PART-001.md:1-1"}
        ))

    def test_output_gate_rejects_missing_requirements_parts_and_unsupported_citations(self):
        answer = self.valid_report().replace("R-17 ", "").replace(
            "PART-010.md ", ""
        ).replace("PART-001.md:1-1", "PART-001.md:2-2")
        issues = synthesis.synthesis_output_issues(answer, {"PART-001.md:1-1"})
        self.assertTrue(any("R-17" in item for item in issues))
        self.assertTrue(any("PART-010.md" in item for item in issues))
        self.assertTrue(any("ссылки" in item for item in issues))

    def test_output_gate_rejects_reordered_deliverables(self):
        answer = self.valid_report()
        first = "## " + synthesis.REQUIRED_HEADINGS[0]
        second = "## " + synthesis.REQUIRED_HEADINGS[1]
        answer = answer.replace(first, "## TEMP", 1).replace(second, first, 1).replace("## TEMP", second, 1)
        issues = synthesis.synthesis_output_issues(answer, {"PART-001.md:1-1"})
        self.assertTrue(any("нормативном порядке" in item for item in issues))

    def test_output_gate_rejects_implementation_authorization(self):
        answer = self.valid_report() + "\nIMPLEMENTATION AUTHORIZED"
        issues = synthesis.synthesis_output_issues(answer, {"PART-001.md:1-1"})
        self.assertTrue(any("IMPLEMENTATION AUTHORIZED" in item for item in issues))


    def test_output_gate_allows_explicit_non_authorization_statement(self):
        answer = self.valid_report() + "\nImplementation Gate: NOT AUTHORIZED. IMPLEMENTATION AUTHORIZED is not granted."
        self.assertEqual([], synthesis.synthesis_output_issues(
            answer, {"PART-001.md:1-1"}
        ))


if __name__ == "__main__":
    unittest.main()
