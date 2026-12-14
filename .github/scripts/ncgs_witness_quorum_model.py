"""Finite quorum-intersection model for independently administered NCGS witnesses.

This module proves quorum arithmetic under an explicit Byzantine fault bound.
It is not a consensus implementation and does not verify cryptographic signatures.
"""
from __future__ import annotations

from dataclasses import dataclass


class QuorumError(ValueError):
    pass


class ReplicaEquivocation(QuorumError):
    pass


def _positive_int(name: str, value: int, minimum: int) -> None:
    if type(value) is not int or value < minimum:
        raise QuorumError(f"{name}_INVALID")


def minimum_intersection(n: int, q: int) -> int:
    _positive_int("N", n, 1)
    _positive_int("Q", q, 1)
    if q > n:
        raise QuorumError("Q_EXCEEDS_N")
    return max(0, 2 * q - n)


def minimum_safe_available_quorum(n: int, f: int) -> int | None:
    _positive_int("N", n, 1)
    if type(f) is not int or f < 0 or f >= n:
        raise QuorumError("F_INVALID")
    if n < 3 * f + 1:
        return None
    return (n + f + 2) // 2


@dataclass(frozen=True)
class QuorumProfile:
    n: int
    f: int
    q: int

    def __post_init__(self):
        _positive_int("N", self.n, 1)
        if type(self.f) is not int or self.f < 0 or self.f >= self.n:
            raise QuorumError("F_INVALID")
        _positive_int("Q", self.q, 1)
        if self.q > self.n:
            raise QuorumError("Q_EXCEEDS_N")

    @property
    def intersection_lower_bound(self) -> int:
        return minimum_intersection(self.n, self.q)

    @property
    def safe_against_f_byzantine_replicas(self) -> bool:
        return self.intersection_lower_bound >= self.f + 1

    @property
    def available_with_f_unavailable_replicas(self) -> bool:
        return self.q <= self.n - self.f

    @property
    def feasible(self) -> bool:
        return (
            self.safe_against_f_byzantine_replicas
            and self.available_with_f_unavailable_replicas
        )


@dataclass(frozen=True)
class Vote:
    replica_id: str
    stream_id: str
    sequence: int
    previous_hash: str | None
    event_digest: str


class ReplicaVoteLedger:
    """Honest-replica rule: persist at most one digest per stream/sequence."""

    def __init__(self, replica_id: str):
        if not replica_id:
            raise QuorumError("REPLICA_ID_REQUIRED")
        self.replica_id = replica_id
        self._votes: dict[tuple[str, int], Vote] = {}

    def vote(
        self,
        stream_id: str,
        sequence: int,
        previous_hash: str | None,
        event_digest: str,
    ) -> Vote:
        if not stream_id:
            raise QuorumError("STREAM_ID_REQUIRED")
        _positive_int("SEQUENCE", sequence, 1)
        if not event_digest:
            raise QuorumError("EVENT_DIGEST_REQUIRED")
        key = (stream_id, sequence)
        candidate = Vote(
            self.replica_id,stream_id,sequence,previous_hash,event_digest
        )
        existing = self._votes.get(key)
        if existing is not None:
            if existing != candidate:
                raise ReplicaEquivocation("REPLICA_ALREADY_VOTED_FOR_DIFFERENT_EVENT")
            return existing
        self._votes[key] = candidate
        return candidate


def verify_quorum_certificate(
    votes: tuple[Vote, ...],
    profile: QuorumProfile,
    stream_id: str,
    sequence: int,
    previous_hash: str | None,
    event_digest: str,
) -> bool:
    if not profile.feasible:
        raise QuorumError("QUORUM_PROFILE_NOT_SAFE_AND_AVAILABLE")
    if not isinstance(votes, tuple):
        raise QuorumError("VOTES_MUST_BE_TUPLE")
    if not stream_id or not event_digest:
        raise QuorumError("CERTIFICATE_BINDING_REQUIRED")
    _positive_int("SEQUENCE", sequence, 1)

    replica_ids = [vote.replica_id for vote in votes]
    if any(not isinstance(value, str) or not value for value in replica_ids):
        raise QuorumError("REPLICA_ID_INVALID")
    if len(set(replica_ids)) != len(replica_ids):
        raise QuorumError("DUPLICATE_REPLICA_VOTE")
    if len(replica_ids) < profile.q:
        raise QuorumError("QUORUM_THRESHOLD_NOT_MET")

    expected = (stream_id,sequence,previous_hash,event_digest)
    for vote in votes:
        actual = (
            vote.stream_id,vote.sequence,vote.previous_hash,vote.event_digest
        )
        if actual != expected:
            raise QuorumError("CONFLICTING_CERTIFICATE_BINDING")
    return True
