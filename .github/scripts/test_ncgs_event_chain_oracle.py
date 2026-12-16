import hashlib
import json
import shutil
import struct
import subprocess
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

import rfc8785

from ncgs_event_chain_oracle import (
    canonical_event_bytes,
    compute_event_hash,
    parse_event_bytes,
    verify_event_chain,
)

ROOT=Path(__file__).resolve().parents[2]
NODE_REFERENCE=ROOT/".github"/"scripts"/"jcs_reference_oracle.mjs"

NUMBER_VECTORS={
 "0000000000000000":"0",
 "8000000000000000":"0",
 "0000000000000001":"5e-324",
 "8000000000000001":"-5e-324",
 "7fefffffffffffff":"1.7976931348623157e+308",
 "ffefffffffffffff":"-1.7976931348623157e+308",
 "4340000000000000":"9007199254740992",
 "c340000000000000":"-9007199254740992",
 "4430000000000000":"295147905179352830000",
 "44b52d02c7e14af5":"9.999999999999997e+22",
 "44b52d02c7e14af6":"1e+23",
 "44b52d02c7e14af7":"1.0000000000000001e+23",
 "444b1ae4d6e2ef4e":"999999999999999700000",
 "444b1ae4d6e2ef4f":"999999999999999900000",
 "444b1ae4d6e2ef50":"1e+21",
 "3eb0c6f7a0b5ed8c":"9.999999999999997e-7",
 "3eb0c6f7a0b5ed8d":"0.000001",
 "41b3de4355555553":"333333333.3333332",
 "41b3de4355555554":"333333333.33333325",
 "41b3de4355555555":"333333333.3333333",
 "41b3de4355555556":"333333333.3333334",
 "41b3de4355555557":"333333333.33333343",
 "becbf647612f3696":"-0.0000033333333333333333",
 "43143ff3c1cb0959":"1424953923781206.2",
}

