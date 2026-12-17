"""Actual-byte SHA-256 verification against trusted GitHub artifact metadata."""
from __future__ import annotations
import hashlib
import json
import re
import urllib.request
from urllib.parse import urlsplit, quote
from pathlib import Path
from typing import Any


class _GitHubSafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Never forward GitHub bearer credentials to a different host."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        redirected=super().redirect_request(req,fp,code,msg,headers,newurl)
        if redirected and urlsplit(req.full_url).netloc != urlsplit(newurl).netloc:
            redirected.remove_header("Authorization")
            redirected.remove_header("X-GitHub-Api-Version")
        return redirected


def verify_artifact_bytes(artifact_bytes: bytes | None, trusted_expected_sha256: str | None, *,
                          source_revision: str | None = None,
                          expected_source_revision: str | None = None) -> dict[str, Any]:
    """Compare bytes with a supplied digest; this alone is NOT an authenticated verification."""
    if artifact_bytes is None:
        return {"status":"NOT_VERIFIED","reason":"ARTIFACT_BYTES_UNAVAILABLE","actual_sha256":None}
    if not isinstance(artifact_bytes,bytes):
        return {"status":"NOT_VERIFIED","reason":"ARTIFACT_BYTES_MUST_BE_BYTES","actual_sha256":None}
    if not isinstance(trusted_expected_sha256,str) or not re.fullmatch(r"[0-9a-f]{64}",trusted_expected_sha256):
        return {"status":"NOT_VERIFIED","reason":"EXPECTED_SHA256_UNAVAILABLE_OR_INVALID","actual_sha256":None}
    actual=hashlib.sha256(artifact_bytes).hexdigest()
    if expected_source_revision is not None and source_revision != expected_source_revision:
        return {"status":"NOT_VERIFIED","reason":"SOURCE_REVISION_MISMATCH","actual_sha256":actual}
    if actual != trusted_expected_sha256:
        return {"status":"FAILED","reason":"ARTIFACT_SHA256_MISMATCH","actual_sha256":actual}
    return {"status":"MATCHED_INPUT_DIGEST","reason":"BYTES_MATCH_SUPPLIED_DIGEST_BUT_DIGEST_SOURCE_IS_NOT_AUTHENTICATED","actual_sha256":actual}


def read_artifact_bytes(path: str | Path) -> bytes:
    return Path(path).read_bytes()


