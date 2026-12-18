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
BRANCH = "engineering/ncves-supreme-remediation-20261218"
BODY = """GIGACHAT_MODE: implementation_review

SOURCE_REPOSITORY: 2nw8m4zf5y-jpg/NAGAPLAS-EAX

branch: engineering/ncves-supreme-remediation-20261218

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

    def test_rejects_wrong_analysis_mode(self):
        issue = issue_payload(body=BODY.replace("implementation_review", "contract_review"))
        with self.assertRaises(ValueError):
            build_issue_event(issue, REPOSITORY, OWNER, BRANCH)

    def test_rejects_missing_file_list(self):
        issue = issue_payload(body=BODY.replace("## Files to analyze\n- ncves/roadmap-rev03/functional_runner.py\n- ncves/roadmap-rev03/test_functional_runner.py\n", ""))
        with self.assertRaises(ValueError):
            build_issue_event(issue, REPOSITORY, OWNER, BRANCH)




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

if __name__ == "__main__":
    unittest.main()
