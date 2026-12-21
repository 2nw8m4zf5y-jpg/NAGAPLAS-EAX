"""Independent DEP-01 reference oracle using pairwise reachability, not the production SCC algorithm."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path
from typing import Any

EXPECTED_EDGES = {
    ("NCVES-DEP-01-EDGE-A-TO-B", "A", "B"),
    ("NCVES-DEP-01-EDGE-B-TO-A", "B", "A"),
}
EXPECTED_EDGE_SEMANTICS = {
    ("NCVES-DEP-01-EDGE-A-TO-B", "A", "B", "CONSTRAINS", "HARD_PREREQUISITE", True),
    ("NCVES-DEP-01-EDGE-B-TO-A", "B", "A", "CONSTRAINS", "HARD_PREREQUISITE", True),
}
OWNER_DECISION_BLOB_SHA = "73a920f2729572bf9a59a829b7b83ae72703a522"
EXPECTED_AUTHORIZED_MAPPING = "CONSTRAINS / HARD_PREREQUISITE / strict_prerequisite=true"
DEP01_EXECUTION_SCOPE = "GRAPH_PROJECTION_AND_CYCLIC_EDGE_RECORDS"


def _reachable(start: str, adjacency: dict[str, set[str]]) -> set[str]:
    seen: set[str] = set()
    stack = list(adjacency.get(start, set()))
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(adjacency.get(node, set()) - seen)
    return seen


def _node_id(value: Any) -> Any:
    if isinstance(value, dict):
        return value.get("node_id")
    return value


def _edge_semantics(edge: Any) -> tuple[Any, ...] | None:
    if not isinstance(edge, dict):
        return None
    relation_id = edge.get("relation_id", edge.get("id"))
    source = _node_id(edge.get("source"))
    target = _node_id(edge.get("target"))
    relation_type = edge.get("relation_type")
    dependency_class = edge.get("dependency_class")
    strict = edge.get("strict_prerequisite")
    if not all(isinstance(value, str) and value for value in (relation_id, source, target, relation_type, dependency_class)):
        return None
    if type(strict) is not bool:
        return None
    return (relation_id, source, target, relation_type, dependency_class, strict)


def _canonical(value: Any) -> str | None:
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    except (TypeError, ValueError):
        return None


def _normalise_input_edge(edge: dict[str, Any]) -> dict[str, Any]:
    source = edge["source"]
    target = edge["target"]
    if not isinstance(source, dict) or not isinstance(target, dict):
        raise ValueError("edge source/target must be objects")
    return {
        "relation_id": edge["relation_id"],
        "source": source["node_id"],
        "target": target["node_id"],
        "relation_type": edge["relation_type"],
        "dependency_class": edge["dependency_class"],
        "strict_prerequisite": edge["strict_prerequisite"],
        "owner": edge["owner"],
        "owner_authority": edge["owner_authority"],
        "decision_record_id": edge["decision_record_id"],
        "rationale": edge["rationale"],
        "source_locator": edge["source_locator"],
        "exit_condition": edge["exit_condition"],
        "source_revision": source["revision"],
        "target_revision": target["revision"],
    }


def evaluate_dep01_graph(payload: dict[str, Any]) -> dict[str, Any]:
    """Compute SCC equivalence classes by pairwise reachability."""
    errors: list[str] = []
    edges = payload.get("edges")
    if not isinstance(edges, list):
        return {
            "verdict": "FAIL",
            "algorithm": "PAIRWISE_REACHABILITY_EQUIVALENCE_CLASSES",
            "errors": ["EDGES_NOT_A_LIST"],
            "actual_scc": [],
            "expected_scc": [["A", "B"]],
            "actual_decision": "NOT_BLOCKED",
            "actual_strict_edges": [],
            "actual_cyclic_edge_ids": [],
        }

    strict_edges: list[tuple[str, str, str]] = []
    all_ids: list[str] = []
    adjacency: dict[str, set[str]] = {}
    for index, edge in enumerate(edges):
        if not isinstance(edge, dict):
            errors.append(f"EDGE_{index}_NOT_OBJECT")
            continue
        relation_id = edge.get("relation_id")
        source = edge.get("source", {}).get("node_id") if isinstance(edge.get("source"), dict) else None
        target = edge.get("target", {}).get("node_id") if isinstance(edge.get("target"), dict) else None
        relation_type = edge.get("relation_type")
        dependency_class = edge.get("dependency_class")
        strict = edge.get("strict_prerequisite")
        if not all(isinstance(value, str) and value for value in (relation_id, source, target)):
            errors.append(f"EDGE_{index}_IDENTITY_INVALID")
            continue
        all_ids.append(relation_id)
        if strict is True:
            if relation_type != "CONSTRAINS" or dependency_class != "HARD_PREREQUISITE":
                errors.append(f"EDGE_{relation_id}_STRICT_SEMANTICS_MISMATCH")
                continue
            strict_edges.append((relation_id, source, target))
            adjacency.setdefault(source, set()).add(target)
            adjacency.setdefault(target, set())
        elif strict is False and relation_type == "INFORMS" and dependency_class == "OPTIONAL_RELATIONSHIP":
            continue
        else:
            errors.append(f"EDGE_{relation_id}_CLASSIFICATION_INVALID")

    if len(all_ids) != len(set(all_ids)):
        errors.append("DUPLICATE_EDGE_ID")
    if set(strict_edges) != EXPECTED_EDGES:
        errors.append("FROZEN_STRICT_EDGE_SET_MISMATCH")

    reach = {node: _reachable(node, adjacency) for node in adjacency}
    unassigned = set(adjacency)
    components = []
    while unassigned:
        node = min(unassigned)
        component = sorted(
            other
            for other in unassigned
            if other == node or (other in reach.get(node, set()) and node in reach.get(other, set()))
        )
        components.append(component)
        unassigned.difference_update(component)

    actual_scc = sorted((component for component in components if len(component) > 1), key=lambda item: item[0])
    expected_scc = [["A", "B"]]
    actual_decision = "BLOCKED" if actual_scc else "NOT_BLOCKED"
    actual_cyclic_edge_ids = sorted(
        relation_id
        for relation_id, source, target in strict_edges
        if source == target or source in reach.get(target, set())
    )
    verdict = "PASS" if not errors and actual_scc == expected_scc and actual_decision == "BLOCKED" else "FAIL"
    return {
        "verdict": verdict,
        "algorithm": "PAIRWISE_REACHABILITY_EQUIVALENCE_CLASSES",
        "production_algorithm_imported": False,
        "actual_scc": actual_scc,
        "expected_scc": expected_scc,
        "actual_decision": actual_decision,
        "actual_strict_edges": [
            {"relation_id": item[0], "source": item[1], "target": item[2]}
            for item in sorted(strict_edges)
        ],
        "actual_cyclic_edge_ids": actual_cyclic_edge_ids,
        "errors": errors,
    }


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
        "source_locator": edge["source_locator"],
        "exit_condition": edge["exit_condition"],
        "source_revision": edge["source"]["revision"],
        "target_revision": edge["target"]["revision"],
    }


def _verify_durable_persistence(
    observation: dict[str, Any],
    expected_records: list[dict[str, Any]],
) -> list[str]:
    """Independently inspect SQLite bytes after the adapter's writer process has exited."""
    errors: list[str] = []
    persisted = observation.get("persistence_observation") if isinstance(observation, dict) else None
    if not isinstance(persisted, dict):
        return ["DURABLE_PERSISTENCE_OBSERVATION_MISSING"]

    database_value = persisted.get("database_path_absolute")
    if not isinstance(database_value, str) or not database_value:
        return ["DURABLE_PERSISTENCE_DATABASE_PATH_MISSING"]
    database = Path(database_value).resolve()
    if database.name != "dependency-graph.sqlite3" or database.parent.name != "dep01-persistence":
        errors.append("DURABLE_PERSISTENCE_DATABASE_PATH_INVALID")
    if not database.is_file():
        return errors + ["DURABLE_PERSISTENCE_DATABASE_MISSING"]

    relative_value = persisted.get("database_path_relative")
    if (
        not isinstance(relative_value, str)
        or Path(relative_value).is_absolute()
        or ".." in Path(relative_value).parts
    ):
        errors.append("DURABLE_PERSISTENCE_RELATIVE_PATH_INVALID")

    graph_id = persisted.get("graph_id")
    if not isinstance(graph_id, str) or not graph_id:
        return errors + ["DURABLE_PERSISTENCE_GRAPH_ID_MISSING"]

    connection = None
    try:
        connection = sqlite3.connect(f"file:{database.as_posix()}?mode=ro", uri=True, timeout=5.0)
        quick_check = connection.execute("PRAGMA quick_check").fetchone()
        if not quick_check or quick_check[0] != "ok":
            errors.append("DURABLE_PERSISTENCE_SQLITE_INTEGRITY_FAILURE")
        user_version = connection.execute("PRAGMA user_version").fetchone()[0]
        if user_version != 1:
            errors.append("DURABLE_PERSISTENCE_SCHEMA_VERSION_MISMATCH")
        row = connection.execute(
            "SELECT schema_version, record_count, payload, payload_sha256 "
            "FROM dependency_snapshots WHERE graph_id = ?",
            (graph_id,),
        ).fetchone()
        if row is None:
            errors.append("DURABLE_PERSISTENCE_SNAPSHOT_NOT_FOUND")
        else:
            schema_version, record_count, raw_payload, expected_digest = row
            payload = bytes(raw_payload)
            actual_digest = hashlib.sha256(payload).hexdigest()
            if actual_digest != expected_digest:
                errors.append("PERSISTED_SNAPSHOT_SHA256_MISMATCH")
            if persisted.get("payload_sha256") != actual_digest:
                errors.append("PERSISTENCE_OBSERVATION_SHA256_MISMATCH")
            if schema_version != 1 or persisted.get("schema_version") != 1:
                errors.append("PERSISTED_SNAPSHOT_SCHEMA_VERSION_MISMATCH")
            if record_count != len(expected_records) or persisted.get("record_count") != record_count:
                errors.append("PERSISTED_SNAPSHOT_RECORD_COUNT_MISMATCH")
            try:
                decoded = json.loads(payload.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                decoded = None
                errors.append("PERSISTED_SNAPSHOT_JSON_INVALID")
            if isinstance(decoded, dict):
                if set(decoded) != {"graph_id", "records", "schema_version"}:
                    errors.append("PERSISTED_SNAPSHOT_ENVELOPE_INVALID")
                if decoded.get("graph_id") != graph_id or decoded.get("schema_version") != 1:
                    errors.append("PERSISTED_SNAPSHOT_IDENTITY_MISMATCH")
                if _canonical(decoded) != payload.decode("utf-8"):
                    errors.append("PERSISTED_SNAPSHOT_NOT_CANONICAL")
                if _canonical(decoded.get("records")) != _canonical(expected_records):
                    errors.append("PERSISTED_ORIGINAL_EDGE_RECORDS_MISMATCH")
                if _canonical(persisted.get("readback_records")) != _canonical(decoded.get("records")):
                    errors.append("PERSISTENCE_READER_OUTPUT_MISMATCH")
            else:
                errors.append("PERSISTED_SNAPSHOT_ENVELOPE_INVALID")
        if persisted.get("database_size_bytes") != database.stat().st_size:
            errors.append("PERSISTED_DATABASE_SIZE_MISMATCH")
    except (OSError, sqlite3.Error, ValueError, TypeError) as exc:
        errors.append("DURABLE_PERSISTENCE_READBACK_ERROR:" + type(exc).__name__)
    finally:
        if connection is not None:
            connection.close()

    writer_pid = persisted.get("writer_process_id")
    reader_pid = persisted.get("reader_process_id")
    if not isinstance(writer_pid, int) or writer_pid <= 0:
        errors.append("PERSISTENCE_WRITER_PROCESS_ID_INVALID")
    if not isinstance(reader_pid, int) or reader_pid <= 0:
        errors.append("PERSISTENCE_READER_PROCESS_ID_INVALID")
    if isinstance(writer_pid, int) and isinstance(reader_pid, int) and writer_pid == reader_pid:
        errors.append("PERSISTENCE_WRITER_READER_PROCESS_NOT_DISTINCT")
    if persisted.get("writer_exit_code") != 0 or persisted.get("reader_exit_code") != 0:
        errors.append("PERSISTENCE_PROCESS_EXIT_FAILURE")
    if persisted.get("writer_process_terminated_before_reload") is not True:
        errors.append("PERSISTENCE_WRITER_NOT_TERMINATED_BEFORE_RELOAD")
    if persisted.get("readback_exact_match") is not True:
        errors.append("PERSISTENCE_READBACK_NOT_EXACT")
    if persisted.get("status") != "PERSISTED_AND_RELOADED":
        errors.append("PERSISTENCE_STATUS_NOT_COMPLETE")
    return list(dict.fromkeys(errors))


def verify_dep01(record: dict[str, Any], fixture: dict[str, Any], observation: dict[str, Any]) -> dict[str, Any]:
    """Independently verify graph semantics and exact cyclic-edge record carry-through."""
    graph_errors: list[str] = []
    authority_errors: list[str] = []

    if not isinstance(record, dict) or record.get("test_id") != "NCVES-RM-DEP-01":
        authority_errors.append("FROZEN_TEST_ID_MISMATCH")

    payload = fixture.get("payload", {}) if isinstance(fixture, dict) else {}
    if not isinstance(payload, dict):
        payload = {}
        graph_errors.append("FIXTURE_PAYLOAD_INVALID")

    graph = evaluate_dep01_graph(payload)
    graph_errors.extend(graph["errors"])
    if graph["verdict"] != "PASS":
        graph_errors.append("INDEPENDENT_GRAPH_EXPECTATION_FAILED")

    assessment = observation.get("adapter_assessment") if isinstance(observation, dict) else None
    sut_outputs = observation.get("sut_outputs") if isinstance(observation, dict) else None
    if not isinstance(observation, dict) or observation.get("execution_scope") != DEP01_EXECUTION_SCOPE:
        graph_errors.append("SUT_EXECUTION_SCOPE_NOT_EXPLICIT")
    if not isinstance(sut_outputs, dict):
        graph_errors.append("SUT_GRAPH_PROJECTION_MISSING")
        sut_outputs = {}
    if not isinstance(assessment, dict):
        graph_errors.append("ADAPTER_ASSESSMENT_MISSING")
        assessment = {}

    expected_raw_edges = payload.get("edges", [])
    if not isinstance(expected_raw_edges, list):
        expected_raw_edges = []
        graph_errors.append("FIXTURE_ORIGINAL_EDGE_RECORDS_INVALID")
    expected_cyclic_edge_ids = graph.get("actual_cyclic_edge_ids", [])
    expected_cyclic_id_set = set(expected_cyclic_edge_ids)
    expected_raw_cyclic_edges = sorted(
        [
            edge for edge in expected_raw_edges
            if isinstance(edge, dict) and edge.get("relation_id") in expected_cyclic_id_set
        ],
        key=lambda edge: edge.get("relation_id", ""),
    )
    persistence_errors = _verify_durable_persistence(observation, expected_raw_cyclic_edges)
    observed_raw_edges = sut_outputs.get("original_edge_records")
    raw_records_match = (
        isinstance(observed_raw_edges, list)
        and _canonical(observed_raw_edges) == _canonical(expected_raw_cyclic_edges)
    )
    if not raw_records_match:
        graph_errors.append("SUT_ORIGINAL_EDGE_RECORDS_MISMATCH")
    if set(sut_outputs) != {"strongly_connected_components", "original_edge_records"}:
        graph_errors.append("SUT_OUTPUTS_CONTAIN_ADAPTER_DERIVED_OR_UNSUPPORTED_FIELDS")

    observed_ids_from_raw = [
        edge.get("relation_id") if isinstance(edge, dict) else None
        for edge in observed_raw_edges
    ] if isinstance(observed_raw_edges, list) else []
    observed_ids_match = observed_ids_from_raw == expected_cyclic_edge_ids
    if not observed_ids_match:
        graph_errors.append("SUT_CYCLIC_EDGE_IDS_MISMATCH")

    expected_original_edges = [
        _normalise_original_edge_record(edge)
        for edge in expected_raw_cyclic_edges
        if isinstance(edge, dict)
    ]
    if sut_outputs.get("strongly_connected_components") != graph["expected_scc"]:
        graph_errors.append("SUT_SCC_DIFFERS_FROM_INDEPENDENT_ORACLE")

    adapter_derived = assessment.get("adapter_derived")
    if not isinstance(adapter_derived, dict):
        graph_errors.append("ADAPTER_DERIVED_ASSESSMENT_MISSING")
        adapter_derived = {}
    if adapter_derived.get("derivation_origin") != "ENGINEERING_ADAPTER_DERIVED_FROM_SUT_RETURNS_AND_FROZEN_FIXTURE":
        graph_errors.append("ADAPTER_DERIVED_ORIGIN_NOT_EXPLICIT")
    if adapter_derived.get("cycle_present") is not bool(graph["expected_scc"]):
        graph_errors.append("ADAPTER_DERIVED_CYCLE_PRESENCE_MISMATCH")
    if adapter_derived.get("cyclic_edge_ids") != expected_cyclic_edge_ids:
        graph_errors.append("ADAPTER_DERIVED_CYCLIC_EDGE_IDS_MISMATCH")
    if adapter_derived.get("normalized_original_edges") != expected_original_edges:
        graph_errors.append("ADAPTER_DERIVED_NORMALIZED_EDGE_RECORDS_MISMATCH")
    if adapter_derived.get("observed_edge_ids") != observed_ids_from_raw:
        graph_errors.append("ADAPTER_DERIVED_OBSERVED_EDGE_IDS_MISMATCH")
    if adapter_derived.get("original_edges_preserved") is not raw_records_match:
        graph_errors.append("ADAPTER_DERIVED_PRESERVATION_FLAG_MISMATCH")
    expected_status = "SUT_RETURNED_FULL_CYCLIC_EDGE_RECORDS" if raw_records_match else "NOT_VERIFIED"
    if adapter_derived.get("original_edge_preservation_status") != expected_status:
        graph_errors.append("ADAPTER_DERIVED_PRESERVATION_STATUS_MISMATCH")

    if assessment.get("decision_origin") != "NOT_EXPOSED_BY_PRODUCTION_SUT":
        graph_errors.append("SUT_DECISION_ORIGIN_MISREPRESENTED")

    if assessment.get("metadata_validation_origin") != "ENGINEERING_ADAPTER_VALIDATION_OF_FIXTURE_DERIVED_NORMALIZED_RECORDS":
        graph_errors.append("ADAPTER_METADATA_VALIDATION_ORIGIN_NOT_EXPLICIT")
    metadata = assessment.get("metadata_validation", {})
    if not isinstance(metadata, dict):
        graph_errors.append("ADAPTER_EDGE_METADATA_INVALID")
        metadata = {}
    if metadata.get("decision") != "PASS":
        graph_errors.append("SUT_EDGE_METADATA_VALIDATION_FAILED")
    if metadata.get("schema_status") != "PASS":
        graph_errors.append("SUT_EDGE_METADATA_SCHEMA_FAILED")
    if metadata.get("issues") != []:
        graph_errors.append("SUT_EDGE_METADATA_ISSUES_PRESENT")
    if metadata.get("authorized_mapping") != EXPECTED_AUTHORIZED_MAPPING:
        graph_errors.append("SUT_EDGE_METADATA_MAPPING_MISMATCH")

    if assessment.get("edge_deletion_permitted") is not False:
        graph_errors.append("ADAPTER_EDGE_DELETION_PERMISSION_NOT_DENIED")
    if assessment.get("edge_relabeling_permitted") is not False:
        graph_errors.append("ADAPTER_EDGE_RELABELING_PERMISSION_NOT_DENIED")

    if metadata.get("decision_record_blob_sha") != OWNER_DECISION_BLOB_SHA:
        authority_errors.append("OWNER_DECISION_RECORD_BLOB_MISMATCH")
    if metadata.get("decision_actor") != "DELEGATED_ENGINEERING_AUTHORITY":
        authority_errors.append("OWNER_DECISION_ACTOR_MISMATCH")

    owner_path = Path(__file__).resolve().parent / "NCVES-REV033-OWNER-DECISION-RECORD-003.md"
    owner_bytes = owner_path.read_bytes()
    owner_sha = hashlib.sha1(b"blob " + str(len(owner_bytes)).encode("ascii") + b"\0" + owner_bytes).hexdigest()
    owner_text = owner_bytes.decode("utf-8")
    decision = payload.get("decision", {})
    if owner_sha != OWNER_DECISION_BLOB_SHA:
        authority_errors.append("OWNER_DECISION_RECORD_BLOB_MISMATCH")
    if (
        decision.get("decision_id") != "NCVES-DEP01-OWNER-DECISION-002"
        or decision.get("decision_actor") != "DELEGATED_ENGINEERING_AUTHORITY"
    ):
        authority_errors.append("OWNER_DECISION_IDENTITY_MISMATCH")
    if not all(
        token in owner_text
        for token in (
            "NCVES-DEP01-OWNER-DECISION-002",
            "CONSTRAINS",
            "HARD_PREREQUISITE",
            "synthetic strict-cycle negative-control",
        )
    ):
        authority_errors.append("OWNER_DECISION_SCOPE_TEXT_MISMATCH")
    if payload.get("scope_limit") != "TEST_FIXTURE_ONLY_NOT_A_PRODUCTION_DEPENDENCY_ASSERTION":
        authority_errors.append("PRODUCTION_SCOPE_BOUNDARY_MISSING")

    errors = list(dict.fromkeys(graph_errors + persistence_errors + authority_errors))
    graph_verdict = "FAIL" if graph_errors else "PASS"
    durable_persistence_verified = not persistence_errors
    owner_authority_authenticated = False
    authority_gaps = ["OWNER_AUTHORITY_NOT_AUTHENTICATED"]
    owner_decision_content_verified = not authority_errors
    original_edges_verified = raw_records_match
    observed_edge_ids_verified = observed_ids_match

    if errors:
        decision_result = "FAIL"
        rationale = "Graph output, original edge records, metadata or pinned owner-decision content comparison failed: " + ", ".join(errors)
    else:
        decision_result = "BLOCKED"
        rationale = (
            "The algorithmically distinct Engineering reference oracle verifies the SCC, exact original cyclic-edge records, "
            "and SQLite persistence/reload after the writer process exits. This is runner-local file-backed persistence, "
            "not proof of replicated production storage or role-independent Auditor verification. Overall decision remains "
            "BLOCKED because Owner authority is not externally authenticated."
        )

    return {
        "oracle_id": "NCVES-DEP-01-INDEPENDENT-GRAPH-AND-AUTHORITY-ORACLE-001",
        "graph_verdict": graph_verdict,
        "decision": decision_result,
        "rationale": rationale,
        "algorithm": graph["algorithm"],
        "independent_scc": graph["actual_scc"],
        "expected_scc": graph["expected_scc"],
        "actual_cyclic_edge_ids": graph["actual_cyclic_edge_ids"],
        "expected_cyclic_edge_ids": graph["actual_cyclic_edge_ids"],
        "original_edges_verified": original_edges_verified,
        "observed_edge_ids_verified": observed_edge_ids_verified,
        "original_edge_preservation_status": "ENGINEERING_REFERENCE_VERIFIED_AT_FUNCTION_RETURN_BOUNDARY" if original_edges_verified else "NOT_VERIFIED",
        "durable_persistence_verified": durable_persistence_verified,
        "durable_persistence_status": "ENGINEERING_REFERENCE_VERIFIED_ACROSS_PROCESS_RELOAD" if durable_persistence_verified else "NOT_VERIFIED",
        "persistence_errors": persistence_errors,
        "sut_execution_scope": observation.get("execution_scope") if isinstance(observation, dict) else None,
        "decision_origin": "ENGINEERING_REFERENCE_ORACLE",
        "cyclic_edge_ids_verified": "SUT_CYCLIC_EDGE_IDS_MISMATCH" not in graph_errors,
        "owner_decision_blob_sha": owner_sha,
        "oracle_type": "ENGINEERING_REFERENCE_ORACLE",
        "independence_scope": "ALGORITHMIC_ONLY; NOT ROLE-INDEPENDENT OR OWNER-AUTHORITY-AUTHENTICATED",
        "owner_decision_content_verified": owner_decision_content_verified,
        "owner_authority_authenticated": owner_authority_authenticated,
        "authority_gaps": authority_gaps,
        "graph_errors": list(dict.fromkeys(graph_errors)),
        "authority_errors": list(dict.fromkeys(authority_errors)),
        "errors": errors,
        "common_mode_risks": [
            "The SUT and reference oracle consume the same source-pinned frozen fixture; the oracle independently pins the required edge identities, directions and dependency semantics.",
            "The new SQLite snapshot is a runner-local file-backed boundary; this test does not prove replicated storage, host-loss recovery, or integration with the NAGAPLAS application database.",
            "The owner decision record is Git-blob-pinned but not cryptographically authenticated by an external trust source.",
            "The oracle uses pairwise graph reachability and does not import the production iterative Tarjan SCC implementation.",
        ],
    }
