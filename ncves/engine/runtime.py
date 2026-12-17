"""Authoritative NCVES runtime path for registry, finding and freshness operations."""
from __future__ import annotations
import hashlib
from pathlib import Path
from typing import Any, Callable
from .freshness import persist_evidence_freshness
from .lifecycle import persist_finding_transition
from .registry import load_json, validate_registry

class NCVESRuntimeService:
    """Route normal NCVES state-changing operations through one durable store."""
    def __init__(self, event_store):
        self.event_store = event_store

    def validate_registry_file(self, path: str | Path, schema_path: str | Path | None = None, *,
        authority_resolver: Callable | None = None, artifact_bytes_resolver: Callable | None = None,
        archive_resolver: Callable | None = None, stream_id: str = "evidence-freshness:NCVES"
    ) -> tuple[list[str], dict[str, Any] | None]:
        registry = load_json(path)
        errors = validate_registry(registry, load_json(schema_path) if schema_path else None,
            authority_resolver=authority_resolver, artifact_bytes_resolver=artifact_bytes_resolver,
            archive_resolver=archive_resolver)
        if errors:
            return errors, None
        digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        event_id = f"registry-freshness-{digest}"
        snapshot = self.event_store.get_stream(stream_id)
        expected_version = snapshot["version"] if snapshot is not None else 0
        _, event = persist_evidence_freshness(registry, self.event_store, stream_id=stream_id,
            event_id=event_id, expected_version=expected_version)
        return [], event

    def transition_finding(self, **kwargs):
        return persist_finding_transition(self.event_store, **kwargs)

    def recompute_evidence_freshness(self, registry: dict[str, Any], *, stream_id: str,
        event_id: str, expected_version: int):
        return persist_evidence_freshness(registry, self.event_store, stream_id=stream_id,
            event_id=event_id, expected_version=expected_version)
