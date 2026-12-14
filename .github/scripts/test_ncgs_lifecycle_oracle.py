import json,sys,unittest
from itertools import product
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/".github/scripts"))
from ncgs_lifecycle_oracle import STATES,TRANSITIONS,validate_event
OLD=ROOT/"docs/ncgs/source/schemas/contract-transition-event.schema.json"
NEW=ROOT/"docs/ncgs/candidate/contract-transition-event.schema.json"
FULL={"required_sections_complete":True,"unresolved_fields_marked":True,"spec_hash_computed":True,
"reviewers_assigned":True,"scope_recorded":True,"sla_recorded":True,"actor_is_authorized_owner":True,
"blocking_conflicts":0,"required_reviews_complete":True,"reason_present":True,"review_finding_ref":True,
"sla_exceeded":True,"new_revision":True,"rejection_history_retained":True,"baseline_manifest_valid":True,
"hard_prerequisites_satisfied":True,"impact_recorded":True,"notice_recorded":True,
"successor_or_migration_path":True,"owner_identified":True,"sunset_date":True,"successor_active":True,
"migrations_recorded":True,"before_sunset":True,"compatibility_passed":True,"graph_checks_passed":True,
"actor_authorized_to_create":True}
def ev(s,k,t,**extra):
 d={"event_id":"evt-1","contract_id":"NAGAPLAS-CGF-001","contract_revision":"0.3.0","spec_hash":"a"*64,
 "sequence":2,"from_state":s,"event_type":k,"to_state":t,"actor_id":"owner","actor_type":"HUMAN",
 "occurred_at":"2026-12-13T00:00:00Z","previous_event_hash":"b"*64,"event_hash":"c"*64,
 "owner_decision_ref":"decision","reason":"reason","sla_ref":"sla","escalation_target":"owner"}
 d.update(extra);return d
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.old=Draft202012Validator(json.loads(OLD.read_text()))
  cls.new=Draft202012Validator(json.loads(NEW.read_text()))
 def test_exhaustive_state_event_target_matrix(self):
  expected={(s,k,t) for (s,k),t in TRANSITIONS.items()}
  for s,k,t in product(STATES,{k for _,k in TRANSITIONS},STATES):
   self.assertEqual(not validate_event(ev(s,k,t),FULL),(s,k,t) in expected,(s,k,t))
 def test_source_schema_false_accepts_illegal_approval(self):
  bad=ev("DRAFT","approve","ACTIVE")
  self.assertTrue(self.old.is_valid(bad))
  self.assertFalse(self.new.is_valid(bad))
  self.assertIn("INVALID_STATE_EVENT_TRANSITION",validate_event(bad,FULL))
 def test_candidate_schema_accepts_all_nineteen_normative_rows(self):
  for (s,k),t in TRANSITIONS.items():
   x=ev(s,k,t)
   self.assertTrue(self.new.is_valid(x),(s,k,t))
 def test_initialize_candidate_policy(self):
  good=ev(None,"INITIALIZE","DRAFT",sequence=1,previous_event_hash=None)
  self.assertTrue(self.new.is_valid(good))
  self.assertEqual([],validate_event(good,FULL))
  bad=ev(None,"INITIALIZE","ACTIVE",sequence=1,previous_event_hash=None)
  self.assertFalse(self.new.is_valid(bad))
 def test_rejected_transition_is_state_preserving(self):
  good=ev("ACTIVE","TRANSITION_REJECTED","ACTIVE")
  bad=ev("ACTIVE","TRANSITION_REJECTED","DRAFT")
  self.assertTrue(self.new.is_valid(good));self.assertFalse(self.new.is_valid(bad))
  self.assertEqual([],validate_event(good,FULL))
  self.assertIn("REJECTED_ATTEMPT_MUST_PRESERVE_STATE",validate_event(bad,FULL))
 def test_approval_fails_with_blocking_conflict(self):
  x=ev("IN_REVIEW","approve","APPROVED")
  c=dict(FULL,blocking_conflicts=1)
  self.assertIn("BLOCKING_CONFLICTS_REMAIN",validate_event(x,c))
 def test_ai_authored_approval_requires_human_attestation(self):
  x=ev("IN_REVIEW","approve","APPROVED")
  c=dict(FULL,author_type="AI",human_attestation_valid=False)
  self.assertIn("HUMAN_ATTESTATION_INVALID_OR_MISSING",validate_event(x,c))
 def test_approval_requires_human_actor_and_actual_decision_reference(self):
  x=ev("IN_REVIEW","approve","APPROVED",owner_decision_ref="")
  self.assertIn("OWNER_DECISION_REFERENCE_MISSING",validate_event(x,FULL))
  x=ev("IN_REVIEW","approve","APPROVED",actor_type="AI")
  self.assertIn("APPROVAL_ACTOR_MUST_BE_HUMAN",validate_event(x,FULL))
 def test_activation_fails_without_hard_prerequisites(self):
  x=ev("APPROVED","activate","ACTIVE")
  c=dict(FULL,hard_prerequisites_satisfied=False)
  self.assertIn("HARD_PREREQUISITES_UNSATISFIED",validate_event(x,c))
 def test_timeout_escalation_is_not_approval(self):
  x=ev("IN_REVIEW","escalate_timeout","IN_REVIEW")
  self.assertEqual([],validate_event(x,FULL))
  x=ev("IN_REVIEW","escalate_timeout","IN_REVIEW",sla_ref="")
  self.assertIn("SLA_REFERENCE_MISSING",validate_event(x,FULL))
  c=dict(FULL,sla_exceeded=False)
  self.assertIn("REVIEW_SLA_NOT_EXCEEDED",validate_event(x,c))
 def test_deprecation_requires_sunset_date(self):
  x=ev("ACTIVE","deprecate","DEPRECATED")
  c=dict(FULL);c.pop("sunset_date")
  self.assertIn("SUNSET_DATE_MISSING",validate_event(x,c))
 def test_supersession_requires_migration_record(self):
  x=ev("ACTIVE","supersede","SUPERSEDED")
  c=dict(FULL,migrations_recorded=False)
  self.assertIn("DEPENDENT_MIGRATIONS_NOT_RECORDED",validate_event(x,c))
 def test_withdrawal_requires_impact_record(self):
  x=ev("APPROVED","withdraw","WITHDRAWN")
  c=dict(FULL,impact_recorded=False)
  self.assertIn("WITHDRAWAL_IMPACT_NOT_RECORDED",validate_event(x,c))
 def test_reject_and_withdraw_require_event_rationale(self):
  x=ev("IN_REVIEW","reject","REJECTED",reason="")
  self.assertIn("REJECTION_REASON_MISSING",validate_event(x,FULL))
  x=ev("APPROVED","withdraw","WITHDRAWN",reason="")
  self.assertIn("WITHDRAWAL_REASON_MISSING",validate_event(x,FULL))
 def test_source_schema_does_not_constrain_initialize_or_rejected_attempt(self):
  init=ev(None,"INITIALIZE","ACTIVE",sequence=1,previous_event_hash=None)
  rejected=ev("ACTIVE","TRANSITION_REJECTED","DRAFT")
  self.assertTrue(self.old.is_valid(init));self.assertTrue(self.old.is_valid(rejected))
  self.assertFalse(self.new.is_valid(init));self.assertFalse(self.new.is_valid(rejected))
    def test_spec_hash_self_comparison_when_external_identity_is_missing(self):
        event = ev("DRAFT", "submit_for_review", "PROPOSED")
        # Characterization: missing expected identity currently falls back
        # to the event's own hash, so this invalid context is falsely accepted.
        self.assertNotIn("SPEC_HASH_MISMATCH", validate_event(event, FULL))
        wrong = dict(FULL, current_spec_hash="b" * 64)
        self.assertIn("SPEC_HASH_MISMATCH", validate_event(event, wrong))

    def test_initialize_and_rejected_events_skip_external_spec_hash_check(self):
        initialize = ev(None, "INITIALIZE", "DRAFT", sequence=1, previous_event_hash=None)
        rejected = ev("ACTIVE", "TRANSITION_REJECTED", "ACTIVE")
        wrong = dict(FULL, current_spec_hash="b" * 64)
        self.assertNotIn("SPEC_HASH_MISMATCH", validate_event(initialize, wrong))
        self.assertNotIn("SPEC_HASH_MISMATCH", validate_event(rejected, wrong))

if __name__=="__main__":unittest.main(verbosity=2)
