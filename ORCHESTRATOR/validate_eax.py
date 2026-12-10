#!/usr/bin/env python3
"""Read-only EAX exchange and registry validator. It never edits repository content."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from protocol_validation import derive_exchange_state, validate_issue_handoff

SCHEMA_PATH = Path("SCHEMAS/document-metadata.schema.json")
EXCHANGE_PATH = Path("EXCHANGE")
REGISTRY_SPECS = (
    ("evidence", Path("SCHEMAS/evidence-record.schema.json"), Path("REGISTRIES/evidence"), "ev_id"),
    ("decisions", Path("SCHEMAS/decision-record.schema.json"), Path("REGISTRIES/decisions"), "dec_id"),
    ("issues", Path("SCHEMAS/issue-record.schema.json"), Path("REGISTRIES/issues"), "issue_id"),
)


def load_json(path: Path) -> tuple[Any | None, str | None]:
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return None, f"{path.as_posix()}: invalid UTF-8 JSON: {exc}"


def build_validator(root: Path, schema_path: Path, errors: list[str]):
    schema, error = load_json(root / schema_path)
    if error:
        errors.append(error)
        return None
    try:
        Draft202012Validator.check_schema(schema)
    except Exception as exc:
        errors.append(f"{schema_path.as_posix()}: invalid JSON Schema: {exc}")
        return None
    return Draft202012Validator(schema, format_checker=FormatChecker())


def validate_repository(root: Path, expected_source_commit_sha: str | None = None) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    metadata_validator = build_validator(root, SCHEMA_PATH, errors)
    if metadata_validator is None:
        return sorted(set(errors))

    exchange = root / EXCHANGE_PATH
    markdown_files = sorted(p for p in exchange.rglob("*.md") if p.is_file()) if exchange.exists() else []
    metadata_files = sorted(p for p in exchange.rglob("*.meta.json") if p.is_file()) if exchange.exists() else []
    document_ids: dict[str, Path] = {}
    document_records: list[tuple[str, dict[str, Any], Path]] = []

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
        for issue in sorted(metadata_validator.iter_errors(metadata), key=lambda e: str(list(e.path))):
            location = ".".join(str(part) for part in issue.path) or "$"
            errors.append(f"{rel}:{location}: {issue.message}")

        document_id = metadata.get("document_id")
        if isinstance(document_id, str):
            if md_path.name != f"{document_id}.md":
                errors.append(f"{rel}: document_id does not match paired filename")
            if document_id in document_ids:
                errors.append(f"{rel}: duplicate document_id {document_id}")
            else:
                document_ids[document_id] = md_path

        try:
            digest = hashlib.sha256(md_path.read_bytes()).hexdigest()
        except OSError as exc:
            errors.append(f"{md_path.relative_to(root)}: cannot read bytes: {exc}")
            continue
        if metadata.get("content_sha256") != digest:
            errors.append(f"{rel}: content_sha256 mismatch; expected {digest}")
        document_records.append((str(document_id), metadata, meta_path))

    known_documents = set(document_ids)
    for document_id, metadata, meta_path in document_records:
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
            elif ref not in known_documents:
                errors.append(f"{meta_path.relative_to(root)}: unresolved document reference {ref}")

    registry_ids: dict[str, set[str]] = {"evidence": set(), "decisions": set(), "issues": set()}
    registry_records: dict[str, list[tuple[str, dict[str, Any], Path]]] = {
        "evidence": [], "decisions": [], "issues": []
    }
    for kind, schema_path, directory_rel, id_field in REGISTRY_SPECS:
        directory = root / directory_rel
        if not directory.exists():
            continue
        registry_validator = build_validator(root, schema_path, errors)
        if registry_validator is None:
            continue
        for record_path in sorted(directory.glob("*.json")):
            if not record_path.is_file():
                continue
            record, load_error = load_json(record_path)
            if load_error:
                errors.append(load_error)
                continue
            if not isinstance(record, dict):
                errors.append(f"{record_path.relative_to(root)}: registry record root must be an object")
                continue
            rel = record_path.relative_to(root).as_posix()
            for issue in sorted(registry_validator.iter_errors(record), key=lambda e: str(list(e.path))):
                location = ".".join(str(part) for part in issue.path) or "$"
                errors.append(f"{rel}:{location}: {issue.message}")
            record_id = record.get(id_field)
            if isinstance(record_id, str):
                if record_path.stem != record_id:
                    errors.append(f"{rel}: {id_field} does not match filename")
                if record_id in registry_ids[kind]:
                    errors.append(f"{rel}: duplicate {id_field} {record_id}")
                registry_ids[kind].add(record_id)
                registry_records[kind].append((record_id, record, record_path))

    for kind, records in registry_records.items():
        for record_id, record, record_path in records:
            rel = record_path.relative_to(root)
            if kind == "evidence":
                document_fields = ("related_document_ids",)
            elif kind == "decisions":
                document_fields = ("source_document_ids",)
            else:
                document_fields = (
                    "source_document_ids", "response_document_ids",
                    "reverification_document_ids", "resolution_document_ids",
                )
            for field in document_fields:
                refs = record.get(field, [])
                if isinstance(refs, list):
                    for ref in refs:
                        if isinstance(ref, str) and ref not in known_documents:
                            errors.append(f"{rel}: unresolved document reference {ref}")
            if kind == "decisions":
                for ref in record.get("supersedes", []):
                    if isinstance(ref, str):
                        if ref == record_id:
                            errors.append(f"{rel}: decision cannot supersede itself")
                        elif ref not in registry_ids["decisions"]:
                            errors.append(f"{rel}: unresolved decision reference {ref}")
            if kind == "issues":
                for ref in record.get("evidence_ids", []):
                    if isinstance(ref, str) and ref not in registry_ids["evidence"]:
                        errors.append(f"{rel}: unresolved evidence reference {ref}")

    errors.extend(validate_issue_handoff(
        root=root,
        known_documents=known_documents,
        evidence_records=registry_records["evidence"],
        issue_records=registry_records["issues"],
        expected_source_commit_sha=expected_source_commit_sha,
    ))
    return sorted(set(errors))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository_root", nargs="?", default=".", type=Path)
    parser.add_argument("--expected-source-commit", help="trusted pinned source commit SHA; freshness is not checked when omitted")
    args = parser.parse_args()
    errors = validate_repository(args.repository_root, args.expected_source_commit)
    if errors:
        print("EAX validation: FAILED")
        for item in errors:
            print(f"- {item}")
        return 1
    print("EAX validation: PASSED")
    if args.expected_source_commit:
        print(f"Source commit pin: VERIFIED ({args.expected_source_commit})")
    else:
        print("Source commit freshness: NOT CHECKED (no trusted --expected-source-commit supplied)")
    print("Derived exchange state:")
    print(json.dumps(derive_exchange_state(args.repository_root), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