class GitHubArtifactBytesResolver:
    """Verify an Actions artifact archive against GitHub's authenticated run/artifact API."""
    def __init__(self,repository: str,token: str,*,api_url: str="https://api.github.com"):
        self.repository,self.token=repository,token
        self.api_url=api_url.rstrip("/")

    def _request(self,url: str):
        request=urllib.request.Request(url,headers={
            "Accept":"application/vnd.github+json","Authorization":f"Bearer {self.token}",
            "X-GitHub-Api-Version":"2022-11-28","User-Agent":"NCVES-artifact-verifier"})
        opener=urllib.request.build_opener(_GitHubSafeRedirectHandler())
        with opener.open(request,timeout=15) as response:
            return response.read()

    def _get_json(self,path: str):
        return json.loads(self._request(self.api_url+path).decode("utf-8"))

    def _get_bytes(self,url: str):
        return self._request(url)

    def verify(self,run_id: int,run_attempt: int,artifact_name: str,expected_source_sha: str,
               expected_workflow_identity: str,expected_digest: str|None=None,expected_size: int|None=None) -> dict[str,Any]:
        try:
            run=self._get_json(f"/repos/{self.repository}/actions/runs/{run_id}")
            workflow_path=(run.get("path") or "").split("@",1)[0]
            workflow_ids={run.get("name"),workflow_path,str(run.get("workflow_id"))}
            if (not expected_workflow_identity or expected_workflow_identity not in workflow_ids
                or run.get("id")!=run_id or run.get("run_attempt")!=run_attempt
                or run.get("repository",{}).get("full_name")!=self.repository
                or run.get("head_sha")!=expected_source_sha
                or run.get("status")!="completed" or run.get("conclusion")!="success"):
                return {"status":"NOT_VERIFIED","reason":"RUN_IDENTITY_OR_SOURCE_REVISION_MISMATCH"}
            items=self._get_json(f"/repos/{self.repository}/actions/runs/{run_id}/artifacts?per_page=100").get("artifacts",[])
            matches=[item for item in items if item.get("name")==artifact_name]
            if len(matches)!=1:
                return {"status":"NOT_VERIFIED","reason":"ARTIFACT_MISSING_OR_AMBIGUOUS"}
            artifact=matches[0]
            digest=artifact.get("digest","")
            if artifact.get("expired") or not isinstance(digest,str) or not digest.startswith("sha256:"):
                return {"status":"NOT_VERIFIED","reason":"ARTIFACT_EXPIRED_OR_TRUSTED_DIGEST_UNAVAILABLE"}
            trusted_digest=digest.removeprefix("sha256:")
            if expected_digest is not None and expected_digest!=trusted_digest:
                return {"status":"FAILED","reason":"REGISTRY_DIGEST_DIFFERS_FROM_GITHUB_METADATA"}
            size=artifact.get("size_in_bytes")
            if expected_size is not None and size!=expected_size:
                return {"status":"FAILED","reason":"REGISTRY_SIZE_DIFFERS_FROM_GITHUB_METADATA"}
            archive_url=artifact.get("archive_download_url")
            if not archive_url:
                return {"status":"NOT_VERIFIED","reason":"ARTIFACT_DOWNLOAD_URL_UNAVAILABLE"}
            if urlsplit(archive_url).scheme!="https" or urlsplit(archive_url).netloc!=urlsplit(self.api_url).netloc:
                return {"status":"NOT_VERIFIED","reason":"ARTIFACT_DOWNLOAD_HOST_NOT_TRUSTED"}
            archive_bytes=self._get_bytes(archive_url)
            actual=hashlib.sha256(archive_bytes).hexdigest()
            if len(archive_bytes)!=size or actual!=trusted_digest:
                return {"status":"FAILED","reason":"DOWNLOADED_ARCHIVE_BYTES_MISMATCH","actual_sha256":actual}
            return {"status":"VERIFIED","reason":"GITHUB_RUN_AND_ARCHIVE_BYTES_VERIFIED",
                    "actual_sha256":actual,"run_id":run_id,"run_attempt":run_attempt,
                    "source_sha":expected_source_sha,"artifact_id":artifact.get("id")}
        except Exception as exc:
            return {"status":"NOT_VERIFIED","reason":f"GITHUB_ARTIFACT_LOOKUP_FAILED:{type(exc).__name__}"}


    def verify_previous_completed_run(self,current_run_id: int,branch: str,artifact_name: str,
                                      expected_workflow_identity: str) -> dict[str,Any]:
        """Verify the newest prior successful run artifact using authenticated live GitHub APIs."""
        try:
            current=self._get_json(f"/repos/{self.repository}/actions/runs/{current_run_id}")
            workflow_id=current.get("workflow_id")
            if (current.get("id")!=current_run_id
                or current.get("repository",{}).get("full_name")!=self.repository
                or current.get("head_branch")!=branch
                or current.get("name")!=expected_workflow_identity
                or current.get("status") not in {"queued","in_progress"}
                or not isinstance(workflow_id,int)):
                return {"status":"NOT_VERIFIED","reason":"CURRENT_RUN_IDENTITY_MISMATCH"}
            query=quote(branch,safe="")
            runs=self._get_json(
                f"/repos/{self.repository}/actions/workflows/{workflow_id}/runs"
                f"?branch={query}&status=success&per_page=100"
            ).get("workflow_runs",[])
            candidates=[
                run for run in runs
                if run.get("id")!=current_run_id
                and run.get("workflow_id")==workflow_id
                and run.get("head_branch")==branch
                and isinstance(current.get("run_number"),int)
                and isinstance(current.get("created_at"),str)
                and isinstance(run.get("run_number"),int)
                and run.get("run_number")<current["run_number"]
                and isinstance(run.get("created_at"),str)
                and run.get("created_at")<current["created_at"]
                and run.get("status")=="completed"
                and run.get("conclusion")=="success"
                and run.get("repository",{}).get("full_name")==self.repository
                and isinstance(run.get("run_attempt"),int)
                and isinstance(run.get("head_sha"),str)
                and re.fullmatch(r"[0-9a-f]{40}",run.get("head_sha",""))
            ]
            if not candidates:
                return {"status":"NOT_VERIFIED","reason":"NO_PRIOR_SUCCESSFUL_RUN_ON_SAME_WORKFLOW_AND_BRANCH"}
            previous=max(candidates,key=lambda run:(run.get("run_number",0),run.get("created_at","")))
            result=self.verify(
                previous["id"],previous["run_attempt"],artifact_name,previous["head_sha"],
                expected_workflow_identity
            )
            if result.get("status")=="VERIFIED":
                result["previous_run_id"]=previous["id"]
                result["previous_run_number"]=previous.get("run_number")
            return result
        except Exception as exc:
            return {"status":"NOT_VERIFIED","reason":f"PREVIOUS_RUN_LOOKUP_FAILED:{type(exc).__name__}"}

    def __call__(self,evidence: dict) -> dict[str,Any]:
        artifact=evidence.get("artifact_identity")
        if not artifact:
            return {"status":"NOT_VERIFIED","reason":"ARTIFACT_IDENTITY_MISSING"}
        bindings={item.get("commit_sha") for item in evidence.get("commit_bindings",[])
                  if item.get("repository")==self.repository}
        if len(bindings)!=1:
            return {"status":"NOT_VERIFIED","reason":"SOURCE_COMMIT_BINDING_MISSING_OR_AMBIGUOUS"}
        return self.verify(evidence.get("run_id"),evidence.get("run_attempt"),artifact.get("name"),
                           next(iter(bindings)),evidence.get("workflow_identity"),artifact.get("sha256"),artifact.get("size_bytes"))
