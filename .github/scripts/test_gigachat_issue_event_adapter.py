import unittest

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


if __name__ == "__main__":
    unittest.main()
