"""Cryptographically acquire GitHub Actions host identity for NCVES Level-2 acceptance.

A plain mapping copied from a report is never a host-context capability. Acceptance
requires a short-lived GitHub OIDC JWT, verified against GitHub's published JWKS,
and cross-checked against the current runner environment and this exact workflow.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

OIDC_ISSUER = "https://token.actions.githubusercontent.com"
OIDC_AUDIENCE = "ncves-level2-replay"
OIDC_JWKS_URL = OIDC_ISSUER + "/.well-known/jwks"
EXPECTED_REPOSITORY = "2nw8m4zf5y-jpg/NAGAPLAS-EAX"
EXPECTED_REPOSITORY_ID = "1490981369"
EXPECTED_WORKFLOW_PATH = ".github/workflows/ncves-rev03-preflight.yml"
HOST_CONTEXT_FIELDS = ("repository", "ref", "ref_name", "commit_sha", "host_run_id", "run_attempt")
_HEX40 = re.compile(r"^[0-9a-f]{40}$")
_POSITIVE = re.compile(r"^[1-9][0-9]*$")
_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_ACTIONS_RUNNER_REQUEST_HOST = re.compile(r"^run-actions-[0-9]+-azure-[a-z0-9-]+\.actions\.githubusercontent\.com$")
_MAX_HTTP_BYTES = 1_048_576


class HostContextTrustError(ValueError):
    """Raised when actual GitHub Actions host identity cannot be authenticated."""



def _is_pinned_https_origin(url: str, expected_host: str) -> bool:
    try:
        parts = urllib.parse.urlsplit(url)
        port = parts.port
    except ValueError:
        return False
    return (
        parts.scheme == "https"
        and parts.hostname == expected_host
        and not parts.username
        and not parts.password
        and port in (None, 443)
    )


class _PinnedHostRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Reject an untrusted redirect before urllib can forward Authorization."""

    def __init__(self, expected_host: str) -> None:
        super().__init__()
        if not isinstance(expected_host, str) or not expected_host:
            raise HostContextTrustError("a pinned GitHub OIDC response host is required")
        self.expected_host = expected_host

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not _is_pinned_https_origin(newurl, self.expected_host):
            # urllib closes the redirect response only after redirect_request returns.
            # We reject here, so close it explicitly before raising.
            close = getattr(fp, "close", None)
            if callable(close):
                try:
                    close()
                except Exception:
                    pass
            raise HostContextTrustError(
                "GitHub OIDC redirect target is not the pinned HTTPS origin"
            )
        return super().redirect_request(req, fp, code, msg, headers, newurl)

@dataclass(frozen=True, slots=True)
class HostContextCapability:
    """Immutable proof-derived context. verify() never accepts one from its caller."""
    repository: str
    ref: str
    ref_name: str
    commit_sha: str
    host_run_id: str
    run_attempt: str
    workflow_ref: str
    workflow_sha: str
    repository_id: str
    event_name: str
    token_sha256: str
    jti: str

    def context(self) -> dict[str, str]:
        return {field: getattr(self, field) for field in HOST_CONTEXT_FIELDS}

    def binding_identity(self) -> tuple[str, ...]:
        return tuple(getattr(self, field) for field in (
            *HOST_CONTEXT_FIELDS, "workflow_ref", "workflow_sha",
            "repository_id", "event_name"
        ))


def assert_same_host_context(first: HostContextCapability,
                             second: HostContextCapability) -> None:
    if type(first) is not HostContextCapability or type(second) is not HostContextCapability:
        raise HostContextTrustError("verified GitHub OIDC host-context capabilities are required")
    if first.binding_identity() != second.binding_identity():
        raise HostContextTrustError("GitHub Actions host context changed during Level-2 verification")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise HostContextTrustError("OIDC JSON contains a duplicate object key")
        result[key] = value
    return result


def _decode_json(raw: bytes, label: str) -> dict[str, Any]:
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
    except (UnicodeDecodeError, json.JSONDecodeError, HostContextTrustError) as exc:
        raise HostContextTrustError(f"{label} is malformed") from exc
    if not isinstance(value, dict):
        raise HostContextTrustError(f"{label} must be a JSON object")
    return value


def _b64url_decode(value: str) -> bytes:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise HostContextTrustError("OIDC JWT contains malformed base64url data")
    try:
        return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
    except (ValueError, TypeError) as exc:
        raise HostContextTrustError("OIDC JWT contains malformed base64url data") from exc


