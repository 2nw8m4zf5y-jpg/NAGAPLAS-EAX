"""NON-NORMATIVE NCGS actor-separation cross-record verifier candidate."""
from __future__ import annotations
from collections.abc import Callable, Mapping
from typing import Any
from jsonschema import Draft202012Validator, FormatChecker

ROLE_NAMES = (
 "request_initiator","authenticated_identity","responsible_authority","action_performer",
 "authorized_identity","reviewer","approver","decision_maker","record_author",
 "event_creator","persistence_writer","cryptographic_signer",
)
AUTHORITY_ROLES={"action_performer","authorized_identity","reviewer","approver","decision_maker"}
DECISION_ROLES={"approver","decision_maker"}
AI_PROTECTED={"OWNER_DECISION","HUMAN_ATTESTATION","DELEGATION","TRANSITION_EVENT"}
AI_ATTESTED={"CONTRACT","PATCH","EVIDENCE_BUNDLE","REVIEW_ARTIFACT"}
ROLE_FIELDS={
 "action_performer":("authority_ref",),
 "authorized_identity":("authority_ref",),
 "reviewer":("authority_ref","reviewed_artifact_ref"),
 "approver":("authority_ref","decision_ref"),
 "decision_maker":("authority_ref","decision_ref"),
 "record_author":("author_type",),
 "persistence_writer":("write_receipt_ref","persisted_artifact_sha256"),
 "cryptographic_signer":("key_ref","signature_ref","signature_scheme","signed_payload_sha256"),
}
def _nonblank(v: Any)->bool:
 return isinstance(v,str) and bool(v.strip())
def _same_contract(item: Mapping[str,Any],ctx: Mapping[str,Any])->bool:
 ci=ctx["contract_identity"]
 return (item.get("operation_id")==ctx["operation_id"] and item.get("contract_id")==ci["contract_id"]
  and item.get("contract_revision")==ci["contract_revision"] and item.get("spec_hash")==ci["spec_hash"])
