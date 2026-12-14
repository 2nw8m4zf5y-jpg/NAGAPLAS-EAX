"""NCGS normative Markdown spec_hash canonicalization helper.

Implements the exact byte-level algorithm in NCGS §24.4:
UTF-8 without BOM; normalize CRLF and bare CR to LF; preserve every
other code point; SHA-256 over resulting UTF-8 bytes.
"""
from __future__ import annotations

import hashlib


UTF8_BOM = b"\xef\xbb\xbf"


def canonicalize_normative_markdown(raw: bytes) -> bytes:
    if type(raw) is not bytes:
        raise TypeError("NORMATIVE_SOURCE_MUST_BE_BYTES")
    if raw.startswith(UTF8_BOM):
        raise ValueError("UTF8_BOM_FORBIDDEN")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError("INVALID_UTF8") from exc
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text.encode("utf-8")


def compute_spec_hash(raw: bytes) -> str:
    return hashlib.sha256(canonicalize_normative_markdown(raw)).hexdigest()
