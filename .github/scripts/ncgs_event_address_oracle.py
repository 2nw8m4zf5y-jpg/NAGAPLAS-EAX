"""Typed NCGS event-address candidate bound to immutable event bytes.

The address is a structured tuple, not a normative URI. Rev0.3.2 does not
specify a canonical serialization for lifecycle_event_refs; this candidate
does not invent one.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import re
from typing import Any, Mapping

from ncgs_event_chain_oracle import compute_event_hash, parse_event_bytes

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_CONTRACT_ID = re.compile(r"^[A-Z][A-Z0-9-]{2,63}$")
_SEMVER = re.compile(r"^(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)$")
_IDENTITY_FIELDS = ("contract_id", "contract_revision", "spec_hash")


class EventAddressError(ValueError):
    pass


@dataclass(frozen=True)
class EventAddress:
    stream_id: str
    contract_id: str
    contract_revision: str
    spec_hash: str
    sequence: int
    event_id: str
    event_hash: str
    raw_sha256: str

    @property
    def key(self) -> tuple[str, str, str, str, int, str, str, str]:
        return (
            self.stream_id,
            self.contract_id,
            self.contract_revision,
            self.spec_hash,
            self.sequence,
            self.event_id,
            self.event_hash,
            self.raw_sha256,
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "stream_id": self.stream_id,
            "contract_id": self.contract_id,
            "contract_revision": self.contract_revision,
            "spec_hash": self.spec_hash,
            "sequence": self.sequence,
            "event_id": self.event_id,
            "event_hash": self.event_hash,
            "raw_sha256": self.raw_sha256,
        }


def build_event_address(store_identity: Mapping[str, str], raw_event: bytes) -> EventAddress:
    if not isinstance(store_identity, Mapping):
        raise EventAddressError("STORE_IDENTITY_REQUIRED")
    if type(raw_event) is not bytes:
        raise EventAddressError("EVENT_RAW_BYTES_REQUIRED")
    for field in (*_IDENTITY_FIELDS, "stream_id"):
        value = store_identity.get(field)
        if not isinstance(value, str) or not value.strip():
            raise EventAddressError(f"STORE_{field.upper()}_REQUIRED")
    if not _CONTRACT_ID.fullmatch(store_identity["contract_id"]):
        raise EventAddressError("STORE_CONTRACT_ID_INVALID")
    if not _SEMVER.fullmatch(store_identity["contract_revision"]):
        raise EventAddressError("STORE_CONTRACT_REVISION_INVALID")
    if not _SHA256.fullmatch(store_identity["spec_hash"]):
        raise EventAddressError("STORE_SPEC_HASH_INVALID")
    try:
        event = parse_event_bytes(raw_event)
    except Exception as exc:
        raise EventAddressError(f"EVENT_BYTES_INVALID:{type(exc).__name__}") from exc
    for field in _IDENTITY_FIELDS:
        if event.get(field) != store_identity[field]:
            raise EventAddressError(f"EVENT_{field.upper()}_MISMATCH")
    event_id = event.get("event_id")
    sequence = event.get("sequence")
    event_hash = event.get("event_hash")
    if not isinstance(event_id, str) or not event_id.strip():
        raise EventAddressError("EVENT_ID_INVALID")
    if type(sequence) is not int or sequence < 1:
        raise EventAddressError("EVENT_SEQUENCE_INVALID")
    if not isinstance(event_hash, str) or not _SHA256.fullmatch(event_hash):
        raise EventAddressError("EVENT_HASH_INVALID")
    if compute_event_hash(event) != event_hash:
        raise EventAddressError("EVENT_HASH_MISMATCH")
    return EventAddress(
        store_identity["stream_id"],
        store_identity["contract_id"],
        store_identity["contract_revision"],
        store_identity["spec_hash"],
        sequence,
        event_id,
        event_hash,
        hashlib.sha256(raw_event).hexdigest(),
    )


def verify_event_address(
    address: EventAddress,
    store_identity: Mapping[str, str],
    raw_event: bytes,
) -> tuple[str, ...]:
    try:
        expected = build_event_address(store_identity, raw_event)
    except (EventAddressError, TypeError) as exc:
        return (str(exc),)
    if not isinstance(address, EventAddress):
        return ("EVENT_ADDRESS_OBJECT_REQUIRED",)
    if address != expected:
        return ("EVENT_ADDRESS_BINDING_MISMATCH",)
    return ()
