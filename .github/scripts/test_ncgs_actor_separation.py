import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from ncgs_actor_separation_oracle import ROLE_NAMES, validate_actor_separation

ROOT = Path(__file__).resolve().parents[2]
with (ROOT / "docs/ncgs/candidate/actor-separation-context-candidate.schema.json").open(encoding="utf-8") as f:
    SCHEMA = json.load(f)

def _common(record, kind, **fields):
    ci=record["contract_identity"]
    return {"record_kind":kind,"operation_id":record["operation_id"],"contract_id":ci["contract_id"],
            "contract_revision":ci["contract_revision"],"spec_hash":ci["spec_hash"],**fields}

def fixture():
    digest="a"*64
    record={"schema_version":"1.0.0","operation_id":"OP-001","action_id":"ACT-001","artifact_kind":"PATCH",
      "contract_identity":{"contract_id":"NAGAPLAS-CGF-001","contract_revision":"0.3.2","spec_hash":"b"*64},
      "event_ref":"event://EV-001","artifact_sha256":digest,
      "roles":{r:{"applicable":False,"not_applicable_reason":"Not used in fixture"} for r in ROLE_NAMES}}
    refs={}; ids={}
    def activate(role, actor_type="HUMAN", **extra):
        aid=f"actor-{role}"; iid=f"identity-{role}"; ir=f"identity://{role}"; ar=f"auth://{role}"
        record["roles"][role]={"applicable":True,"actor_id":aid,"actor_type":actor_type,
          "identity_ref":ir,"authentication_ref":ar,**extra}
        refs[(ir,"IDENTITY")]=_common(record,"IDENTITY",identity_id=iid,actor_id=aid,actor_type=actor_type,status="ACTIVE")
        refs[(ar,"AUTHENTICATION")]=_common(record,"AUTHENTICATION",identity_id=iid,status="AUTHENTICATED")
        ids[role]=iid
        return iid
    activate("request_initiator"); activate("authenticated_identity")
    activate("responsible_authority")
    activate("action_performer",authority_ref="authority://perform")
    activate("authorized_identity",authority_ref="authority://grant")
    activate("reviewer",authority_ref="authority://review",reviewed_artifact_ref="artifact://reviewed")
    activate("approver",authority_ref="authority://approval",decision_ref="decision://approval")
    activate("decision_maker",authority_ref="authority://decision",decision_ref="decision://decision")
    activate("record_author",actor_type="AI",author_type="MIXED",authorship_provenance_ref="provenance://author",
             human_attestation_ref="attestation://human")
    activate("event_creator")
    activate("persistence_writer",actor_type="AUTOMATION",write_receipt_ref="receipt://write",persisted_artifact_sha256=digest)
    activate("cryptographic_signer",key_ref="key://signer",signature_ref="signature://signer",
             signature_scheme="TEST-ORACLE",signed_payload_sha256=digest)

    # These are explicit policy aliases: the authentication record and authority
    # subject are separately referenced, but identity equality is declared.
    for alias, source in [("authenticated_identity", "request_initiator"),
                          ("authorized_identity", "decision_maker")]:
        alias_slot = record["roles"][alias]
        source_slot = record["roles"][source]
        alias_slot["actor_id"] = source_slot["actor_id"]
        alias_slot["actor_type"] = source_slot["actor_type"]
        alias_slot["identity_ref"] = source_slot["identity_ref"]
        ids[alias] = ids[source]
        refs[(alias_slot["authentication_ref"], "AUTHENTICATION")]["identity_id"] = ids[source]

    for role,ref,principal,cap in [
      ("action_performer","authority://perform",ids["action_performer"],"perform"),
      ("authorized_identity","authority://grant",ids["authorized_identity"],"grant"),
      ("reviewer","authority://review",ids["reviewer"],"review"),
      ("approver","authority://approval",ids["approver"],"approve"),
      ("decision_maker","authority://decision",ids["decision_maker"],"decide")]:
        refs[(ref,"AUTHORITY")]=_common(record,"AUTHORITY",principal_identity_id=principal,
          issuer_identity_id=ids["responsible_authority"],status="AUTHORIZED",capability=cap,action_id=record["action_id"])
    for role,ref in [("approver","decision://approval"),("decision_maker","decision://decision")]:
        refs[(ref,"DECISION")]=_common(record,"DECISION",decision_maker_identity_id=ids[role],
          action_id=record["action_id"],authority_ref=record["roles"][role]["authority_ref"],status="RECORDED")
    refs[("artifact://reviewed","ARTIFACT")]=_common(record,"ARTIFACT",artifact_sha256=digest)
    refs[("provenance://author","AUTHORSHIP_PROVENANCE")]=_common(record,"AUTHORSHIP_PROVENANCE",
      author_identity_id=ids["record_author"],author_type="MIXED",artifact_sha256=digest)
    refs[("attestation://human","HUMAN_ATTESTATION")]=_common(record,"HUMAN_ATTESTATION",
      reviewer_identity_id=ids["reviewer"],reviewed_author_identity_id=ids["record_author"],artifact_sha256=digest)
    refs[("event://EV-001","EVENT")]=_common(record,"EVENT",event_id="EV-001",
      actor_id=record["roles"]["action_performer"]["actor_id"],actor_type=record["roles"]["action_performer"]["actor_type"],
      creator_identity_id=ids["event_creator"])
    refs[("receipt://write","WRITE_RECEIPT")]=_common(record,"WRITE_RECEIPT",
      writer_identity_id=ids["persistence_writer"],artifact_sha256=digest)
    refs[("key://signer","SIGNING_KEY")]=_common(record,"SIGNING_KEY",
      owner_identity_id=ids["cryptographic_signer"],status="ACTIVE")
    refs[("signature://signer","SIGNATURE")]=_common(record,"SIGNATURE",
      signer_identity_id=ids["cryptographic_signer"],key_ref="key://signer",
      signed_payload_sha256=digest,signature_scheme="TEST-ORACLE")
    policy={"required_roles":list(ROLE_NAMES),"role_capabilities":{"action_performer":"perform",
      "authorized_identity":"grant","reviewer":"review","approver":"approve","decision_maker":"decide"},
      "authority_issuer_role":"responsible_authority","authenticated_identity_subject_role":"request_initiator",
      "authorized_identity_subject_role":"decision_maker","event_actor_role":"action_performer",
      "distinct_role_pairs":[],"require_human_attestation_for_ai_authored_artifacts":True,
      "independent_human_attestation":True}
    return record,refs,ids,policy

