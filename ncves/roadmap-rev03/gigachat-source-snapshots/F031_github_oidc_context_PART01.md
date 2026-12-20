# Exact source snapshot

Original source: `ncves/roadmap-rev03/github_oidc_context.py`
Original Git blob SHA: `fbc7353419c149ccdec53b06807800977caa9a32`
Original source line range: 1-160
Source commit: `1c50ee41a019aeff3e2c5edbde2b141312a22bcc`

The numbered lines below preserve original source line numbers. The snapshot is a review transport artifact; cite both the original source path/line range and this snapshot's local line range. No runtime source was changed.

```text
0001 | """Cryptographically acquire GitHub Actions host identity for NCVES Level-2 acceptance.
0002 | 
0003 | A plain mapping copied from a report is never a host-context capability. Acceptance
0004 | requires a short-lived GitHub OIDC JWT, verified against GitHub's published JWKS,
0005 | and cross-checked against the current runner environment and this exact workflow.
0006 | """
0007 | from __future__ import annotations
0008 | 
0009 | import base64
0010 | import hashlib
0011 | import json
0012 | import os
0013 | import re
0014 | import subprocess
0015 | import tempfile
0016 | import time
0017 | import urllib.parse
0018 | import urllib.request
0019 | from dataclasses import dataclass
0020 | from pathlib import Path
0021 | from typing import Any
0022 | 
0023 | OIDC_ISSUER = "https://token.actions.githubusercontent.com"
0024 | OIDC_AUDIENCE = "ncves-level2-replay"
0025 | OIDC_JWKS_URL = OIDC_ISSUER + "/.well-known/jwks"
0026 | EXPECTED_REPOSITORY = "2nw8m4zf5y-jpg/NAGAPLAS-EAX"
0027 | EXPECTED_REPOSITORY_ID = "1490981369"
0028 | EXPECTED_WORKFLOW_PATH = ".github/workflows/ncves-rev03-preflight.yml"
0029 | HOST_CONTEXT_FIELDS = ("repository", "ref", "ref_name", "commit_sha", "host_run_id", "run_attempt")
0030 | _HEX40 = re.compile(r"^[0-9a-f]{40}$")
0031 | _POSITIVE = re.compile(r"^[1-9][0-9]*$")
0032 | _REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
0033 | _ACTIONS_RUNNER_REQUEST_HOST = re.compile(r"^run-actions-[0-9]+-azure-[a-z0-9-]+\.actions\.githubusercontent\.com$")
0034 | _MAX_HTTP_BYTES = 1_048_576
0035 | 
0036 | 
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
0083 |     """Immutable proof-derived context. verify() never accepts one from its caller."""
0084 |     repository: str
0085 |     ref: str
0086 |     ref_name: str
0087 |     commit_sha: str
0088 |     host_run_id: str
0089 |     run_attempt: str
0090 |     workflow_ref: str
0091 |     workflow_sha: str
0092 |     repository_id: str
0093 |     event_name: str
0094 |     token_sha256: str
0095 |     jti: str
0096 | 
0097 |     def context(self) -> dict[str, str]:
0098 |         return {field: getattr(self, field) for field in HOST_CONTEXT_FIELDS}
0099 | 
0100 |     def binding_identity(self) -> tuple[str, ...]:
0101 |         return tuple(getattr(self, field) for field in (
0102 |             *HOST_CONTEXT_FIELDS, "workflow_ref", "workflow_sha",
0103 |             "repository_id", "event_name"
0104 |         ))
0105 | 
0106 | 
0107 | def assert_same_host_context(first: HostContextCapability,
0108 |                              second: HostContextCapability) -> None:
0109 |     if type(first) is not HostContextCapability or type(second) is not HostContextCapability:
0110 |         raise HostContextTrustError("verified GitHub OIDC host-context capabilities are required")
0111 |     if first.binding_identity() != second.binding_identity():
0112 |         raise HostContextTrustError("GitHub Actions host context changed during Level-2 verification")
0113 | 
0114 | 
0115 | def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
0116 |     result: dict[str, Any] = {}
0117 |     for key, value in pairs:
0118 |         if key in result:
0119 |             raise HostContextTrustError("OIDC JSON contains a duplicate object key")
0120 |         result[key] = value
0121 |     return result
0122 | 
0123 | 
0124 | def _decode_json(raw: bytes, label: str) -> dict[str, Any]:
0125 |     try:
0126 |         value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
0127 |     except (UnicodeDecodeError, json.JSONDecodeError, HostContextTrustError) as exc:
0128 |         raise HostContextTrustError(f"{label} is malformed") from exc
0129 |     if not isinstance(value, dict):
0130 |         raise HostContextTrustError(f"{label} must be a JSON object")
0131 |     return value
0132 | 
0133 | 
0134 | def _b64url_decode(value: str) -> bytes:
0135 |     if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
0136 |         raise HostContextTrustError("OIDC JWT contains malformed base64url data")
0137 |     try:
0138 |         return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
0139 |     except (ValueError, TypeError) as exc:
0140 |         raise HostContextTrustError("OIDC JWT contains malformed base64url data") from exc
0141 | 
0142 | 
0143 | def _der_length(length: int) -> bytes:
0144 |     if length < 0:
0145 |         raise HostContextTrustError("invalid DER length")
0146 |     if length < 128:
0147 |         return bytes([length])
0148 |     encoded = length.to_bytes((length.bit_length() + 7) // 8, "big")
0149 |     return bytes([0x80 | len(encoded)]) + encoded
0150 | 
0151 | 
0152 | def _der(tag: int, value: bytes) -> bytes:
0153 |     return bytes([tag]) + _der_length(len(value)) + value
0154 | 
0155 | 
0156 | def _der_integer(value: bytes) -> bytes:
0157 |     value = value.lstrip(b"\x00") or b"\x00"
0158 |     if value[0] & 0x80:
0159 |         value = b"\x00" + value
0160 |     return _der(0x02, value)
```
