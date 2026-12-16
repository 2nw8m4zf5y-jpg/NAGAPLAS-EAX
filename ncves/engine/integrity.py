"""Actual-byte artifact integrity verification for NCVES evidence."""
from __future__ import annotations
import hashlib
import re
from pathlib import Path
from typing import Any


def verify_artifact_bytes(artifact_bytes: bytes | None, trusted_expected_sha256: str | None, *,
                          source_revision: str | None = None,
                          expected_source_revision: str | None = None) -> dict[str, Any]:
    """Hash actual bytes and compare with a separately trusted digest and revision binding."""
    if artifact_bytes is None:
        return {"status": "NOT_VERIFIED", "reason": "ARTIFACT_BYTES_UNAVAILABLE", "actual_sha256": None}
    if not isinstance(artifact_bytes, bytes):
        return {"status": "NOT_VERIFIED", "reason": "ARTIFACT_BYTES_MUST_BE_BYTES", "actual_sha256": None}
    if not isinstance(trusted_expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", trusted_expected_sha256):
        return {"status": "NOT_VERIFIED", "reason": "TRUSTED_EXPECTED_SHA256_UNAVAILABLE_OR_INVALID", "actual_sha256": None}
    actual = hashlib.sha256(artifact_bytes).hexdigest()
    if expected_source_revision is not None and source_revision != expected_source_revision:
        return {"status": "NOT_VERIFIED", "reason": "SOURCE_REVISION_MISMATCH", "actual_sha256": actual}
    if actual != trusted_expected_sha256:
        return {"status": "FAILED", "reason": "ARTIFACT_SHA256_MISMATCH", "actual_sha256": actual}
    return {"status": "VERIFIED", "reason": "ACTUAL_BYTES_MATCH_TRUSTED_DIGEST", "actual_sha256": actual}


def read_artifact_bytes(path: str | Path) -> bytes:
    """Read exact file bytes; missing or unreadable files raise to the CLI boundary."""
    return Path(path).read_bytes()
