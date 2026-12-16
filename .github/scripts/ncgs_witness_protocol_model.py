"""Finite model of the NCGS external-witness commit/recovery protocol.

Research model only. It does not implement a durable witness service, signatures,
or an external anti-rollback trust root.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json


class WitnessProtocolError(RuntimeError):
    pass


class WitnessUnavailable(WitnessProtocolError):
    pass


class StaleWitnessHead(WitnessProtocolError):
    pass


class EventIdConflict(WitnessProtocolError):
    pass


class WitnessIntegrityError(WitnessProtocolError):
    pass


class LocalProjectionConflict(WitnessProtocolError):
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
        raise WitnessProtocolError("EVENT_MUST_BE_RAW_BYTES")
    try:
        value = json.loads(raw_event.decode("utf-8"), object_pairs_hook=_unique_object)
    except (UnicodeDecodeError, ValueError, TypeError) as exc:
        raise WitnessProtocolError("EVENT_JSON_INVALID") from exc
    if type(value) is not dict:
        raise WitnessProtocolError("EVENT_MUST_BE_OBJECT")
    required = ("event_id", "sequence", "previous_event_hash", "event_hash")
    if any(key not in value for key in required):
        raise WitnessProtocolError("EVENT_IDENTITY_FIELDS_MISSING")
    if not isinstance(value["event_id"], str) or not value["event_id"]:
        raise WitnessProtocolError("EVENT_ID_INVALID")
    if type(value["sequence"]) is not int or value["sequence"] < 1:
        raise WitnessProtocolError("EVENT_SEQUENCE_INVALID")
    if value["previous_event_hash"] is not None and (
        not isinstance(value["previous_event_hash"], str) or not value["previous_event_hash"]
    ):
        raise WitnessProtocolError("PREVIOUS_EVENT_HASH_INVALID")
    if not isinstance(value["event_hash"], str) or not value["event_hash"]:
        raise WitnessProtocolError("EVENT_HASH_INVALID")
    return value


def raw_digest(raw_event: bytes) -> str:
    return hashlib.sha256(raw_event).hexdigest()


@dataclass(frozen=True)
class WitnessEntry:
    stream_id: str
    sequence: int
    event_id: str
    event_hash: str
    previous_event_hash: str | None
    raw_event: bytes
    raw_sha256: str
    witness_generation: int


@dataclass(frozen=True)
class WitnessReceipt:
    stream_id: str
    sequence: int
    event_id: str
    event_hash: str
    previous_event_hash: str | None
    raw_sha256: str
    witness_generation: int


@dataclass(frozen=True)
class RecoveryResult:
    status: str
    replayed: int
    pending_uncommitted: tuple[str, ...]
    quarantined_pending: tuple[str, ...]


class ExternalAnchor:
    """Independent expected head snapshot; its own custody is an assumption."""

    def __init__(self, stream_id: str, sequence: int, head_hash: str | None):
        self.stream_id = stream_id
        self.sequence = sequence
        self.head_hash = head_hash

    def verify(self, witness: "WitnessLog") -> None:
        if witness.stream_id != self.stream_id:
            raise WitnessIntegrityError("ANCHOR_STREAM_MISMATCH")
        if (witness.sequence, witness.head_hash) != (self.sequence, self.head_hash):
            raise WitnessIntegrityError("WITNESS_ROLLBACK_OR_HEAD_MISMATCH")


class WitnessLog:
    """Abstract linearizable, durable append-only witness log."""

    def __init__(self, stream_id: str):
        if not stream_id:
            raise ValueError("STREAM_ID_REQUIRED")
        self.stream_id = stream_id
        self._entries: tuple[WitnessEntry, ...] = ()
        self.available = True

    @property
    def entries(self) -> tuple[WitnessEntry, ...]:
        return self._entries

    @property
    def sequence(self) -> int:
        return len(self._entries)

    @property
    def head_hash(self) -> str | None:
        return self._entries[-1].event_hash if self._entries else None

    def append(
        self,
        raw_event: bytes,
        expected_sequence: int,
        expected_head_hash: str | None,
    ) -> WitnessReceipt:
        if not self.available:
            raise WitnessUnavailable("WITNESS_UNAVAILABLE")
        event = decode_event(raw_event)
        digest = raw_digest(raw_event)

        # Resolve exact retries before checking the now-stale expected head.
        for entry in self._entries:
            if entry.event_id == event["event_id"]:
                if entry.raw_event != raw_event or entry.raw_sha256 != digest:
                    raise EventIdConflict("EVENT_ID_REUSED_WITH_DIFFERENT_BYTES")
                return self._receipt(entry)

        if (expected_sequence, expected_head_hash) != (self.sequence, self.head_hash):
            raise StaleWitnessHead("EXPECTED_WITNESS_HEAD_STALE")
        if event["sequence"] != self.sequence + 1:
            raise WitnessProtocolError("EVENT_SEQUENCE_NOT_NEXT")
        if event["previous_event_hash"] != self.head_hash:
            raise WitnessProtocolError("EVENT_PREVIOUS_HASH_MISMATCH")

        entry = WitnessEntry(
            stream_id=self.stream_id,
            sequence=event["sequence"],
            event_id=event["event_id"],
            event_hash=event["event_hash"],
            previous_event_hash=event["previous_event_hash"],
            raw_event=raw_event,
            raw_sha256=digest,
            witness_generation=self.sequence + 1,
        )
        self._entries = self._entries + (entry,)
        return self._receipt(entry)

    @staticmethod
    def _receipt(entry: WitnessEntry) -> WitnessReceipt:
        return WitnessReceipt(
            entry.stream_id,
            entry.sequence,
            entry.event_id,
            entry.event_hash,
            entry.previous_event_hash,
            entry.raw_sha256,
            entry.witness_generation,
        )

    def verify(self) -> None:
        previous = None
        seen_event_ids = set()
        for expected_sequence, entry in enumerate(self._entries, start=1):
            event = decode_event(entry.raw_event)
            if entry.event_id in seen_event_ids:
                raise WitnessIntegrityError("WITNESS_DUPLICATE_EVENT_ID")
            seen_event_ids.add(entry.event_id)
            if entry.stream_id != self.stream_id:
                raise WitnessIntegrityError("WITNESS_ENTRY_STREAM_MISMATCH")
            if entry.sequence != expected_sequence or event["sequence"] != expected_sequence:
                raise WitnessIntegrityError("WITNESS_SEQUENCE_DISCONTINUITY")
            if event["event_id"] != entry.event_id or event["event_hash"] != entry.event_hash:
                raise WitnessIntegrityError("WITNESS_EVENT_IDENTITY_MISMATCH")
            if event["previous_event_hash"] != previous or entry.previous_event_hash != previous:
                raise WitnessIntegrityError("WITNESS_PREVIOUS_HASH_MISMATCH")
            if raw_digest(entry.raw_event) != entry.raw_sha256:
                raise WitnessIntegrityError("WITNESS_RAW_BYTES_DIGEST_MISMATCH")
            if entry.witness_generation != expected_sequence:
                raise WitnessIntegrityError("WITNESS_GENERATION_DISCONTINUITY")
            previous = entry.event_hash

    def restore_snapshot_for_test(self, entries: tuple[WitnessEntry, ...]) -> None:
        """Fault injection only: simulate witness storage rollback."""
        self._entries = tuple(entries)


class LocalProjection:
    """Rebuildable local projection. Only witness-committed events are authoritative."""

    def __init__(self, stream_id: str):
        self.stream_id = stream_id
        self._committed: list[WitnessEntry] = []
        self._pending: dict[str, bytes] = {}
        self.quarantined_pending: list[tuple[str, bytes, str]] = []
        self.quarantined = False

    @property
    def committed(self) -> tuple[WitnessEntry, ...]:
        return tuple(self._committed)

    @property
    def pending_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._pending))

    @property
    def sequence(self) -> int:
        return len(self._committed)

    @property
    def head_hash(self) -> str | None:
        return self._committed[-1].event_hash if self._committed else None

    def prepare(self, raw_event: bytes) -> None:
        event = decode_event(raw_event)
        digest = raw_digest(raw_event)
        if event["event_id"] in self._pending:
            if self._pending[event["event_id"]] != raw_event:
                raise EventIdConflict("LOCAL_PENDING_EVENT_ID_CONFLICT")
            return
        for entry in self._committed:
            if entry.event_id == event["event_id"]:
                if entry.raw_event != raw_event:
                    raise EventIdConflict("LOCAL_COMMITTED_EVENT_ID_CONFLICT")
                return
        if event["sequence"] != self.sequence + 1:
            raise WitnessProtocolError("LOCAL_PREPARE_SEQUENCE_NOT_NEXT")
        if event["previous_event_hash"] != self.head_hash:
            raise WitnessProtocolError("LOCAL_PREPARE_PREVIOUS_HASH_MISMATCH")
        if not digest:
            raise WitnessProtocolError("LOCAL_PREPARE_DIGEST_FAILURE")
        self._pending[event["event_id"]] = raw_event

    def finalize(self, receipt: WitnessReceipt, raw_event: bytes) -> None:
        event = decode_event(raw_event)
        if receipt.stream_id != self.stream_id:
            raise WitnessProtocolError("RECEIPT_STREAM_MISMATCH")
        if receipt.raw_sha256 != raw_digest(raw_event):
            raise WitnessProtocolError("RECEIPT_RAW_BYTES_MISMATCH")
        if (
            receipt.event_id != event["event_id"]
            or receipt.event_hash != event["event_hash"]
            or receipt.sequence != event["sequence"]
            or receipt.previous_event_hash != event["previous_event_hash"]
        ):
            raise WitnessProtocolError("RECEIPT_EVENT_BINDING_MISMATCH")
        pending = self._pending.get(receipt.event_id)
        if pending is not None and pending != raw_event:
            raise EventIdConflict("LOCAL_PENDING_BYTES_MISMATCH")
        if receipt.sequence != self.sequence + 1 or receipt.previous_event_hash != self.head_hash:
            raise StaleWitnessHead("LOCAL_FINALIZE_HEAD_STALE")
        self._committed.append(
            WitnessEntry(
                receipt.stream_id,
                receipt.sequence,
                receipt.event_id,
                receipt.event_hash,
                receipt.previous_event_hash,
                raw_event,
                receipt.raw_sha256,
                receipt.witness_generation,
            )
        )
        self._pending.pop(receipt.event_id, None)

    def recover(self, witness: WitnessLog) -> RecoveryResult:
        if not witness.available:
            raise WitnessUnavailable("WITNESS_UNAVAILABLE_DURING_RECOVERY")
        witness.verify()
        if witness.stream_id != self.stream_id:
            raise WitnessIntegrityError("RECOVERY_STREAM_MISMATCH")

        authoritative = witness.entries
        if self.sequence > len(authoritative):
            self.quarantined = True
            raise LocalProjectionConflict("LOCAL_PROJECTION_AHEAD_OF_WITNESS")
        for index, local_entry in enumerate(self._committed):
            witness_entry = authoritative[index]
            if (
                local_entry.event_id != witness_entry.event_id
                or local_entry.event_hash != witness_entry.event_hash
                or local_entry.raw_event != witness_entry.raw_event
                or local_entry.raw_sha256 != witness_entry.raw_sha256
            ):
                self.quarantined = True
                raise LocalProjectionConflict("LOCAL_PREFIX_DIFFERS_FROM_WITNESS")

        quarantined_ids = []
        for event_id, raw_event in tuple(self._pending.items()):
            pending_event = decode_event(raw_event)
            sequence = pending_event["sequence"]
            if sequence <= len(authoritative):
                witness_entry = authoritative[sequence - 1]
                if witness_entry.event_id == event_id and witness_entry.raw_event == raw_event:
                    continue
                self.quarantined_pending.append((event_id, raw_event, "PENDING_CONFLICTS_WITH_WITNESS"))
                quarantined_ids.append(event_id)
                self._pending.pop(event_id, None)
            elif sequence != len(authoritative) + 1 or pending_event["previous_event_hash"] != witness.head_hash:
                self.quarantined_pending.append((event_id, raw_event, "PENDING_NOT_NEXT_AFTER_WITNESS"))
                quarantined_ids.append(event_id)
                self._pending.pop(event_id, None)

        replayed = 0
        for witness_entry in authoritative[self.sequence:]:
            self._committed.append(witness_entry)
            self._pending.pop(witness_entry.event_id, None)
            replayed += 1

        pending = self.pending_ids
        status = "RECOVERED_WITH_QUARANTINE" if quarantined_ids else (
            "PENDING_UNCOMMITTED" if pending else "RECOVERED"
        )
        return RecoveryResult(status, replayed, pending, tuple(sorted(quarantined_ids)))

    def inject_local_entry_for_test(self, entry: WitnessEntry) -> None:
        """Fault injection only: simulate local corruption or rollback divergence."""
        self._committed.append(entry)