class ActorSeparationCandidateTests(unittest.TestCase):
    def validate(self,record,refs,policy,verifier=lambda *_:True):
        return validate_actor_separation(record,SCHEMA,resolve_ref=lambda ref,kind:refs.get((ref,kind)),
          policy=policy,verify_signature=verifier)
    def test_candidate_schema_is_valid(self):
        Draft202012Validator.check_schema(SCHEMA)
    def test_complete_explicit_role_map_passes(self):
        r,refs,_,p=fixture(); self.assertEqual(self.validate(r,refs,p),())
    def test_every_role_must_be_explicit(self):
        r,refs,_,p=fixture(); del r["roles"]["event_creator"]
        self.assertTrue(any("ACTOR_CONTEXT_SCHEMA_INVALID" in e for e in self.validate(r,refs,p)))
    def test_not_applicable_requires_reason(self):
        r,refs,_,p=fixture(); r["roles"]["reviewer"]={"applicable":False}
        self.assertTrue(any("ACTOR_CONTEXT_SCHEMA_INVALID" in e for e in self.validate(r,refs,p)))
    def test_not_applicable_cannot_smuggle_identity(self):
        r,refs,_,p=fixture(); r["roles"]["reviewer"]={"applicable":False,"not_applicable_reason":"N/A","identity_ref":"identity://reviewer"}
        self.assertTrue(any("ACTOR_CONTEXT_SCHEMA_INVALID" in e for e in self.validate(r,refs,p)))
    def test_actor_type_is_not_inferred_from_author_type(self):
        r,refs,_,p=fixture(); self.assertEqual(r["roles"]["record_author"]["actor_type"],"AI")
        self.assertEqual(r["roles"]["record_author"]["author_type"],"MIXED")
        self.assertEqual(self.validate(r,refs,p),())
    def test_authenticated_identity_mapping_is_explicit(self):
        r,refs,_,p=fixture(); p["authenticated_identity_subject_role"]="action_performer"
        self.assertIn("AUTHENTICATED_IDENTITY_IDENTITY_BINDING_MISMATCH",self.validate(r,refs,p))
    def test_authorized_identity_mapping_is_explicit(self):
        r,refs,_,p=fixture(); p["authorized_identity_subject_role"]="request_initiator"
        self.assertIn("AUTHORIZED_IDENTITY_IDENTITY_BINDING_MISMATCH",self.validate(r,refs,p))
    def test_missing_event_actor_policy_fails_closed(self):
        r,refs,_,p=fixture(); del p["event_actor_role"]
        self.assertIn("EVENT_ACTOR_ROLE_POLICY_REQUIRED",self.validate(r,refs,p))
    def test_event_actor_must_match_exact_event_record(self):
        r,refs,_,p=fixture(); refs[("event://EV-001","EVENT")]["actor_id"]="forged"
        self.assertIn("EVENT_ACTOR_IDENTITY_BINDING_MISMATCH",self.validate(r,refs,p))
    def test_event_creator_is_distinct_from_event_actor(self):
        r,refs,_,p=fixture(); refs[("event://EV-001","EVENT")]["creator_identity_id"]="identity-action_performer"
        self.assertIn("EVENT_CREATOR_IDENTITY_MISMATCH",self.validate(r,refs,p))
    def test_identity_record_binds_actor_id_and_type(self):
        r,refs,_,p=fixture(); refs[("identity://action_performer","IDENTITY")]["actor_id"]="forged"
        self.assertIn("ACTION_PERFORMER_ACTOR_IDENTITY_BINDING_MISMATCH",self.validate(r,refs,p))
    def test_authentication_binds_same_identity(self):
        r,refs,_,p=fixture(); refs[("auth://request_initiator","AUTHENTICATION")]["identity_id"]="other"
        self.assertIn("REQUEST_INITIATOR_AUTHENTICATION_IDENTITY_MISMATCH",self.validate(r,refs,p))
    def test_authority_binds_principal_and_issuer(self):
        r,refs,_,p=fixture(); refs[("authority://decision","AUTHORITY")]["principal_identity_id"]="other"
        self.assertIn("DECISION_MAKER_AUTHORITY_PRINCIPAL_MISMATCH",self.validate(r,refs,p))
    def test_action_performer_must_have_explicit_authority(self):
        r,refs,_,p=fixture()
        refs[("authority://perform","AUTHORITY")]["principal_identity_id"]="other"
        self.assertIn("ACTION_PERFORMER_AUTHORITY_PRINCIPAL_MISMATCH",self.validate(r,refs,p))
    def test_action_performer_capability_policy_is_required(self):
        r,refs,_,p=fixture(); del p["role_capabilities"]["action_performer"]
        self.assertIn("ACTION_PERFORMER_AUTHORITY_CAPABILITY_POLICY_REQUIRED",self.validate(r,refs,p))
    def test_missing_capability_policy_fails_closed(self):
        r,refs,_,p=fixture(); del p["role_capabilities"]["decision_maker"]
        self.assertIn("DECISION_MAKER_AUTHORITY_CAPABILITY_POLICY_REQUIRED",self.validate(r,refs,p))
    def test_decision_binds_decision_maker_and_authority(self):
        r,refs,_,p=fixture(); refs[("decision://decision","DECISION")]["decision_maker_identity_id"]="other"
        self.assertIn("DECISION_MAKER_DECISION_MAKER_IDENTITY_MISMATCH",self.validate(r,refs,p))
    def test_reviewer_binds_exact_artifact_hash(self):
        r,refs,_,p=fixture(); refs[("artifact://reviewed","ARTIFACT")]["artifact_sha256"]="c"*64
        self.assertIn("REVIEWER_REVIEWED_ARTIFACT_HASH_MISMATCH",self.validate(r,refs,p))
    def test_ai_mixed_author_requires_provenance(self):
        r,refs,_,p=fixture(); del r["roles"]["record_author"]["authorship_provenance_ref"]
        self.assertIn("RECORD_AUTHOR_AUTHORSHIP_PROVENANCE_REFERENCE_REQUIRED",self.validate(r,refs,p))
    def test_ai_mixed_provenance_binds_exact_artifact(self):
        r,refs,_,p=fixture(); refs[("provenance://author","AUTHORSHIP_PROVENANCE")]["artifact_sha256"]="c"*64
        self.assertIn("RECORD_AUTHOR_PROVENANCE_ARTIFACT_HASH_MISMATCH",self.validate(r,refs,p))
    def test_ai_mixed_artifact_requires_human_attestation(self):
        r,refs,_,p=fixture(); del r["roles"]["record_author"]["human_attestation_ref"]
        self.assertIn("RECORD_AUTHOR_HUMAN_ATTESTATION_REFERENCE_REQUIRED",self.validate(r,refs,p))
    def test_human_attestation_independence_is_enforced_by_policy(self):
        r,refs,ids,p=fixture(); refs[("attestation://human","HUMAN_ATTESTATION")]["reviewer_identity_id"]=ids["record_author"]
        self.assertIn("HUMAN_ATTESTATION_SELF_REVIEW_FORBIDDEN",self.validate(r,refs,p))
    def test_ai_cannot_author_transition_event(self):
        r,refs,_,p=fixture(); r["artifact_kind"]="TRANSITION_EVENT"
        self.assertIn("AI_MUST_NOT_AUTHOR_PROTECTED_GOVERNANCE_RECORD",self.validate(r,refs,p))
    def test_automation_is_not_silently_equated_with_ai(self):
        r,refs,_,p=fixture(); a=r["roles"]["record_author"]; a["author_type"]="AUTOMATION"
        refs[("provenance://author","AUTHORSHIP_PROVENANCE")]["author_type"]="AUTOMATION"
        self.assertEqual(self.validate(r,refs,p),())
    def test_writer_receipt_binds_exact_artifact(self):
        r,refs,_,p=fixture(); refs[("receipt://write","WRITE_RECEIPT")]["artifact_sha256"]="c"*64
        self.assertIn("PERSISTENCE_WRITE_ARTIFACT_HASH_MISMATCH",self.validate(r,refs,p))
    def test_signer_binds_exact_artifact_digest(self):
        r,refs,_,p=fixture(); r["roles"]["cryptographic_signer"]["signed_payload_sha256"]="c"*64
        self.assertIn("SIGNER_MUST_BIND_EXACT_ARTIFACT_HASH",self.validate(r,refs,p))
    def test_missing_crypto_verifier_fails_closed(self):
        r,refs,_,p=fixture()
        e=validate_actor_separation(r,SCHEMA,resolve_ref=lambda ref,kind:refs.get((ref,kind)),policy=p,verify_signature=None)
        self.assertIn("CRYPTOGRAPHIC_SIGNATURE_VERIFIER_REQUIRED",e)
    def test_invalid_signature_fails_closed(self):
        r,refs,_,p=fixture(); self.assertIn("CRYPTOGRAPHIC_SIGNATURE_VERIFICATION_FAILED",self.validate(r,refs,p,lambda *_:False))
    def test_distinct_roles_are_policy_controlled_not_assumed(self):
        r,refs,_,p=fixture(); p["distinct_role_pairs"]=[]
        self.assertEqual(self.validate(r,refs,p),())
        p["distinct_role_pairs"]=[["request_initiator","decision_maker"]]
        self.assertNotIn("ROLE_IDENTITIES_MUST_BE_DISTINCT:request_initiator:decision_maker",self.validate(r,refs,p))
        r["roles"]["request_initiator"].update(actor_id=r["roles"]["decision_maker"]["actor_id"],
          actor_type=r["roles"]["decision_maker"]["actor_type"],identity_ref=r["roles"]["decision_maker"]["identity_ref"],
          authentication_ref=r["roles"]["decision_maker"]["authentication_ref"])
        self.assertIn("ROLE_IDENTITIES_MUST_BE_DISTINCT:request_initiator:decision_maker",self.validate(r,refs,p))
    def test_unresolved_identity_fails_closed(self):
        r,refs,_,p=fixture(); del refs[("identity://request_initiator","IDENTITY")]
        self.assertIn("REQUEST_INITIATOR_IDENTITY_REFERENCE_UNRESOLVED",self.validate(r,refs,p))
    def test_cross_contract_reference_fails_closed(self):
        r,refs,_,p=fixture(); refs[("identity://request_initiator","IDENTITY")]["spec_hash"]="f"*64
        self.assertIn("REQUEST_INITIATOR_IDENTITY_CONTRACT_OR_OPERATION_BINDING_MISMATCH",self.validate(r,refs,p))

if __name__=="__main__": unittest.main()