def _der_length(length: int) -> bytes:
    if length < 0:
        raise HostContextTrustError("invalid DER length")
    if length < 128:
        return bytes([length])
    encoded = length.to_bytes((length.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(encoded)]) + encoded


def _der(tag: int, value: bytes) -> bytes:
    return bytes([tag]) + _der_length(len(value)) + value


def _der_integer(value: bytes) -> bytes:
    value = value.lstrip(b"\x00") or b"\x00"
    if value[0] & 0x80:
        value = b"\x00" + value
    return _der(0x02, value)


def _rsa_public_pem(jwk: dict[str, Any]) -> bytes:
    if jwk.get("kty") != "RSA" or jwk.get("use", "sig") != "sig" or jwk.get("alg", "RS256") != "RS256":
        raise HostContextTrustError("OIDC signing key is not an RS256 RSA signing key")
    modulus = _b64url_decode(jwk.get("n"))
    exponent = _b64url_decode(jwk.get("e"))
    if len(modulus) < 256 or len(modulus) > 1024 or not exponent:
        raise HostContextTrustError("OIDC RSA signing key size is outside the accepted bounds")
    rsa_key = _der(0x30, _der_integer(modulus) + _der_integer(exponent))
    algorithm = bytes.fromhex("300d06092a864886f70d0101010500")
    spki = _der(0x30, algorithm + _der(0x03, b"\x00" + rsa_key))
    encoded = base64.encodebytes(spki).replace(b"\n", b"")
    lines = [encoded[i:i + 64] for i in range(0, len(encoded), 64)]
    return b"-----BEGIN PUBLIC KEY-----\n" + b"\n".join(lines) + b"\n-----END PUBLIC KEY-----\n"


def _verify_rs256(signing_input: bytes, signature: bytes, jwk: dict[str, Any]) -> None:
    public_pem = _rsa_public_pem(jwk)
    try:
        with tempfile.TemporaryDirectory(prefix="ncves-github-oidc-") as directory:
            root = Path(directory)
            public_path = root / "github-oidc-public.pem"
            message_path = root / "jwt-signing-input.bin"
            signature_path = root / "jwt-signature.bin"
            public_path.write_bytes(public_pem)
            message_path.write_bytes(signing_input)
            signature_path.write_bytes(signature)
            result = subprocess.run(
                ["openssl", "dgst", "-sha256", "-verify", str(public_path),
                 "-signature", str(signature_path), str(message_path)],
                check=False, capture_output=True, timeout=10,
            )
    except (OSError, subprocess.SubprocessError) as exc:
        raise HostContextTrustError("OpenSSL could not verify the GitHub OIDC signature") from exc
    if result.returncode != 0:
        raise HostContextTrustError("GitHub OIDC JWT signature verification failed")


def _fetch_json(url: str, headers: dict[str, str] | None = None, *, expected_host: str) -> dict[str, Any]:
    if not _is_pinned_https_origin(url, expected_host):
        raise HostContextTrustError("GitHub OIDC endpoint has an untrusted HTTPS origin")
    request = urllib.request.Request(url, headers=headers or {}, method="GET")
    opener = urllib.request.build_opener(_PinnedHostRedirectHandler(expected_host))
    try:
        with opener.open(request, timeout=10) as response:
            if not _is_pinned_https_origin(response.geturl(), expected_host):
                raise HostContextTrustError("GitHub OIDC response redirected to an untrusted origin")
            raw = response.read(_MAX_HTTP_BYTES + 1)
    except HostContextTrustError:
        raise
    except Exception as exc:
        raise HostContextTrustError("GitHub OIDC endpoint could not be reached") from exc
    if len(raw) > _MAX_HTTP_BYTES:
        raise HostContextTrustError("GitHub OIDC response exceeds the size limit")
    return _decode_json(raw, "GitHub OIDC response")


