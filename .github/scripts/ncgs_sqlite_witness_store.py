"""SQLite-backed local witness prototype for NCGS lifecycle event custody.

This is a research backend, not an independently administered trust domain.
Event semantic/JCS verification and actor authority are upstream obligations.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import sqlite3
from typing import Callable


class WitnessStoreError(RuntimeError):
    pass


class StaleWitnessHead(WitnessStoreError):
    pass


class EventIdConflict(WitnessStoreError):
    pass


class WitnessIntegrityError(WitnessStoreError):
    pass


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"DUPLICATE_JSON_KEY:{key}")
        result[key] = value
    return result


def decode_event(raw_event: bytes) -> dict:
    if type(raw_event) is not bytes:
        raise WitnessStoreError("EVENT_MUST_BE_RAW_BYTES")
    try:
        event = json.loads(raw_event.decode("utf-8"), object_pairs_hook=_unique_object)
    except (UnicodeDecodeError, ValueError, TypeError) as exc:
        raise WitnessStoreError("EVENT_JSON_INVALID") from exc
    if type(event) is not dict:
        raise WitnessStoreError("EVENT_MUST_BE_OBJECT")
    required = ("event_id", "sequence", "previous_event_hash", "event_hash")
    if any(key not in event for key in required):
        raise WitnessStoreError("EVENT_IDENTITY_FIELDS_MISSING")
    if not isinstance(event["event_id"], str) or not event["event_id"]:
        raise WitnessStoreError("EVENT_ID_INVALID")
    if type(event["sequence"]) is not int or event["sequence"] < 1:
        raise WitnessStoreError("EVENT_SEQUENCE_INVALID")
    if event["previous_event_hash"] is not None and (
        not isinstance(event["previous_event_hash"], str) or not event["previous_event_hash"]
    ):
        raise WitnessStoreError("PREVIOUS_EVENT_HASH_INVALID")
    if not isinstance(event["event_hash"], str) or not event["event_hash"]:
        raise WitnessStoreError("EVENT_HASH_INVALID")
    return event


def raw_sha256(raw_event: bytes) -> str:
    return hashlib.sha256(raw_event).hexdigest()


@dataclass(frozen=True)
class WitnessReceipt:
    stream_id: str
    sequence: int
    event_id: str
    event_hash: str
    previous_event_hash: str | None
    raw_sha256: str
    generation: int


@dataclass(frozen=True)
class WitnessEntry:
    sequence: int
    event_id: str
    event_hash: str
    previous_event_hash: str | None
    raw_event: bytes
    raw_sha256: str
    generation: int


class SQLiteWitnessStore:
    """A separate SQLite file holding a monotonic append-only witness log."""

    SCHEMA_VERSION = 1

    def __init__(self, database_path: str, stream_id: str):
        if not stream_id:
            raise ValueError("STREAM_ID_REQUIRED")
        self.database_path = database_path
        self.stream_id = stream_id
        self._fault_hook: Callable[[str], None] | None = None
        self._connection = sqlite3.connect(
            database_path, timeout=15.0, isolation_level=None
        )
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys=ON")
        self._connection.execute("PRAGMA busy_timeout=15000")
        self._connection.execute("PRAGMA journal_mode=WAL")
        self._connection.execute("PRAGMA synchronous=FULL")
        try:
            self._initialize_schema()
            self.verify()
        except Exception:
            self._connection.close()
            raise

    def _initialize_schema(self) -> None:
        self._connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS witness_meta (
                singleton INTEGER PRIMARY KEY CHECK (singleton=1),
                schema_version INTEGER NOT NULL,
                stream_id TEXT NOT NULL,
                sequence INTEGER NOT NULL CHECK (sequence>=0),
                head_hash TEXT,
                generation INTEGER NOT NULL CHECK (generation>=0)
            );

            CREATE TABLE IF NOT EXISTS witness_events (
                sequence INTEGER PRIMARY KEY CHECK (sequence>=1),
                event_id TEXT NOT NULL UNIQUE,
                event_hash TEXT NOT NULL UNIQUE,
                previous_event_hash TEXT,
                raw_event BLOB NOT NULL,
                raw_sha256 TEXT NOT NULL,
                generation INTEGER NOT NULL UNIQUE
            );

            CREATE TRIGGER IF NOT EXISTS witness_events_no_update
            BEFORE UPDATE ON witness_events
            BEGIN
                SELECT RAISE(ABORT,'WITNESS_EVENT_IMMUTABLE');
            END;

            CREATE TRIGGER IF NOT EXISTS witness_events_no_delete
            BEFORE DELETE ON witness_events
            BEGIN
                SELECT RAISE(ABORT,'WITNESS_EVENT_IMMUTABLE');
            END;

            CREATE TRIGGER IF NOT EXISTS witness_meta_identity_immutable
            BEFORE UPDATE OF schema_version,stream_id ON witness_meta
            BEGIN
                SELECT RAISE(ABORT,'WITNESS_IDENTITY_IMMUTABLE');
            END;

            CREATE TRIGGER IF NOT EXISTS witness_meta_no_delete
            BEFORE DELETE ON witness_meta
            BEGIN
                SELECT RAISE(ABORT,'WITNESS_META_IMMUTABLE');
            END;
            """
        )
        row = self._connection.execute(
            "SELECT singleton FROM witness_meta WHERE singleton=1"
        ).fetchone()
        if row is None:
            count = self._connection.execute(
                "SELECT COUNT(*) AS n FROM witness_events"
            ).fetchone()["n"]
            if count:
                raise WitnessIntegrityError("EVENTS_EXIST_WITHOUT_WITNESS_META")
            self._connection.execute(
                """INSERT INTO witness_meta
                   (singleton,schema_version,stream_id,sequence,head_hash,generation)
                   VALUES (1,?,?,0,NULL,0)""",
                (self.SCHEMA_VERSION,self.stream_id),
            )

    def _meta(self):
        row = self._connection.execute(
            """SELECT schema_version,stream_id,sequence,head_hash,generation
               FROM witness_meta WHERE singleton=1"""
        ).fetchone()
        if row is None:
            raise WitnessIntegrityError("WITNESS_META_MISSING")
        if row["schema_version"] != self.SCHEMA_VERSION:
            raise WitnessIntegrityError("WITNESS_SCHEMA_VERSION_MISMATCH")
        if row["stream_id"] != self.stream_id:
            raise WitnessIntegrityError("WITNESS_STREAM_ID_MISMATCH")
        return row

    @property
    def head(self) -> tuple[int, str | None]:
        row = self._meta()
        return row["sequence"], row["head_hash"]

    @property
    def events(self) -> tuple[bytes, ...]:
        return tuple(entry.raw_event for entry in self.verify())

    def _read_entries(self) -> tuple[WitnessEntry, ...]:
        rows = self._connection.execute(
            """SELECT sequence,event_id,event_hash,previous_event_hash,
                      raw_event,raw_sha256,generation
               FROM witness_events ORDER BY sequence"""
        ).fetchall()
        entries = []
        previous = None
        seen_ids = set()
        for expected_sequence, row in enumerate(rows, start=1):
            raw = bytes(row["raw_event"])
            event = decode_event(raw)
            if row["sequence"] != expected_sequence or event["sequence"] != expected_sequence:
                raise WitnessIntegrityError("WITNESS_SEQUENCE_DISCONTINUITY")
            if event["event_id"] != row["event_id"] or event["event_hash"] != row["event_hash"]:
                raise WitnessIntegrityError("WITNESS_EVENT_ROW_IDENTITY_MISMATCH")
            if row["event_id"] in seen_ids:
                raise WitnessIntegrityError("WITNESS_DUPLICATE_EVENT_ID")
            seen_ids.add(row["event_id"])
            if event["previous_event_hash"] != previous or row["previous_event_hash"] != previous:
                raise WitnessIntegrityError("WITNESS_PREVIOUS_HASH_MISMATCH")
            digest = raw_sha256(raw)
            if row["raw_sha256"] != digest:
                raise WitnessIntegrityError("WITNESS_RAW_BYTES_DIGEST_MISMATCH")
            if row["generation"] != expected_sequence:
                raise WitnessIntegrityError("WITNESS_GENERATION_DISCONTINUITY")
            entries.append(
                WitnessEntry(
                    row["sequence"],row["event_id"],row["event_hash"],
                    row["previous_event_hash"],raw,digest,row["generation"]
                )
            )
            previous = row["event_hash"]
        return tuple(entries)

    def verify(self) -> tuple[WitnessEntry, ...]:
        meta = self._meta()
        entries = self._read_entries()
        expected_head = entries[-1].event_hash if entries else None
        if meta["sequence"] != len(entries):
            raise WitnessIntegrityError("WITNESS_META_SEQUENCE_MISMATCH")
        if meta["head_hash"] != expected_head:
            raise WitnessIntegrityError("WITNESS_META_HEAD_MISMATCH")
        if meta["generation"] != len(entries):
            raise WitnessIntegrityError("WITNESS_META_GENERATION_MISMATCH")
        return entries

    def verify_anchor(self, expected_sequence: int, expected_head_hash: str | None) -> None:
        actual = self.head
        if actual != (expected_sequence, expected_head_hash):
            raise WitnessIntegrityError("EXTERNAL_ANCHOR_MISMATCH")

    @staticmethod
    def _receipt(stream_id: str, entry: WitnessEntry) -> WitnessReceipt:
        return WitnessReceipt(
            stream_id,entry.sequence,entry.event_id,entry.event_hash,
            entry.previous_event_hash,entry.raw_sha256,entry.generation
        )

    def lookup_event(self, event_id: str) -> WitnessReceipt | None:
        entries = self.verify()
        for entry in entries:
            if entry.event_id == event_id:
                return self._receipt(self.stream_id,entry)
        return None

    def append(
        self,
        raw_event: bytes,
        expected_sequence: int,
        expected_head_hash: str | None,
    ) -> WitnessReceipt:
        event = decode_event(raw_event)
        digest = raw_sha256(raw_event)
        self._connection.execute("BEGIN IMMEDIATE")
        try:
            entries = self.verify()
            existing = self._connection.execute(
                """SELECT sequence,event_id,event_hash,previous_event_hash,
                          raw_event,raw_sha256,generation
                   FROM witness_events WHERE event_id=?""",
                (event["event_id"],),
            ).fetchone()
            if existing is not None:
                if bytes(existing["raw_event"]) != raw_event or existing["raw_sha256"] != digest:
                    raise EventIdConflict("EVENT_ID_REUSED_WITH_DIFFERENT_BYTES")
                entry = WitnessEntry(
                    existing["sequence"],existing["event_id"],existing["event_hash"],
                    existing["previous_event_hash"],bytes(existing["raw_event"]),
                    existing["raw_sha256"],existing["generation"]
                )
                self._connection.execute("ROLLBACK")
                return self._receipt(self.stream_id,entry)

            current_sequence = len(entries)
            current_head = entries[-1].event_hash if entries else None
            if (expected_sequence,expected_head_hash) != (current_sequence,current_head):
                raise StaleWitnessHead("EXPECTED_WITNESS_HEAD_STALE")
            if event["sequence"] != current_sequence + 1:
                raise WitnessStoreError("EVENT_SEQUENCE_NOT_NEXT")
            if event["previous_event_hash"] != current_head:
                raise WitnessStoreError("EVENT_PREVIOUS_HASH_MISMATCH")

            generation = current_sequence + 1
            self._connection.execute(
                """INSERT INTO witness_events
                   (sequence,event_id,event_hash,previous_event_hash,raw_event,raw_sha256,generation)
                   VALUES (?,?,?,?,?,?,?)""",
                (
                    event["sequence"],event["event_id"],event["event_hash"],
                    event["previous_event_hash"],sqlite3.Binary(raw_event),digest,generation
                ),
            )
            if self._fault_hook:
                self._fault_hook("after_event_insert")

            updated = self._connection.execute(
                """UPDATE witness_meta SET sequence=?,head_hash=?,generation=?
                   WHERE singleton=1 AND sequence=? AND head_hash IS ?""",
                (event["sequence"],event["event_hash"],generation,current_sequence,current_head),
            )
            if updated.rowcount != 1:
                raise StaleWitnessHead("WITNESS_COMPARE_AND_SWAP_FAILED")
            if self._fault_hook:
                self._fault_hook("after_meta_update")

            self._connection.execute("COMMIT")
            receipt = WitnessReceipt(
                self.stream_id,event["sequence"],event["event_id"],event["event_hash"],
                event["previous_event_hash"],digest,generation
            )
            if self._fault_hook:
                self._fault_hook("after_commit")
            return receipt
        except Exception:
            if self._connection.in_transaction:
                self._connection.execute("ROLLBACK")
            raise

    def close(self) -> None:
        self._connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
