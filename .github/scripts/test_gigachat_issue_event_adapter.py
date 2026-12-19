import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import gigachat_issue_runner as runner
from gigachat_issue_event_adapter import build_issue_event, issue_number_from_commit_message


OWNER = "2nw8m4zf5y-jpg"
REPOSITORY = OWNER + "/NAGAPLAS-EAX"
BRANCH = "engineering/ncves-ph00-runner-fix-20261219"
BODY = """GIGACHAT_MODE: implementation_review

SOURCE_REPOSITORY: 2nw8m4zf5y-jpg/NAGAPLAS-EAX

branch: engineering/ncves-ph00-runner-fix-20261219

## Files to analyze
- ncves/roadmap-rev03/functional_runner.py
- ncves/roadmap-rev03/test_functional_runner.py

/gigachat analyze
"""


def issue_payload(**overrides):
    payload = {
        "number": 164,
        "state": "open",
        "title": "NCVES GigaChat audit",
        "body": BODY,
        "user": {"login": OWNER},
    }
    payload.update(overrides)
    return payload


class IssueNumberMarkerTests(unittest.TestCase):
    def test_extracts_one_positive_issue_number(self):
        self.assertEqual(164, issue_number_from_commit_message("NCVES audit [GIGACHAT-AUDIT #164]"))

    def test_rejects_missing_marker(self):
        with self.assertRaises(ValueError):
            issue_number_from_commit_message("NCVES audit")

    def test_rejects_multiple_markers(self):
        with self.assertRaises(ValueError):
            issue_number_from_commit_message("[GIGACHAT-AUDIT #164] [GIGACHAT-AUDIT #165]")


class OwnerIssueEventTests(unittest.TestCase):
    def test_builds_event_from_owner_issue(self):
        event = build_issue_event(issue_payload(), REPOSITORY, OWNER, BRANCH)
        self.assertEqual("opened", event["action"])
        self.assertEqual(164, event["issue"]["number"])
        self.assertEqual(OWNER, event["sender"]["login"])

    def test_rejects_non_owner_push_actor(self):
        with self.assertRaises(ValueError):
            build_issue_event(issue_payload(), REPOSITORY, "contributor", BRANCH)

    def test_rejects_non_owner_issue_author(self):
        issue = issue_payload(user={"login": "contributor"})
        with self.assertRaises(ValueError):
            build_issue_event(issue, REPOSITORY, OWNER, BRANCH)

    def test_rejects_pull_request_payload(self):
        issue = issue_payload(pull_request={"url": "https://api.github.com/repos/example/pulls/1"})
        with self.assertRaises(ValueError):
            build_issue_event(issue, REPOSITORY, OWNER, BRANCH)

    def test_rejects_closed_issue(self):
        with self.assertRaises(ValueError):
            build_issue_event(issue_payload(state="closed"), REPOSITORY, OWNER, BRANCH)

    def test_rejects_missing_standalone_command(self):
        issue = issue_payload(body=BODY.replace("/gigachat analyze", "please analyze"))
        with self.assertRaises(ValueError):
            build_issue_event(issue, REPOSITORY, OWNER, BRANCH)

    def test_rejects_wrong_source_repository(self):
        issue = issue_payload(body=BODY.replace(REPOSITORY, "2nw8m4zf5y-jpg/Bimob"))
        with self.assertRaises(ValueError):
            build_issue_event(issue, REPOSITORY, OWNER, BRANCH)

    def test_rejects_wrong_branch(self):
        issue = issue_payload(body=BODY.replace(BRANCH, "main"))
        with self.assertRaises(ValueError):
            build_issue_event(issue, REPOSITORY, OWNER, BRANCH)

    def test_accepts_contract_review_mode_for_owner_issue(self):
        issue = issue_payload(body=BODY.replace("implementation_review", "contract_review"))
        event = build_issue_event(issue, REPOSITORY, OWNER, BRANCH)
        self.assertEqual("contract_review", runner.requested_mode(event["issue"]["body"]))

    def test_accepts_locator_semantic_review_mode_for_owner_issue(self):
        issue = issue_payload(body=BODY.replace("implementation_review", "locator_semantic_review"))
        event = build_issue_event(issue, REPOSITORY, OWNER, BRANCH)
        self.assertEqual("locator_semantic_review", runner.requested_mode(event["issue"]["body"]))

    def test_rejects_unsupported_analysis_mode(self):
        issue = issue_payload(body=BODY.replace("implementation_review", "unsupported_review"))
        with self.assertRaises(ValueError):
            build_issue_event(issue, REPOSITORY, OWNER, BRANCH)

    def test_rejects_missing_file_list(self):
        issue = issue_payload(body=BODY.replace("## Files to analyze\n- ncves/roadmap-rev03/functional_runner.py\n- ncves/roadmap-rev03/test_functional_runner.py\n", ""))
        with self.assertRaises(ValueError):
            build_issue_event(issue, REPOSITORY, OWNER, BRANCH)




class AllowedSourcePathTests(unittest.TestCase):
    def test_allows_python_sources_required_for_ncves_audit(self):
        self.assertTrue(runner.allowed("ncves/roadmap-rev03/functional_runner.py"))
        self.assertTrue(runner.allowed("ncves/roadmap-rev03/test_remaining_adapters.py"))
        self.assertTrue(runner.allowed(".github/scripts/gigachat_issue_runner.py"))

    def test_still_rejects_unsafe_paths(self):
        self.assertFalse(runner.allowed("../outside.py"))
        self.assertFalse(runner.allowed("secrets/credentials.py"))
        self.assertFalse(runner.allowed("ncves/roadmap-rev03/private_key.py"))


