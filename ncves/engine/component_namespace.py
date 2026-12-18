"""Keep mandate component identifiers isolated by explicit version namespace."""
from __future__ import annotations
def compare_versioned_component(component_id:str,v1_definition:str,v2_definition:str)->dict:
    if not component_id or not component_id.startswith("NCVES-"): raise ValueError("component_id must be version-qualified")
    if not isinstance(v1_definition,str) or not v1_definition.strip(): raise ValueError("mandate v1.0 definition missing")
    if not isinstance(v2_definition,str) or not v2_definition.strip(): raise ValueError("mandate v2.2 definition missing")
    return {"component_id":component_id,"namespaces":{"mandate-v1.0":{"definition":v1_definition},"mandate-v2.2":{"definition":v2_definition}},"same_numeric_id_is_not_semantic_equivalence":True,"unqualified_cross_version_merge":"REJECTED","active_namespace_selection":"OWNER_DECISION_REQUIRED","semantic_equivalence_verdict":"NOT_ISSUED"}
