"""Dependency-aware evidence freshness recomputation."""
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