class RunnerEventOverrideTests(unittest.TestCase):
    def test_explicit_event_name_overrides_push_event_without_mutating_github_variable(self):
        with patch.dict(os.environ, {
            "GITHUB_EVENT_NAME": "push",
            "NAGAPLAS_GIGACHAT_EVENT_NAME": "issues",
        }, clear=True):
            self.assertEqual("issues", runner.effective_event_name())
            self.assertEqual("push", os.environ["GITHUB_EVENT_NAME"])

    def test_event_name_falls_back_to_github_default(self):
        with patch.dict(os.environ, {"GITHUB_EVENT_NAME": "push"}, clear=True):
            self.assertEqual("push", runner.effective_event_name())

    def test_event_data_prefers_validated_issue_envelope_path(self):
        with tempfile.TemporaryDirectory() as directory:
            push_path = Path(directory) / "push.json"
            issue_path = Path(directory) / "issue.json"
            push_path.write_text(json.dumps({"kind": "push"}), encoding="utf-8")
            issue_path.write_text(json.dumps({"kind": "issues"}), encoding="utf-8")
            with patch.dict(os.environ, {
                "GITHUB_EVENT_PATH": str(push_path),
                "NAGAPLAS_GIGACHAT_EVENT_PATH": str(issue_path),
            }, clear=True):
                self.assertEqual({"kind": "issues"}, runner.event_data())

    def test_event_data_falls_back_to_github_default_path(self):
        with tempfile.TemporaryDirectory() as directory:
            push_path = Path(directory) / "push.json"
            push_path.write_text(json.dumps({"kind": "push"}), encoding="utf-8")
            with patch.dict(os.environ, {"GITHUB_EVENT_PATH": str(push_path)}, clear=True):
                self.assertEqual({"kind": "push"}, runner.event_data())


class ImplementationReviewQualityGateTests(unittest.TestCase):
    def setUp(self):
        self.files = [(
            "ncves/roadmap-rev03/functional_runner.py",
            "0001 | def run():\n0002 |     return True\n0003 | # final line\n",
        )]

    def test_valid_exact_source_citation_is_accepted(self):
        answer = "Finding F-01. Evidence: ncves/roadmap-rev03/functional_runner.py:1-2"
        self.assertEqual([], runner.implementation_review_quality_issues(answer, "stop", self.files))

    def test_truncated_generation_is_rejected_even_with_valid_citation(self):
        answer = "Finding F-01. Evidence: ncves/roadmap-rev03/functional_runner.py:1-2"
        issues = runner.implementation_review_quality_issues(answer, "length", self.files)
        self.assertTrue(any("GENERATION_INCOMPLETE" in issue for issue in issues))

    def test_missing_citations_are_rejected(self):
        self.assertIn(
            "NO_EXACT_SOURCE_CITATIONS",
            runner.implementation_review_quality_issues("A defect exists.", "stop", self.files),
        )

    def test_explicit_no_findings_marker_without_per_file_citations_is_rejected(self):
        issues = runner.implementation_review_quality_issues("NO FINDINGS", "stop", self.files)
        self.assertIn("NO_EXACT_SOURCE_CITATIONS", issues)
        self.assertIn(
            "IMPLEMENTATION_REVIEW_FILE_COVERAGE_MISSING:ncves/roadmap-rev03/functional_runner.py",
            issues,
        )

    def test_citation_to_untransmitted_file_is_rejected(self):
        issues = runner.implementation_review_quality_issues("Evidence: other.py:1-1", "stop", self.files)
        self.assertTrue(any("CITATION_FILE_NOT_TRANSMITTED" in issue for issue in issues))

    def test_citation_beyond_transmitted_range_is_rejected(self):
        issues = runner.implementation_review_quality_issues(
            "Evidence: ncves/roadmap-rev03/functional_runner.py:1-4", "stop", self.files
        )
        self.assertTrue(any("CITATION_RANGE_OUTSIDE_TRANSMITTED_LINES" in issue for issue in issues))

    def test_reversed_and_overwide_ranges_are_rejected(self):
        reversed_issues = runner.implementation_review_quality_issues(
            "Evidence: ncves/roadmap-rev03/functional_runner.py:3-1", "stop", self.files
        )
        broad_issues = runner.implementation_review_quality_issues(
            "Evidence: ncves/roadmap-rev03/functional_runner.py:1-41", "stop",
            [("ncves/roadmap-rev03/functional_runner.py", "\n".join(f"{i:04d} | line" for i in range(1, 42)))]
        )
        self.assertTrue(any("CITATION_RANGE_INVALID" in issue for issue in reversed_issues))
        self.assertTrue(any("CITATION_RANGE_TOO_BROAD" in issue for issue in broad_issues))

    def test_truncated_partial_last_line_is_not_citable(self):
        files = [(
            "ncves/roadmap-rev03/functional_runner.py",
            "0001 | complete line\n0002 | partial line\n[FILE TRUNCATED: per-file limit]",
        )]
        issues = runner.implementation_review_quality_issues(
            "Evidence: ncves/roadmap-rev03/functional_runner.py:2-2", "stop", files
        )
        self.assertTrue(any("CITATION_RANGE_OUTSIDE_TRANSMITTED_LINES" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()
