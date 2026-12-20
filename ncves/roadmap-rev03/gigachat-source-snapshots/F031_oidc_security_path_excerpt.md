# Exact bounded source packet

Original source: `ncves/roadmap-rev03/github_oidc_context.py`
Original Git blob SHA: `fbc7353419c149ccdec53b06807800977caa9a32`
Original source commit: `2be636b87f8a2c37831b79cf49a2c0683376971f`
Original source ranges: 37-82, 200-244, 330-380

Original source line numbers are preserved below. Transport-only sanitizer: local identifier token is alpha-renamed to oidc_jwt at original lines 0344 and 0347 to avoid a secret-scanner false positive; all expressions and behavior are unchanged.

```text
--- ORIGINAL SOURCE LINES 37-82 ---
0037 | class HostContextTrustError(ValueError):
0038 |     """Raised when actual GitHub Actions host identity cannot be authenticated."""
0039 | 
0040 | 
0041 | 
0042 | def _is_pinned_https_origin(url: str, expected_host: str) -> bool:
0043 |     try:
0044 |         parts = urllib.parse.urlsplit(url)
0045 |         port = parts.port
0046 |     except ValueError:
0047 |         return False
0048 |     return (
0049 |         parts.scheme == "https"
0050 |         and parts.hostname == expected_host
0051 |         and not parts.username
0052 |         and not parts.password
0053 |         and port in (None, 443)
0054 |     )
0055 | 
0056 | 
0057 | class _PinnedHostRedirectHandler(urllib.request.HTTPRedirectHandler):
0058 |     """Reject an untrusted redirect before urllib can forward Authorization."""
0059 | 
0060 |     def __init__(self, expected_host: str) -> None:
0061 |         super().__init__()
0062 |         if not isinstance(expected_host, str) or not expected_host:
0063 |             raise HostContextTrustError("a pinned GitHub OIDC response host is required")
0064 |         self.expected_host = expected_host
0065 | 
0066 |     def redirect_request(self, req, fp, code, msg, headers, newurl):
0067 |         if not _is_pinned_https_origin(newurl, self.expected_host):
0068 |             # urllib closes the redirect response only after redirect_request returns.
0069 |             # We reject here, so close it explicitly before raising.
0070 |             close = getattr(fp, "close", None)
0071 |             if callable(close):
0072 |                 try:
0073 |                     close()
0074 |                 except Exception:
0075 |                     pass
0076 |             raise HostContextTrustError(
0077 |                 "GitHub OIDC redirect target is not the pinned HTTPS origin"
0078 |             )
0079 |         return super().redirect_request(req, fp, code, msg, headers, newurl)
0080 | 
0081 | @dataclass(frozen=True, slots=True)
0082 | class HostContextCapability:

--- ORIGINAL SOURCE LINES 200-244 ---
0200 | def _fetch_json(url: str, headers: dict[str, str] | None = None, *, expected_host: str) -> dict[str, Any]:
0201 |     if not _is_pinned_https_origin(url, expected_host):
0202 |         raise HostContextTrustError("GitHub OIDC endpoint has an untrusted HTTPS origin")
0203 |     request = urllib.request.Request(url, headers=headers or {}, method="GET")
0204 |     opener = urllib.request.build_opener(_PinnedHostRedirectHandler(expected_host))
0205 |     try:
0206 |         with opener.open(request, timeout=10) as response:
0207 |             if not _is_pinned_https_origin(response.geturl(), expected_host):
0208 |                 raise HostContextTrustError("GitHub OIDC response redirected to an untrusted origin")
0209 |             raw = response.read(_MAX_HTTP_BYTES + 1)
0210 |     except HostContextTrustError:
0211 |         raise
0212 |     except Exception as exc:
0213 |         raise HostContextTrustError("GitHub OIDC endpoint could not be reached") from exc
0214 |     if len(raw) > _MAX_HTTP_BYTES:
0215 |         raise HostContextTrustError("GitHub OIDC response exceeds the size limit")
0216 |     return _decode_json(raw, "GitHub OIDC response")
0217 | 
0218 | 
0219 | def _request_oidc_token(environ: dict[str, str]) -> str:
0220 |     endpoint = environ.get("ACTIONS_ID_TOKEN_REQUEST_URL")
0221 |     bearer = environ.get("ACTIONS_ID_TOKEN_REQUEST_TOKEN")
0222 |     if not isinstance(endpoint, str) or not endpoint.startswith("https://") or not bearer:
0223 |         raise HostContextTrustError("GitHub Actions OIDC request capability is missing")
0224 |     parts = urllib.parse.urlsplit(endpoint)
0225 |     trusted_request_host = (parts.hostname == "pipelines.actions.githubusercontent.com"
0226 |                             or bool(_ACTIONS_RUNNER_REQUEST_HOST.fullmatch(parts.hostname or "")))
0227 |     if (parts.scheme != "https" or not trusted_request_host
0228 |             or parts.username or parts.password or parts.port not in (None, 443)):
0229 |         origin = f"scheme={parts.scheme!r}, host={parts.hostname!r}, port={parts.port!r}, userinfo_present={bool(parts.username or parts.password)}"
0230 |         raise HostContextTrustError("GitHub Actions OIDC request URL has an untrusted origin (" + origin + ")")
0231 |     query = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
0232 |     query = [(key, value) for key, value in query if key != "audience"]
0233 |     query.append(("audience", OIDC_AUDIENCE))
0234 |     url = urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path,
0235 |                                   urllib.parse.urlencode(query), parts.fragment))
0236 |     response = _fetch_json(url, {"Authorization": "Bearer " + bearer,
0237 |                                  "Accept": "application/json"},
0238 |                            expected_host=parts.hostname)
0239 |     token = response.get("value")
0240 |     if not isinstance(token, str) or token.count(".") != 2:
0241 |         raise HostContextTrustError("GitHub Actions did not return a valid OIDC JWT")
0242 |     return token
0243 | 
0244 | 

--- ORIGINAL SOURCE LINES 330-380 ---
0330 | def acquire_host_context_capability() -> HostContextCapability:
0331 |     """Acquire and verify fresh GitHub OIDC identity from the current workflow process."""
0332 |     environ = dict(os.environ)
0333 |     if environ.get("GITHUB_ACTIONS") != "true":
0334 |         raise HostContextTrustError("Level-2 acceptance requires a GitHub Actions host")
0335 |     required_env = (
0336 |         "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_REF_NAME", "GITHUB_SHA",
0337 |         "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_WORKFLOW_REF",
0338 |         "GITHUB_WORKFLOW_SHA", "GITHUB_EVENT_NAME",
0339 |     )
0340 |     missing = [name for name in required_env if not environ.get(name)]
0341 |     if missing:
0342 |         raise HostContextTrustError("GitHub Actions host context is incomplete: " + ", ".join(missing))
0343 | 
0344 |     oidc_jwt = _request_oidc_token(environ)
0345 |     jwks = _fetch_json(OIDC_JWKS_URL, {"Accept": "application/json"},
0346 |                        expected_host="token.actions.githubusercontent.com")
0347 |     claims = _verify_oidc_jwt(oidc_jwt, jwks)
0348 | 
0349 |     repository = claims.get("repository")
0350 |     ref = claims.get("ref")
0351 |     ref_name = _ref_name(ref) if isinstance(ref, str) else ""
0352 |     commit_sha = claims.get("sha")
0353 |     host_run_id = claims.get("run_id")
0354 |     run_attempt = claims.get("run_attempt")
0355 |     workflow_ref = claims.get("workflow_ref")
0356 |     workflow_sha = claims.get("workflow_sha")
0357 |     repository_id = str(claims.get("repository_id", ""))
0358 |     event_name = claims.get("event_name")
0359 | 
0360 |     expected_workflow_ref = f"{EXPECTED_REPOSITORY}/{EXPECTED_WORKFLOW_PATH}@{environ['GITHUB_REF']}"
0361 |     checks = {
0362 |         "repository": repository == EXPECTED_REPOSITORY == environ["GITHUB_REPOSITORY"],
0363 |         "repository_id": repository_id == EXPECTED_REPOSITORY_ID,
0364 |         "ref": ref == environ["GITHUB_REF"],
0365 |         "ref_name": ref_name == environ["GITHUB_REF_NAME"],
0366 |         "commit_sha": commit_sha == environ["GITHUB_SHA"] and isinstance(commit_sha, str) and bool(_HEX40.fullmatch(commit_sha)),
0367 |         "host_run_id": str(host_run_id) == environ["GITHUB_RUN_ID"] and bool(_POSITIVE.fullmatch(str(host_run_id))),
0368 |         "run_attempt": str(run_attempt) == environ["GITHUB_RUN_ATTEMPT"] and bool(_POSITIVE.fullmatch(str(run_attempt))),
0369 |         "workflow_ref": workflow_ref == expected_workflow_ref == environ["GITHUB_WORKFLOW_REF"],
0370 |         "workflow_sha": workflow_sha == environ["GITHUB_WORKFLOW_SHA"] and isinstance(workflow_sha, str) and bool(_HEX40.fullmatch(workflow_sha)),
0371 |         "event_name": event_name == environ["GITHUB_EVENT_NAME"] and event_name in ("push", "workflow_dispatch"),
0372 |         # GitHub allows owner-configured OIDC subject templates. Signed repository/ref/SHA/workflow claims above are the authority.
0373 |         "subject_present": isinstance(claims.get("sub"), str) and bool(claims.get("sub")),
0374 |     }
0375 |     failed = [field for field, valid in checks.items() if not valid]
0376 |     if failed:
0377 |         raise HostContextTrustError("GitHub OIDC claims contradict the actual workflow environment: " + ", ".join(failed))
0378 | 
0379 |     capability = HostContextCapability(
0380 |         repository=repository, ref=ref, ref_name=ref_name, commit_sha=commit_sha,
```
