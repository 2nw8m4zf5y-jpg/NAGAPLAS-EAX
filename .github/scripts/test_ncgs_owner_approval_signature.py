from __future__ import annotations
import base64, copy, hashlib, json, subprocess, unittest
from pathlib import Path
import rfc8785
from ncgs_owner_approval_signature_oracle import build_owner_approval_signature_payload, verify_signed_owner_approval_decision

SEED_HEX = "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"
RFC_PUBLIC_HEX = "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
SIGNER_SCRIPT = r"""
const crypto = require("node:crypto");
const fs = require("node:fs");
const payload = Buffer.from(fs.readFileSync(0, "utf8"), "base64");
const seed = Buffer.from("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60", "hex");
const prefix = Buffer.from("302e020100300506032b657004220420", "hex");
const privateKey = crypto.createPrivateKey({ key: Buffer.concat([prefix, seed]), format: "der", type: "pkcs8" });
const spki = crypto.createPublicKey(privateKey).export({ format: "der", type: "spki" });
const publicKey = spki.subarray(spki.length - 32);
const signature = crypto.sign(null, payload, privateKey);
process.stdout.write(JSON.stringify({ public_key_b64: publicKey.toString("base64"), public_key_hex: publicKey.toString("hex"), signature_b64: signature.toString("base64") }));
"""

def sign_fixture(payload):
    result = subprocess.run(["node", "-e", SIGNER_SCRIPT], input=base64.b64encode(payload).decode("ascii"), text=True, capture_output=True, timeout=10, check=False)
    if result.returncode != 0:
        raise AssertionError(result.stderr or "Node fixture signer failed")
    value = json.loads(result.stdout)
    if value["public_key_hex"] != RFC_PUBLIC_HEX:
        raise AssertionError("test seed did not derive RFC 8032 public key")
    return value["public_key_b64"], value["signature_b64"]

def decision():
    return {
        "schema_version":"1.0.0","decision_id":"approval-001","decision_type":"APPROVE",
        "contract_id":"NAGAPLAS-CGF-001","contract_revision":"0.3.2","spec_hash":"a"*64,
        "approving_owner_id":"owner-1","approved_at":"2026-12-13T10:00:00Z",
        "scope":{"scope_type":"ENTIRE_CONTRACT"},"rationale":"All required review and acceptance gates are satisfied.",
        "authority_ref":"authority://owners/owner-1","authenticated_identity_ref":"identity://owner-1",
        "evidence_refs":["evidence://ac-001-pass","evidence://ac-022-pass"],
        "signature":{"algorithm":"Ed25519","key_id":"owner-key-1","value":"pending"}
    }