def _request_oidc_token(environ: dict[str, str]) -> str:
    endpoint = environ.get("ACTIONS_ID_TOKEN_REQUEST_URL")
    bearer = environ.get("ACTIONS_ID_TOKEN_REQUEST_TOKEN")
    if not isinstance(endpoint, str) or not endpoint.startswith("https://") or not bearer:
        raise HostContextTrustError("GitHub Actions OIDC request capability is missing")
    parts = urllib.parse.urlsplit(endpoint)
    trusted_request_host = (parts.hostname == "pipelines.actions.githubusercontent.com"
                            or bool(_ACTIONS_RUNNER_REQUEST_HOST.fullmatch(parts.hostname or "")))
    if (parts.scheme != "https" or not trusted_request_host
            or parts.username or parts.password or parts.port not in (None, 443)):
        origin = f"scheme={parts.scheme!r}, host={parts.hostname!r}, port={parts.port!r}, userinfo_present={bool(parts.username or parts.password)}"
        raise HostContextTrustError("GitHub Actions OIDC request URL has an untrusted origin (" + origin + ")")
    query = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
    query = [(key, value) for key, value in query if key != "audience"]
    query.append(("audience", OIDC_AUDIENCE))
    url = urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path,
                                  urllib.parse.urlencode(query), parts.fragment))
    response = _fetch_json(url, {"Authorization": "Bearer " + bearer,
                                 "Accept": "application/json"},
                           expected_host=parts.hostname)
    token = response.get("value")
    if not isinstance(token, str) or token.count(".") != 2:
        raise HostContextTrustError("GitHub Actions did not return a valid OIDC JWT")
    return token


def _verify_oidc_jwt(token: str, jwks: dict[str, Any], now: int | None = None) -> dict[str, Any]:
    parts = token.split(".")
    if len(parts) != 3:
        raise HostContextTrustError("OIDC token is not a compact JWT")
    header = _decode_json(_b64url_decode(parts[0]), "OIDC JWT header")
    claims = _decode_json(_b64url_decode(parts[1]), "OIDC JWT claims")
    signature = _b64url_decode(parts[2])
    if header.get("alg") != "RS256" or not isinstance(header.get("kid"), str):
        raise HostContextTrustError("OIDC JWT algorithm or key identifier is unsupported")
    keys = jwks.get("keys")
    if not isinstance(keys, list):
        raise HostContextTrustError("GitHub OIDC JWKS has no keys array")
    matching = [key for key in keys if isinstance(key, dict) and key.get("kid") == header["kid"]]
    if len(matching) != 1:
        raise HostContextTrustError("OIDC signing key is missing or ambiguous in GitHub JWKS")
    _verify_rs256((parts[0] + "." + parts[1]).encode("ascii"), signature, matching[0])

    current = int(time.time()) if now is None else now
    if claims.get("iss") != OIDC_ISSUER:
        raise HostContextTrustError("OIDC issuer is not GitHub Actions")
    if claims.get("aud") != OIDC_AUDIENCE:
        raise HostContextTrustError("OIDC audience is not the NCVES Level-2 verifier")
    for field in ("exp", "iat", "nbf"):
        if type(claims.get(field)) is not int:
            raise HostContextTrustError(f"OIDC {field} claim is missing or malformed")
    if claims["exp"] <= current or claims["nbf"] > current + 60 or claims["iat"] > current + 60:
        raise HostContextTrustError("OIDC token is expired or not yet valid")
    if claims["exp"] <= claims["iat"] or claims["exp"] - claims["iat"] > 600:
        raise HostContextTrustError("OIDC token validity interval is invalid")
    if not isinstance(claims.get("jti"), str) or not claims["jti"]:
        raise HostContextTrustError("OIDC token ID is missing")
    return claims


def _ref_name(ref: str) -> str:
    if ref.startswith("refs/heads/"):
        return ref[len("refs/heads/"):]
    if ref.startswith("refs/tags/"):
        return ref[len("refs/tags/"):]
    match = re.fullmatch(r"refs/pull/([1-9][0-9]*)/merge", ref)
    if match:
        return match.group(1) + "/merge"
    raise HostContextTrustError("GitHub OIDC ref is malformed or unsupported")


def validate_context_shape(context: Any) -> list[str]:
    if not isinstance(context, dict):
        return ["report execution context is missing or malformed"]
    errors: list[str] = []
    for field in HOST_CONTEXT_FIELDS:
        value = context.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"execution context.{field} is missing")
    if errors:
        return errors
    if not _REPOSITORY.fullmatch(context["repository"]):
        errors.append("execution context.repository is malformed")
    try:
        expected_ref_name = _ref_name(context["ref"])
        if context["ref_name"] != expected_ref_name:
            errors.append("execution context.ref_name does not match ref")
    except HostContextTrustError:
        errors.append("execution context.ref is malformed")
    if not _HEX40.fullmatch(context["commit_sha"]):
        errors.append("execution context.commit_sha is malformed")
    if not _POSITIVE.fullmatch(context["host_run_id"]):
        errors.append("execution context.host_run_id is malformed")
    if not _POSITIVE.fullmatch(context["run_attempt"]):
        errors.append("execution context.run_attempt is malformed")
    return errors