def validate_actor_separation(context: Mapping[str,Any],schema: Mapping[str,Any],*,
 resolve_ref: Callable[[str,str],Mapping[str,Any]|None]|None,
 policy: Mapping[str,Any]|None,
 verify_signature: Callable[[str,str,str,str],bool]|None=None)->tuple[str,...]:
 if not isinstance(context,Mapping): return ("ACTOR_CONTEXT_OBJECT_REQUIRED",)
 if not isinstance(schema,Mapping): return ("ACTOR_CONTEXT_SCHEMA_REQUIRED",)
 if not isinstance(policy,Mapping): return ("ACTOR_POLICY_REQUIRED",)
 if not callable(resolve_ref): return ("EXACT_REFERENCE_RESOLVER_REQUIRED",)
 errors=[]
 try:
  Draft202012Validator.check_schema(dict(schema))
  for issue in Draft202012Validator(dict(schema),format_checker=FormatChecker()).iter_errors(dict(context)):
   path="/".join(str(p) for p in issue.absolute_path)
   errors.append(f"ACTOR_CONTEXT_SCHEMA_INVALID:{path}:{issue.validator}")
 except Exception as exc:
  return (f"ACTOR_CONTEXT_SCHEMA_VALIDATION_FAILED:{type(exc).__name__}",)
 if errors: return tuple(sorted(set(errors)))
 roles=context["roles"]; identities={}; identity_records={}
 def resolve(ref:Any,kind:str,role:str):
  if not _nonblank(ref):
   errors.append(f"{role.upper()}_{kind}_REFERENCE_REQUIRED"); return None
  try: item=resolve_ref(ref,kind)
  except Exception: item=None
  if not isinstance(item,Mapping):
   errors.append(f"{role.upper()}_{kind}_REFERENCE_UNRESOLVED"); return None
  if not _same_contract(item,context): errors.append(f"{role.upper()}_{kind}_CONTRACT_OR_OPERATION_BINDING_MISMATCH")
  if item.get("record_kind")!=kind: errors.append(f"{role.upper()}_{kind}_RECORD_KIND_MISMATCH")
  return item
 for role in ROLE_NAMES:
  slot=roles[role]
  if not slot["applicable"]:
   if role in set(policy.get("required_roles",())): errors.append(f"REQUIRED_ROLE_NOT_APPLICABLE:{role}")
   continue
  for field in ROLE_FIELDS.get(role,()):
   if not _nonblank(slot.get(field)): errors.append(f"{role.upper()}_{field.upper()}_REQUIRED")
  identity=resolve(slot.get("identity_ref"),"IDENTITY",role)
  auth=resolve(slot.get("authentication_ref"),"AUTHENTICATION",role)
  if identity is None or auth is None: continue
  iid=identity.get("identity_id")
  if not _nonblank(iid): errors.append(f"{role.upper()}_IDENTITY_ID_INVALID"); continue
  identities[role]=iid; identity_records[role]=identity
  if identity.get("actor_id")!=slot["actor_id"]: errors.append(f"{role.upper()}_ACTOR_IDENTITY_BINDING_MISMATCH")
  if identity.get("actor_type")!=slot["actor_type"]: errors.append(f"{role.upper()}_ACTOR_TYPE_IDENTITY_BINDING_MISMATCH")
  if identity.get("status")!="ACTIVE": errors.append(f"{role.upper()}_IDENTITY_NOT_ACTIVE")
  if auth.get("identity_id")!=iid: errors.append(f"{role.upper()}_AUTHENTICATION_IDENTITY_MISMATCH")
  if auth.get("status")!="AUTHENTICATED": errors.append(f"{role.upper()}_IDENTITY_NOT_AUTHENTICATED")
  if role in AUTHORITY_ROLES or _nonblank(slot.get("authority_ref")):
   authority=resolve(slot.get("authority_ref"),"AUTHORITY",role)
   expected=policy.get("role_capabilities",{}).get(role)
   if expected is None: errors.append(f"{role.upper()}_AUTHORITY_CAPABILITY_POLICY_REQUIRED")
   elif authority is not None:
    if authority.get("principal_identity_id")!=iid: errors.append(f"{role.upper()}_AUTHORITY_PRINCIPAL_MISMATCH")
    if authority.get("status")!="AUTHORIZED": errors.append(f"{role.upper()}_AUTHORITY_NOT_ACTIVE")
    if authority.get("capability")!=expected: errors.append(f"{role.upper()}_AUTHORITY_CAPABILITY_MISMATCH")
    if authority.get("action_id")!=context["action_id"]: errors.append(f"{role.upper()}_AUTHORITY_ACTION_SCOPE_MISMATCH")
    issuer_role=policy.get("authority_issuer_role")
    if issuer_role:
     issuer=identities.get(issuer_role)
     if issuer is None: errors.append("AUTHORITY_ISSUER_ROLE_NOT_RESOLVED")
     elif authority.get("issuer_identity_id")!=issuer: errors.append("AUTHORITY_ISSUER_IDENTITY_MISMATCH")
  if role in DECISION_ROLES:
   decision=resolve(slot.get("decision_ref"),"DECISION",role)
   if decision is not None:
    if decision.get("decision_maker_identity_id")!=iid: errors.append(f"{role.upper()}_DECISION_MAKER_IDENTITY_MISMATCH")
    if decision.get("action_id")!=context["action_id"]: errors.append(f"{role.upper()}_DECISION_ACTION_MISMATCH")
    if decision.get("authority_ref")!=slot.get("authority_ref"): errors.append(f"{role.upper()}_DECISION_AUTHORITY_REFERENCE_MISMATCH")
  if role=="reviewer":
   artifact=resolve(slot.get("reviewed_artifact_ref"),"ARTIFACT",role)
   if artifact is not None and artifact.get("artifact_sha256")!=context["artifact_sha256"]:
    errors.append("REVIEWER_REVIEWED_ARTIFACT_HASH_MISMATCH")
  if role=="record_author":
   at=slot.get("author_type")
   if at not in {"HUMAN","AI","AUTOMATION","MIXED"}: errors.append("RECORD_AUTHOR_TYPE_REQUIRED")
   if at in {"AI","MIXED"}:
    provenance=resolve(slot.get("authorship_provenance_ref"),"AUTHORSHIP_PROVENANCE",role)
    if provenance is not None:
     if provenance.get("author_identity_id")!=iid: errors.append("RECORD_AUTHOR_PROVENANCE_IDENTITY_MISMATCH")
     if provenance.get("author_type")!=at: errors.append("RECORD_AUTHOR_PROVENANCE_TYPE_MISMATCH")
     if provenance.get("artifact_sha256")!=context["artifact_sha256"]: errors.append("RECORD_AUTHOR_PROVENANCE_ARTIFACT_HASH_MISMATCH")
    if context["artifact_kind"] in AI_PROTECTED: errors.append("AI_MUST_NOT_AUTHOR_PROTECTED_GOVERNANCE_RECORD")
    if context["artifact_kind"] in AI_ATTESTED:
     if policy.get("require_human_attestation_for_ai_authored_artifacts",True) is not True:
      errors.append("AI_HUMAN_ATTESTATION_POLICY_CANNOT_BE_DISABLED")
     att=resolve(slot.get("human_attestation_ref"),"HUMAN_ATTESTATION",role)
     if att is not None:
      if att.get("artifact_sha256")!=context["artifact_sha256"]: errors.append("HUMAN_ATTESTATION_ARTIFACT_HASH_MISMATCH")
      if att.get("reviewed_author_identity_id")!=iid: errors.append("HUMAN_ATTESTATION_AUTHOR_BINDING_MISMATCH")
      if policy.get("independent_human_attestation",False) and att.get("reviewer_identity_id")==iid:
       errors.append("HUMAN_ATTESTATION_SELF_REVIEW_FORBIDDEN")
   elif at=="AUTOMATION" and context["artifact_kind"] in AI_PROTECTED and not policy.get("automation_governance_policy"):
    errors.append("AUTOMATION_GOVERNANCE_POLICY_REQUIRED")
  if role=="event_creator":
   event=resolve(context["event_ref"],"EVENT",role)
   if event is not None and event.get("creator_identity_id")!=iid: errors.append("EVENT_CREATOR_IDENTITY_MISMATCH")
  if role=="persistence_writer":
   if slot.get("persisted_artifact_sha256")!=context["artifact_sha256"]: errors.append("PERSISTENCE_WRITER_DECLARED_HASH_MISMATCH")
   receipt=resolve(slot.get("write_receipt_ref"),"WRITE_RECEIPT",role)
   if receipt is not None:
    if receipt.get("writer_identity_id")!=iid: errors.append("PERSISTENCE_WRITER_IDENTITY_MISMATCH")
    if receipt.get("artifact_sha256")!=context["artifact_sha256"]: errors.append("PERSISTENCE_WRITE_ARTIFACT_HASH_MISMATCH")
  if role=="cryptographic_signer":
   key=resolve(slot.get("key_ref"),"SIGNING_KEY",role)
   sig=resolve(slot.get("signature_ref"),"SIGNATURE",role)
   if key is not None:
    if key.get("owner_identity_id")!=iid: errors.append("SIGNING_KEY_OWNER_MISMATCH")
    if key.get("status")!="ACTIVE": errors.append("SIGNING_KEY_NOT_ACTIVE")
   if sig is not None:
    if sig.get("signer_identity_id")!=iid: errors.append("SIGNATURE_SIGNER_IDENTITY_MISMATCH")
    if sig.get("key_ref")!=slot.get("key_ref"): errors.append("SIGNATURE_KEY_REFERENCE_MISMATCH")
    if sig.get("signed_payload_sha256")!=slot.get("signed_payload_sha256"): errors.append("SIGNATURE_PAYLOAD_BINDING_MISMATCH")
    if sig.get("signature_scheme")!=slot.get("signature_scheme"): errors.append("SIGNATURE_SCHEME_MISMATCH")
   if slot.get("signed_payload_sha256")!=context["artifact_sha256"]: errors.append("SIGNER_MUST_BIND_EXACT_ARTIFACT_HASH")
   if not callable(verify_signature): errors.append("CRYPTOGRAPHIC_SIGNATURE_VERIFIER_REQUIRED")
   elif _nonblank(slot.get("signature_ref")) and _nonblank(slot.get("key_ref")) and _nonblank(slot.get("signature_scheme")) and _nonblank(slot.get("signed_payload_sha256")):
    if not verify_signature(slot["signature_ref"],slot["key_ref"],slot["signed_payload_sha256"],slot["signature_scheme"]):
     errors.append("CRYPTOGRAPHIC_SIGNATURE_VERIFICATION_FAILED")
 for pair in policy.get("distinct_role_pairs",()):
  if not isinstance(pair,(list,tuple)) or len(pair)!=2:
   errors.append("DISTINCT_ROLE_PAIR_POLICY_INVALID"); continue
  left,right=pair
  if left not in ROLE_NAMES or right not in ROLE_NAMES: errors.append("DISTINCT_ROLE_PAIR_UNKNOWN_ROLE")
  elif left in identities and right in identities and identities[left]==identities[right]:
   errors.append(f"ROLE_IDENTITIES_MUST_BE_DISTINCT:{left}:{right}")
 def check_mapping(key,source):
  mapped=policy.get(key)
  if mapped not in ROLE_NAMES: errors.append(f"{key.upper()}_MAPPING_POLICY_REQUIRED")
  elif mapped not in identities or source not in identities: errors.append(f"{key.upper()}_MAPPED_ROLE_NOT_RESOLVED")
  elif identities[mapped]!=identities[source]:
   label = "AUTHENTICATED_IDENTITY" if key == "authenticated_identity_subject_role" else "AUTHORIZED_IDENTITY"
   errors.append(f"{label}_IDENTITY_BINDING_MISMATCH")
 check_mapping("authenticated_identity_subject_role","authenticated_identity")
 check_mapping("authorized_identity_subject_role","authorized_identity")
 event_actor_role=policy.get("event_actor_role")
 if event_actor_role not in ROLE_NAMES: errors.append("EVENT_ACTOR_ROLE_POLICY_REQUIRED")
 elif event_actor_role not in identities: errors.append("EVENT_ACTOR_ROLE_NOT_RESOLVED")
 else:
  event=resolve(context["event_ref"],"EVENT","event_actor")
  if event is not None:
   actor=identity_records[event_actor_role]
   if event.get("actor_id")!=actor.get("actor_id"): errors.append("EVENT_ACTOR_IDENTITY_BINDING_MISMATCH")
   if event.get("actor_type")!=actor.get("actor_type"): errors.append("EVENT_ACTOR_TYPE_BINDING_MISMATCH")
 for role in policy.get("required_roles",()):
  if role not in ROLE_NAMES: errors.append(f"REQUIRED_ROLE_UNKNOWN:{role}")
 return tuple(sorted(set(errors)))
