"""Read-only GitHub Git-object resolver for exact repository/commit/path pins.

Research tooling only. The caller must supply a credential with read access to
the target repository. No branch or tag is used to resolve content.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
from collections.abc import Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


_REPOSITORY_RE = re.compile(r"^https://github\\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$")
_COMMIT_RE = re.compile(r"^[a-f0-9]{40}$")


class GitHubExactPinResolutionError(RuntimeError):
    """Raised when an exact GitHub repository/commit/path pin cannot be verified."""


class GitHubExactPinResolver:
    def __init__(
        self,
        token: str | None = None,
        *,
        api_base_url: str = "https://api.github.com",
        opener: Callable[..., object] = urlopen,
        timeout: float = 20.0,
    ) -> None:
        self._token = token or os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        self._api_base_url = api_base_url.rstrip("/")
        if not self._api_base_url.startswith("https://"):
            raise ValueError("GITHUB_API_BASE_URL_MUST_USE_HTTPS")
        self._opener = opener
        self._timeout = timeout
        self._json_cache: dict[str, dict] = {}

    @staticmethod
    def _git_blob_sha1(raw: bytes) -> str:
        header = b"blob " + str(len(raw)).encode("ascii") + b"\x00"
        return hashlib.sha1(header + raw).hexdigest()

    @staticmethod
    def _validate_pin(repository_url: str, commit_sha: str, path: str) -> tuple[str, str]:
        match = _REPOSITORY_RE.fullmatch(repository_url) if isinstance(repository_url, str) else None
        if not match:
            raise ValueError("GITHUB_REPOSITORY_URL_INVALID")
        if not isinstance(commit_sha, str) or not _COMMIT_RE.fullmatch(commit_sha):
            raise ValueError("GITHUB_COMMIT_MUST_BE_FULL_SHA")
        if (
            not isinstance(path, str) or not path or path.startswith("/") or "\\" in path
            or any(part in {"", ".", ".."} for part in path.split("/"))
        ):
            raise ValueError("GITHUB_REPOSITORY_PATH_INVALID")
        return match.group(1), match.group(2)

    def _get_json(self, url: str) -> dict:
        if url in self._json_cache:
            return self._json_cache[url]
        if not self._token:
            raise GitHubExactPinResolutionError("GITHUB_READ_TOKEN_REQUIRED")
        request = Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {self._token}",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "NAGAPLAS-NCGS-ExactPinResolver/1.0",
            },
            method="GET",
        )
        try:
            response = self._opener(request, timeout=self._timeout)
            with response as opened:
                raw = opened.read()
        except HTTPError as exc:
            raise GitHubExactPinResolutionError(f"GITHUB_API_HTTP_ERROR:{exc.code}") from None
        except URLError:
            raise GitHubExactPinResolutionError("GITHUB_API_TRANSPORT_ERROR") from None
        except Exception as exc:
            raise GitHubExactPinResolutionError(
                f"GITHUB_API_RESPONSE_ERROR:{type(exc).__name__}"
            ) from None
        try:
            value = json.loads(raw.decode("utf-8", errors="strict"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise GitHubExactPinResolutionError("GITHUB_API_JSON_INVALID") from None
        if not isinstance(value, dict):
            raise GitHubExactPinResolutionError("GITHUB_API_OBJECT_REQUIRED")
        self._json_cache[url] = value
        return value

    def __call__(self, repository_url: str, full_commit_sha: str, path: str) -> bytes | None:
        owner, repository = self._validate_pin(repository_url, full_commit_sha, path)
        prefix = f"{self._api_base_url}/repos/{owner}/{repository}/git"
        commit = self._get_json(f"{prefix}/commits/{full_commit_sha}")
        tree = commit.get("tree")
        if not isinstance(tree, dict) or not isinstance(tree.get("sha"), str):
            raise GitHubExactPinResolutionError("GITHUB_COMMIT_TREE_REFERENCE_INVALID")
        tree_sha = tree["sha"]
        components = path.split("/")
        blob_sha = None

        for index, component in enumerate(components):
            tree_object = self._get_json(f"{prefix}/trees/{tree_sha}")
            if tree_object.get("truncated") is True:
                raise GitHubExactPinResolutionError("GITHUB_TREE_RESPONSE_TRUNCATED")
            entries = tree_object.get("tree")
            if not isinstance(entries, list):
                raise GitHubExactPinResolutionError("GITHUB_TREE_ENTRIES_INVALID")
            matches = [entry for entry in entries if isinstance(entry, dict) and entry.get("path") == component]
            if len(matches) != 1:
                return None
            entry = matches[0]
            if index < len(components) - 1:
                if entry.get("type") != "tree" or not isinstance(entry.get("sha"), str):
                    return None
                tree_sha = entry["sha"]
            else:
                if entry.get("type") != "blob" or not isinstance(entry.get("sha"), str):
                    return None
                blob_sha = entry["sha"]

        if blob_sha is None:
            return None
        blob = self._get_json(f"{prefix}/blobs/{blob_sha}")
        if blob.get("sha") != blob_sha or blob.get("encoding") != "base64":
            raise GitHubExactPinResolutionError("GITHUB_BLOB_IDENTITY_OR_ENCODING_INVALID")
        encoded = blob.get("content")
        if not isinstance(encoded, str):
            raise GitHubExactPinResolutionError("GITHUB_BLOB_CONTENT_MISSING")
        try:
            raw = base64.b64decode("".join(encoded.split()), validate=True)
        except (ValueError, base64.binascii.Error):
            raise GitHubExactPinResolutionError("GITHUB_BLOB_BASE64_INVALID") from None
        if blob.get("size") != len(raw):
            raise GitHubExactPinResolutionError("GITHUB_BLOB_SIZE_MISMATCH")
        if self._git_blob_sha1(raw) != blob_sha:
            raise GitHubExactPinResolutionError("GITHUB_BLOB_SHA1_MISMATCH")
        return raw
