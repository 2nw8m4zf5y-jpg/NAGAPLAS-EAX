"""Owner-authority and blocked-work controls; no inferred approvals."""
from __future__ import annotations
from collections import deque
from ncves.engine.phase_gate import git_blob_sha
from typing import Any
def evaluate_owner_decision(test_id:str,matrix_item:dict[str,Any]|None,explicit_record:dict[str,Any]|None,record_bytes:bytes|None=None,*,matrix_document_bytes:bytes|None=None,expected_matrix_blob_sha:str|None=None)->dict[str,Any]:
    """Verify the exact pinned matrix artifact, exact matrix row and persisted decision record."""
    if not isinstance(matrix_item,dict):
        return {"decision":"BLOCKED","reason":"no exact owner-decision matrix item is registered"}
    if not isinstance(explicit_record,dict):
        return {"decision":"BLOCKED","reason":"no explicit owner decision record exists for this exact test/scope"}
    if not isinstance(matrix_document_bytes,bytes) or not isinstance(expected_matrix_blob_sha,str):
        return {"decision":"BLOCKED","reason":"exact owner-decision matrix artifact bytes and pinned blob SHA are required"}
    actual_matrix_blob_sha=git_blob_sha(matrix_document_bytes)
    if actual_matrix_blob_sha!=expected_matrix_blob_sha:
        return {"decision":"FAIL","reason":"owner-decision matrix artifact blob SHA mismatch","expected":expected_matrix_blob_sha,"actual":actual_matrix_blob_sha}
    import json
    try:
        matrix_document=json.loads(matrix_document_bytes.decode("utf-8"))
    except (UnicodeDecodeError,json.JSONDecodeError):
        return {"decision":"FAIL","reason":"owner-decision matrix artifact is not valid UTF-8 JSON"}
    bindings=matrix_document.get("decision_bindings") if isinstance(matrix_document,dict) else None
    if not isinstance(bindings,list):
        return {"decision":"BLOCKED","reason":"owner-decision matrix has no exact decision_bindings registry"}
    matrix_item_id=matrix_item.get("matrix_item_id")
    if not isinstance(matrix_item_id,str) or not matrix_item_id:
        return {"decision":"BLOCKED","reason":"matrix_item_id is required"}
    matches=[row for row in bindings if isinstance(row,dict) and row.get("matrix_item_id")==matrix_item_id]
    if len(matches)!=1:
        return {"decision":"FAIL","reason":"matrix item ID is missing or non-unique in the pinned matrix","matrix_item_id":matrix_item_id,"matches":len(matches)}
    canonical=lambda value:json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    if canonical(matches[0])!=canonical(matrix_item):
        return {"decision":"FAIL","reason":"caller-supplied matrix item differs from the exact row in the pinned matrix","matrix_item_id":matrix_item_id}
    matrix_fields={"matrix_item_id","test_id","decision_id","allowed_actor","authority_kind","allowed_decisions","scope","source_blob_sha","record_blob_sha","record_required_text"}
    missing_matrix=sorted(matrix_fields-set(matrix_item))
    if missing_matrix:
        return {"decision":"BLOCKED","reason":"owner decision matrix evidence incomplete","missing_fields":missing_matrix}
    record_fields={"test_id","decision_id","actor","decision","scope","source_blob_sha","record_blob_sha","rationale"}
    missing_record=sorted(record_fields-set(explicit_record))
    if missing_record:
        return {"decision":"BLOCKED","reason":"owner decision evidence incomplete","missing_fields":missing_record}
    if matrix_item["test_id"]!=test_id or explicit_record["test_id"]!=test_id:
        return {"decision":"FAIL","reason":"test identity mismatch"}
    for field in ("decision_id","scope","source_blob_sha","record_blob_sha"):
        if explicit_record[field]!=matrix_item[field]:
            return {"decision":"FAIL","reason":"decision binding mismatch","field":field}
    actor=explicit_record["actor"]
    if actor!=matrix_item["allowed_actor"]:
        return {"decision":"FAIL","reason":"decision actor is not authorized by the matrix","actor":actor}
    authority={"OWNER":"OWNER","DELEGATED_ENGINEERING_AUTHORITY":"DELEGATED"}.get(actor)
    if authority is None or authority!=matrix_item["authority_kind"]:
        return {"decision":"FAIL","reason":"authority kind does not match the recorded actor"}
    if explicit_record["decision"] not in matrix_item["allowed_decisions"]:
        return {"decision":"FAIL","reason":"decision value is not authorized"}
    if not explicit_record["rationale"]:
        return {"decision":"BLOCKED","reason":"decision rationale missing"}
    import re
    sha=re.compile(r"^[0-9a-f]{40}$")
    if not sha.fullmatch(str(matrix_item["source_blob_sha"])) or not sha.fullmatch(str(matrix_item["record_blob_sha"])):
        return {"decision":"FAIL","reason":"source or record blob SHA is malformed"}
    if not isinstance(record_bytes,bytes):
        return {"decision":"BLOCKED","reason":"exact owner decision record bytes unavailable"}
    actual=git_blob_sha(record_bytes)
    if actual!=matrix_item["record_blob_sha"]:
        return {"decision":"FAIL","reason":"owner decision record blob SHA mismatch","expected":matrix_item["record_blob_sha"],"actual":actual}
    try:
        text=record_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return {"decision":"FAIL","reason":"owner decision record is not UTF-8"}
    anchors=matrix_item["record_required_text"]
    if not isinstance(anchors,list) or not anchors:
        return {"decision":"BLOCKED","reason":"exact record text anchors missing from matrix"}
    missing_anchors=[anchor for anchor in anchors if not isinstance(anchor,str) or anchor not in text]
    if missing_anchors:
        return {"decision":"FAIL","reason":"owner decision record does not contain its exact binding anchors","missing_anchors":missing_anchors}
    observed="OBSERVED_OWNER_DECISION" if actor=="OWNER" else "OBSERVED_DELEGATED_AUTHORITY_DECISION"
    return {"decision":observed,"test_id":test_id,"matrix_item_id":matrix_item["matrix_item_id"],"matrix_blob_sha":actual_matrix_blob_sha,"decision_id":explicit_record["decision_id"],"actor":actor,"authority_kind":authority,"value":explicit_record["decision"],"scope":explicit_record["scope"],"source_blob_sha":explicit_record["source_blob_sha"],"record_blob_sha":actual}
