"""SUT adapter for the frozen synthetic NCVES DEP-01 scenario."""
from __future__ import annotations

import atexit
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from copy import deepcopy
from pathlib import Path
from typing import Any

from ncves.engine.dependency_graph import cyclic_edges, strongly_connected_components, validate_dependency_edge_metadata
from ncves.engine.phase_gate import git_blob_sha

_DEP01_OWNER_DECISION_BLOB_SHA = "73a920f2729572bf9a59a829b7b83ae72703a522"
_DEP01_SOURCE_ID = "SRC-NCVES-REV03"
_DEP01_SOURCE_BLOB_SHA = "26466bc925c9cf2a4781671024bd00344413a4fe"
_DEP01_EXECUTION_SCOPE = "GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"
_REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_EVIDENCE_ROOT = Path(tempfile.mkdtemp(prefix="ncves-dep01-test-evidence-"))
atexit.register(shutil.rmtree, str(_DEFAULT_EVIDENCE_ROOT), ignore_errors=True)


def _persist_and_reload_original_edge_records(
    records: list[dict[str, Any]],
    execution_context: dict[str, Any] | None,
) -> dict[str, Any]:
    context = execution_context if isinstance(execution_context, dict) else {}
    configured_root = context.get("evidence_root")
    evidence_root = (
        Path(configured_root).resolve()
        if isinstance(configured_root, str) and configured_root
        else _DEFAULT_EVIDENCE_ROOT / uuid.uuid4().hex
    )
    evidence_root.mkdir(parents=True, exist_ok=True)
    storage_root = evidence_root / "dep01-persistence"
    storage_root.mkdir(parents=True, exist_ok=True)
    database_path = storage_root / "dependency-graph.sqlite3"

    records_digest = hashlib.sha256(_canonical(records).encode("utf-8")).hexdigest()
    graph_id = f"NCVES-RM-DEP-01:{records_digest}"
    input_path = storage_root / f"writer-input-{uuid.uuid4().hex}.json"
    input_bytes = _canonical({"graph_id": graph_id, "records": records}).encode("utf-8")
    with input_path.open("xb") as stream:
        stream.write(input_bytes)
        stream.flush()
        os.fsync(stream.fileno())

    writer = subprocess.run(
        [
            sys.executable, "-m", "ncves.engine.dependency_store",
            "write", "--db", str(database_path), "--input", str(input_path),
        ],
        cwd=str(_REPOSITORY_ROOT),
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    base = {
        "storage_boundary": "NCVES_DEPENDENCY_GRAPH_SQLITE_SNAPSHOT_V1",
        "database_path_absolute": str(database_path.resolve()),
        "database_path_relative": str(database_path.relative_to(evidence_root)),
        "graph_id": graph_id,
        "schema_version": 1,
        "record_count": len(records),
        "database_size_bytes": database_path.stat().st_size if database_path.is_file() else None,
        "writer_process_terminated_before_reload": True,
        "readback_exact_match": False,
        "readback_records": None,
    }
    if writer.returncode != 0:
        return {
            **base,
            "writer_process_id": None,
            "reader_process_id": None,
            "writer_exit_code": writer.returncode,
            "reader_exit_code": None,
            "payload_sha256": None,
            "status": "PERSISTENCE_WRITE_FAILED",
            "error": writer.stderr.strip(),
        }
    try:
        writer_result = json.loads(writer.stdout)
    except json.JSONDecodeError:
        return {
            **base,
            "writer_process_id": None,
            "reader_process_id": None,
            "writer_exit_code": writer.returncode,
            "reader_exit_code": None,
            "payload_sha256": None,
            "status": "PERSISTENCE_WRITER_OUTPUT_INVALID",
            "error": "writer did not return valid JSON",
        }

    # The writer subprocess has exited before a separate process opens the database.
    reader = subprocess.run(
        [
            sys.executable, "-m", "ncves.engine.dependency_store",
            "read", "--db", str(database_path), "--graph-id", graph_id,
        ],
        cwd=str(_REPOSITORY_ROOT),
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if reader.returncode != 0:
        return {
            **base,
            "writer_process_id": writer_result.get("writer_pid"),
            "reader_process_id": None,
            "writer_exit_code": writer.returncode,
            "reader_exit_code": reader.returncode,
            "payload_sha256": writer_result.get("payload_sha256"),
            "status": "PERSISTENCE_RELOAD_FAILED",
            "error": reader.stderr.strip(),
        }
    try:
        reader_result = json.loads(reader.stdout)
    except json.JSONDecodeError:
        return {
            **base,
            "writer_process_id": writer_result.get("writer_pid"),
            "reader_process_id": None,
            "writer_exit_code": writer.returncode,
            "reader_exit_code": reader.returncode,
            "payload_sha256": writer_result.get("payload_sha256"),
            "status": "PERSISTENCE_READER_OUTPUT_INVALID",
            "error": "reader did not return valid JSON",
        }
    exact_match = _canonical(reader_result.get("records")) == _canonical(records)
    return {
        **base,
        "schema_version": reader_result.get("schema_version"),
        "record_count": reader_result.get("record_count"),
        "payload_sha256": reader_result.get("payload_sha256"),
        "database_size_bytes": reader_result.get("database_size_bytes"),
        "writer_process_id": writer_result.get("writer_pid"),
        "reader_process_id": reader_result.get("reader_pid"),
        "writer_exit_code": writer.returncode,
        "reader_exit_code": reader.returncode,
        "readback_exact_match": exact_match,
        "readback_records": reader_result.get("records"),
        "status": "PERSISTED_AND_RELOADED" if exact_match else "PERSISTENCE_READBACK_MISMATCH",
    }


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _validate_raw_edges(raw_edges: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_edges, list) or not raw_edges:
        raise ValueError("DEP-01 edges must be a non-empty list")
    for index, edge in enumerate(raw_edges):
        if not isinstance(edge, dict):
            raise ValueError(f"DEP-01 edge {index} must be an object")
        source, target = edge.get("source"), edge.get("target")
        if not isinstance(source, dict) or not isinstance(target, dict):
            raise ValueError(f"DEP-01 edge {index} source/target must be objects")
        for field in ("relation_id", "relation_type", "dependency_class", "owner",
                      "owner_authority", "decision_record_id", "rationale",
                      "exit_condition"):
            if not isinstance(edge.get(field), str) or not edge[field]:
                raise ValueError(f"DEP-01 edge {index} {field} is invalid")
        source_locators = edge.get("source_locator")
        if not isinstance(source_locators, list) or not source_locators:
            raise ValueError(f"DEP-01 edge {index} source_locator must be a non-empty list")
        for locator_index, locator in enumerate(source_locators):
            if not isinstance(locator, dict):
                raise ValueError(f"DEP-01 edge {index} source_locator[{locator_index}] must be an object")
            for locator_field in ("source", "repository", "path", "commit_sha", "blob_sha"):
                value = locator.get(locator_field)
                if not isinstance(value, str) or not value:
                    raise ValueError(
                        f"DEP-01 edge {index} source_locator[{locator_index}] {locator_field} is invalid"
                    )
            for digest_field in ("commit_sha", "blob_sha"):
                digest = locator[digest_field]
                if len(digest) != 40 or any(char not in "0123456789abcdef" for char in digest):
                    raise ValueError(
                        f"DEP-01 edge {index} source_locator[{locator_index}] {digest_field} must be a lowercase Git SHA-1"
                    )
        for endpoint_name, endpoint in (("source", source), ("target", target)):
            if not isinstance(endpoint.get("node_id"), str) or not endpoint["node_id"]:
                raise ValueError(f"DEP-01 edge {index} {endpoint_name} node_id is invalid")
            if not isinstance(endpoint.get("revision"), str) or not endpoint["revision"]:
                raise ValueError(f"DEP-01 edge {index} {endpoint_name} revision is invalid")
        if type(edge.get("strict_prerequisite")) is not bool:
            raise ValueError(f"DEP-01 edge {index} strict_prerequisite must be boolean")
    return raw_edges


def _normalise_original_edge_record(edge: dict[str, Any]) -> dict[str, Any]:
    return {
        "relation_id": edge["relation_id"],
        "source": edge["source"]["node_id"],
        "target": edge["target"]["node_id"],
        "relation_type": edge["relation_type"],
        "dependency_class": edge["dependency_class"],
        "strict_prerequisite": edge["strict_prerequisite"],
        "owner": edge["owner"],
        "owner_authority": edge["owner_authority"],
        "decision_record_id": edge["decision_record_id"],
        "rationale": edge["rationale"],
        "source_locator": deepcopy(edge["source_locator"]),
        "exit_condition": edge["exit_condition"],
        "source_revision": edge["source"]["revision"],
        "target_revision": edge["target"]["revision"],
    }


def observe_dep01(
    record: dict[str, Any],
    fixture: dict[str, Any],
    execution_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if not isinstance(record, dict) or record.get("test_id") != "NCVES-RM-DEP-01":
        raise ValueError("DEP-01 adapter received a different test record")
    if not isinstance(fixture, dict) or not isinstance(fixture.get("payload"), dict):
        raise ValueError("DEP-01 fixture payload must be an object")
    payload = fixture["payload"]
    raw_edges = _validate_raw_edges(payload.get("edges"))

    # The production filter receives the complete raw source records directly.
    # A deep copy isolates the frozen fixture from mutations at the SUT boundary.
    graph_edges = [
        {
            "id": edge["relation_id"],
            "source_node": edge["source"]["node_id"],
            "target_node": edge["target"]["node_id"],
        }
        for edge in raw_edges
    ]
    nodes = {node for edge in graph_edges for node in (edge["source_node"], edge["target_node"])}
    components = strongly_connected_components(nodes, graph_edges)
    sut_input_records = deepcopy(raw_edges)
    cyclic_edge_records = cyclic_edges(sut_input_records)
    original_edge_records = cyclic_edge_records
    persistence_observation = _persist_and_reload_original_edge_records(
        original_edge_records, execution_context
    )
    cyclic_ids = [
        edge.get("relation_id", edge.get("id"))
        for edge in cyclic_edge_records
        if isinstance(edge, dict)
    ]
    verified_records = []
    for edge in cyclic_edge_records:
        if not isinstance(edge, dict) or not isinstance(edge.get("relation_id"), str) or not edge["relation_id"]:
            continue
        try:
            normalised = _normalise_original_edge_record(edge)
        except (KeyError, TypeError, ValueError):
            continue
        verified_records.append((edge["relation_id"], normalised))
    verified_records.sort(key=lambda item: item[0])
    original_edges = [item[1] for item in verified_records]
    observed_edge_ids = [
        edge.get("relation_id", edge.get("id"))
        for edge in cyclic_edge_records
        if isinstance(edge, dict)
    ]
    component_by_node = {node: component for component in components for node in component}
    expected_cyclic_records = [
        edge for edge in raw_edges
        if component_by_node.get(edge["source"]["node_id"]) is not None
        and component_by_node.get(edge["source"]["node_id"]) is component_by_node.get(edge["target"]["node_id"])
    ]
    expected_cyclic_records.sort(key=lambda edge: edge["relation_id"])
    original_edges_preserved = (
        len(cyclic_edge_records) == len(expected_cyclic_records)
        and _canonical(cyclic_edge_records) == _canonical(expected_cyclic_records)
    )

    owner_record_path = Path(__file__).resolve().parents[1] / "NCVES-REV033-OWNER-DECISION-RECORD-003.md"
    owner_record_bytes = owner_record_path.read_bytes()
    owner_record_blob_sha = git_blob_sha(owner_record_bytes)
    decision = payload.get("decision")
    if not isinstance(decision, dict):
        raise ValueError("DEP-01 decision must be an object")
    if owner_record_blob_sha != _DEP01_OWNER_DECISION_BLOB_SHA:
        raise ValueError("DEP-01 delegated decision record blob pin mismatch")
    decision_id = decision.get("decision_id")
    decision_actor = decision.get("decision_actor")
    if (
        not isinstance(decision_id, str)
        or not decision_id.strip()
        or not isinstance(decision_actor, str)
        or not decision_actor.strip()
    ):
        raise ValueError("DEP-01 delegated decision identity/actor mismatch")
    if decision_id != "NCVES-DEP01-OWNER-DECISION-002" or decision_actor != "DELEGATED_ENGINEERING_AUTHORITY":
        raise ValueError("DEP-01 delegated decision identity/actor mismatch")
    owner_text = owner_record_bytes.decode("utf-8")
    required_owner_text = ("Owner-Delegated Decision Record 003", "owner explicitly instructed the Engineering Assistant", "NCVES-DEP01-OWNER-DECISION-002", "CONSTRAINS", "HARD_PREREQUISITE", "synthetic strict-cycle negative-control")
    if not all(token in owner_text for token in required_owner_text):
        raise ValueError("DEP-01 delegated authority scope is not present in the pinned record")

    node_bindings = {
        node: {"source_id": _DEP01_SOURCE_ID, "source_blob_sha": _DEP01_SOURCE_BLOB_SHA}
        for node in sorted(nodes)
    }
    normalized_edges = []
    for edge in raw_edges:
        normalized_edges.append({
            "id": edge["relation_id"],
            "source_node": edge["source"]["node_id"],
            "target_node": edge["target"]["node_id"],
            "relation_type": edge["relation_type"],
            "dependency_class": edge["dependency_class"],
            "strict_prerequisite": edge["strict_prerequisite"],
            "owner": edge["owner"],
            "version": edge["source"]["revision"],
            "rationale": edge["rationale"],
            "source_locator": "; ".join(item["source"] for item in edge["source_locator"]),
            "exit_condition": edge["exit_condition"],
            "test_id": record["test_id"],
            "decision_record_ref": decision["decision_id"],
            "decision_record_blob_sha": owner_record_blob_sha,
            "source_revision": dict(node_bindings[edge["source"]["node_id"]]),
            "target_revision": dict(node_bindings[edge["target"]["node_id"]]),
        })
    metadata_payload = {"node_bindings": node_bindings, "edges": normalized_edges}
    schema_issues = []
    try:
        validate_dependency_edge_metadata(record["test_id"], metadata_payload, decision["decision_id"], owner_record_blob_sha)
        schema_status = "PASS"
    except ValueError as exc:
        schema_status = "FAIL"
        schema_issues = [str(exc)]
    metadata_validation = {
        "decision": "PASS" if schema_status == "PASS" else "FAIL",
        "schema_status": schema_status,
        "issues": schema_issues,
        "reason": "Both synthetic edges are explicitly mapped to registered NCGS CONSTRAINS / HARD_PREREQUISITE semantics by the pinned owner-delegated decision; the strict cycle remains an intentional BLOCKED negative-control.",
        "owner_clarification_required": False,
        "unresolved_relation_types": [],
        "unresolved_dependency_classes": [],
        "authorized_mapping": "CONSTRAINS / HARD_PREREQUISITE / strict_prerequisite=true",
        "decision_actor": decision["decision_actor"],
        "decision_record_blob_sha": owner_record_blob_sha,
    }
    return {
        "observation_type": "SUT_EXECUTION",
        "execution_class": "SUT_EXECUTED",
        "execution_scope": _DEP01_EXECUTION_SCOPE,
        "sut_outputs": {
            "strongly_connected_components": components,
            "original_edge_records": original_edge_records,
        },
        "persistence_observation": persistence_observation,
        "adapter_assessment": {
            "decision_origin": "NOT_EXPOSED_BY_PRODUCTION_SUT",
            "adapter_derived": {
                "derivation_origin": "ENGINEERING_ADAPTER_DERIVED_FROM_SUT_RETURNS_AND_FROZEN_FIXTURE",
                "cycle_present": bool(components),
                "cyclic_edge_ids": cyclic_ids,
                "normalized_original_edges": original_edges,
                "observed_edge_ids": observed_edge_ids,
                "original_edges_preserved": original_edges_preserved,
                "original_edge_preservation_status": (
                    "SUT_RETURNED_FULL_CYCLIC_EDGE_RECORDS" if original_edges_preserved else "NOT_VERIFIED"
                ),
                "original_edge_preservation_reason": (
                    "Adapter-derived comparison of raw production return records with the fixture-selected cyclic "
                    "records. Level-2, Level-3 and the reference oracle independently re-derive identifiers and "
                    "compare raw records; this is not itself SUT evidence or durable persistence."
                ),
            },
            "metadata_validation_origin": "ENGINEERING_ADAPTER_VALIDATION_OF_FIXTURE_DERIVED_NORMALIZED_RECORDS",
            "metadata_validation": metadata_validation,
            "scope_limit": payload.get("scope_limit"),
            "edge_deletion_permitted": False,
            "edge_relabeling_permitted": False,
        },
    }
