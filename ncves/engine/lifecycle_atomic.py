"""Crash-consistent, cross-process serialized finding lifecycle append (AUDIT-025 DEF-001).

The public lifecycle API delegates here so all writers use one lock and an atomic
whole-log replacement. Evidence publication is create-only and recoverable when
a process exits after publishing evidence but before committing the event.
"""
from __future__ import annotations

import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from . import lifecycle as _legacy


@contextmanager
def _exclusive_store_lock(store: Path) -> Iterator[None]:
    lock_path = store.with_name(store.name + ".lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        if os.name == "nt":
            import msvcrt
            if os.fstat(fd).st_size == 0:
                os.write(fd, b"0")
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


def _fsync_directory(folder: Path) -> None:
    if os.name == "nt":
        return
    descriptor = os.open(folder, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _atomic_create_evidence(path: Path, payload: bytes, digest: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        existing = path.read_bytes()
        if existing != payload or _legacy._sha256(existing) != digest:
            raise ValueError("append-only evidence path exists with different bytes")
        return
    fd, temp_name = tempfile.mkstemp(prefix=".pending-lifecycle-evidence-", dir=path.parent)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temp_path, 0o444)
        try:
            os.link(temp_path, path)
        except FileExistsError:
            existing = path.read_bytes()
            if existing != payload or _legacy._sha256(existing) != digest:
                raise ValueError("append-only evidence publication conflict")
        _fsync_directory(path.parent)
        existing = path.read_bytes()
        if existing != payload or _legacy._sha256(existing) != digest:
            raise ValueError("evidence publication read-back mismatch")
    finally:
        temp_path.unlink(missing_ok=True)


def _atomic_replace_log(store: Path, previous: bytes, appended: bytes) -> None:
    fd, temp_name = tempfile.mkstemp(prefix=".pending-lifecycle-log-", dir=store.parent)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(previous)
            stream.write(appended)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_path, store)
        _fsync_directory(store.parent)
    finally:
        temp_path.unlink(missing_ok=True)


def append_finding_event_atomic(
    store_path: str | Path,
    event: dict[str, Any],
    evidence_bytes: bytes | None,
    expected_test_id: str,
    expected_source_blob_sha: str,
    initial_state: str,
    test_harness: bool = False,
) -> dict[str, Any]:
    """Serialize lifecycle transitions and atomically publish complete event history."""
    if not isinstance(evidence_bytes, bytes) or not evidence_bytes:
        return {"decision": "BLOCKED", "reason": "evidence bytes are required; non-empty labels are not evidence"}
    if event.get("test_id") != expected_test_id or event.get("source_blob_sha") != expected_source_blob_sha:
        return {"decision": "FAIL", "reason": "event test/source identity mismatch"}
    if not _legacy.GIT_SHA1_RE.fullmatch(expected_source_blob_sha):
        return {"decision": "FAIL", "reason": "expected source blob SHA is malformed"}
    if not isinstance(event.get("event_id"), str) or not event["event_id"]:
        return {"decision": "BLOCKED", "reason": "event_id is required"}

    evidence_class = event.get("evidence_class")
    if test_harness:
        if evidence_class != "SYNTHETIC_TEST_HARNESS_ONLY":
            return {"decision": "BLOCKED", "reason": "isolated test harness requires an explicit synthetic-only evidence class"}
    else:
        if evidence_class == "SYNTHETIC_TEST_HARNESS_ONLY":
            return {"decision": "BLOCKED", "reason": "synthetic test evidence cannot authorize a production finding transition"}
        required_class = _legacy.PRODUCTION_EVIDENCE_CLASS.get(event.get("to_state"))
        if required_class and evidence_class != required_class:
            return {"decision": "BLOCKED", "reason": f"{event.get('to_state')} requires evidence class {required_class}"}

    evidence_sha = _legacy._sha256(evidence_bytes)
    if event.get("evidence_sha256") not in (None, evidence_sha):
        return {"decision": "FAIL", "reason": "supplied evidence SHA-256 does not match exact evidence bytes"}
    try:
        evidence_record = json.loads(evidence_bytes.decode("utf-8"))
    except Exception as exc:
        return {"decision": "FAIL", "reason": f"evidence payload is not structured JSON: {exc}"}
    if (
        evidence_record.get("test_id") != expected_test_id
        or evidence_record.get("source_blob_sha") != expected_source_blob_sha
        or evidence_record.get("finding_id") != event.get("finding_id")
        or evidence_record.get("evidence_class") != evidence_class
        or evidence_record.get("scenario_variant") != event.get("scenario_variant")
    ):
        return {"decision": "FAIL", "reason": "evidence payload test/finding/source/class/scenario identity mismatch"}

    store = Path(store_path)
    store.parent.mkdir(parents=True, exist_ok=True)
    with _exclusive_store_lock(store):
        # Staging files never represent committed events. They are safe to remove
        # only while holding the same inter-process lock used by every writer.
        for pattern in (".pending-lifecycle-evidence-*", ".pending-lifecycle-log-*"):
            for abandoned in store.parent.glob(pattern):
                try:
                    abandoned.unlink()
                except FileNotFoundError:
                    pass

        current = _legacy.replay_finding_events(
            store, expected_test_id, expected_source_blob_sha, initial_state
        )
        if current.get("decision") != "PASS":
            return {
                "decision": "FAIL",
                "reason": "existing event chain is invalid: " + str(current.get("reason")),
            }

        existing_events = current.get("events", [])
        for previous_event in existing_events:
            if previous_event.get("event_id") == event["event_id"]:
                same = (
                    previous_event.get("test_id") == expected_test_id
                    and previous_event.get("finding_id") == event.get("finding_id")
                    and previous_event.get("from_state") == event.get("from_state")
                    and previous_event.get("to_state") == event.get("to_state")
                    and previous_event.get("actor") == event.get("actor")
                    and previous_event.get("source_blob_sha") == expected_source_blob_sha
                    and previous_event.get("evidence_sha256") == evidence_sha
                    and previous_event.get("evidence_class") == evidence_class
                    and previous_event.get("scenario_variant") == event.get("scenario_variant")
                )
                if same:
                    return {
                        "decision": "PASS",
                        "event_hash": previous_event["event_hash"],
                        "event_count": current["event_count"],
                        "current_state": current["current_state"],
                        "readback_verified": True,
                        "idempotent_replay": True,
                        "store_sha256": current["store_sha256"],
                        "evidence_sha256": evidence_sha,
                        "evidence_class": evidence_class,
                        "test_harness": test_harness,
                    }
                return {"decision": "FAIL", "reason": "event_id replay conflicts with committed event"}

        from_state = event.get("from_state")
        to_state = event.get("to_state")
        actor = event.get("actor")
        if from_state != current.get("current_state"):
            return {"decision": "FAIL", "reason": "event from_state does not match persisted lifecycle state"}
        evidence_path_text = event.get("evidence_path")
        if not isinstance(evidence_path_text, str) or not evidence_path_text.strip():
            return {"decision": "BLOCKED", "reason": "event evidence_path is required"}
        try:
            evidence_path = _legacy._safe_evidence_path(store.parent, evidence_path_text)
        except Exception as exc:
            return {"decision": "FAIL", "reason": str(exc)}
        allowed, reason = _legacy.check_finding_transition(
            from_state, to_state, actor, [evidence_path_text]
        )
        if not allowed:
            return {"decision": "BLOCKED", "reason": reason}

        try:
            _atomic_create_evidence(evidence_path, evidence_bytes, evidence_sha)
            previous_raw = store.read_bytes() if store.exists() else b""
            core = {
                "event_id": event["event_id"],
                "test_id": expected_test_id,
                "finding_id": event.get("finding_id"),
                "sequence": current["event_count"] + 1,
                "initial_state": initial_state,
                "from_state": from_state,
                "to_state": to_state,
                "actor": actor,
                "source_blob_sha": expected_source_blob_sha,
                "evidence_path": evidence_path_text,
                "evidence_sha256": evidence_sha,
                "evidence_class": evidence_class,
                "test_harness": test_harness,
                "scenario_variant": event.get("scenario_variant"),
                "previous_event_hash": current.get("last_event_hash"),
            }
            record = {**core, "event_hash": _legacy._sha256(_legacy._canonical(core))}
            _atomic_replace_log(store, previous_raw, _legacy._canonical(record) + b"\n")
            readback = _legacy.replay_finding_events(
                store, expected_test_id, expected_source_blob_sha, initial_state
            )
            if readback.get("decision") != "PASS" or readback.get("current_state") != to_state:
                return {"decision": "FAIL", "reason": "append-only event read-back failed", "readback": readback}
            return {
                "decision": "PASS",
                "event_hash": record["event_hash"],
                "event_count": readback["event_count"],
                "current_state": readback["current_state"],
                "readback_verified": True,
                "idempotent_replay": False,
                "store_sha256": readback["store_sha256"],
                "evidence_sha256": evidence_sha,
                "evidence_class": evidence_class,
                "test_harness": test_harness,
            }
        except Exception as exc:
            return {"decision": "FAIL", "reason": f"finding event persistence failed: {exc}"}
