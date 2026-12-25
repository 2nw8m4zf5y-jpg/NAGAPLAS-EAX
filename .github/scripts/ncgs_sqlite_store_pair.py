"""Candidate coordinator for a local SQLite event projection and witness log.

NON-PRODUCTION EAX research adapter. The witness database is not an independent
trust domain. Callers must authenticate the external checkpoint and provide an
event verifier that independently validates event authority/authenticity.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from ncgs_append_only_event_store_model import EventStoreSnapshot, append_event
from ncgs_event_chain_oracle import parse_event_bytes
from ncgs_sqlite_event_store import (
    EventStoreError,
    SQLiteEventStore,
    StaleWriteError,
    StoredAppend,
)
from ncgs_sqlite_witness_store import (
    EventIdConflict,
    SQLiteWitnessStore,
    StaleWitnessHead,
    WitnessIntegrityError,
    WitnessReceipt,
)


class StorePairError(RuntimeError):
    pass


class ExternalCheckpointMismatch(StorePairError):
    pass


class LocalProjectionMismatch(StorePairError):
    pass


class EventAuthorizationRejected(StorePairError):
    pass


class ProjectionCommitPending(StorePairError):
    """Witness commit succeeded but the local projection did not commit."""


@dataclass(frozen=True)
class StorePairRecovery:
    status: str
    replayed: int
    sequence: int
    head_hash: str | None


@dataclass(frozen=True)
class StorePairAppend:
    receipt: WitnessReceipt
    projection: StoredAppend
    checkpoint_sequence: int
    checkpoint_head_hash: str


class SQLiteWitnessedEventStore:
    """Coordinates two SQLite prototypes without claiming independent custody.

    The external checkpoint is a trusted prefix (sequence + event hash). A
    witness suffix beyond that prefix is accepted only when event_verifier
    authenticates every event. The caller remains responsible for obtaining
    the checkpoint from an independently protected authority and persisting
    the returned checkpoint after successful witness commit.
    """

    def __init__(
        self,
        event_store: SQLiteEventStore,
        witness_store: SQLiteWitnessStore,
        *,
        stream_id: str,
        trusted_checkpoint_sequence: int,
        trusted_checkpoint_head_hash: str | None,
        event_verifier: Callable[[bytes], bool],
    ):
        if not isinstance(stream_id, str) or not stream_id.strip():
            raise ValueError("STREAM_ID_REQUIRED")
        if type(trusted_checkpoint_sequence) is not int or trusted_checkpoint_sequence < 0:
            raise ValueError("TRUSTED_CHECKPOINT_SEQUENCE_INVALID")
        if trusted_checkpoint_sequence == 0 and trusted_checkpoint_head_hash is not None:
            raise ValueError("GENESIS_CHECKPOINT_HASH_MUST_BE_NULL")
        if trusted_checkpoint_sequence > 0 and (
            not isinstance(trusted_checkpoint_head_hash, str) or not trusted_checkpoint_head_hash
        ):
            raise ValueError("TRUSTED_CHECKPOINT_HASH_REQUIRED")
        if not callable(event_verifier):
            raise ValueError("EVENT_VERIFIER_REQUIRED")
        self.event_store = event_store
        self.witness_store = witness_store
        self.stream_id = stream_id
        self.trusted_checkpoint_sequence = trusted_checkpoint_sequence
        self.trusted_checkpoint_head_hash = trusted_checkpoint_head_hash
        self.event_verifier = event_verifier

    def _verify_authority(self, raw_event: bytes) -> None:
        try:
            accepted = self.event_verifier(raw_event)
        except Exception as exc:
            raise EventAuthorizationRejected(
                f"EVENT_AUTHORITY_VERIFIER_FAILED:{type(exc).__name__}"
            ) from exc
        if accepted is not True:
            raise EventAuthorizationRejected("EVENT_AUTHORITY_NOT_VERIFIED")

    def recover(self) -> StorePairRecovery:
        if self.witness_store.stream_id != self.stream_id:
            raise WitnessIntegrityError("WITNESS_STREAM_ID_MISMATCH")
        entries = self.witness_store.verify()

        if self.trusted_checkpoint_sequence > len(entries):
            raise ExternalCheckpointMismatch("WITNESS_BEHIND_TRUSTED_CHECKPOINT")
        if self.trusted_checkpoint_sequence == 0:
            if self.trusted_checkpoint_head_hash is not None:
                raise ExternalCheckpointMismatch("GENESIS_CHECKPOINT_HASH_MISMATCH")
        elif entries[self.trusted_checkpoint_sequence - 1].event_hash != self.trusted_checkpoint_head_hash:
            raise ExternalCheckpointMismatch("TRUSTED_CHECKPOINT_NOT_A_WITNESS_PREFIX")

        # Rebuild and validate the complete witness chain independently of the
        # local projection. This catches malformed event bytes before replay.
        snapshot = EventStoreSnapshot(
            self.event_store.contract_id,
            self.event_store.contract_revision,
            self.event_store.spec_hash,
            (),
        )
        expected_head = None
        expected_sequence = 0
        for entry in entries:
            self._verify_authority(entry.raw_event)
            result = append_event(
                snapshot,
                entry.raw_event,
                expected_head,
                expected_head,
                expected_sequence,
                self.event_store.event_schema,
            )
            if not result.accepted:
                raise StorePairError("WITNESS_EVENT_CHAIN_INVALID:" + "|".join(result.errors))
            snapshot = result.snapshot
            expected_head = result.next_head_hash
            expected_sequence = result.next_sequence
            event = parse_event_bytes(entry.raw_event)
            if (
                event.get("event_id") != entry.event_id
                or event.get("event_hash") != entry.event_hash
                or event.get("sequence") != entry.sequence
            ):
                raise WitnessIntegrityError("WITNESS_ENTRY_EVENT_BINDING_MISMATCH")

        local_events = self.event_store.read_raw_events()
        if len(local_events) > len(entries):
            raise LocalProjectionMismatch("LOCAL_PROJECTION_AHEAD_OF_WITNESS")
        for index, local_raw in enumerate(local_events):
            if local_raw != entries[index].raw_event:
                raise LocalProjectionMismatch("LOCAL_PROJECTION_PREFIX_DIFFERS_FROM_WITNESS")

        replayed = 0
        for entry in entries[len(local_events):]:
            try:
                self.event_store.append(
                    entry.raw_event,
                    self.event_store.trusted_head_hash,
                    self.event_store.trusted_sequence,
                )
            except Exception as exc:
                raise ProjectionCommitPending(
                    f"WITNESS_COMMITTED_LOCAL_REPLAY_FAILED:{type(exc).__name__}"
                ) from exc
            replayed += 1

        return StorePairRecovery(
            "RECOVERED" if replayed == 0 else "RECOVERED_WITH_REPLAY",
            replayed,
            self.event_store.trusted_sequence,
            self.event_store.trusted_head_hash,
        )

    def append(self, raw_event: bytes) -> StorePairAppend:
        if type(raw_event) is not bytes:
            raise StorePairError("EVENT_MUST_BE_RAW_BYTES")
        self.recover()
        event = parse_event_bytes(raw_event)

        existing_entries = self.witness_store.verify()
        existing = next((item for item in existing_entries if item.event_id == event.get("event_id")), None)
        if existing is not None:
            if existing.raw_event != raw_event:
                raise EventIdConflict("EVENT_ID_REUSED_WITH_DIFFERENT_BYTES")
            receipt = self.witness_store.lookup_event(existing.event_id)
            if receipt is None:
                raise WitnessIntegrityError("WITNESS_RECEIPT_MISSING_AFTER_LOOKUP")
            return StorePairAppend(
                receipt,
                StoredAppend(receipt.event_id, receipt.event_hash, receipt.sequence),
                receipt.sequence,
                receipt.event_hash,
            )

        self._verify_authority(raw_event)
        snapshot = self.event_store.validate_current()
        preflight = append_event(
            snapshot,
            raw_event,
            self.event_store.trusted_head_hash,
            self.event_store.trusted_head_hash,
            self.event_store.trusted_sequence,
            self.event_store.event_schema,
        )
        if not preflight.accepted:
            raise EventStoreError("APPEND_PREFLIGHT_REJECTED:" + "|".join(preflight.errors))

        witness_head_sequence, witness_head_hash = self.witness_store.head
        if (witness_head_sequence, witness_head_hash) != (
            self.event_store.trusted_sequence,
            self.event_store.trusted_head_hash,
        ):
            raise StaleWitnessHead("LOCAL_AND_WITNESS_HEADS_DIVERGED_AFTER_RECOVERY")

        receipt = self.witness_store.append(
            raw_event,
            witness_head_sequence,
            witness_head_hash,
        )
        if (
            receipt.raw_sha256 is None
            or receipt.event_id != event.get("event_id")
            or receipt.event_hash != event.get("event_hash")
            or receipt.sequence != event.get("sequence")
        ):
            raise WitnessIntegrityError("WITNESS_RECEIPT_BINDING_INVALID")

        try:
            projection = self.event_store.append(
                raw_event,
                self.event_store.trusted_head_hash,
                self.event_store.trusted_sequence,
            )
        except Exception as exc:
            raise ProjectionCommitPending(
                f"WITNESS_COMMITTED_LOCAL_PROJECTION_PENDING:{type(exc).__name__}"
            ) from exc

        return StorePairAppend(
            receipt,
            projection,
            receipt.sequence,
            receipt.event_hash,
        )
