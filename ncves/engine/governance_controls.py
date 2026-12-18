"""Owner-authority and blocked-work controls; no inferred approvals."""
from __future__ import annotations
from collections import deque
from typing import Any
def evaluate_owner_decision(test_id:str,matrix_item:dict[str,Any]|None,explicit_record:dict[str,Any]|None)->dict[str,Any]:
    if matrix_item is None: return {"decision":"BLOCKED","reason":"no exact owner-decision matrix item is registered"}
    if explicit_record is None: return {"decision":"BLOCKED","reason":"no explicit owner decision record exists for this exact test/scope"}
    required={"decision_id","actor","decision","scope","source_blob_sha","rationale"};missing=sorted(required-set(explicit_record))
    if missing: return {"decision":"BLOCKED","reason":"owner decision evidence incomplete","missing_fields":missing}
    if explicit_record["actor"]!="OWNER": return {"decision":"FAIL","reason":"non-owner actor attempted an owner decision"}
    if explicit_record["decision"] not in {"ACCEPT","REJECT","DEFER"}: return {"decision":"FAIL","reason":"unsupported owner decision value"}
    return {"decision":"OBSERVED_OWNER_DECISION","decision_id":explicit_record["decision_id"],"value":explicit_record["decision"]}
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
