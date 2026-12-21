import base64, hashlib, json, os, shutil, subprocess, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from auditor_provenance import (
    AUDITOR_STAGES, COUNTER_KEYS, GENESIS_HASH, SCHEMA_REVISION, TRUST_ROOT_SCHEMA_REVISION,
    TrustValidationError, canonical_json_bytes, event_hash, load_trust_root,
    sha256_hex, validate_auditor_events, lifecycle_from_environment,
)

AUTH = "Independent Auditor for independent verification; Engineering Assistant is specification author only."
TESTS = [{"test_id":"CASE-001","oracle_author":AUTH,"independent_oracle_required":True}]
SOURCE, MANIFEST, REGISTER = "a"*40, "b"*40, "c"*40
TIMESTAMP = "2026-12-19T14:00:00Z"
ARTIFACT = b"auditor-origin evidence bytes"

def openssl(*args):
    return subprocess.run(["openssl",*args],check=True,capture_output=True,timeout=10).stdout

class KeyPair:
    def __init__(self, seed_byte):
        self.temp=tempfile.TemporaryDirectory(prefix="ncves-test-key-"); self.root=Path(self.temp.name)
        der=bytes.fromhex("302e020100300506032b657004220420")+bytes([seed_byte])*32
        (self.root/"private.der").write_bytes(der)
        openssl("pkey","-inform","DER","-in",str(self.root/"private.der"),"-out",str(self.root/"private.pem"))
        pub=openssl("pkey","-in",str(self.root/"private.pem"),"-pubout","-outform","DER")
        self.public_b64=base64.b64encode(pub[-32:]).decode("ascii")
    def sign(self,message):
        (self.root/"message.bin").write_bytes(message)
        sig=openssl("pkeyutl","-sign","-inkey",str(self.root/"private.pem"),"-rawin","-in",str(self.root/"message.bin"))
        return base64.b64encode(sig).decode("ascii")
    def close(self): self.temp.cleanup()

def key_entry(pair,key_id,principal,role,revoked_at=None,valid_until="2027-12-31T23:59:59Z",
              introduced_revision=1,valid_from="2026-01-01T00:00:00Z"):
    return {"key_id":key_id,"principal_id":principal,"role":role,"algorithm":"Ed25519",
        "public_key_b64":pair.public_b64,"introduced_revision":introduced_revision,"valid_from":valid_from,
        "valid_until":valid_until,"revoked_at":revoked_at,"allowed_case_ids":["CASE-001"]}

def trust_root(auditor,owner=None,revoked_at=None,valid_until="2027-12-31T23:59:59Z"):
    keys=[key_entry(auditor,"auditor-key-1","auditor-principal-1","INDEPENDENT_AUDITOR",revoked_at,valid_until)]
    if owner: keys.append(key_entry(owner,"owner-key-1","owner-principal-1","OWNER"))
    return {"schema_revision":TRUST_ROOT_SCHEMA_REVISION,"trust_root_id":"NCVES-TEST-ROOT",
        "revision":1,"accepted_revisions":[1],"registry_heads":{},"keys":keys}

def signed_event(pair,*,key_id="auditor-key-1",principal="auditor-principal-1",role="INDEPENDENT_AUDITOR",
    stage="AUTHORED",sequence=1,previous=GENESIS_HASH,verdict=None,case="CASE-001",
    source=SOURCE,manifest=MANIFEST,register=REGISTER,timestamp=TIMESTAMP,evidence=ARTIFACT,event_id=None,trust_revision=1):
    digest=hashlib.sha256(evidence).hexdigest(); locator="artifacts/"+digest
    event={"schema_revision":SCHEMA_REVISION,"event_id":event_id or f"event-{case}-{sequence}-{stage.lower().replace("_", "-")}",
        "case_id":case,"stage":stage,"actor_principal_id":principal,"actor_role":role,"key_id":key_id,
        "algorithm":"Ed25519","trust_root_id":"NCVES-TEST-ROOT","trust_root_revision":trust_revision,
        "source_commit_sha":source,"manifest_revision":"2.29","manifest_blob_sha":manifest,
        "register_blob_sha":register,"evidence_locator":locator,"evidence_sha256":digest,
        "sequence":sequence,"previous_event_hash":previous,"timestamp":timestamp,"verdict":verdict,"signature":""}
    event["signature"]=pair.sign(canonical_json_bytes({k:v for k,v in event.items() if k!="signature"}))
    return event,locator,evidence

