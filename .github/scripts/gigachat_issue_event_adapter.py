#!/usr/bin/env python3
"""Create a validated event envelope from an owner-authored GigaChat Issue."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

from gigachat_issue_runner import (
    MAX_FILES,
    allowed,
    has_explicit_command,
    requested_mode,
    requested_paths,
    target_ref,
    target_repository,
)

API = "https://api.github.com"
MARKER = re.compile(r"\[GIGACHAT-AUDIT\s+#([1-9][0-9]*)\]")


def issue_number_from_commit_message(message: str) -> int:
    matches = MARKER.findall(message or "")
    if len(matches) != 1:
        raise ValueError("commit message must contain exactly one [GIGACHAT-AUDIT #N] marker")
    return int(matches[0])


def build_issue_event(issue: dict, repository: str, actor: str, expected_branch: str) -> dict:
    owner = (repository or "").split("/", 1)[0]
    if not owner:
        raise ValueError("GITHUB_REPOSITORY is invalid")
    if (actor or "").casefold() != owner.casefold():
        raise ValueError("fallback trigger actor is not the repository owner")
    if not isinstance(issue, dict) or not isinstance(issue.get("number"), int) or issue["number"] <= 0:
        raise ValueError("GitHub issue payload has no valid issue number")
    if issue.get("pull_request"):
        raise ValueError("pull requests are not valid GigaChat issue triggers")
    if issue.get("state") != "open":
        raise ValueError("GigaChat audit issue must remain open")
    user = issue.get("user") or {}
    issue_author = user.get("login") if isinstance(user, dict) else None
    if not isinstance(issue_author, str) or issue_author.casefold() != owner.casefold():
        raise ValueError("GigaChat audit issue was not authored by the repository owner")

    body = issue.get("body") or ""
    if not has_explicit_command(body):
        raise ValueError("issue body does not contain a standalone /gigachat analyze command")
    if target_repository(body) != repository:
        raise ValueError("issue SOURCE_REPOSITORY must equal the authenticated EAX repository")
    if target_ref(body) != expected_branch:
        raise ValueError("issue branch must equal the exact branch that triggered this fallback")
    # requested_mode validates the explicit allowlist (implementation_review or contract_review).
    # Contract reviews remain read-only and require the same owner, branch and explicit file-list checks.
    requested_mode(body)

    paths = requested_paths(body)
    if not paths or len(paths) > MAX_FILES:
        raise ValueError("issue must contain an explicit file list within the runner limit")
    unsafe = [path for path in paths if not allowed(path)]
    if unsafe:
        raise ValueError("issue file list contains paths excluded by the GigaChat runner")

    return {
        "action": "opened",
        "issue": issue,
        "sender": {"login": issue_author},
    }


def fetch_issue(repository: str, issue_number: int, token: str) -> dict:
    if not token:
        raise ValueError("GITHUB_TOKEN is unavailable")
    request = Request(
        f"{API}/repos/{repository}/issues/{issue_number}",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "NAGAPLAS-GigaChat-Fallback/1.0",
        },
        method="GET",
    )
    with urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("number") != issue_number:
        raise ValueError("GitHub returned a different issue number")
    return payload


def main() -> None:
    repository = os.environ["GITHUB_REPOSITORY"]
    actor = os.environ["GITHUB_ACTOR"]
    branch = os.environ["GITHUB_REF_NAME"]
    message = os.environ["NAGAPLAS_GIGACHAT_HEAD_COMMIT_MESSAGE"]
    token = os.environ["GITHUB_TOKEN"]
    issue_number = issue_number_from_commit_message(message)
    issue = fetch_issue(repository, issue_number, token)
    event = build_issue_event(issue, repository, actor, branch)

    output_path = Path(os.environ["RUNNER_TEMP"]) / "gigachat-issue-event.json"
    output_path.write_text(json.dumps(event, ensure_ascii=False), encoding="utf-8")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        output.write(f"event_path={output_path}\n")
        output.write(f"issue_number={issue_number}\n")
    print(
        "GIGACHAT_EVENT_ADAPTER=VERIFIED; "
        f"issue={issue_number}; branch={branch}; requested_files={len(requested_paths(issue.get('body') or ''))}"
    )


if __name__ == "__main__":
    main()
