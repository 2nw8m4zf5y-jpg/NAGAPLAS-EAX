"""SQLite transactional prototype for NCGS lifecycle event persistence.

Research-only reference implementation. The trusted head/sequence are supplied
by an external checkpoint authority; this SQLite database is not itself a
tamper-proof witness.
"""
from dataclasses import dataclass
import sqlite3
from typing import Any

from ncgs_append_only_event_store_model import (
    EventStoreSnapshot,
    append_event,
    validate_store_snapshot,
)
from ncgs_event_chain_oracle import parse_event_bytes


class EventStoreError(RuntimeError):
    pass


class StaleWriteError(EventStoreError):
    pass


class StoreIntegrityError(EventStoreError):
    pass


@dataclass(frozen=True)
class StoredAppend:
    event_id: str
    event_hash: str
    sequence: int


class SQLiteEventStore:
    def __init__(
        self,
        database_path: str,
        contract_id: str,
        contract_revision: str,
        spec_hash: str,
        event_schema: dict[str, Any],
        trusted_head_hash: str | None,
        trusted_sequence: int,
    ):
        self.database_path = database_path
        self.contract_id = contract_id
        self.contract_revision = contract_revision
        self.spec_hash = spec_hash
        self.event_schema = event_schema
        self.trusted_head_hash = trusted_head_hash
        self.trusted_sequence = trusted_sequence
        self._connection = sqlite3.connect(
            database_path, timeout=10.0, isolation_level=None
        )
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys=ON")
        self._connection.execute("PRAGMA journal_mode=WAL")
        self._connection.execute("PRAGMA synchronous=FULL")
        try:
            self._initialize_schema()
            self.validate_current()
        except Exception:
            self._connection.close()
            raise

    def _initialize_schema(self):
        self._connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS store_meta (
                singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
                contract_id TEXT NOT NULL,
                contract_revision TEXT NOT NULL,
                spec_hash TEXT NOT NULL,
                head_hash TEXT,
                sequence INTEGER NOT NULL CHECK (sequence >= 0),
                generation INTEGER NOT NULL CHECK (generation >= 0)
            );

            CREATE TABLE IF NOT EXISTS lifecycle_events (
                sequence INTEGER PRIMARY KEY CHECK (sequence >= 1),
                event_id TEXT NOT NULL UNIQUE,
                event_hash TEXT NOT NULL UNIQUE,
                raw_event BLOB NOT NULL
            );

            CREATE TRIGGER IF NOT EXISTS lifecycle_events_no_update
            BEFORE UPDATE ON lifecycle_events
            BEGIN
                SELECT RAISE(ABORT, 'LIFECYCLE_EVENT_IMMUTABLE');
            END;

            CREATE TRIGGER IF NOT EXISTS lifecycle_events_no_delete
            BEFORE DELETE ON lifecycle_events
            BEGIN
                SELECT RAISE(ABORT, 'LIFECYCLE_EVENT_IMMUTABLE');
            END;

            CREATE TRIGGER IF NOT EXISTS store_meta_identity_immutable
            BEFORE UPDATE OF contract_id, contract_revision, spec_hash ON store_meta
            BEGIN
                SELECT RAISE(ABORT, 'STORE_IDENTITY_IMMUTABLE');
            END;

            CREATE TRIGGER IF NOT EXISTS store_meta_no_delete
            BEFORE DELETE ON store_meta
            BEGIN
                SELECT RAISE(ABORT, 'STORE_META_IMMUTABLE');
            END;
            """
        )
        row = self._connection.execute(
            "SELECT singleton FROM store_meta WHERE singleton=1"
        ).fetchone()
        if row is None:
            event_count = self._connection.execute(
                "SELECT COUNT(*) AS n FROM lifecycle_events"
            ).fetchone()["n"]
            if event_count:
                raise StoreIntegrityError("EVENTS_EXIST_WITHOUT_STORE_METADATA")
            self._connection.execute(
                """INSERT INTO store_meta
                   (singleton,contract_id,contract_revision,spec_hash,head_hash,sequence,generation)
                   VALUES (1,?,?,?,?,0,0)""",
                (self.contract_id,self.contract_revision,self.spec_hash,None),
            )

    def _read_snapshot(self):
        rows = self._connection.execute(
            "SELECT sequence,event_id,event_hash,raw_event FROM lifecycle_events ORDER BY sequence"
        ).fetchall()
        raw_events = []
        for row in rows:
            raw = bytes(row["raw_event"])
            try:
                event = parse_event_bytes(raw)
            except (UnicodeDecodeError, ValueError, TypeError) as exc:
                raise StoreIntegrityError(f"STORED_EVENT_INVALID:{type(exc).__name__}") from exc
            if (
                event.get("sequence") != row["sequence"]
                or event.get("event_id") != row["event_id"]
                or event.get("event_hash") != row["event_hash"]
            ):
                raise StoreIntegrityError("EVENT_ROW_METADATA_MISMATCH")
            raw_events.append(raw)
        return EventStoreSnapshot(
            self.contract_id,
            self.contract_revision,
            self.spec_hash,
            tuple(raw_events),
        )

    def validate_current(self):
        row = self._connection.execute(
            """SELECT contract_id,contract_revision,spec_hash,head_hash,sequence
               FROM store_meta WHERE singleton=1"""
        ).fetchone()
        if row is None:
            raise StoreIntegrityError("STORE_METADATA_MISSING")
        if (
            row["contract_id"] != self.contract_id
            or row["contract_revision"] != self.contract_revision
            or row["spec_hash"] != self.spec_hash
        ):
            raise StoreIntegrityError("STORE_IDENTITY_MISMATCH")
        if row["head_hash"] != self.trusted_head_hash or row["sequence"] != self.trusted_sequence:
            raise StaleWriteError("STORE_HEAD_DIFFERS_FROM_TRUSTED_CHECKPOINT")
        snapshot = self._read_snapshot()
        errors = validate_store_snapshot(
            snapshot,
            self.trusted_head_hash,
            self.trusted_sequence,
            self.event_schema,
        )
        if errors:
            raise StoreIntegrityError("STORE_CHAIN_INVALID:" + "|".join(errors))
        return snapshot

    def append(self, raw_event: bytes, expected_head_hash: str | None, expected_sequence: int):
        if type(raw_event) is not bytes:
            raise EventStoreError("CANDIDATE_EVENT_NOT_RAW_BYTES")
        if expected_head_hash != self.trusted_head_hash or expected_sequence != self.trusted_sequence:
            raise StaleWriteError("STALE_EXPECTED_HEAD_OR_SEQUENCE")

        self._connection.execute("BEGIN IMMEDIATE")
        try:
            snapshot = self.validate_current()
            result = append_event(
                snapshot,
                raw_event,
                expected_head_hash,
                self.trusted_head_hash,
                self.trusted_sequence,
                self.event_schema,
            )
            if not result.accepted:
                raise EventStoreError("APPEND_REJECTED:" + "|".join(result.errors))

            event = parse_event_bytes(raw_event)
            self._connection.execute(
                """INSERT INTO lifecycle_events(sequence,event_id,event_hash,raw_event)
                   VALUES (?,?,?,?)""",
                (event["sequence"],event["event_id"],event["event_hash"],sqlite3.Binary(raw_event)),
            )
            updated = self._connection.execute(
                """UPDATE store_meta
                   SET head_hash=?, sequence=?, generation=generation+1
                   WHERE singleton=1 AND head_hash IS ? AND sequence=?""",
                (result.next_head_hash,result.next_sequence,expected_head_hash,expected_sequence),
            )
            if updated.rowcount != 1:
                raise StaleWriteError("COMPARE_AND_SWAP_FAILED")
            self._connection.execute("COMMIT")
        except Exception:
            if self._connection.in_transaction:
                self._connection.execute("ROLLBACK")
            raise

        self.trusted_head_hash = result.next_head_hash
        self.trusted_sequence = result.next_sequence
        return StoredAppend(event["event_id"],event["event_hash"],event["sequence"])

    def read_raw_events(self):
        return self.validate_current().events

    def close(self):
        self._connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
