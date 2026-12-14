"""Finite append-only lifecycle event-store protocol model.

This is an abstract candidate protocol, not a persistent storage backend.
The caller supplies a trusted head hash and sequence obtained from an
independently protected checkpoint. Event bytes are never mutated in place.
"""
from dataclasses import dataclass
import re
from typing import Any

from ncgs_event_chain_oracle import parse_event_bytes, verify_event_chain

_HASH_RE = re.compile(r"^[a-f0-9]{64}$")


@dataclass(frozen=True)
class EventStoreSnapshot:
    contract_id: str
    contract_revision: str
    spec_hash: str
    events: tuple[bytes, ...] = ()

    def __post_init__(self):
        if not self.contract_id or not self.contract_revision:
            raise ValueError("STORE_IDENTITY_REQUIRED")
        if not isinstance(self.spec_hash, str) or not _HASH_RE.fullmatch(self.spec_hash):
            raise ValueError("STORE_SPEC_HASH_INVALID")
        if not isinstance(self.events, tuple) or any(type(item) is not bytes for item in self.events):
            raise TypeError("STORE_EVENTS_MUST_BE_IMMUTABLE_BYTES_TUPLE")


@dataclass(frozen=True)
class AppendResult:
    accepted: bool
    errors: tuple[str, ...]
    snapshot: EventStoreSnapshot
    next_head_hash: str | None
    next_sequence: int


def validate_store_snapshot(
    snapshot: EventStoreSnapshot,
    trusted_head_hash: str | None,
    trusted_sequence: int,
    event_schema: dict[str, Any],
) -> tuple[str, ...]:
    """Validate a chain against an independently protected head/sequence anchor."""
    if type(trusted_sequence) is not int or trusted_sequence < 0:
        return ("TRUSTED_SEQUENCE_INVALID",)
    if not snapshot.events:
        errors = []
        if trusted_sequence != 0:
            errors.append("TRUSTED_SEQUENCE_MISMATCH")
        if trusted_head_hash is not None:
            errors.append("TRUSTED_HEAD_MISMATCH")
        return tuple(sorted(errors))

    chain = verify_event_chain(snapshot.events, event_schema=event_schema)
    errors = list(chain["errors"])
    if len(snapshot.events) != trusted_sequence:
        errors.append("TRUSTED_SEQUENCE_MISMATCH")
    if chain["head_hash"] != trusted_head_hash:
        errors.append("TRUSTED_HEAD_MISMATCH")
    try:
        first = parse_event_bytes(snapshot.events[0])
        identity = (
            first.get("contract_id"),
            first.get("contract_revision"),
            first.get("spec_hash"),
        )
        expected = (
            snapshot.contract_id,
            snapshot.contract_revision,
            snapshot.spec_hash,
        )
        if identity != expected:
            errors.append("STORE_IDENTITY_MISMATCH")
    except (UnicodeDecodeError, ValueError, TypeError):
        errors.append("STORE_IDENTITY_UNREADABLE")
    return tuple(sorted(set(errors)))


def append_event(
    snapshot: EventStoreSnapshot,
    raw_event: bytes,
    expected_head_hash: str | None,
    trusted_head_hash: str | None,
    trusted_sequence: int,
    event_schema: dict[str, Any],
) -> AppendResult:
    """Apply one compare-and-swap append to an immutable snapshot.

    The caller must atomically persist both the returned event bytes and the
    new trusted head/sequence. This pure function cannot provide that storage
    guarantee by itself.
    """
    if type(raw_event) is not bytes:
        return AppendResult(False, ("CANDIDATE_EVENT_NOT_RAW_BYTES",), snapshot,
                            trusted_head_hash, trusted_sequence)

    if expected_head_hash != trusted_head_hash:
        return AppendResult(False, ("STALE_EXPECTED_HEAD",), snapshot,
                            trusted_head_hash, trusted_sequence)

    current_errors = validate_store_snapshot(
        snapshot, trusted_head_hash, trusted_sequence, event_schema
    )
    if current_errors:
        return AppendResult(False, tuple("EXISTING_STORE_INVALID:" + e for e in current_errors),
                            snapshot, trusted_head_hash, trusted_sequence)

    try:
        event = parse_event_bytes(raw_event)
    except (UnicodeDecodeError, ValueError, TypeError) as exc:
        return AppendResult(False, (f"CANDIDATE_EVENT_INVALID:{type(exc).__name__}",),
                            snapshot, trusted_head_hash, trusted_sequence)

    identity = (
        event.get("contract_id"),
        event.get("contract_revision"),
        event.get("spec_hash"),
    )
    expected_identity = (
        snapshot.contract_id,
        snapshot.contract_revision,
        snapshot.spec_hash,
    )
    if identity != expected_identity:
        return AppendResult(False, ("CANDIDATE_IDENTITY_MISMATCH",), snapshot,
                            trusted_head_hash, trusted_sequence)

    if event.get("sequence") != trusted_sequence + 1 or type(event.get("sequence")) is not int:
        return AppendResult(False, ("CANDIDATE_SEQUENCE_NOT_NEXT",), snapshot,
                            trusted_head_hash, trusted_sequence)

    if event.get("previous_event_hash") != trusted_head_hash:
        return AppendResult(False, ("CANDIDATE_PREVIOUS_HASH_MISMATCH",), snapshot,
                            trusted_head_hash, trusted_sequence)

    candidate_events = snapshot.events + (raw_event,)
    chain = verify_event_chain(candidate_events, event_schema=event_schema)
    if chain["errors"]:
        return AppendResult(False, tuple(chain["errors"]), snapshot,
                            trusted_head_hash, trusted_sequence)

    new_snapshot = EventStoreSnapshot(
        snapshot.contract_id,
        snapshot.contract_revision,
        snapshot.spec_hash,
        candidate_events,
    )
    return AppendResult(
        True,
        (),
        new_snapshot,
        chain["head_hash"],
        trusted_sequence + 1,
    )
