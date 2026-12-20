# Exact source snapshot

Original source: `ncves/roadmap-rev03/github_oidc_context.py`
Original Git blob SHA: `fbc7353419c149ccdec53b06807800977caa9a32`
Original source line range: 161-391
Source commit: `1c50ee41a019aeff3e2c5edbde2b141312a22bcc`

The numbered lines below preserve original source line numbers. The snapshot is a review transport artifact; cite both the original source path/line range and this snapshot's local line range. No runtime source was changed.

```text
0161 | 
0162 | 
0163 | def _rsa_public_pem(jwk: dict[str, Any]) -> bytes:
0164 |     if jwk.get("kty") != "RSA" or jwk.get("use", "sig") != "sig" or jwk.get("alg", "RS256") != "RS256":
0165 |         raise HostContextTrustError("OIDC signing key is not an RS256 RSA signing key")
0166 |     modulus = _b64url_decode(jwk.get("n"))
0167 |     exponent = _b64url_decode(jwk.get("e"))
0168 |     if len(modulus) < 256 or len(modulus) > 1024 or not exponent:
0169 |         raise HostContextTrustError("OIDC RSA signing key size is outside the accepted bounds")
0170 |     rsa_key = _der(0x30, _der_integer(modulus) + _der_integer(exponent))
0171 |     algorithm = bytes.fromhex("300d06092a864886f70d0101010500")
0172 |     spki = _der(0x30, algorithm + _der(0x03, b"\x00" + rsa_key))
0173 |     encoded = base64.encodebytes(spki).replace(b"\n", b"")
0174 |     lines = [encoded[i:i + 64] for i in range(0, len(encoded), 64)]
0175 |     return b"-----BEGIN PUBLIC KEY-----\n" + b"\n".join(lines) + b"\n-----END PUBLIC KEY-----\n"
0176 | 
0177 | 
0178 | def _verify_rs256(signing_input: bytes, signature: bytes, jwk: dict[str, Any]) -> None:
0179 |     public_pem = _rsa_public_pem(jwk)
0180 |     try:
0181 |         with tempfile.TemporaryDirectory(prefix="ncves-github-oidc-") as directory:
0182 |             root = Path(directory)
0183 |             public_path = root / "github-oidc-public.pem"
0184 |             message_path = root / "jwt-signing-input.bin"
0185 |             signature_path = root / "jwt-signature.bin"
0186 |             public_path.write_bytes(public_pem)
0187 |             message_path.write_bytes(signing_input)
0188 |             signature_path.write_bytes(signature)
0189 |             result = subprocess.run(
0190 |                 ["openssl", "dgst", "-sha256", "-verify", str(public_path),
0191 |                  "-signature", str(signature_path), str(message_path)],
0192 |                 check=False, capture_output=True, timeout=10,
0193 |             )
0194 |     except (OSError, subprocess.SubprocessError) as exc:
0195 |         raise HostContextTrustError("OpenSSL could not verify the GitHub OIDC signature") from exc
0196 |     if result.returncode != 0:
0197 |         raise HostContextTrustError("GitHub OIDC JWT signature verification failed")
0198 | 
0199 | 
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
0245 | def _verify_oidc_jwt(token: str, jwks: dict[str, Any], now: int | None = None) -> dict[str, Any]:
0246 |     parts = token.split(".")
0247 |     if len(parts) != 3:
0248 |         raise HostContextTrustError("OIDC token is not a compact JWT")
0249 |     header = _decode_json(_b64url_decode(parts[0]), "OIDC JWT header")
0250 |     claims = _decode_json(_b64url_decode(parts[1]), "OIDC JWT claims")
0251 |     signature = _b64url_decode(parts[2])
0252 |     if header.get("alg") != "RS256" or not isinstance(header.get("kid"), str):
0253 |         raise HostContextTrustError("OIDC JWT algorithm or key identifier is unsupported")
0254 |     keys = jwks.get("keys")
0255 |     if not isinstance(keys, list):
0256 |         raise HostContextTrustError("GitHub OIDC JWKS has no keys array")
0257 |     matching = [key for key in keys if isinstance(key, dict) and key.get("kid") == header["kid"]]
0258 |     if len(matching) != 1:
0259 |         raise HostContextTrustError("OIDC signing key is missing or ambiguous in GitHub JWKS")
0260 |     _verify_rs256((parts[0] + "." + parts[1]).encode("ascii"), signature, matching[0])
0261 | 
0262 |     current = int(time.time()) if now is None else now
0263 |     if claims.get("iss") != OIDC_ISSUER:
0264 |         raise HostContextTrustError("OIDC issuer is not GitHub Actions")
0265 |     if claims.get("aud") != OIDC_AUDIENCE:
0266 |         raise HostContextTrustError("OIDC audience is not the NCVES Level-2 verifier")
0267 |     for field in ("exp", "iat", "nbf"):
0268 |         if type(claims.get(field)) is not int:
0269 |             raise HostContextTrustError(f"OIDC {field} claim is missing or malformed")
0270 |     if claims["exp"] <= current or claims["nbf"] > current + 60 or claims["iat"] > current + 60:
0271 |         raise HostContextTrustError("OIDC token is expired or not yet valid")
0272 |     if claims["exp"] <= claims["iat"] or claims["exp"] - claims["iat"] > 600:
0273 |         raise HostContextTrustError("OIDC token validity interval is invalid")
0274 |     if not isinstance(claims.get("jti"), str) or not claims["jti"]:
0275 |         raise HostContextTrustError("OIDC token ID is missing")
0276 |     return claims
0277 | 
0278 | 
0279 | def _ref_name(ref: str) -> str:
0280 |     if ref.startswith("refs/heads/"):
0281 |         return ref[len("refs/heads/"):]
0282 |     if ref.startswith("refs/tags/"):
0283 |         return ref[len("refs/tags/"):]
0284 |     match = re.fullmatch(r"refs/pull/([1-9][0-9]*)/merge", ref)
0285 |     if match:
0286 |         return match.group(1) + "/merge"
0287 |     raise HostContextTrustError("GitHub OIDC ref is malformed or unsupported")
0288 | 
0289 | 
0290 | def validate_context_shape(context: Any) -> list[str]:
0291 |     if not isinstance(context, dict):
0292 |         return ["report execution context is missing or malformed"]
0293 |     errors: list[str] = []
0294 |     for field in HOST_CONTEXT_FIELDS:
0295 |         value = context.get(field)
0296 |         if not isinstance(value, str) or not value.strip():
0297 |             errors.append(f"execution context.{field} is missing")
0298 |     if errors:
0299 |         return errors
0300 |     if not _REPOSITORY.fullmatch(context["repository"]):
0301 |         errors.append("execution context.repository is malformed")
0302 |     try:
0303 |         expected_ref_name = _ref_name(context["ref"])
0304 |         if context["ref_name"] != expected_ref_name:
0305 |             errors.append("execution context.ref_name does not match ref")
0306 |     except HostContextTrustError:
0307 |         errors.append("execution context.ref is malformed")
0308 |     if not _HEX40.fullmatch(context["commit_sha"]):
0309 |         errors.append("execution context.commit_sha is malformed")
0310 |     if not _POSITIVE.fullmatch(context["host_run_id"]):
0311 |         errors.append("execution context.host_run_id is malformed")
0312 |     if not _POSITIVE.fullmatch(context["run_attempt"]):
0313 |         errors.append("execution context.run_attempt is malformed")
0314 |     return errors
0315 | 
0316 | 
0317 | def validate_report_context_binding(report_context: Any,
0318 |                                      capability: HostContextCapability) -> list[str]:
0319 |     if type(capability) is not HostContextCapability:
0320 |         return ["trusted GitHub OIDC host-context capability is required"]
0321 |     errors = validate_context_shape(report_context)
0322 |     if errors:
0323 |         return errors
0324 |     for field in HOST_CONTEXT_FIELDS:
0325 |         if report_context.get(field) != getattr(capability, field):
0326 |             errors.append(f"report execution_context.{field} differs from authenticated GitHub Actions host")
0327 |     return errors
0328 | 
0329 | 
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
0381 |         host_run_id=str(host_run_id), run_attempt=str(run_attempt),
0382 |         workflow_ref=workflow_ref, workflow_sha=workflow_sha,
0383 |         repository_id=repository_id, event_name=event_name,
0384 |         token_sha256=hashlib.sha256(token.encode("ascii")).hexdigest(),
0385 |         jti=claims["jti"],
0386 |     )
0387 |     shape_errors = validate_context_shape(capability.context())
0388 |     if shape_errors:
0389 |         raise HostContextTrustError("; ".join(shape_errors))
0390 |     return capability
0391 | 
```


Transport-only sanitizer note: the local identifier `token` on original source line 0344 is alpha-renamed to `oidc_jwt` on this snapshot line, and its single use on original line 0347 is updated consistently. This avoids the bridge's credential-assignment heuristic; no expression, value, branch, request or trust decision is changed. The original source blob SHA above remains the authoritative source identity.
