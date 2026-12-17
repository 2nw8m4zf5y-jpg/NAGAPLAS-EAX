"""SQLite-backed append-only NCVES event storage.

The database must live on a persistent local filesystem. SQLite WAL provides
atomic commits and process-safe writer serialization on one host; it is not a
multi-host database or a substitute for a durable shared database service.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
from typing import Any, Callable

SCHEMA_VERSION = 1
APPLICATION_ID = 0x4E435645
GENESIS_HASH = hashlib.sha256(b"NCVES_EVENT_STORE_V1_GENESIS").hexdigest()
_HASH_PREFIX = b"NCVES_EVENT_V1\0"


class EventStoreError(RuntimeError):
    """Base error for event-store failures."""


class ConcurrencyConflict(EventStoreError):
    """The caller's expected stream version or state is stale."""


class IdempotencyConflict(EventStoreError):
    """An event ID was reused for a different immutable event."""


class StoreCorruptionError(EventStoreError):
    """The database, event chain, or persisted projection is inconsistent."""


class StoreBusyError(EventStoreError):
    """SQLite could not acquire its writer lock within the configured timeout."""


def _canonical_json(value: Any) -> str:
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise EventStoreError(f"Value is not canonical JSON: {exc}") from exc


def _decode_canonical(value: str, label: str) -> Any:
    try:
        decoded = json.loads(value)
    except (TypeError, json.JSONDecodeError) as exc:
        raise StoreCorruptionError(f"{label} is not valid JSON") from exc
    if _canonical_json(decoded) != value:
        raise StoreCorruptionError(f"{label} is not canonically serialized")
    return decoded


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def _event_digest(*, stream_id: str, sequence: int, event_id: str,
                  event_type: str, payload_json: str, state_after_json: str,
                  previous_hash: str, created_at: str) -> str:
    envelope = {
        "stream_id": stream_id,
        "sequence": sequence,
        "event_id": event_id,
        "event_type": event_type,
        "payload": _decode_canonical(payload_json, "event payload"),
        "state_after": _decode_canonical(state_after_json, "event state"),
        "previous_hash": previous_hash,
        "created_at": created_at,
    }
    return hashlib.sha256(_HASH_PREFIX + _canonical_json(envelope).encode("utf-8")).hexdigest()