def validate_report_context_binding(report_context: Any,
                                     capability: HostContextCapability) -> list[str]:
    if type(capability) is not HostContextCapability:
        return ["trusted GitHub OIDC host-context capability is required"]
    errors = validate_context_shape(report_context)
    if errors:
        return errors
    for field in HOST_CONTEXT_FIELDS:
        if report_context.get(field) != getattr(capability, field):
            errors.append(f"report execution_context.{field} differs from authenticated GitHub Actions host")
    return errors


def acquire_host_context_capability() -> HostContextCapability:
    """Acquire and verify fresh GitHub OIDC identity from the current workflow process."""
    environ = dict(os.environ)
    if environ.get("GITHUB_ACTIONS") != "true":
        raise HostContextTrustError("Level-2 acceptance requires a GitHub Actions host")
    required_env = (
        "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_REF_NAME", "GITHUB_SHA",
        "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_WORKFLOW_REF",
        "GITHUB_WORKFLOW_SHA", "GITHUB_EVENT_NAME",
    )
    missing = [name for name in required_env if not environ.get(name)]
    if missing:
        raise HostContextTrustError("GitHub Actions host context is incomplete: " + ", ".join(missing))

    token = _request_oidc_token(environ)
    jwks = _fetch_json(OIDC_JWKS_URL, {"Accept": "application/json"},
                       expected_host="token.actions.githubusercontent.com")
    claims = _verify_oidc_jwt(token, jwks)

    repository = claims.get("repository")
    ref = claims.get("ref")
    ref_name = _ref_name(ref) if isinstance(ref, str) else ""
    commit_sha = claims.get("sha")
    host_run_id = claims.get("run_id")
    run_attempt = claims.get("run_attempt")
    workflow_ref = claims.get("workflow_ref")
    workflow_sha = claims.get("workflow_sha")
    repository_id = str(claims.get("repository_id", ""))
    event_name = claims.get("event_name")

    expected_workflow_ref = f"{EXPECTED_REPOSITORY}/{EXPECTED_WORKFLOW_PATH}@{environ['GITHUB_REF']}"
    checks = {
        "repository": repository == EXPECTED_REPOSITORY == environ["GITHUB_REPOSITORY"],
        "repository_id": repository_id == EXPECTED_REPOSITORY_ID,
        "ref": ref == environ["GITHUB_REF"],
        "ref_name": ref_name == environ["GITHUB_REF_NAME"],
        "commit_sha": commit_sha == environ["GITHUB_SHA"] and isinstance(commit_sha, str) and bool(_HEX40.fullmatch(commit_sha)),
        "host_run_id": str(host_run_id) == environ["GITHUB_RUN_ID"] and bool(_POSITIVE.fullmatch(str(host_run_id))),
        "run_attempt": str(run_attempt) == environ["GITHUB_RUN_ATTEMPT"] and bool(_POSITIVE.fullmatch(str(run_attempt))),
        "workflow_ref": workflow_ref == expected_workflow_ref == environ["GITHUB_WORKFLOW_REF"],
        "workflow_sha": workflow_sha == environ["GITHUB_WORKFLOW_SHA"] and isinstance(workflow_sha, str) and bool(_HEX40.fullmatch(workflow_sha)),
        "event_name": event_name == environ["GITHUB_EVENT_NAME"] and event_name in ("push", "workflow_dispatch"),
        # GitHub allows owner-configured OIDC subject templates. Signed repository/ref/SHA/workflow claims above are the authority.
        "subject_present": isinstance(claims.get("sub"), str) and bool(claims.get("sub")),
    }
    failed = [field for field, valid in checks.items() if not valid]
    if failed:
        raise HostContextTrustError("GitHub OIDC claims contradict the actual workflow environment: " + ", ".join(failed))

    capability = HostContextCapability(
        repository=repository, ref=ref, ref_name=ref_name, commit_sha=commit_sha,
        host_run_id=str(host_run_id), run_attempt=str(run_attempt),
        workflow_ref=workflow_ref, workflow_sha=workflow_sha,
        repository_id=repository_id, event_name=event_name,
        token_sha256=hashlib.sha256(token.encode("ascii")).hexdigest(),
        jti=claims["jti"],
    )
    shape_errors = validate_context_shape(capability.context())
    if shape_errors:
        raise HostContextTrustError("; ".join(shape_errors))
    return capability
