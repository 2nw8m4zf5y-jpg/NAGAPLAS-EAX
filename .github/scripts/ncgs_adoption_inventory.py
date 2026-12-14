"""Classifier for a captured NCGS Documents repository tree inventory.

This is a snapshot characterization helper. It does not query GitHub or
claim that a later repository state is unchanged.
"""
import re


def classify_paths(paths):
    paths = sorted(set(paths))
    return {
        "metadata_sidecars": [p for p in paths if p.lower().endswith(".meta.json")],
        "event_catalogues_or_records": [
            p for p in paths
            if "/events/" in p or "/event/" in p or "/lifecycle/" in p
            or "/lifecycles/" in p or p.endswith(".event.json")
            or p.endswith(".transition.json")
        ],
        "event_schemas": [p for p in paths if p.endswith("contract-transition-event.schema.json")],
        "baseline_manifests": [
            p for p in paths
            if p.endswith("/baseline-manifest.json") or p.endswith("/baseline-manifest.yaml")
        ],
        "pilot_validation_artifacts": [
            p for p in paths
            if re.search(r"(^|[/_.-])pilots?([/_.-]|$)", p, re.IGNORECASE)
        ],
    }