class SQLiteEventStore:
    """Append-only event log with atomic snapshots, CAS and recovery.

    Each append is one BEGIN IMMEDIATE transaction: event insertion and stream
    projection update either both commit or neither commits. Event IDs are
    global idempotency keys. A caller must reload and recompute after a CAS
    conflict; the store never silently overwrites a concurrent update.
    """

    def __init__(self, path: str | Path, *, busy_timeout_ms: int = 5000,
                 fault_hook: Callable[[str], None] | None = None):
        self._configure(path, busy_timeout_ms, fault_hook)
        if not self.path.is_file():
            raise StoreCorruptionError(f"Existing event-store database does not exist: {self.path}")
        self._validate_existing()

    def _configure(self, path: str | Path, busy_timeout_ms: int,
                   fault_hook: Callable[[str], None] | None) -> None:
        raw_path = str(path)
        if raw_path == ":memory:" or raw_path.startswith("file:"):
            raise ValueError("A durable local filesystem database path is required")
        if busy_timeout_ms < 0:
            raise ValueError("busy_timeout_ms must be non-negative")
        self.path = Path(raw_path).expanduser().resolve()
        self.busy_timeout_ms = busy_timeout_ms
        self._fault_hook = fault_hook

    @classmethod
    def create_new(cls, path: str | Path, *, busy_timeout_ms: int = 5000,
                   fault_hook: Callable[[str], None] | None = None) -> "SQLiteEventStore":
        instance = cls.__new__(cls)
        instance._configure(path, busy_timeout_ms, fault_hook)
        if instance.path.exists():
            raise FileExistsError(f"Refusing to initialize an existing database: {instance.path}")
        instance.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            instance._initialize()
            instance._validate_existing()
        except Exception:
            for suffix in ("", "-wal", "-shm"):
                try:
                    Path(str(instance.path) + suffix).unlink(missing_ok=True)
                except OSError:
                    pass
            raise
        return instance

    @classmethod
    def open_existing(cls, path: str | Path, *, busy_timeout_ms: int = 5000,
                      fault_hook: Callable[[str], None] | None = None) -> "SQLiteEventStore":
        return cls(path, busy_timeout_ms=busy_timeout_ms, fault_hook=fault_hook)

    def _connect(self, *, readonly: bool = False) -> sqlite3.Connection:
        target = self.path.as_uri() + "?mode=ro" if readonly else str(self.path)
        connection = sqlite3.connect(target, uri=readonly,
            timeout=self.busy_timeout_ms / 1000, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute(f"PRAGMA busy_timeout = {int(self.busy_timeout_ms)}")
        connection.execute("PRAGMA synchronous = FULL")
        return connection

    def _validate_existing(self) -> None:
        connection = self._connect(readonly=True)
        try:
            connection.execute("BEGIN")
            self._check_database(connection)
            connection.rollback()
        except sqlite3.DatabaseError as exc:
            raise StoreCorruptionError(f"Unrecognized or malformed event-store database: {exc}") from exc
        finally:
            connection.close()

    def _initialize(self) -> None:
        connection = self._connect()
        try:
            mode = connection.execute("PRAGMA journal_mode = WAL").fetchone()[0]
            if str(mode).lower() != "wal":
                raise EventStoreError(f"SQLite WAL mode unavailable: {mode}")
            connection.execute("BEGIN IMMEDIATE")
            try:
                version = int(connection.execute("PRAGMA user_version").fetchone()[0])
                application_id = int(connection.execute("PRAGMA application_id").fetchone()[0])
                if version not in (0, SCHEMA_VERSION):
                    raise StoreCorruptionError(f"Unsupported event-store schema version: {version}")
                if application_id not in (0, APPLICATION_ID):
                    raise StoreCorruptionError("Database belongs to a different application")
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS streams (
                        stream_id TEXT PRIMARY KEY,
                        version INTEGER NOT NULL CHECK(version >= 0),
                        head_hash TEXT NOT NULL CHECK(length(head_hash) = 64),
                        state_json TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                """)
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS events (
                        stream_id TEXT NOT NULL REFERENCES streams(stream_id),
                        sequence INTEGER NOT NULL CHECK(sequence >= 1),
                        event_id TEXT NOT NULL UNIQUE,
                        event_type TEXT NOT NULL,
                        payload_json TEXT NOT NULL,
                        state_after_json TEXT NOT NULL,
                        previous_hash TEXT NOT NULL CHECK(length(previous_hash) = 64),
                        event_hash TEXT NOT NULL CHECK(length(event_hash) = 64),
                        created_at TEXT NOT NULL,
                        PRIMARY KEY(stream_id, sequence)
                    )
                """)
                connection.execute("CREATE INDEX IF NOT EXISTS events_stream_event ON events(stream_id, event_id)")
                connection.execute("""CREATE TRIGGER IF NOT EXISTS events_no_update
                    BEFORE UPDATE ON events
                    BEGIN SELECT RAISE(ABORT, 'NCVES event history is immutable'); END""")
                connection.execute("""CREATE TRIGGER IF NOT EXISTS events_no_delete
                    BEFORE DELETE ON events
                    BEGIN SELECT RAISE(ABORT, 'NCVES event history is immutable'); END""")
                connection.execute(f"PRAGMA application_id = {APPLICATION_ID}")
                connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
                connection.commit()
            except Exception:
                connection.rollback()
                raise
        except sqlite3.OperationalError as exc:
            if "locked" in str(exc).lower() or "busy" in str(exc).lower():
                raise StoreBusyError(str(exc)) from exc
            raise
        finally:
            connection.close()

    @staticmethod
    def _validate_schema(connection: sqlite3.Connection) -> None:
        application_id = int(connection.execute("PRAGMA application_id").fetchone()[0])
        user_version = int(connection.execute("PRAGMA user_version").fetchone()[0])
        if application_id != APPLICATION_ID:
            raise StoreCorruptionError(f"Incorrect event-store application_id: {application_id}")
        if user_version != SCHEMA_VERSION:
            raise StoreCorruptionError(f"Unsupported event-store schema version: {user_version}")
        tables = {row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()}
        required = {"streams", "events"}
        if not required.issubset(tables):
            raise StoreCorruptionError(f"Required event-store tables are missing: {sorted(required - tables)}")
        columns = {
            "streams": {"stream_id", "version", "head_hash", "state_json", "updated_at"},
            "events": {"stream_id", "sequence", "event_id", "event_type", "payload_json",
                       "state_after_json", "previous_hash", "event_hash", "created_at"},
        }
        for table, expected in columns.items():
            actual = {row[1] for row in connection.execute(f"PRAGMA table_info({table})").fetchall()}
            if not expected.issubset(actual):
                raise StoreCorruptionError(f"Malformed {table} table; missing columns: {sorted(expected - actual)}")
        triggers = {row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='trigger'"
        ).fetchall()}
        if not {"events_no_update", "events_no_delete"}.issubset(triggers):
            raise StoreCorruptionError("Event-store immutability triggers are missing")

    def _inject(self, stage: str) -> None:
        if self._fault_hook is not None:
            self._fault_hook(stage)

    @staticmethod
    def _row_to_event(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "stream_id": row["stream_id"],
            "sequence": row["sequence"],
            "event_id": row["event_id"],
            "event_type": row["event_type"],
            "payload": _decode_canonical(row["payload_json"], "event payload"),
            "state_after": _decode_canonical(row["state_after_json"], "event state"),
            "previous_hash": row["previous_hash"],
            "event_hash": row["event_hash"],
            "created_at": row["created_at"],
        }

    def get_stream(self, stream_id: str) -> dict[str, Any] | None:
        connection = self._connect()
        try:
            row = connection.execute(
                "SELECT stream_id, version, head_hash, state_json, updated_at FROM streams WHERE stream_id = ?",
                (stream_id,),
            ).fetchone()
            if row is None:
                return None
            return {
                "stream_id": row["stream_id"],
                "version": row["version"],
                "head_hash": row["head_hash"],
                "state": _decode_canonical(row["state_json"], "stream state"),
                "updated_at": row["updated_at"],
            }
        finally:
            connection.close()

    def get_event(self, event_id: str) -> dict[str, Any] | None:
        connection = self._connect()
        try:
            row = connection.execute("SELECT * FROM events WHERE event_id = ?", (event_id,)).fetchone()
            return None if row is None else self._row_to_event(row)
        finally:
            connection.close()

    def read_events(self, stream_id: str) -> list[dict[str, Any]]:
        connection = self._connect()
        try:
            rows = connection.execute(
                "SELECT * FROM events WHERE stream_id = ? ORDER BY sequence", (stream_id,)
            ).fetchall()
            return [self._row_to_event(row) for row in rows]
        finally:
            connection.close()

    def append_event(self, *, stream_id: str, event_id: str, event_type: str,
                     payload: dict[str, Any], state_after: dict[str, Any],
                     expected_version: int, initial_state: dict[str, Any] | None = None,
                     expected_state: dict[str, Any] | None = None,
                     created_at: str | None = None) -> dict[str, Any]:
        if not all(isinstance(value, str) and value.strip()
                   for value in (stream_id, event_id, event_type)):
            raise ValueError("stream_id, event_id and event_type must be non-empty strings")
        if not isinstance(expected_version, int) or expected_version < 0:
            raise ValueError("expected_version must be a non-negative integer")
        if not isinstance(payload, dict) or not isinstance(state_after, dict):
            raise ValueError("payload and state_after must be JSON objects")
        payload_json = _canonical_json(payload)
        state_after_json = _canonical_json(state_after)
        initial_state_json = _canonical_json(initial_state if initial_state is not None else {})
        expected_state_json = None if expected_state is None else _canonical_json(expected_state)
        timestamp = created_at or _utc_now()
        connection = self._connect()
        try:
            try:
                connection.execute("BEGIN IMMEDIATE")
            except sqlite3.OperationalError as exc:
                if "locked" in str(exc).lower() or "busy" in str(exc).lower():
                    raise StoreBusyError(str(exc)) from exc
                raise
            try:
                self._check_database(connection)
                existing = connection.execute(
                    "SELECT * FROM events WHERE event_id = ?", (event_id,)
                ).fetchone()
                if existing is not None:
                    self._validate_stream(connection, existing["stream_id"])
                    same = (
                        existing["stream_id"] == stream_id
                        and existing["event_type"] == event_type
                        and existing["payload_json"] == payload_json
                        and existing["state_after_json"] == state_after_json
                    )
                    if not same:
                        raise IdempotencyConflict(f"Event ID {event_id} is already bound to different content")
                    result = self._row_to_event(existing)
                    result["idempotent"] = True
                    connection.rollback()
                    return result

                stream = self._validate_stream(connection, stream_id)
                if stream is None:
                    if expected_version != 0:
                        raise ConcurrencyConflict(
                            f"Stream {stream_id} does not exist; expected version {expected_version}"
                        )
                    connection.execute(
                        "INSERT INTO streams(stream_id, version, head_hash, state_json, updated_at) VALUES(?,0,?,?,?)",
                        (stream_id, GENESIS_HASH, initial_state_json, timestamp),
                    )
                    current_version, previous_hash, current_state_json = 0, GENESIS_HASH, initial_state_json
                else:
                    current_version = int(stream["version"])
                    previous_hash = stream["head_hash"]
                    current_state_json = stream["state_json"]

                if current_version != expected_version:
                    raise ConcurrencyConflict(
                        f"Stream {stream_id} version is {current_version}; expected {expected_version}"
                    )
                if expected_state_json is not None and current_state_json != expected_state_json:
                    raise ConcurrencyConflict(f"Stream {stream_id} state changed since it was read")

                sequence = current_version + 1
                event_hash = _event_digest(
                    stream_id=stream_id, sequence=sequence, event_id=event_id,
                    event_type=event_type, payload_json=payload_json,
                    state_after_json=state_after_json, previous_hash=previous_hash,
                    created_at=timestamp,
                )
                connection.execute("""
                    INSERT INTO events(
                        stream_id, sequence, event_id, event_type, payload_json,
                        state_after_json, previous_hash, event_hash, created_at
                    ) VALUES(?,?,?,?,?,?,?,?,?)
                """, (
                    stream_id, sequence, event_id, event_type, payload_json,
                    state_after_json, previous_hash, event_hash, timestamp,
                ))
                self._inject("after_event_insert")
                updated = connection.execute("""
                    UPDATE streams
                    SET version = ?, head_hash = ?, state_json = ?, updated_at = ?
                    WHERE stream_id = ? AND version = ? AND head_hash = ?
                """, (
                    sequence, event_hash, state_after_json, timestamp,
                    stream_id, current_version, previous_hash,
                ))
                if updated.rowcount != 1:
                    raise ConcurrencyConflict(f"Stream {stream_id} compare-and-swap failed")
                self._inject("after_stream_update")
                self._inject("before_commit")
                connection.commit()
                result = {
                    "stream_id": stream_id, "sequence": sequence, "event_id": event_id,
                    "event_type": event_type, "payload": payload,
                    "state_after": state_after, "previous_hash": previous_hash,
                    "event_hash": event_hash, "created_at": timestamp,
                    "idempotent": False,
                }
                self._inject("after_commit")
                return result
            except sqlite3.OperationalError as exc:
                connection.rollback()
                if "locked" in str(exc).lower() or "busy" in str(exc).lower():
                    raise StoreBusyError(str(exc)) from exc
                raise
            except Exception:
                connection.rollback()
                raise
        finally:
            connection.close()

    @staticmethod
    def _checked_events(rows: list[sqlite3.Row], stream_id: str) -> tuple[int, str, str | None]:
        previous_hash = GENESIS_HASH
        expected_sequence = 1
        last_state_json = None
        for row in rows:
            if row["stream_id"] != stream_id or row["sequence"] != expected_sequence:
                raise StoreCorruptionError(f"Event sequence gap or stream mismatch in {stream_id}")
            if row["previous_hash"] != previous_hash:
                raise StoreCorruptionError(f"Previous-hash mismatch at {stream_id}:{expected_sequence}")
            _decode_canonical(row["payload_json"], "event payload")
            _decode_canonical(row["state_after_json"], "event state")
            actual = _event_digest(
                stream_id=stream_id, sequence=expected_sequence,
                event_id=row["event_id"], event_type=row["event_type"],
                payload_json=row["payload_json"], state_after_json=row["state_after_json"],
                previous_hash=row["previous_hash"], created_at=row["created_at"],
            )
            if actual != row["event_hash"]:
                raise StoreCorruptionError(f"Event hash mismatch at {stream_id}:{expected_sequence}")
            previous_hash = actual
            last_state_json = row["state_after_json"]
            expected_sequence += 1
        return expected_sequence - 1, previous_hash, last_state_json

    @staticmethod
    def _validate_stream(connection: sqlite3.Connection, stream_id: str) -> sqlite3.Row | None:
        stream = connection.execute(
            "SELECT stream_id, version, head_hash, state_json, updated_at FROM streams WHERE stream_id = ?",
            (stream_id,),
        ).fetchone()
        if stream is None:
            return None
        rows = connection.execute("SELECT * FROM events WHERE stream_id = ? ORDER BY sequence", (stream_id,)).fetchall()
        version, head_hash, last_state_json = SQLiteEventStore._checked_events(rows, stream_id)
        state_json = stream["state_json"]
        _decode_canonical(state_json, "stream state")
        if int(stream["version"]) != version or stream["head_hash"] != head_hash:
            raise StoreCorruptionError(f"Stream projection identity mismatch: {stream_id}")
        if last_state_json is not None and state_json != last_state_json:
            raise StoreCorruptionError(f"Stream projection state mismatch: {stream_id}")
        if last_state_json is None and (version != 0 or head_hash != GENESIS_HASH):
            raise StoreCorruptionError(f"Empty stream has invalid head: {stream_id}")
        return stream

    @staticmethod
    def _check_database(connection: sqlite3.Connection) -> None:
        SQLiteEventStore._validate_schema(connection)
        result = connection.execute("PRAGMA integrity_check").fetchall()
        if len(result) != 1 or result[0][0] != "ok":
            raise StoreCorruptionError(f"SQLite integrity_check failed: {[row[0] for row in result]}")
        foreign_errors = connection.execute("PRAGMA foreign_key_check").fetchall()
        if foreign_errors:
            raise StoreCorruptionError("SQLite foreign_key_check found orphaned rows")

    def verify(self) -> dict[str, int]:
        """Verify an existing store using a read-only SQLite connection."""
        connection = self._connect(readonly=True)
        try:
            connection.execute("BEGIN")
            self._check_database(connection)
            streams = connection.execute("SELECT * FROM streams ORDER BY stream_id").fetchall()
            event_count = 0
            for stream in streams:
                rows = connection.execute(
                    "SELECT * FROM events WHERE stream_id = ? ORDER BY sequence",
                    (stream["stream_id"],),
                ).fetchall()
                version, head_hash, last_state_json = self._checked_events(rows, stream["stream_id"])
                state_json = stream["state_json"]
                _decode_canonical(state_json, "stream state")
                if int(stream["version"]) != version or stream["head_hash"] != head_hash:
                    raise StoreCorruptionError(f"Stream projection identity mismatch: {stream['stream_id']}")
                if last_state_json is not None and state_json != last_state_json:
                    raise StoreCorruptionError(f"Stream projection state mismatch: {stream['stream_id']}")
                if last_state_json is None and (version != 0 or head_hash != GENESIS_HASH):
                    raise StoreCorruptionError(f"Empty stream has invalid head: {stream['stream_id']}")
                event_count += len(rows)
            connection.commit()
            return {"streams_checked": len(streams), "events_checked": event_count}
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def recover(self) -> dict[str, int]:
        """Verify immutable history and rebuild only a stale stream projection.

        A broken event chain is never rewritten or guessed. SQLite transaction
        recovery handles interrupted writes; this method reconciles a valid
        committed log with its materialized stream snapshot.
        """
        connection = self._connect()
        try:
            try:
                connection.execute("BEGIN IMMEDIATE")
            except sqlite3.OperationalError as exc:
                if "locked" in str(exc).lower() or "busy" in str(exc).lower():
                    raise StoreBusyError(str(exc)) from exc
                raise
            self._check_database(connection)
            streams = connection.execute("SELECT * FROM streams ORDER BY stream_id").fetchall()
            repaired = 0
            event_count = 0
            for stream in streams:
                rows = connection.execute(
                    "SELECT * FROM events WHERE stream_id = ? ORDER BY sequence",
                    (stream["stream_id"],),
                ).fetchall()
                version, head_hash, last_state_json = self._checked_events(rows, stream["stream_id"])
                stored_version = int(stream["version"])
                if stored_version > version:
                    raise StoreCorruptionError(f"Committed stream references missing events: {stream['stream_id']}")
                if last_state_json is None:
                    _decode_canonical(stream["state_json"], "stream state")
                    if stored_version != 0 or stream["head_hash"] != GENESIS_HASH:
                        raise StoreCorruptionError(f"Empty stream has invalid committed history: {stream['stream_id']}")
                elif (stored_version != version or stream["head_hash"] != head_hash
                      or stream["state_json"] != last_state_json):
                    connection.execute("""
                        UPDATE streams SET version = ?, head_hash = ?, state_json = ?, updated_at = ?
                        WHERE stream_id = ?
                    """, (version, head_hash, last_state_json, rows[-1]["created_at"], stream["stream_id"]))
                    repaired += 1
                event_count += len(rows)
            connection.commit()
            return {
                "streams_checked": len(streams),
                "events_checked": event_count,
                "projections_rebuilt": repaired,
            }
        except sqlite3.OperationalError as exc:
            connection.rollback()
            if "locked" in str(exc).lower() or "busy" in str(exc).lower():
                raise StoreBusyError(str(exc)) from exc
            raise
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
