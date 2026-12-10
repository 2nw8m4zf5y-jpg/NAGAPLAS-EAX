#!/usr/bin/env python3
"""Read-only EAX exchange validator. It never edits repository content."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

SCHEMA_PATH = Path("SCHEMAS/document-metadata.schema.json")
EXCHANGE_PATH = Path("EXCHANGE")


def load_json(path: Path) -> tuple[Any | None, str | None]:
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return None, f"{path.as_posix()}: invalid UTF-8 JSON: {exc}"


def validate_repository(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    schema, error = load_json(root / SCHEMA_PATH)
    if error:
        return [error]
    try:
        Draft202012Validator.check_schema(schema)
    except Exception as exc:
        return [f"{SCHEMA_PATH.as_posix()}: invalid JSON Schema: {exc}"]

    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    exchange = root / EXCHANGE_PATH
    if not exchange.exists():
        return []

    markdown_files = sorted(p for p in exchange.rglob("*.md") if p.is_file())
    metadata_files = sorted(p for p in exchange.rglob("*.meta.json") if p.is_file())
    ids: dict[str, Path] = {}
    records: list[tuple[str, dict[str, Any], Path]] = []

    for md_path in markdown_files:
        if not md_path.with_suffix(".meta.json").is_file():
            errors.append(f"{md_path.relative_to(root)}: missing paired metadata")

    for meta_path in metadata_files:
        md_path = meta_path.with_name(meta_path.name.removesuffix(".meta.json") + ".md")
        if not md_path.is_file():
            errors.append(f"{meta_path.relative_to(root)}: missing paired Markdown document")
            continue
        metadata, load_error = load_json(meta_path)
        if load_error:
            errors.append(load_error)
            continue
        if not isinstance(metadata, dict):
            errors.append(f"{meta_path.relative_to(root)}: metadata root must be an object")
            continue

        rel = meta_path.relative_to(root).as_posix()
        for issue in sorted(validator.iter_errors(metadata), key=lambda e: str(list(e.path))):
            location = ".".join(str(part) for part in issue.path) or "$"
            errors.append(f"{rel}:{location}: {issue.message}")

        document_id = metadata.get("document_id")
        if isinstance(document_id, str):
            if md_path.name != f"{document_id}.md":
                errors.append(f"{rel}: document_id does not match paired filename")
            if document_id in ids:
                errors.append(f"{rel}: duplicate document_id {document_id}")
            else:
                ids[document_id] = md_path

        try:
            digest = hashlib.sha256(md_path.read_bytes()).hexdigest()
        except OSError as exc:
            errors.append(f"{md_path.relative_to(root)}: cannot read bytes: {exc}")
            continue
        if metadata.get("content_sha256") != digest:
            errors.append(f"{rel}: content_sha256 mismatch; expected {digest}")
        records.append((str(document_id), metadata, meta_path))

    known = set(ids)
    for document_id, metadata, meta_path in records:
        refs: list[str] = []
        for field in ("parent_document_ids", "related_document_ids"):
            value = metadata.get(field, [])
            if isinstance(value, list):
                refs.extend(x for x in value if isinstance(x, str))
        reply = metadata.get("reply_to")
        if isinstance(reply, str):
            refs.append(reply)
        for ref in sorted(set(refs)):
            if ref == document_id:
                errors.append(f"{meta_path.relative_to(root)}: self-reference is forbidden")
            elif ref not in known:
                errors.append(f"{meta_path.relative_to(root)}: unresolved document reference {ref}")

    return sorted(set(errors))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository_root", nargs="?", default=".", type=Path)
    args = parser.parse_args()
    errors = validate_repository(args.repository_root)
    if errors:
        print("EAX validation: FAILED")
        for item in errors:
            print(f"- {item}")
        return 1
    print("EAX validation: PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
