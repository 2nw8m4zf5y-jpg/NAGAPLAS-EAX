"""Preserve the owner-selected, version-qualified mandate lineage boundary."""
from __future__ import annotations
def compare_versioned_component(component_id:str,v1_definition:str,v2_definition:str,owner_decision_id:str|None=None)->dict:
    if not component_id or not component_id.startswith("NCVES-"): raise ValueError("component_id must be version-qualified")
    if not isinstance(v1_definition,str) or not v1_definition.strip(): raise ValueError("mandate v1.0 definition missing")
    if not isinstance(v2_definition,str) or not v2_definition.strip(): raise ValueError("mandate v2.2 definition missing")
    if owner_decision_id!="ODR-NCVES-001": raise ValueError("explicit ODR-NCVES-001 namespace decision required")
    return {"component_id":component_id,"namespaces":{"mandate-v1.0":{"definition":v1_definition,"role":"HISTORICAL_RESEARCH_LINEAGE"},"mandate-v2.2":{"definition":v2_definition,"role":"BOOTSTRAP_SECURITY_ROLE_SEPARATION_BASELINE"}},"owner_decision_id":owner_decision_id,"owner_decision_status":"RECORDED_OPTION_C","same_numeric_id_is_not_semantic_equivalence":True,"unqualified_cross_version_merge":"REJECTED","active_namespace_selection":"NO_SINGLE_SUCCESSOR_SELECTED_BY_ODR001","successor_design":"REQUIRES_SEPARATE_VERSIONED_DESIGN_AND_OWNER_REVIEW","semantic_equivalence_verdict":"NOT_ISSUED"}
