import base64
import hashlib
import json
import os
import unittest
from urllib.error import HTTPError
from unittest.mock import patch

from ncgs_baseline_manifest import verify_baseline_provenance_artifacts
from ncgs_github_exact_pin_resolver import GitHubExactPinResolutionError, GitHubExactPinResolver


def git_blob_sha1(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\x00" + raw).hexdigest()


class FakeResponse:
    def __init__(self, raw):
        self.raw = raw
    def __enter__(self):
        return self
    def __exit__(self, *_):
        return False
    def read(self):
        return self.raw


class GitHubExactPinResolverUnitTests(unittest.TestCase):
    def setUp(self):
        self.raw = b"exact pinned test artifact\n"
        self.blob_sha = git_blob_sha1(self.raw)
        self.urls = {
            "https://api.github.test/repos/owner/repo/git/commits/" + "a"*40:
                {"tree": {"sha": "root-tree"}},
            "https://api.github.test/repos/owner/repo/git/trees/root-tree":
                {"truncated": False, "tree": [{"path": "docs", "type": "tree", "sha": "docs-tree"}]},
            "https://api.github.test/repos/owner/repo/git/trees/docs-tree":
                {"truncated": False, "tree": [{"path": "artifact.txt", "type": "blob", "sha": self.blob_sha}]},
            "https://api.github.test/repos/owner/repo/git/blobs/" + self.blob_sha:
                {"sha": self.blob_sha, "encoding": "base64", "size": len(self.raw),
                 "content": base64.b64encode(self.raw).decode("ascii")},
        }
        self.calls = []
        def opener(request, timeout=20):
            self.calls.append((request.full_url, request.headers, timeout))
            payload = self.urls.get(request.full_url)
            if payload is None:
                raise AssertionError("Unexpected URL " + request.full_url)
            return FakeResponse(json.dumps(payload).encode("utf-8"))
        self.opener = opener
        self.resolver = GitHubExactPinResolver("test-token", api_base_url="https://api.github.test", opener=opener)

    def test_exact_commit_path_resolves_bytes_and_verifies_git_blob_sha(self):
        raw = self.resolver("https://github.com/owner/repo", "a"*40, "docs/artifact.txt")
        self.assertEqual(raw, self.raw)
        self.assertEqual(git_blob_sha1(raw), self.blob_sha)
        self.assertTrue(all(call[1].get("Authorization") == "Bearer test-token" for call in self.calls))

    def test_same_resolver_caches_git_objects_without_changing_pin(self):
        self.resolver("https://github.com/owner/repo", "a"*40, "docs/artifact.txt")
        first_count = len(self.calls)
        self.resolver("https://github.com/owner/repo", "a"*40, "docs/artifact.txt")
        self.assertEqual(len(self.calls), first_count)

    def test_missing_path_returns_none(self):
        self.urls["https://api.github.test/repos/owner/repo/git/trees/docs-tree"]["tree"] = []
        self.assertIsNone(self.resolver("https://github.com/owner/repo", "a"*40, "docs/missing.txt"))

    def test_invalid_repository_url_rejected_before_network(self):
        with self.assertRaisesRegex(ValueError, "GITHUB_REPOSITORY_URL_INVALID"):
            self.resolver("https://github.com/owner/repo?ref=main", "a"*40, "docs/artifact.txt")
        self.assertEqual(self.calls, [])

    def test_short_commit_sha_rejected_before_network(self):
        with self.assertRaisesRegex(ValueError, "GITHUB_COMMIT_MUST_BE_FULL_SHA"):
            self.resolver("https://github.com/owner/repo", "abc123", "docs/artifact.txt")
        self.assertEqual(self.calls, [])

    def test_traversal_path_rejected_before_network(self):
        with self.assertRaisesRegex(ValueError, "GITHUB_REPOSITORY_PATH_INVALID"):
            self.resolver("https://github.com/owner/repo", "a"*40, "docs/../secret")
        self.assertEqual(self.calls, [])

    def test_truncated_tree_fails_closed(self):
        self.urls["https://api.github.test/repos/owner/repo/git/trees/root-tree"]["truncated"] = True
        with self.assertRaisesRegex(GitHubExactPinResolutionError, "GITHUB_TREE_RESPONSE_TRUNCATED"):
            self.resolver("https://github.com/owner/repo", "a"*40, "docs/artifact.txt")

    def test_blob_content_sha_mismatch_fails_closed(self):
        self.urls["https://api.github.test/repos/owner/repo/git/blobs/" + self.blob_sha]["content"] = base64.b64encode(b"tampered").decode("ascii")
        with self.assertRaisesRegex(GitHubExactPinResolutionError, "GITHUB_BLOB_SIZE_MISMATCH|GITHUB_BLOB_SHA1_MISMATCH"):
            self.resolver("https://github.com/owner/repo", "a"*40, "docs/artifact.txt")

    def test_missing_token_fails_closed(self):
        with patch.dict(os.environ, {"GH_TOKEN": "", "GITHUB_TOKEN": ""}):
            resolver = GitHubExactPinResolver(None, api_base_url="https://api.github.test", opener=self.opener)
            with self.assertRaisesRegex(GitHubExactPinResolutionError, "GITHUB_READ_TOKEN_REQUIRED"):
                resolver("https://github.com/owner/repo", "a"*40, "docs/artifact.txt")


class GitHubExactPinResolverLiveTests(unittest.TestCase):
    @unittest.skipUnless(os.getenv("NCGS_LIVE_GITHUB_RESOLVER") == "1" and
                         (os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")),
                         "live GitHub resolver requires read-only workflow token")
    def test_live_exact_pin_resolves_real_eax_source_and_evidence(self):
        repo = "https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX"
        commit = "cbcfe9a1ea94942fda8f8e05c5c9301403479b14"
        resolver = GitHubExactPinResolver()
        evidence_path = "docs/ncgs/reports/NCGS_HRA_026_BASELINE_PROVENANCE_EXACT_PIN_RESOLVER.md"
        evidence = resolver(repo, commit, evidence_path)
        self.assertIsInstance(evidence, bytes)
        self.assertGreater(len(evidence), 0)
        provenance = {
            "repository": repo,
            "commit_sha": commit,
            "source_artifact_identities": [{
                "repository": repo, "commit_sha": commit,
                "path": ".github/scripts/ncgs_baseline_manifest.py",
                "blob_sha": "eb5e96f130b6ffb893234d6fc100474d92ebc93f",
            }],
            "approved_exceptions": [],
            "conflicts": [],
            "test_evidence_baseline": [{
                "ref": "NCGS-E-117-HRA-026",
                "repository": repo, "commit_sha": commit,
                "path": evidence_path,
                "sha256": hashlib.sha256(evidence).hexdigest(),
            }],
        }
        self.assertEqual(verify_baseline_provenance_artifacts(provenance, resolver), ())


if __name__ == "__main__":
    unittest.main()
