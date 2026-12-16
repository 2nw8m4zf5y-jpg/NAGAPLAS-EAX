"""GitHub Actions-backed actor identity and role verification.

Role strings in registry JSON are claims only. This resolver checks the referenced
workflow run against GitHub's authenticated REST API. Auditor identities remain
blocked until an owner-approved, independently controlled identity mapping exists.
"""
from __future__ import annotations
import json
import urllib.request


class GitHubActionsAuthorityResolver:
    def __init__(self, repository: str, token: str, *, api_url: str = "https://api.github.com"):
        self.repository, self.token = repository, token
        self.api_url = api_url.rstrip("/")
        self._repo_metadata = None

    def _get(self, path: str):
        request = urllib.request.Request(
            self.api_url + path,
            headers={"Accept":"application/vnd.github+json","Authorization":f"Bearer {self.token}",
                     "X-GitHub-Api-Version":"2022-11-28","User-Agent":"NCVES-authority-verifier"},
        )
        with urllib.request.urlopen(request, timeout=8) as response:
            return json.loads(response.read().decode("utf-8"))

    def __call__(self, actor: str, identity: dict, record: dict, event: dict) -> bool:
        if not isinstance(identity, dict) or identity.get("provider") != "GITHUB_ACTIONS":
            return False
        if identity.get("repository") != self.repository or actor == "AUDITOR":
            return False
        run_id = identity.get("run_id")
        if not isinstance(run_id, int) or run_id < 1:
            return False
        run = self._get(f"/repos/{self.repository}/actions/runs/{run_id}")
        actual_actor = run.get("actor") or {}
        actual_path = (run.get("path") or "").split("@", 1)[0]
        if (
            run.get("id") != run_id
            or run.get("run_attempt") != identity.get("run_attempt")
            or run.get("repository", {}).get("full_name") != self.repository
            or actual_actor.get("login") != identity.get("actor_login")
            or str(actual_actor.get("id")) != str(identity.get("actor_id"))
            or run.get("head_sha") != identity.get("head_sha")
            or actual_path != identity.get("workflow_path")
            or run.get("event") != identity.get("event_name")
        ):
            return False
        if actor == "OWNER":
            if self._repo_metadata is None:
                self._repo_metadata = self._get(f"/repos/{self.repository}")
            owner_id = (self._repo_metadata.get("owner") or {}).get("id")
            return owner_id is not None and str(owner_id) == str(actual_actor.get("id"))
        if actor == "ENGINEERING":
            return run.get("event") == "push" and str(run.get("head_branch", "")).startswith(("research/", "feature/"))
        if actor == "VERIFICATION":
            return actual_path == ".github/workflows/ncves-bootstrap.yml" and run.get("status") == "completed" and run.get("conclusion") == "success"
        return False
