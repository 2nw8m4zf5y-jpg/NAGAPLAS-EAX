"""Versioned, immutable SQLite snapshots for NCVES dependency graph records."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
_TABLE = "dependency_snapshots"


def canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def _validate_records(records: Any) -> list[dict[str, Any]]:
    if not isinstance(records, list) or not records:
        raise ValueError("dependency snapshot records must be a non-empty list")
    seen: set[str] = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise ValueError(f"dependency snapshot record {index} must be an object")
        record_id = record.get("relation_id", record.get("id"))
        if not isinstance(record_id, str) or not record_id.strip():
            raise ValueError(f"dependency snapshot record {index} has no stable identity")
        if record_id in seen:
            raise ValueError("dependency snapshot contains duplicate record identities")
        seen.add(record_id)
    return records


def _fsync_path(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _fsync_directory(path: Path) -> None:
    try:
        descriptor = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def write_snapshot(database_path: str | Path, graph_id: str, records: Any) -> dict[str, Any]:
    """Commit one immutable snapshot; exact repeats are idempotent, conflicts fail closed."""
    if not isinstance(graph_id, str) or not graph_id.strip():
        raise ValueError("dependency snapshot graph_id must be non-empty")
    validated = _validate_records(records)
    payload = canonical_json_bytes(
        {"graph_id": graph_id, "records": validated, "schema_version": SCHEMA_VERSION}
    )
    digest = hashlib.sha256(payload).hexdigest()
    database = Path(database_path)
    database.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(database), timeout=5.0, isolation_level=None)
    created = False
    try:
        connection.execute("PRAGMA journal_mode=DELETE")
        connection.execute("PRAGMA synchronous=FULL")
        connection.execute("PRAGMA busy_timeout=5000")
        user_version = connection.execute("PRAGMA user_version").fetchone()[0]
        if user_version not in (0, SCHEMA_VERSION):
            raise ValueError("unsupported dependency snapshot database schema")
        connection.execute("BEGIN IMMEDIATE")
        connection.execute(
            f"""CREATE TABLE IF NOT EXISTS {_TABLE} (
                graph_id TEXT PRIMARY KEY NOT NULL,
                schema_version INTEGER NOT NULL,
                record_count INTEGER NOT NULL CHECK(record_count > 0),
                payload BLOB NOT NULL,
                payload_sha256 TEXT NOT NULL
            )"""
        )
        existing = connection.execute(
            f"SELECT schema_version, record_count, payload, payload_sha256 "
            f"FROM {_TABLE} WHERE graph_id = ?",
            (graph_id,),
        ).fetchone()
        if existing is not None:
            same = (
                existing[0] == SCHEMA_VERSION
                and existing[1] == len(validated)
                and bytes(existing[2]) == payload
                and existing[3] == digest
            )
            if not same:
                raise ValueError("dependency snapshot identity is immutable; conflicting rewrite rejected")
        else:
            connection.execute(
                f"INSERT INTO {_TABLE} "
                "(graph_id, schema_version, record_count, payload, payload_sha256) "
                "VALUES (?, ?, ?, ?, ?)",
                (graph_id, SCHEMA_VERSION, len(validated), sqlite3.Binary(payload), digest),
            )
            created = True
        connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
        connection.execute("COMMIT")
    except Exception:
        if connection.in_transaction:
            connection.execute("ROLLBACK")
        raise
    finally:
        connection.close()

    _fsync_path(database)
    _fsync_directory(database.parent)
    return {
        "graph_id": graph_id,
        "schema_version": SCHEMA_VERSION,
        "record_count": len(validated),
        "payload_sha256": digest,
        "created": created,
        "database_size_bytes": database.stat().st_size,
    }


def read_snapshot(database_path: str | Path, graph_id: str) -> dict[str, Any]:
    """Reopen a committed snapshot read-only and verify schema, digest and canonical bytes."""
    database = Path(database_path).resolve()
    if not database.is_file():
        raise FileNotFoundError("dependency snapshot database is missing")
    uri = f"file:{database.as_posix()}?mode=ro"
    connection = sqlite3.connect(uri, uri=True, timeout=5.0)
    try:
        check = connection.execute("PRAGMA quick_check").fetchone()
        if not check or check[0] != "ok":
            raise ValueError("dependency snapshot SQLite integrity check failed")
        user_version = connection.execute("PRAGMA user_version").fetchone()[0]
        if user_version != SCHEMA_VERSION:
            raise ValueError("unsupported dependency snapshot database schema")
        row = connection.execute(
            f"SELECT schema_version, record_count, payload, payload_sha256 "
            f"FROM {_TABLE} WHERE graph_id = ?",
            (graph_id,),
        ).fetchone()
        if row is None:
            raise KeyError("dependency snapshot graph_id was not found")
        schema_version, record_count, raw_payload, expected_digest = row
        payload = bytes(raw_payload)
        actual_digest = hashlib.sha256(payload).hexdigest()
        if schema_version != SCHEMA_VERSION:
            raise ValueError("dependency snapshot row schema version mismatch")
        if actual_digest != expected_digest:
            raise ValueError("dependency snapshot payload SHA-256 mismatch")
        decoded = json.loads(payload.decode("utf-8"))
        if not isinstance(decoded, dict) or set(decoded) != {"graph_id", "records", "schema_version"}:
            raise ValueError("dependency snapshot payload envelope is invalid")
        if decoded["graph_id"] != graph_id or decoded["schema_version"] != SCHEMA_VERSION:
            raise ValueError("dependency snapshot payload identity mismatch")
        records = _validate_records(decoded["records"])
        if len(records) != record_count:
            raise ValueError("dependency snapshot record count mismatch")
        if canonical_json_bytes(decoded) != payload:
            raise ValueError("dependency snapshot payload is not canonical JSON")
        return {
            "graph_id": graph_id,
            "schema_version": SCHEMA_VERSION,
            "record_count": record_count,
            "payload_sha256": actual_digest,
            "records": records,
            "database_size_bytes": database.stat().st_size,
        }
    finally:
        connection.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    writer = subparsers.add_parser("write")
    writer.add_argument("--db", required=True)
    writer.add_argument("--input", required=True)
    reader = subparsers.add_parser("read")
    reader.add_argument("--db", required=True)
    reader.add_argument("--graph-id", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "write":
            source = json.loads(Path(args.input).read_text(encoding="utf-8"))
            if not isinstance(source, dict) or set(source) != {"graph_id", "records"}:
                raise ValueError("writer input envelope is invalid")
            result = write_snapshot(args.db, source["graph_id"], source["records"])
            result["writer_pid"] = os.getpid()
        else:
            result = read_snapshot(args.db, args.graph_id)
            result["reader_pid"] = os.getpid()
        sys.stdout.write(json.dumps(result, ensure_ascii=False, sort_keys=True) + "\n")
        return 0
    except Exception as exc:
        sys.stderr.write(f"{type(exc).__name__}: {exc}\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