def affected_dependants(blocked_nodes:list[str],edges:list[dict[str,Any]])->list[str]:
    graph:dict[str,set[str]]={}
    for edge in edges:
        if edge.get("strict_prerequisite") is True and isinstance(edge.get("source_node"),str) and isinstance(edge.get("target_node"),str):
            graph.setdefault(edge["source_node"],set()).add(edge["target_node"])
    seen=set(blocked_nodes);queue=deque(blocked_nodes)
    while queue:
        for dependent in sorted(graph.get(queue.popleft(),())):
            if dependent not in seen: seen.add(dependent);queue.append(dependent)
    return sorted(seen)
def evaluate_dependency_permission(test_id:str,edges:list[dict[str,Any]],owner_decision:dict[str,Any]|None)->dict[str,Any]:
    if not edges: return {"decision":"BLOCKED","reason":"dependency edges absent"}
    ids=[x.get("id") for x in edges]
    if any(not isinstance(x,str) or not x for x in ids) or len(set(ids))!=len(ids): return {"decision":"FAIL","reason":"dependency edge identity missing or duplicated"}
    if owner_decision is None or owner_decision.get("actor")!="OWNER" or owner_decision.get("decision") not in {"ACCEPT","REJECT","DEFER","AUTHORIZE"}:
        return {"decision":"BLOCKED","reason":"explicit owner decision for staged/bootstrap or edge reclassification is absent","original_edges_preserved":True,"edge_ids":ids}
    return {"decision":"OWNER_DECISION_PRESENT_REQUIRES_INDEPENDENT_GRAPH_ORACLE","edge_ids":ids,"original_edges_preserved":True}