def lifecycle_chain(auditor,stages=AUDITOR_STAGES,owner=None,verdict="PASS"):
    events,artifacts,previous=[],{},GENESIS_HASH
    for i,stage in enumerate(stages,1):
        event,locator,payload=signed_event(auditor,stage=stage,sequence=i,previous=previous,
            verdict=verdict if stage=="VERDICT_ISSUED" else None,event_id=f"event-{i}-{stage.lower().replace("_", "-")}")
        events.append(event); artifacts[locator]=payload; previous=event_hash(event)
    if owner:
        event,locator,payload=signed_event(owner,key_id="owner-key-1",principal="owner-principal-1",
            role="OWNER",stage="OWNER_ACCEPTED",sequence=len(events)+1,previous=previous,event_id="event-owner-accepted")
        events.append(event); artifacts[locator]=payload
    return events,artifacts

def validate(events,artifacts,root,pin_heads=True):
    root=dict(root)
    if pin_heads:
        heads={}
        for event in events:
            if isinstance(event,dict) and isinstance(event.get("case_id"),str):
                heads[event["case_id"]]=event_hash(event)
        root["registry_heads"]=heads
    loaded=load_trust_root(json.dumps(root),sha256_hex(canonical_json_bytes(root)))
    return validate_auditor_events(TESTS,events,expected_source_commit_sha=SOURCE,
        expected_manifest_revision="2.29",expected_manifest_blob_sha=MANIFEST,
        expected_register_blob_sha=REGISTER,trust_root=loaded,artifact_bytes_by_locator=artifacts)

class AuditorLifecycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which("openssl"): raise unittest.SkipTest("OpenSSL required for Ed25519 tests")
    def setUp(self):
        self.auditor,self.owner=KeyPair(7),KeyPair(9); self.root=trust_root(self.auditor,self.owner)
    def tearDown(self): self.auditor.close(); self.owner.close()
    def assert_rejected(self,events,artifacts=None,root=None,pin_heads=True):
        result=validate(events,artifacts or {},self.root if root is None else root,pin_heads=pin_heads)
        self.assertEqual(result["auditor_trust_model_status"],"REJECTED_FAIL_CLOSED")
        self.assertTrue(result["auditor_evidence_errors"])
        for key in ("independent_oracle_authored_count","independent_oracle_executed_count",
            "independent_oracle_verified_count","independent_verdicts_issued_count",
            "independently_accepted_count","owner_acceptance_count"): self.assertEqual(result[key],0,key)
        return result
    def test_01_valid_full_signed_lifecycle(self):
        events,artifacts=lifecycle_chain(self.auditor); result=validate(events,artifacts,self.root)
        self.assertEqual(result["auditor_trust_model_status"],"VERIFIED_EXTERNAL_ATTESTATION")
        self.assertEqual([result[k] for k in ("independent_oracle_authored_count","independent_oracle_executed_count",
            "independent_oracle_verified_count","independent_verdicts_issued_count","independently_accepted_count")],[1]*5)
        self.assertEqual(result["owner_acceptance_count"],0)
    def test_02_owner_acceptance_is_separate(self):
        events,artifacts=lifecycle_chain(self.auditor,owner=self.owner); result=validate(events,artifacts,self.root)
        self.assertEqual(result["independently_accepted_count"],1); self.assertEqual(result["owner_acceptance_count"],1)
    def test_03_signature_payload_tampering(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",)); events[0]["actor_principal_id"]="forged"
        self.assert_rejected(events,artifacts)
    def test_04_invalid_signature_bytes(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",))
        events[0]["signature"]=base64.b64encode(b"x"*64).decode("ascii"); self.assert_rejected(events,artifacts)
    def test_05_untrusted_key_and_wrong_algorithm(self):
        for field,value in (("key_id","unknown-key"),("algorithm","RS256")):
            events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",)); events[0][field]=value
            with self.subTest(field=field): self.assert_rejected(events,artifacts)
    def test_06_revoked_key(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",))
        self.assert_rejected(events,artifacts,trust_root(self.auditor,self.owner,revoked_at="2026-12-01T00:00:00Z"))
    def test_07_expired_key(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",))
        self.assert_rejected(events,artifacts,trust_root(self.auditor,self.owner,valid_until="2026-12-01T00:00:00Z"))
    def test_08_duplicate_event_id_and_replay(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",)); events.append(dict(events[0]))
        self.assert_rejected(events,artifacts)
    def test_09_sequence_gap(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED","EXECUTED")); events[1]["sequence"]=3
        self.assert_rejected(events,artifacts)
    def test_10_chain_fork_and_truncation(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED","EXECUTED"))
        fork=[dict(x) for x in events]; fork[1]["previous_event_hash"]="f"*64
        self.assert_rejected(fork,artifacts); self.assert_rejected(events[1:],artifacts)
        pinned=dict(self.root); pinned["registry_heads"]={"CASE-001":event_hash(events[-1])}
        self.assert_rejected(events[:-1],artifacts,pinned,pin_heads=False)
    def test_11_cross_case_substitution(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",)); events[0]["case_id"]="CASE-999"
        self.assert_rejected(events,artifacts)
    def test_12_source_manifest_register_binding(self):
        for field,value in (("source_commit_sha","d"*40),("manifest_blob_sha","e"*40),("register_blob_sha","f"*40)):
            events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",)); events[0][field]=value
            with self.subTest(field=field): self.assert_rejected(events,artifacts)
    def test_13_evidence_digest_readback(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",))
        artifacts[events[0]["evidence_locator"]]=b"tampered"; self.assert_rejected(events,artifacts)
    def test_14_auditor_cannot_owner_accept(self):
        events,artifacts=lifecycle_chain(self.auditor)
        event,loc,payload=signed_event(self.auditor,stage="OWNER_ACCEPTED",sequence=6,previous=event_hash(events[-1]))
        events.append(event); artifacts[loc]=payload; self.assert_rejected(events,artifacts)
    def test_15_acceptance_requires_pass_verdict(self):
        events,artifacts=lifecycle_chain(self.auditor,verdict="FAIL"); self.assert_rejected(events,artifacts)
    def test_16_key_rotation_uses_new_cryptographic_identity_and_preserves_old_history(self):
        rotated=KeyPair(11)
        try:
            events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED","EXECUTED"))
            root=json.loads(json.dumps(self.root))
            root["revision"]=2
            root["accepted_revisions"]=[1,2]
            root["keys"][0]["revoked_at"]="2026-12-19T15:00:00Z"
            root["keys"].append(key_entry(rotated,"auditor-key-2","auditor-principal-1",
                "INDEPENDENT_AUDITOR",introduced_revision=2,valid_from="2026-12-19T15:00:01Z"))
            event,locator,payload=signed_event(rotated,key_id="auditor-key-2",
                principal="auditor-principal-1",role="INDEPENDENT_AUDITOR",stage="VERIFIED",
                sequence=3,previous=event_hash(events[-1]),timestamp="2026-12-19T15:01:00Z",
                trust_revision=2)
            events.append(event); artifacts[locator]=payload
            result=validate(events,artifacts,root)
            self.assertEqual(result["independent_oracle_authored_count"],1)
            self.assertEqual(result["independent_oracle_executed_count"],1)
            self.assertEqual(result["independent_oracle_verified_count"],1)
            self.assertEqual(result["independently_accepted_count"],0)
        finally:
            rotated.close()

    def test_30_duplicate_public_key_under_another_key_id_is_rejected(self):
        root=json.loads(json.dumps(self.root))
        root["keys"].append(key_entry(self.auditor,"auditor-key-alias","auditor-principal-2",
            "INDEPENDENT_AUDITOR"))
        with self.assertRaisesRegex(TrustValidationError,"duplicate public-key material"):
            load_trust_root(json.dumps(root),sha256_hex(canonical_json_bytes(root)))

    def test_31_same_public_key_cannot_cross_auditor_and_owner_roles(self):
        root=json.loads(json.dumps(self.root))
        root["keys"].append(key_entry(self.auditor,"owner-key-alias","owner-principal-2","OWNER"))
        with self.assertRaisesRegex(TrustValidationError,"duplicate public-key material"):
            load_trust_root(json.dumps(root),sha256_hex(canonical_json_bytes(root)))

    def test_32_noncanonical_base64_key_encoding_is_rejected(self):
        root=json.loads(json.dumps(self.root))
        encoded=root["keys"][0]["public_key_b64"]
        alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
        index=alphabet.index(encoded[-2])
        root["keys"][0]["public_key_b64"]=encoded[:-2]+alphabet[index | 1]+encoded[-1]
        with self.assertRaisesRegex(TrustValidationError,"not canonical"):
            load_trust_root(json.dumps(root),sha256_hex(canonical_json_bytes(root)))

    def test_34_key_material_cannot_be_reused_in_later_trust_root_revision(self):
        root=json.loads(json.dumps(self.root))
        root["revision"]=2
        root["accepted_revisions"]=[1,2]
        root["keys"].append(key_entry(self.auditor,"auditor-key-reused-after-rotation",
            "auditor-principal-1","INDEPENDENT_AUDITOR",introduced_revision=2))
        with self.assertRaisesRegex(TrustValidationError,"duplicate public-key material"):
            load_trust_root(json.dumps(root),sha256_hex(canonical_json_bytes(root)))

    def test_35_unknown_role_missing_key_and_malformed_trust_record_fail_closed(self):
        unknown_role=json.loads(json.dumps(self.root))
        unknown_role["keys"][0]["role"]="UNRECOGNIZED_ROLE"
        with self.assertRaisesRegex(TrustValidationError,"role unsupported"):
            load_trust_root(json.dumps(unknown_role),sha256_hex(canonical_json_bytes(unknown_role)))
        missing_key=json.loads(json.dumps(self.root))
        missing_key["keys"][0].pop("public_key_b64")
        with self.assertRaisesRegex(TrustValidationError,"invalid fields"):
            load_trust_root(json.dumps(missing_key),sha256_hex(canonical_json_bytes(missing_key)))
        malformed_key=json.loads(json.dumps(self.root))
        malformed_key["keys"][0]["public_key_b64"]="not-base64!"
        with self.assertRaisesRegex(TrustValidationError,"invalid base64"):
            load_trust_root(json.dumps(malformed_key),sha256_hex(canonical_json_bytes(malformed_key)))

    def test_33_rotated_key_cannot_sign_before_its_introduction_revision(self):
        rotated=KeyPair(13)
        try:
            root=json.loads(json.dumps(self.root))
            root["revision"]=2
            root["accepted_revisions"]=[1,2]
            root["keys"].append(key_entry(rotated,"auditor-key-2","auditor-principal-1",
                "INDEPENDENT_AUDITOR",introduced_revision=2,valid_from="2026-12-19T15:00:01Z"))
            events,artifacts=lifecycle_chain(rotated,stages=("AUTHORED",))
            events[0]["key_id"]="auditor-key-2"
            events[0]["trust_root_revision"]=1
            events[0]["signature"]=rotated.sign(canonical_json_bytes({k:v for k,v in events[0].items() if k!="signature"}))
            self.assert_rejected(events,artifacts,root)
        finally:
            rotated.close()
    def test_17_unaccepted_root_revision(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",)); events[0]["trust_root_revision"]=2
        self.assert_rejected(events,artifacts)
    def test_18_external_root_digest_mismatch(self):
        with self.assertRaises(TrustValidationError): load_trust_root(json.dumps(self.root),"0"*64)
    def test_19_missing_root_keeps_all_counters_zero(self):
        result=validate_auditor_events(TESTS,[],expected_source_commit_sha=SOURCE,expected_manifest_revision="2.29",
            expected_manifest_blob_sha=MANIFEST,expected_register_blob_sha=REGISTER,trust_root=None)
        self.assertEqual(result["auditor_trust_model_status"],"UNAVAILABLE_FAIL_CLOSED")
        self.assertTrue(all(result[k]==0 for k in result if k in COUNTER_KEYS))
    def test_20_environment_root_and_external_registry_positive_path(self):
        events,artifacts=lifecycle_chain(self.auditor)
        with tempfile.TemporaryDirectory(prefix="ncves-external-registry-") as temp:
            registry=Path(temp); (registry/"artifacts").mkdir()
            (registry/"events.json").write_text(json.dumps(events),encoding="utf-8")
            for locator,payload in artifacts.items(): (registry/locator).write_bytes(payload)
            pinned_root=dict(self.root); pinned_root["registry_heads"]={"CASE-001":event_hash(events[-1])}
            env={"NCVES_AUDITOR_TRUST_ROOT_JSON":json.dumps(pinned_root),
                "NCVES_AUDITOR_TRUST_ROOT_SHA256":sha256_hex(canonical_json_bytes(pinned_root)),
                "NCVES_AUDITOR_EVIDENCE_REGISTRY_PATH":str(registry)}
            with patch.dict(os.environ,env,clear=True):
                result=lifecycle_from_environment(TESTS,Path.cwd(),source_commit_sha=SOURCE,
                    manifest_revision="2.29",manifest_blob_sha=MANIFEST,register_blob_sha=REGISTER)
        self.assertEqual(result["auditor_trust_model_status"],"VERIFIED_EXTERNAL_ATTESTATION")
        self.assertEqual(result["independently_accepted_count"],1)
    def test_21_registry_inside_engineering_checkout_is_rejected(self):
        env={"NCVES_AUDITOR_TRUST_ROOT_JSON":json.dumps(self.root),
            "NCVES_AUDITOR_TRUST_ROOT_SHA256":sha256_hex(canonical_json_bytes(self.root)),
            "NCVES_AUDITOR_EVIDENCE_REGISTRY_PATH":str(Path.cwd())}
        with patch.dict(os.environ,env,clear=True):
            result=lifecycle_from_environment(TESTS,Path.cwd(),source_commit_sha=SOURCE,
                manifest_revision="2.29",manifest_blob_sha=MANIFEST,register_blob_sha=REGISTER)
        self.assertEqual(result["auditor_trust_model_status"],"INVALID_REGISTRY_FAIL_CLOSED")
        self.assertTrue(all(result[k]==0 for k in COUNTER_KEYS))
    def test_22_partial_lifecycle_is_reported_as_partial_not_fully_verified(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",))
        result=validate(events,artifacts,self.root)
        self.assertEqual(result["auditor_trust_model_status"],"PARTIAL_EXTERNAL_ATTESTATION")
        self.assertEqual(result["independent_oracle_authored_count"],1)
        self.assertEqual(result["independently_accepted_count"],0)
    def test_23_future_trust_root_revisions_are_rejected(self):
        root=dict(self.root); root["accepted_revisions"]=[1,2]
        with self.assertRaises(TrustValidationError):
            load_trust_root(json.dumps(root),sha256_hex(canonical_json_bytes(root)))
    def test_24_boolean_trust_root_revision_is_rejected(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",))
        events[0]["trust_root_revision"]=True
        self.assert_rejected(events,artifacts)
    def test_25_non_object_registry_event_fails_closed_without_crashing(self):
        with tempfile.TemporaryDirectory(prefix="ncves-invalid-registry-") as temp:
            registry=Path(temp); (registry/"artifacts").mkdir()
            (registry/"events.json").write_text("[null]",encoding="utf-8")
            env={"NCVES_AUDITOR_TRUST_ROOT_JSON":json.dumps(self.root),
                "NCVES_AUDITOR_TRUST_ROOT_SHA256":sha256_hex(canonical_json_bytes(self.root)),
                "NCVES_AUDITOR_EVIDENCE_REGISTRY_PATH":str(registry)}
            with patch.dict(os.environ,env,clear=True):
                result=lifecycle_from_environment(TESTS,Path.cwd(),source_commit_sha=SOURCE,
                    manifest_revision="2.29",manifest_blob_sha=MANIFEST,register_blob_sha=REGISTER)
        self.assertEqual(result["auditor_trust_model_status"],"INVALID_REGISTRY_FAIL_CLOSED")
        self.assertTrue(all(result[k]==0 for k in COUNTER_KEYS))
    def test_27_future_event_timestamp_is_rejected(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",))
        events[0],loc,payload=signed_event(self.auditor,stage="AUTHORED",timestamp="2027-01-01T00:00:00Z")
        artifacts[loc]=payload
        self.assert_rejected(events,artifacts)
    def test_28_deletion_of_the_entire_pinned_chain_is_rejected(self):
        events,artifacts=lifecycle_chain(self.auditor,stages=("AUTHORED",))
        pinned=dict(self.root); pinned["registry_heads"]={"CASE-001":event_hash(events[-1])}
        self.assert_rejected([],{},pinned,pin_heads=False)
    def test_29_canonicalization_rejects_float(self):
        with self.assertRaises(TrustValidationError): canonical_json_bytes({"float":1.5})


    def test_36_duplicate_trust_root_json_keys_are_rejected_at_every_depth(self):
        serialized = json.dumps(self.root, separators=(",", ":"))
        malformed = [
            serialized.replace('"revision":1', '"revision":1,"revision":1', 1),
            serialized.replace('"role":"INDEPENDENT_AUDITOR"', '"role":"INDEPENDENT_AUDITOR","role":"OWNER"', 1),
        ]
        expected = sha256_hex(canonical_json_bytes(self.root))
        for raw in malformed:
            with self.subTest(raw=raw):
                with self.assertRaisesRegex(TrustValidationError, "duplicate JSON object key"):
                    load_trust_root(raw, expected)

    def test_37_non_array_event_inputs_fail_closed_without_crashing(self):
        root = load_trust_root(json.dumps(self.root), sha256_hex(canonical_json_bytes(self.root)))
        for malformed in (None, {}, "not-an-event-array"):
            with self.subTest(value=malformed):
                result = validate_auditor_events(TESTS, malformed,
                    expected_source_commit_sha=SOURCE, expected_manifest_revision="2.29",
                    expected_manifest_blob_sha=MANIFEST, expected_register_blob_sha=REGISTER,
                    trust_root=root, artifact_bytes_by_locator={})
                self.assertEqual(result["auditor_trust_model_status"], "REJECTED_FAIL_CLOSED")
                self.assertTrue(result["auditor_evidence_errors"])
                for key in COUNTER_KEYS:
                    self.assertEqual(result[key], 0, key)
                self.assertEqual(result["owner_acceptance_count"], 0)


    def test_37_same_principal_id_cannot_span_auditor_and_owner_roles(self):
        root=json.loads(json.dumps(self.root))
        root["keys"].append(key_entry(self.owner,"owner-key-same-principal",
            "auditor-principal-1","OWNER"))
        with self.assertRaisesRegex(TrustValidationError,"principal_id cannot span trust roles"):
            load_trust_root(json.dumps(root),sha256_hex(canonical_json_bytes(root)))

    def test_38_same_principal_multiple_keys_within_same_role_are_allowed(self):
        rotated=KeyPair(17)
        try:
            root=json.loads(json.dumps(self.root))
            root["revision"]=2
            root["accepted_revisions"]=[1,2]
            root["keys"].append(key_entry(rotated,"auditor-key-rotation",
                "auditor-principal-1","INDEPENDENT_AUDITOR",introduced_revision=2))
            loaded=load_trust_root(json.dumps(root),sha256_hex(canonical_json_bytes(root)))
            self.assertEqual(len(loaded["keys"]),3)
        finally:
            rotated.close()


    def test_39_principal_id_must_match_canonical_schema_pattern(self):
        for invalid in ("a", "auditor-principal-1 ", "auditor principal", "auditor\nprincipal"):
            with self.subTest(principal_id=invalid):
                root=json.loads(json.dumps(self.root))
                root["keys"][0]["principal_id"]=invalid
                with self.assertRaisesRegex(TrustValidationError,"principal_id is malformed"):
                    load_trust_root(json.dumps(root),sha256_hex(canonical_json_bytes(root)))

    def test_40_allowed_case_ids_must_be_unique_and_canonical(self):
        for invalid in (["CASE-001","CASE-001"], ["bad case"], ["A"], ["CASE-001", {"malformed": True}]):
            with self.subTest(allowed_case_ids=invalid):
                root=json.loads(json.dumps(self.root))
                root["keys"][0]["allowed_case_ids"]=invalid
                with self.assertRaisesRegex(TrustValidationError,"allowed_case_ids invalid"):
                    load_trust_root(json.dumps(root),sha256_hex(canonical_json_bytes(root)))



    def test_41_malformed_trust_root_revision_values_fail_closed_without_crashing(self):
        for invalid in ("1", None, True, 0):
            events, artifacts = lifecycle_chain(self.auditor, stages=("AUTHORED",))
            events[0]["trust_root_revision"] = invalid
            with self.subTest(trust_root_revision=invalid):
                result = validate(events, artifacts, self.root)
                self.assertEqual(result["auditor_trust_model_status"], "REJECTED_FAIL_CLOSED")
                self.assertTrue(result["auditor_evidence_errors"])
                for key in COUNTER_KEYS:
                    self.assertEqual(result[key], 0, key)
                self.assertEqual(result["owner_acceptance_count"], 0)

    def test_42_missing_trust_root_with_none_events_returns_fail_closed_without_crashing(self):
        result = validate_auditor_events(TESTS, None,
            expected_source_commit_sha=SOURCE, expected_manifest_revision="2.29",
            expected_manifest_blob_sha=MANIFEST, expected_register_blob_sha=REGISTER,
            trust_root=None, artifact_bytes_by_locator={})
        self.assertEqual(result["auditor_trust_model_status"], "UNAVAILABLE_FAIL_CLOSED")
        self.assertTrue(result["auditor_evidence_errors"])
        for key in COUNTER_KEYS:
            self.assertEqual(result[key], 0, key)
        self.assertEqual(result["owner_acceptance_count"], 0)

    def test_43_non_string_expected_source_sha_returns_rejected_without_crashing(self):
        events, artifacts = lifecycle_chain(self.auditor, stages=("AUTHORED",))
        loaded = load_trust_root(json.dumps(self.root), sha256_hex(canonical_json_bytes(self.root)))
        result = validate_auditor_events(TESTS, events,
            expected_source_commit_sha=123, expected_manifest_revision="2.29",
            expected_manifest_blob_sha=MANIFEST, expected_register_blob_sha=REGISTER,
            trust_root=loaded, artifact_bytes_by_locator=artifacts)
        self.assertEqual(result["auditor_trust_model_status"], "REJECTED_FAIL_CLOSED")
        self.assertTrue(result["auditor_evidence_errors"])
        for key in COUNTER_KEYS:
            self.assertEqual(result[key], 0, key)
        self.assertEqual(result["owner_acceptance_count"], 0)



    def test_44_trust_root_id_must_match_schema_pattern(self):
        for invalid in ("x", "bad trust root", "root\nname"):
            with self.subTest(trust_root_id=invalid):
                root = json.loads(json.dumps(self.root))
                root["trust_root_id"] = invalid
                with self.assertRaisesRegex(TrustValidationError, "trust-root identity/schema invalid"):
                    load_trust_root(json.dumps(root), sha256_hex(canonical_json_bytes(root)))

    def test_45_event_id_must_match_schema_pattern(self):
        events, artifacts = lifecycle_chain(self.auditor, stages=("AUTHORED",))
        events[0]["event_id"] = "x"
        result = validate(events, artifacts, self.root)
        self.assertEqual(result["auditor_trust_model_status"], "REJECTED_FAIL_CLOSED")
        self.assertTrue(any("event_id malformed" in e for e in result["auditor_evidence_errors"]))

    def test_46_manifest_revision_must_match_schema_pattern(self):
        events, artifacts = lifecycle_chain(self.auditor, stages=("AUTHORED",))
        loaded = load_trust_root(json.dumps(self.root), sha256_hex(canonical_json_bytes(self.root)))
        result = validate_auditor_events(TESTS, events,
            expected_source_commit_sha=SOURCE, expected_manifest_revision="bad revision",
            expected_manifest_blob_sha=MANIFEST, expected_register_blob_sha=REGISTER,
            trust_root=loaded, artifact_bytes_by_locator=artifacts)
        self.assertEqual(result["auditor_trust_model_status"], "REJECTED_FAIL_CLOSED")
        self.assertTrue(result["auditor_evidence_errors"])

    def test_47_evidence_locator_must_match_content_addressed_schema(self):
        events, artifacts = lifecycle_chain(self.auditor, stages=("AUTHORED",))
        events[0]["evidence_locator"] = "../outside/artifact"
        result = validate(events, artifacts, self.root)
        self.assertEqual(result["auditor_trust_model_status"], "REJECTED_FAIL_CLOSED")
        self.assertTrue(any("evidence locator is malformed" in e for e in result["auditor_evidence_errors"]))

    def test_48_trust_root_revision_is_bounded_by_json_safe_integer(self):
        root = json.loads(json.dumps(self.root))
        root["revision"] = 9007199254740992
        root["accepted_revisions"] = [9007199254740992]
        with self.assertRaisesRegex(TrustValidationError, "revision must be positive"):
            load_trust_root(json.dumps(root), sha256_hex(canonical_json_bytes(root)))

    def test_49_event_sequence_cannot_exceed_schema_maximum(self):
        events, artifacts = lifecycle_chain(self.auditor, stages=("AUTHORED",))
        events[0]["sequence"] = 7
        result = validate(events, artifacts, self.root)
        self.assertEqual(result["auditor_trust_model_status"], "REJECTED_FAIL_CLOSED")
        self.assertTrue(any("sequence invalid" in e for e in result["auditor_evidence_errors"]))

    def test_50_non_rfc3339_timestamps_are_rejected(self):
        root = json.loads(json.dumps(self.root))
        root["keys"][0]["valid_from"] = "2026-12-19 14:00:00+00:00"
        with self.assertRaisesRegex(TrustValidationError, "not RFC3339"):
            load_trust_root(json.dumps(root), sha256_hex(canonical_json_bytes(root)))

    def test_51_non_byte_artifact_readback_fails_closed_without_crashing(self):
        events, artifacts = lifecycle_chain(self.auditor, stages=("AUTHORED",))
        locator = events[0]["evidence_locator"]
        artifacts[locator] = "not bytes"
        result = validate(events, artifacts, self.root)
        self.assertEqual(result["auditor_trust_model_status"], "REJECTED_FAIL_CLOSED")
        self.assertTrue(any("not raw bytes" in e for e in result["auditor_evidence_errors"]))


    def test_52_full_signed_lifecycle_for_all_250_frozen_cases(self):
        # Test-only Ed25519 material exercises the complete 250-case lifecycle.
        # It is deliberately not production Auditor authority or Owner acceptance.
        register_path = Path(__file__).resolve().parent / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
        cases = json.loads(register_path.read_text(encoding="utf-8"))["tests"]
        case_ids = [case["test_id"] for case in cases]
        self.assertEqual(len(cases), 250)
        self.assertEqual(len(set(case_ids)), 250)
        self.assertTrue(all(case.get("independent_oracle_required") is True for case in cases))
        self.assertTrue(all(case.get("oracle_author") == AUTH for case in cases))

        root = json.loads(json.dumps(self.root))
        root["keys"][0]["allowed_case_ids"] = case_ids
        events, artifacts, heads = [], {}, {}

        for case_index, case_id in enumerate(case_ids, 1):
            previous = GENESIS_HASH
            for sequence, stage in enumerate(AUDITOR_STAGES, 1):
                evidence = f"NCVES test-only Level-4 evidence:{case_index}:{case_id}:{stage}".encode("utf-8")
                event, locator, payload = signed_event(
                    self.auditor,
                    stage=stage,
                    sequence=sequence,
                    previous=previous,
                    verdict="PASS" if stage == "VERDICT_ISSUED" else None,
                    case=case_id,
                    source=SOURCE,
                    manifest=MANIFEST,
                    register=REGISTER,
                    timestamp=TIMESTAMP,
                    evidence=evidence,
                    event_id=f"event-case-{case_index:03d}-{sequence}-{stage.lower().replace("_", "-")}",
                )
                event["manifest_revision"] = "3.8"
                event["signature"] = self.auditor.sign(
                    canonical_json_bytes({key: value for key, value in event.items() if key != "signature"})
                )
                events.append(event)
                artifacts[locator] = payload
                previous = event_hash(event)
            heads[case_id] = previous

        root["registry_heads"] = heads
        repo_root = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ncves-level4-250-test-registry-") as temp:
            registry = Path(temp)
            (registry / "artifacts").mkdir()
            events_path = registry / "events.json"
            events_path.write_text(json.dumps(events), encoding="utf-8")
            for locator, payload in artifacts.items():
                (registry / locator).write_bytes(payload)

            env = {
                "NCVES_AUDITOR_TRUST_ROOT_JSON": json.dumps(root),
                "NCVES_AUDITOR_TRUST_ROOT_SHA256": sha256_hex(canonical_json_bytes(root)),
                "NCVES_AUDITOR_EVIDENCE_REGISTRY_PATH": str(registry),
            }
            with patch.dict(os.environ, env, clear=True):
                result = lifecycle_from_environment(
                    cases,
                    repo_root,
                    source_commit_sha=SOURCE,
                    manifest_revision="3.8",
                    manifest_blob_sha=MANIFEST,
                    register_blob_sha=REGISTER,
                )

            self.assertEqual(result["auditor_trust_model_status"], "VERIFIED_EXTERNAL_ATTESTATION", json.dumps(result["auditor_evidence_errors"], ensure_ascii=False))
            self.assertEqual(result["cases_assigned_to_auditor_oracle_authority_count"], 250)
            self.assertEqual(result["auditor_evidence_record_count"], 1250)
            for counter in COUNTER_KEYS:
                self.assertEqual(result[counter], 250, counter)
            self.assertEqual(result["owner_acceptance_count"], 0)

            # A missing final event for one case must fail closed against the
            # externally pinned registry head; no partial counters may survive.
            events_path.write_text(json.dumps(events[:-1]), encoding="utf-8")
            with patch.dict(os.environ, env, clear=True):
                truncated = lifecycle_from_environment(
                    cases,
                    repo_root,
                    source_commit_sha=SOURCE,
                    manifest_revision="3.8",
                    manifest_blob_sha=MANIFEST,
                    register_blob_sha=REGISTER,
                )
            self.assertEqual(truncated["auditor_trust_model_status"], "REJECTED_FAIL_CLOSED")
            self.assertTrue(any("final event hash differs" in error for error in truncated["auditor_evidence_errors"]))
            for counter in COUNTER_KEYS:
                self.assertEqual(truncated[counter], 0, counter)
            self.assertEqual(truncated["owner_acceptance_count"], 0)

        self.assertEqual(result["cases_assigned_to_auditor_oracle_authority_count"], 250)
        self.assertEqual(result["auditor_evidence_record_count"], 1250)
        for counter in COUNTER_KEYS:
            self.assertEqual(result[counter], 250, counter)
        self.assertEqual(result["owner_acceptance_count"], 0)

if __name__=="__main__": unittest.main()
