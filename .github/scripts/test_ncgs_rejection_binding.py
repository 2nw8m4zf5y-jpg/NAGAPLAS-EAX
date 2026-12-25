import hashlib, json, unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from ncgs_owner_decision_oracle import verify_owner_decision_binding

ROOT=Path(__file__).resolve().parents[2]
CANDIDATE=ROOT/"docs"/"ncgs"/"candidate"
SOURCE_EVENT=ROOT/"docs"/"ncgs"/"candidate"/"contract-transition-event.schema.json"

def decision(kind="REJECT"):
    return {"schema_version":"1.0.0","decision_id":f"decision-{kind.lower()}","decision_type":kind,
      "contract_id":"NAGAPLAS-CGF-001","contract_revision":"0.3.2","spec_hash":"a"*64,
      "decision_maker_id":"owner-1","decision_at":"2026-12-13T11:00:00Z",
      "scope":{"scope_type":"ENTIRE_CONTRACT"},"rationale":"Authorized owner decision with recorded rationale.",
      "authority_ref":"authority://owners/owner-1","authenticated_identity_ref":"identity://owner-1",
      "evidence_refs":["evidence://decision-basis"],
      "signature":{"algorithm":"Ed25519","key_id":"owner-key-1","value":"signed-payload"}}

def decision_bytes(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode("utf-8")

def event(value,event_type="reject",from_state="IN_REVIEW",to_state="REJECTED",actor_type="AUTOMATION"):
    raw=decision_bytes(value)
    return {"event_id":f"event-{event_type}-001","contract_id":value["contract_id"],
      "contract_revision":value["contract_revision"],"spec_hash":value["spec_hash"],"sequence":5,
      "from_state":from_state,"event_type":event_type,"to_state":to_state,
      "actor_id":"lifecycle-service" if actor_type!="HUMAN" else value["decision_maker_id"],
      "actor_type":actor_type,"occurred_at":"2026-12-13T11:00:01Z",
      "owner_decision_ref":value["decision_id"],"owner_decision_sha256":hashlib.sha256(raw).hexdigest(),
      "previous_event_hash":"b"*64,"event_hash":"c"*64,"reason":"Owner decision recorded."}

class OwnerDecisionSchemaTests(unittest.TestCase):
    def test_generic_owner_decision_schema_accepts_all_four_decision_types(self):
        schema=json.loads((CANDIDATE/"owner-decision.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        for kind in ("REJECT","REOPEN","WITHDRAW","REINSTATE"):
            with self.subTest(kind=kind): self.assertTrue(Draft202012Validator(schema).is_valid(decision(kind)))
    def test_rejection_profile_schema_is_valid_reject_specialization(self):
        schema=json.loads((CANDIDATE/"rejection-decision.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        self.assertTrue(Draft202012Validator(schema).is_valid(decision("REJECT")))
        self.assertFalse(Draft202012Validator(schema).is_valid(decision("WITHDRAW")))
    def test_owner_decision_requires_exact_contract_revision_hash_and_decision_maker(self):
        schema=json.loads((CANDIDATE/"owner-decision.schema.json").read_text())
        for field in ("decision_id","contract_id","contract_revision","spec_hash","decision_maker_id","decision_at","authority_ref"):
            with self.subTest(field=field):
                value=decision(); value.pop(field)
                self.assertFalse(Draft202012Validator(schema).is_valid(value))

class OwnerDecisionEventCandidateTests(unittest.TestCase):
    def test_candidate_event_requires_reference_and_digest_for_all_owner_decision_transitions(self):
        schema=json.loads((CANDIDATE/"contract-transition-event-owner-decision-candidate.schema.json").read_text())
        validator=Draft202012Validator(schema)
        cases=[("reject","REJECT","IN_REVIEW","REJECTED"),("reopen_for_revision","REOPEN","REJECTED","DRAFT"),
               ("withdraw","WITHDRAW","ACTIVE","WITHDRAWN"),("reinstate","REINSTATE","DEPRECATED","ACTIVE")]
        for event_type,kind,source,target in cases:
            with self.subTest(event_type=event_type):
                value=event(decision(kind),event_type,source,target)
                self.assertTrue(validator.is_valid(value))
                missing=dict(value); missing.pop("owner_decision_ref")
                self.assertFalse(validator.is_valid(missing))
                missing=dict(value); missing.pop("owner_decision_sha256")
                self.assertFalse(validator.is_valid(missing))

class OwnerDecisionBindingOracleTests(unittest.TestCase):
    def verify_case(self,kind,event_type,source,target,authorized=("owner-1",),actor_type="AUTOMATION"):
        value=decision(kind); raw=decision_bytes(value); ev=event(value,event_type,source,target,actor_type)
        return verify_owner_decision_binding(value,ev,raw,authorized),value,ev,raw
    def test_valid_owner_decision_binding_for_all_four_transition_types(self):
        cases=[("REJECT","reject","IN_REVIEW","REJECTED"),("REOPEN","reopen_for_revision","REJECTED","DRAFT"),
               ("WITHDRAW","withdraw","ACTIVE","WITHDRAWN"),("REINSTATE","reinstate","DEPRECATED","ACTIVE")]
        for kind,event_type,source,target in cases:
            with self.subTest(event_type=event_type):
                errors,_,_,_=self.verify_case(kind,event_type,source,target)
                self.assertEqual(errors,[])
    def test_withdraw_accepts_each_allowed_source_state(self):
        for source in ("DRAFT","PROPOSED","IN_REVIEW","REJECTED","APPROVED","ACTIVE","DEPRECATED"):
            with self.subTest(source=source):
                errors,_,_,_=self.verify_case("WITHDRAW","withdraw",source,"WITHDRAWN")
                self.assertEqual(errors,[])
    def test_decision_reference_must_match(self):
        _,v,e,b=self.verify_case("REJECT","reject","IN_REVIEW","REJECTED"); e["owner_decision_ref"]="other"
        self.assertIn("DECISION_REFERENCE_MISMATCH",verify_owner_decision_binding(v,e,b,("owner-1",)))
    def test_decision_digest_must_match_exact_stored_bytes(self):
        _,v,e,b=self.verify_case("REJECT","reject","IN_REVIEW","REJECTED"); e["owner_decision_sha256"]="0"*64
        self.assertIn("DECISION_DIGEST_MISMATCH",verify_owner_decision_binding(v,e,b,("owner-1",)))
    def test_contract_revision_must_match(self):
        _,v,e,b=self.verify_case("REJECT","reject","IN_REVIEW","REJECTED"); e["contract_revision"]="0.3.1"
        self.assertIn("REVISION_MISMATCH",verify_owner_decision_binding(v,e,b,("owner-1",)))
    def test_decision_maker_must_be_authorized(self):
        errors,_,_,_=self.verify_case("REJECT","reject","IN_REVIEW","REJECTED",authorized=())
        self.assertIn("DECISION_MAKER_NOT_AUTHORIZED",errors)
    def test_event_cannot_precede_decision(self):
        _,v,e,b=self.verify_case("REJECT","reject","IN_REVIEW","REJECTED"); e["occurred_at"]="2026-12-13T10:59:59Z"
        self.assertIn("OWNER_DECISION_EVENT_PRECEDES_DECISION",verify_owner_decision_binding(v,e,b,("owner-1",)))
    def test_ai_cannot_be_actor_for_owner_controlled_transition_record(self):
        errors,_,_,_=self.verify_case("REJECT","reject","IN_REVIEW","REJECTED",actor_type="AI")
        self.assertIn("OWNER_DECISION_EVENT_ACTOR_AI_FORBIDDEN",errors)
    def test_human_event_writer_must_match_decision_maker(self):
        _,v,e,b=self.verify_case("REJECT","reject","IN_REVIEW","REJECTED",actor_type="HUMAN"); e["actor_id"]="other-owner"
        self.assertIn("HUMAN_EVENT_ACTOR_MISMATCH",verify_owner_decision_binding(v,e,b,("owner-1",)))
    def test_event_and_decision_types_must_match(self):
        _,v,e,b=self.verify_case("REJECT","reject","IN_REVIEW","REJECTED"); v["decision_type"]="WITHDRAW"
        self.assertIn("DECISION_TYPE_EVENT_MISMATCH",verify_owner_decision_binding(v,e,b,("owner-1",)))

    def test_duplicate_decision_json_keys_are_rejected_even_when_last_value_matches(self):
        value=decision("REJECT")
        raw=decision_bytes(value)
        ambiguous=b'{"decision_id":"shadow",'+raw[1:]
        ev=event(value)
        ev["owner_decision_sha256"]=hashlib.sha256(ambiguous).hexdigest()
        errors=verify_owner_decision_binding(value,ev,ambiguous,("owner-1",))
        self.assertIn("DECISION_BYTES_INVALID_JSON",errors)

class CurrentSchemaOwnerDecisionGapTests(unittest.TestCase):
    def test_current_source_schema_accepts_all_owner_decision_transitions_without_reference(self):
        schema=json.loads(SOURCE_EVENT.read_text())
        validator=Draft202012Validator(schema)
        cases=[("reject","IN_REVIEW","REJECTED"),("reopen_for_revision","REJECTED","DRAFT"),
               ("withdraw","ACTIVE","WITHDRAWN"),("reinstate","DEPRECATED","ACTIVE")]
        for event_type,source,target in cases:
            with self.subTest(event_type=event_type):
                value={"event_id":f"event-{event_type}","contract_id":"NAGAPLAS-CGF-001",
                  "contract_revision":"0.3.2","spec_hash":"a"*64,"sequence":5,"from_state":source,
                  "event_type":event_type,"to_state":target,"actor_id":"owner-1","actor_type":"HUMAN",
                  "occurred_at":"2026-12-13T11:00:01Z","previous_event_hash":"b"*64,
                  "event_hash":"c"*64,"reason":"Owner decision."}
                self.assertTrue(validator.is_valid(value))

if __name__=="__main__":
    unittest.main(verbosity=2)