def node_canonical(value):
    if not shutil.which("node"):
        raise unittest.SkipTest("Node reference runtime is not installed")
    raw=json.dumps(value,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")
    result=subprocess.run(["node",str(NODE_REFERENCE)],input=raw,capture_output=True,check=False)
    if result.returncode:
        raise ValueError(result.stderr.decode("utf-8",errors="replace"))
    return result.stdout

def make_event(event_id,sequence,previous_hash,event_type,from_state,to_state):
    event={
      "event_id":event_id,"contract_id":"NAGAPLAS-CGF-001","contract_revision":"0.3.2",
      "spec_hash":"a"*64,"sequence":sequence,"from_state":from_state,
      "event_type":event_type,"to_state":to_state,"actor_id":"owner-1","actor_type":"HUMAN",
      "occurred_at":"2026-12-13T11:00:00Z","previous_event_hash":previous_hash,
      "reason":"Lifecycle event recorded."
    }
    event["event_hash"]=compute_event_hash(event)
    return event

def raw_event(event):
    return json.dumps(event,ensure_ascii=False,indent=2).encode("utf-8")


class JCSVectorTests(unittest.TestCase):
    def test_rfc8785_appendix_b_number_vectors(self):
        for bits,expected in NUMBER_VECTORS.items():
            with self.subTest(bits=bits):
                value=struct.unpack(">d",bytes.fromhex(bits))[0]
                self.assertEqual(rfc8785.dumps(value).decode("utf-8"),expected)

    def test_rfc8785_section_3_2_2_primitive_serialization_example(self):
        value={
          "numbers":[333333333.33333329,1e30,4.50,2e-3,1e-27],
          "string":"€$\x0f\nA'B\"\\\\\"/",
          "literals":[None,True,False]
        }
        expected=r'''{"literals":[null,true,false],"numbers":[333333333.3333333,1e+30,4.5,0.002,1e-27],"string":"€$\u000f\nA'B\"\\\\\"/"}'''
        self.assertEqual(rfc8785.dumps(value).decode("utf-8"),expected)

    def test_jcs_property_order_uses_utf16_code_units(self):
        value={"\ue000":1,"\U00010000":2}
        expected='{"𐀀":2,"":1}'
        self.assertEqual(rfc8785.dumps(value).decode("utf-8"),expected)

    def test_non_finite_numbers_are_rejected(self):
        for value in (float("nan"),float("inf"),float("-inf")):
            with self.subTest(value=value):
                with self.assertRaises(Exception):
                    rfc8785.dumps(value)

    def test_lone_surrogate_is_rejected(self):
        with self.assertRaises(Exception):
            rfc8785.dumps({"bad":"\ud800"})

    def test_node_reference_matches_python_jcs_for_rfc_sample(self):
        value={
          "numbers":[333333333.33333329,1e30,4.50,2e-3,1e-27],
          "string":"€$\x0f\nA'B\"\\\\\"/",
          "literals":[None,True,False]
        }
        self.assertEqual(node_canonical(value),rfc8785.dumps(value))

    def test_node_reference_matches_appendix_b_number_edge_cases(self):
        selected=("0000000000000001","7fefffffffffffff","44b52d02c7e14af6",
                  "3eb0c6f7a0b5ed8d","43143ff3c1cb0959")
        values=[struct.unpack(">d",bytes.fromhex(bits))[0] for bits in selected]
        value={"numbers":values}
        self.assertEqual(node_canonical(value),rfc8785.dumps(value))

    def test_node_reference_matches_utf16_property_order(self):
        value={"\ue000":1,"\U00010000":2}
        self.assertEqual(node_canonical(value),rfc8785.dumps(value))



EVENT_SCHEMA_PATH=ROOT/"docs"/"ncgs"/"candidate"/"contract-transition-event-owner-decision-candidate.schema.json"
EVENT_SCHEMA=json.loads(EVENT_SCHEMA_PATH.read_text(encoding="utf-8"))


def make_decision_chain(event_type, include_ref=True, include_digest=True):
    paths={
        "approve":[
            ("submit_for_review","DRAFT","PROPOSED"),
            ("start_review","PROPOSED","IN_REVIEW"),
            ("approve","IN_REVIEW","APPROVED"),
        ],
        "reject":[
            ("submit_for_review","DRAFT","PROPOSED"),
            ("start_review","PROPOSED","IN_REVIEW"),
            ("reject","IN_REVIEW","REJECTED"),
        ],
        "reopen_for_revision":[
            ("submit_for_review","DRAFT","PROPOSED"),
            ("start_review","PROPOSED","IN_REVIEW"),
            ("reject","IN_REVIEW","REJECTED"),
            ("reopen_for_revision","REJECTED","DRAFT"),
        ],
        "withdraw":[
            ("submit_for_review","DRAFT","PROPOSED"),
            ("start_review","PROPOSED","IN_REVIEW"),
            ("approve","IN_REVIEW","APPROVED"),
            ("activate","APPROVED","ACTIVE"),
            ("withdraw","ACTIVE","WITHDRAWN"),
        ],
        "reinstate":[
            ("submit_for_review","DRAFT","PROPOSED"),
            ("start_review","PROPOSED","IN_REVIEW"),
            ("approve","IN_REVIEW","APPROVED"),
            ("activate","APPROVED","ACTIVE"),
            ("deprecate","ACTIVE","DEPRECATED"),
            ("reinstate","DEPRECATED","ACTIVE"),
        ],
    }
    transitions=paths[event_type]
    genesis=make_event("evt-1",1,None,"INITIALIZE",None,"DRAFT")
    events=[raw_event(genesis)]
    previous_hash=genesis["event_hash"]
    owner_events={"approve","reject","reopen_for_revision","withdraw","reinstate"}
    for index,(kind,from_state,to_state) in enumerate(transitions, start=2):
        event=make_event(f"evt-{index}",index,previous_hash,kind,from_state,to_state)
        is_target=(kind==event_type and index==len(transitions)+1)
        if kind in owner_events and (not is_target or include_ref):
            event["owner_decision_ref"]="owner-decision-001"
        if kind in owner_events and (not is_target or include_digest):
            event["owner_decision_sha256"]="b"*64
        event["event_hash"]=compute_event_hash(event)
        events.append(raw_event(event))
        previous_hash=event["event_hash"]
    return events


class EventSchemaIntegrationTests(unittest.TestCase):
    def test_owner_decision_event_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(EVENT_SCHEMA)

    def test_all_owner_controlled_transition_events_validate_with_reference_and_digest(self):
        transitions=(
            ("approve","IN_REVIEW","APPROVED"),
            ("reject","IN_REVIEW","REJECTED"),
            ("reopen_for_revision","REJECTED","DRAFT"),
            ("withdraw","ACTIVE","WITHDRAWN"),
            ("reinstate","DEPRECATED","ACTIVE"),
        )
        for event_type,from_state,to_state in transitions:
            with self.subTest(event_type=event_type):
                result=verify_event_chain(
                    make_decision_chain(event_type),
                    event_schema=EVENT_SCHEMA,
                )
                self.assertEqual(result["errors"],[])

    def test_all_owner_controlled_transitions_reject_missing_decision_reference(self):
        transitions=(
            ("approve","IN_REVIEW","APPROVED"),
            ("reject","IN_REVIEW","REJECTED"),
            ("reopen_for_revision","REJECTED","DRAFT"),
            ("withdraw","ACTIVE","WITHDRAWN"),
            ("reinstate","DEPRECATED","ACTIVE"),
        )
        for event_type,from_state,to_state in transitions:
            with self.subTest(event_type=event_type):
                errors=verify_event_chain(
                    make_decision_chain(event_type,include_ref=False),
                    event_schema=EVENT_SCHEMA,
                )["errors"]
                self.assertTrue(any("EVENT_SCHEMA_INVALID" in item and "owner_decision_ref" in item for item in errors))

    def test_all_owner_controlled_transitions_reject_missing_decision_digest(self):
        transitions=(
            ("approve","IN_REVIEW","APPROVED"),
            ("reject","IN_REVIEW","REJECTED"),
            ("reopen_for_revision","REJECTED","DRAFT"),
            ("withdraw","ACTIVE","WITHDRAWN"),
            ("reinstate","DEPRECATED","ACTIVE"),
        )
        for event_type,from_state,to_state in transitions:
            with self.subTest(event_type=event_type):
                errors=verify_event_chain(
                    make_decision_chain(event_type,include_digest=False),
                    event_schema=EVENT_SCHEMA,
                )["errors"]
                self.assertTrue(any("EVENT_SCHEMA_INVALID" in item and "owner_decision_sha256" in item for item in errors))

    def test_invalid_date_time_is_rejected_by_event_schema(self):
        raw,first,second=EventChainTests().valid_chain()
        second["occurred_at"]="not-a-date-time"
        second["event_hash"]=compute_event_hash(second)
        raw[1]=raw_event(second)
        errors=verify_event_chain(raw,event_schema=EVENT_SCHEMA)["errors"]
        self.assertTrue(any("EVENT_SCHEMA_INVALID:occurred_at:format" in item for item in errors))

class EventChainTests(unittest.TestCase):
    def valid_chain(self):
        first=make_event("evt-1",1,None,"INITIALIZE",None,"DRAFT")
        second=make_event("evt-2",2,first["event_hash"],"submit_for_review","DRAFT","PROPOSED")
        return [raw_event(first),raw_event(second)],first,second

    def test_two_event_chain_verifies(self):
        raw,first,second=self.valid_chain()
        result=verify_event_chain(raw)
        self.assertEqual(result["errors"],[])
        self.assertEqual(result["event_count"],2)
        self.assertEqual(result["head_hash"],second["event_hash"])

    def test_event_hash_omits_only_event_hash(self):
        _,first,_=self.valid_chain()
        altered=dict(first,event_hash="0"*64)
        self.assertEqual(compute_event_hash(first),compute_event_hash(altered))

    def test_previous_event_hash_is_retained_in_hash_input(self):
        _,first,_=self.valid_chain()
        altered=dict(first,previous_event_hash="f"*64)
        self.assertNotEqual(compute_event_hash(first),compute_event_hash(altered))


    def test_state_chain_discontinuity_is_detected(self):
        raw,first,second=self.valid_chain()
        second["from_state"]="IN_REVIEW"
        second["event_hash"]=compute_event_hash(second)
        raw[1]=raw_event(second)
        self.assertIn("EVENT[1]:STATE_CHAIN_DISCONTINUITY",verify_event_chain(raw)["errors"])

    def test_previous_hash_break_is_detected(self):
        raw,first,second=self.valid_chain()
        second["previous_event_hash"]="f"*64
        raw[1]=raw_event(second)
        self.assertIn("EVENT[1]:PREVIOUS_EVENT_HASH_MISMATCH",verify_event_chain(raw)["errors"])

    def test_event_body_tampering_is_detected(self):
        raw,first,second=self.valid_chain()
        second["reason"]="tampered"
        raw[1]=raw_event(second)
        self.assertIn("EVENT[1]:EVENT_HASH_MISMATCH",verify_event_chain(raw)["errors"])

    def test_sequence_gap_is_detected(self):
        raw,first,second=self.valid_chain()
        second["sequence"]=3
        second["event_hash"]=compute_event_hash(second)
        raw[1]=raw_event(second)
        self.assertIn("EVENT[1]:SEQUENCE_NOT_CONTIGUOUS",verify_event_chain(raw)["errors"])

    def test_wrong_genesis_is_detected(self):
        first=make_event("evt-1",1,None,"submit",None,"PROPOSED")
        self.assertIn("EVENT[0]:GENESIS_NOT_INITIALIZE",verify_event_chain([raw_event(first)])["errors"])

    def test_duplicate_event_id_is_detected(self):
        raw,first,second=self.valid_chain()
        second["event_id"]="evt-1"
        second["event_hash"]=compute_event_hash(second)
        raw[1]=raw_event(second)
        self.assertIn("EVENT[1]:DUPLICATE_EVENT_ID",verify_event_chain(raw)["errors"])

    def test_contract_revision_identity_cannot_change_mid_chain(self):
        raw,first,second=self.valid_chain()
        second["contract_revision"]="0.3.3"
        second["event_hash"]=compute_event_hash(second)
        raw[1]=raw_event(second)
        self.assertIn("EVENT[1]:CHAIN_IDENTITY_MISMATCH",verify_event_chain(raw)["errors"])

    def test_duplicate_json_keys_are_rejected(self):
        raw=b'{"event_id":"a","event_id":"b"}'
        with self.assertRaises(ValueError):
            parse_event_bytes(raw)

    def test_invalid_utf8_is_rejected(self):
        with self.assertRaises(UnicodeDecodeError):
            parse_event_bytes(b'{"x":"\xff"}')

    def test_empty_chain_is_rejected(self):
        self.assertEqual(verify_event_chain([])["errors"],["EMPTY_EVENT_CHAIN"])

    def test_genesis_requires_explicit_null_previous_hash_field(self):
        first=make_event("evt-1",1,None,"INITIALIZE",None,"DRAFT")
        first.pop("previous_event_hash")
        first["event_hash"]=compute_event_hash(first)
        errors=verify_event_chain([raw_event(first)])["errors"]
        self.assertIn("EVENT[0]:PREVIOUS_EVENT_HASH_FIELD_MISSING",errors)
        self.assertIn("EVENT[0]:GENESIS_PREVIOUS_HASH_NOT_NULL",errors)

    def test_genesis_requires_explicit_null_from_state_field(self):
        first=make_event("evt-1",1,None,"INITIALIZE",None,"DRAFT")
        first.pop("from_state")
        first["event_hash"]=compute_event_hash(first)
        self.assertIn("EVENT[0]:INITIALIZE_STATE_INVALID",verify_event_chain([raw_event(first)])["errors"])

    def test_non_finite_number_in_raw_event_is_rejected(self):
        raw=b'{"event_id":"evt-1","bad":NaN}'
        result=verify_event_chain([raw])
        self.assertTrue(any("INVALID_EVENT_JSON" in item for item in result["errors"]))

    def test_lone_surrogate_in_raw_event_fails_jcs(self):
        raw=b'{"event_id":"evt-1","event_hash":"' + b"0"*64 + b'","bad":"\\ud800"}'
        result=verify_event_chain([raw])
        self.assertTrue(any("JCS_CANONICALIZATION_FAILED" in item for item in result["errors"]))

    def test_chain_order_is_not_silently_sorted(self):
        raw,first,second=self.valid_chain()
        self.assertIn("EVENT[0]:GENESIS_NOT_INITIALIZE",verify_event_chain([raw[1],raw[0]])["errors"])


if __name__=="__main__":
    unittest.main(verbosity=2)
