"""Dependency-aware evidence freshness recomputation and persistence."""
from __future__ import annotations
import copy
from typing import Any


def compute_evidence_freshness(registry: dict[str, Any]) -> dict[str, str]:
    """Recompute evidence freshness from exact source revision and blob bindings."""
    sources={item["id"]:item for item in registry["records"]["sources"]}
    result={}
    for evidence in registry["records"]["evidence"]:
        bindings=evidence.get("source_bindings",[])
        if not bindings:
            result[evidence["id"]]="UNBOUND"
            continue
        status="CURRENT"
        for binding in bindings:
            source=sources.get(binding.get("source_id"))
            if source is None or source.get("source_status") in {"SUPERSEDED","UNKNOWN"}:
                status="INVALIDATED"
                break
            if source.get("freshness_status") in {"STALE","INVALIDATED"}:
                status="INVALIDATED"
                break
            if (source.get("source_revision") != binding.get("revision")
                or source.get("blob_identity") != binding.get("blob_identity")):
                status="STALE"
        result[evidence["id"]]=status
    return result


def apply_evidence_freshness(registry: dict[str, Any]) -> dict[str, Any]:
    """Return a copy with recomputed freshness; persistence is deliberately separate."""
    updated=copy.deepcopy(registry)
    statuses=compute_evidence_freshness(updated)
    for evidence in updated["records"]["evidence"]:
        evidence["freshness_status"]=statuses[evidence["id"]]
    return updated


def persist_evidence_freshness(registry: dict[str, Any], store, *, stream_id: str,
                               event_id: str, expected_version: int) -> tuple[dict[str, Any],dict[str, Any]]:
    """Persist a revision-bound freshness result as an immutable event."""
    updated = apply_evidence_freshness(registry)
    statuses = compute_evidence_freshness(updated)
    sources = {
        source["id"]: {
            "source_revision": source["source_revision"],
            "blob_identity": source["blob_identity"],
            "source_status": source.get("source_status"),
        }
        for source in updated["records"]["sources"]
    }
    payload = {"evidence_freshness": statuses, "source_bindings": sources}
    snapshot = store.get_stream(stream_id)
    if snapshot is None:
        if expected_version != 0:
            from .event_store import ConcurrencyConflict
            raise ConcurrencyConflict(f"Freshness stream does not exist; expected version {expected_version}")
        state_before = {}
        initial_state = {}
    else:
        state_before = snapshot["state"]
        initial_state = None
    state_after = {
        "evidence_freshness": statuses,
        "source_bindings": sources,
    }
    event = store.append_event(
        stream_id=stream_id,
        event_id=event_id,
        event_type="EVIDENCE_FRESHNESS_RECOMPUTED",
        payload=payload,
        state_after=state_after,
        expected_version=expected_version,
        initial_state=initial_state,
        expected_state=state_before if snapshot is not None else None,
    )
    return updated, event