def raw_json(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode("utf-8")

def event(value):
    raw=raw_json(value)
    return {
        "event_id":"event-approve-001","contract_id":value["contract_id"],
        "contract_revision":value["contract_revision"],"spec_hash":value["spec_hash"],
        "sequence":4,"from_state":"IN_REVIEW","event_type":"approve","to_state":"APPROVED",
        "actor_id":value["approving_owner_id"],"actor_type":"HUMAN",
        "occurred_at":"2026-12-13T10:00:01Z","owner_decision_ref":value["decision_id"],
        "owner_decision_sha256":hashlib.sha256(raw).hexdigest(),
        "previous_event_hash":"b"*64,"event_hash":"c"*64
    }

class NCGSOwnerApprovalSignatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=Path(__file__).resolve().parents[2]
        cls.decision_schema=json.loads((root/"docs/ncgs/candidate/approval-decision.schema.json").read_text(encoding="utf-8"))
        cls.registry_schema=json.loads((root/"docs/ncgs/candidate/trusted-owner-key-registry-candidate.schema.json").read_text(encoding="utf-8"))

    def fixture(self):
        value=decision()
        _,signature=sign_fixture(build_owner_approval_signature_payload(value))
        value["signature"]["value"]=signature
        registry={
            "schema_version":"1.0.0","registry_id":"NCGS-TRUSTED-OWNERS","revision":"1.0.0",
            "generated_at":"2026-12-13T09:00:00Z",
            "owners":[{
                "owner_id":"owner-1","identity_ref":"identity://owner-1",
                "authority_refs":["authority://owners/owner-1"],
                "allowed_scope_types":["ENTIRE_CONTRACT","REQUIREMENT_SET"],
                "allowed_requirement_ids":["NCGS-AC-001","NCGS-AC-022"],
                "valid_from":"2026-01-01T00:00:00Z","valid_until":"2027-01-01T00:00:00Z",
                "revoked":False,"key_ids":["owner-key-1"],
                "keys":[{
                    "key_id":"owner-key-1","algorithm":"Ed25519",
                    "public_key_b64":sign_fixture(build_owner_approval_signature_payload(value))[0],
                    "valid_from":"2026-01-01T00:00:00Z","valid_until":"2027-01-01T00:00:00Z","revoked":False
                }]
            }]
        }
        registry_raw=raw_json(registry)
        return value,registry,raw_json(value),registry_raw,hashlib.sha256(rfc8785.dumps(registry)).hexdigest()

    def verify(self, fixture, **overrides):
        value,registry,decision_raw,registry_raw,pin=fixture
        args={"decision":value,"event":event(value),"decision_raw":decision_raw,
              "trusted_registry_raw":registry_raw,"trusted_registry_sha256":pin,
              "decision_schema":self.decision_schema,"registry_schema":self.registry_schema}
        args.update(overrides)
        return verify_signed_owner_approval_decision(**args)

    def resign(self,value):
        result=copy.deepcopy(value)
        result["signature"]["value"]="pending"
        _,signature=sign_fixture(build_owner_approval_signature_payload(result))
        result["signature"]["value"]=signature
        return result

    def repin(self,registry):
        return hashlib.sha256(rfc8785.dumps(registry)).hexdigest()

    def test_exact_signed_owner_decision_and_approval_event_pass(self):
        self.assertEqual(self.verify(self.fixture()),())

    def test_owner_approval_and_human_review_use_separate_signature_domains(self):
        value=decision()
        payload=build_owner_approval_signature_payload(value,context="NCGS/HUMAN-REVIEW-ATTESTATION/v1")
        _,signature=sign_fixture(payload)
        value["signature"]["value"]=signature
        fixture=list(self.fixture())
        fixture[0]=value
        fixture[2]=raw_json(value)
        self.assertIn("OWNER_APPROVAL_SIGNATURE_INVALID",self.verify(tuple(fixture)))

    def test_tampered_signed_decision_fails_after_event_digest_is_recomputed(self):
        fixture=list(self.fixture())
        value=copy.deepcopy(fixture[0]); value["rationale"]="tampered after signing"
        fixture[0]=value; fixture[2]=raw_json(value)
        self.assertIn("OWNER_APPROVAL_SIGNATURE_INVALID",self.verify(tuple(fixture)))

    def test_decision_bytes_object_mismatch_fails(self):
        fixture=list(self.fixture())
        fixture[2]=fixture[2].replace(b'"decision_id":"approval-001"',b'"decision_id":"shadow"')
        self.assertTrue(any("APPROVAL_DECISION_BYTES_INVALID:" in x or x=="APPROVAL_DECISION_BYTES_OBJECT_MISMATCH" for x in self.verify(tuple(fixture))))

    def test_missing_and_mismatched_registry_pin_fail_closed(self):
        self.assertIn("OWNER_REGISTRY_TRUST_PIN_REQUIRED",self.verify(self.fixture(),trusted_registry_sha256=None))
        self.assertIn("OWNER_REGISTRY_TRUST_PIN_MISMATCH",self.verify(self.fixture(),trusted_registry_sha256="0"*64))

    def test_malformed_owner_registry_structure_fails_closed_before_set_operations(self):
        fixture=list(self.fixture())
        registry=copy.deepcopy(fixture[1])
        registry["owners"][0]["owner_id"]=["not-a-string"]
        fixture[1]=registry
        fixture[3]=raw_json(registry)
        fixture[4]=self.repin(registry)
        errors=self.verify(tuple(fixture))
        self.assertTrue(any(x.startswith("OWNER_REGISTRY_SCHEMA_INVALID:") for x in errors))

    def test_duplicate_json_properties_in_owner_registry_are_rejected(self):
        fixture=list(self.fixture()); fixture[3]=b'{"registry_id":"first","registry_id":"shadow"}'
        self.assertTrue(any(x.startswith("OWNER_REGISTRY_BYTES_INVALID:") for x in self.verify(tuple(fixture))))

    def test_owner_identity_and_authority_reference_must_match_registry(self):
        fixture=list(self.fixture()); value=copy.deepcopy(fixture[0]); value["authenticated_identity_ref"]="identity://other"
        fixture[0]=self.resign(value); fixture[2]=raw_json(fixture[0])
        self.assertIn("APPROVING_OWNER_IDENTITY_MISMATCH",self.verify(tuple(fixture)))
        fixture=list(self.fixture()); value=copy.deepcopy(fixture[0]); value["authority_ref"]="authority://other"
        fixture[0]=self.resign(value); fixture[2]=raw_json(fixture[0])
        self.assertIn("APPROVING_OWNER_AUTHORITY_REF_NOT_AUTHORIZED",self.verify(tuple(fixture)))

    def test_unknown_owner_is_rejected(self):
        fixture=list(self.fixture()); value=copy.deepcopy(fixture[0]); value["approving_owner_id"]="owner-unknown"
        fixture[0]=self.resign(value); fixture[2]=raw_json(fixture[0])
        self.assertIn("APPROVING_OWNER_NOT_IN_TRUSTED_REGISTRY",self.verify(tuple(fixture)))

    def test_revoked_owner_or_key_is_rejected(self):
        fixture=list(self.fixture()); registry=copy.deepcopy(fixture[1]); registry["owners"][0]["revoked"]=True
        fixture[1]=registry; fixture[3]=raw_json(registry); fixture[4]=self.repin(registry)
        self.assertIn("APPROVING_OWNER_REVOKED_OR_INVALID",self.verify(tuple(fixture)))
        fixture=list(self.fixture()); registry=copy.deepcopy(fixture[1]); registry["owners"][0]["keys"][0]["revoked"]=True
        fixture[1]=registry; fixture[3]=raw_json(registry); fixture[4]=self.repin(registry)
        self.assertIn("OWNER_APPROVAL_KEY_REVOKED_OR_INVALID",self.verify(tuple(fixture)))

    def test_expired_owner_or_key_is_rejected(self):
        fixture=list(self.fixture()); registry=copy.deepcopy(fixture[1]); registry["owners"][0]["valid_until"]="2026-12-13T09:59:59Z"
        fixture[1]=registry; fixture[3]=raw_json(registry); fixture[4]=self.repin(registry)
        self.assertIn("APPROVING_OWNER_OUTSIDE_VALIDITY_INTERVAL",self.verify(tuple(fixture)))
        fixture=list(self.fixture()); registry=copy.deepcopy(fixture[1]); registry["owners"][0]["keys"][0]["valid_until"]="2026-12-13T09:59:59Z"
        fixture[1]=registry; fixture[3]=raw_json(registry); fixture[4]=self.repin(registry)
        self.assertIn("OWNER_APPROVAL_KEY_OUTSIDE_VALIDITY_INTERVAL",self.verify(tuple(fixture)))

    def test_scope_and_requirement_ids_must_be_authorized(self):
        fixture=list(self.fixture()); registry=copy.deepcopy(fixture[1]); registry["owners"][0]["allowed_scope_types"]=["REQUIREMENT_SET"]
        fixture[1]=registry; fixture[3]=raw_json(registry); fixture[4]=self.repin(registry)
        self.assertIn("APPROVAL_SCOPE_TYPE_NOT_AUTHORIZED",self.verify(tuple(fixture)))
        fixture=list(self.fixture()); value=copy.deepcopy(fixture[0]); value["scope"]={"scope_type":"REQUIREMENT_SET","requirement_ids":["NCGS-AC-999"]}
        fixture[0]=self.resign(value); fixture[2]=raw_json(fixture[0])
        self.assertIn("APPROVAL_REQUIREMENT_SCOPE_NOT_AUTHORIZED",self.verify(tuple(fixture)))

    def test_unknown_key_and_duplicate_key_ids_are_rejected(self):
        fixture=list(self.fixture()); value=copy.deepcopy(fixture[0]); value["signature"]["key_id"]="unknown-key"
        fixture[0]=self.resign(value); fixture[2]=raw_json(fixture[0])
        self.assertIn("OWNER_APPROVAL_SIGNING_KEY_NOT_AUTHORIZED",self.verify(tuple(fixture)))
        fixture=list(self.fixture()); registry=copy.deepcopy(fixture[1]); registry["owners"][0]["keys"].append(copy.deepcopy(registry["owners"][0]["keys"][0]))
        fixture[1]=registry; fixture[3]=raw_json(registry); fixture[4]=self.repin(registry)
        self.assertIn("APPROVING_OWNER_KEY_IDS_NOT_UNIQUE",self.verify(tuple(fixture)))

    def test_approval_event_exact_revision_binding_is_enforced(self):
        fixture=self.fixture(); bad_event=event(fixture[0]); bad_event["contract_revision"]="0.3.1"
        self.assertIn("REVISION_MISMATCH",self.verify(fixture,event=bad_event))

    def test_unavailable_node_crypto_runtime_fails_closed(self):
        self.assertIn("NODE_CRYPTO_RUNTIME_UNAVAILABLE",self.verify(self.fixture(),node_executable="node-not-installed"))

if __name__=="__main__":
    unittest.main(verbosity=2)
