"""Generic read-only GitHub source adapter with exact revision/blob binding."""
from __future__ import annotations
import base64
import json
import re
import urllib.parse
import urllib.request


class GitHubReadOnlySourceAdapter:
    def __init__(self, repository: str, token: str, *, api_url: str = "https://api.github.com"):
        self.repository,self.token=repository,token
        self.api_url=api_url.rstrip("/")

    def _get_json(self,path: str):
        request=urllib.request.Request(self.api_url+path,headers={
            "Accept":"application/vnd.github+json","Authorization":f"Bearer {self.token}",
            "X-GitHub-Api-Version":"2022-11-28","User-Agent":"NCVES-read-only-source-adapter"})
        with urllib.request.urlopen(request,timeout=8) as response:
            return json.loads(response.read().decode("utf-8"))

    def read_source(self, relative_path: str, commit_sha: str) -> dict:
        if not isinstance(commit_sha,str) or not re.fullmatch(r"[0-9a-f]{40}",commit_sha):
            raise ValueError("An exact 40-character Git commit SHA is required.")
        if not isinstance(relative_path,str) or not relative_path or relative_path.startswith("/") or any(
            part in {"",".",".."} for part in relative_path.split("/")
        ):
            raise ValueError("Source path must be relative and cannot traverse directories.")
        encoded=urllib.parse.quote(relative_path,safe="/")
        data=self._get_json(f"/repos/{self.repository}/contents/{encoded}?ref={commit_sha}")
        if data.get("type")!="file" or data.get("path")!=relative_path or data.get("encoding")!="base64":
            raise ValueError("GitHub did not return the exact requested file at the requested revision.")
        content=base64.b64decode(data["content"],validate=False)
        return {
            "repository":self.repository,
            "path":relative_path,
            "commit_sha":commit_sha,
            "blob_sha":data["sha"],
            "size_bytes":len(content),
            "content_bytes":content,
        }
