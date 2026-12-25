from __future__ import annotations
import base64, copy, hashlib, json, subprocess, unittest
from pathlib import Path
import rfc8785
from ncgs_review_signature_oracle import build_human_review_signature_payload, verify_ed25519_signature, verify_human_review_attestation_signature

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

class NCGSReviewSignatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[2]
        cls.attestation_schema = json.loads((root / "docs/ncgs/source/schemas/human-review-attestation.schema.json").read_text(encoding="utf-8"))
        cls.registry_schema = json.loads((root / "docs/ncgs/candidate/trusted-reviewer-key-registry-candidate.schema.json").read_text(encoding="utf-8"))

    def fixture(self):
        attestation = {
            "attestation_id":"attestation-001","reviewer_id":"reviewer-1","reviewer_type":"HUMAN",
            "contract_id":"NCGS-001","contract_revision":"0.3.2","spec_hash":"a"*64,
            "reviewed_artifact_refs":["artifact://contract/rev-0.3.2"],"reviewed_diff_sha256":"b"*64,
            "review_scope":"NCGS_REVIEW","checklist_results":[{"check_id":"C-01","result":"PASS","notes":"reviewed"}],
            "findings":[],"decision":"ATTESTED","reviewed_at":"2026-12-14T20:00:00Z",
            "authenticated_identity_ref":"identity://reviewer-1",
            "signature":{"algorithm":"Ed25519","key_id":"review-key-1","value":"pending"}
        }
        payload=build_human_review_signature_payload(attestation)
        public_key_b64,signature_b64=sign_fixture(payload)
        attestation["signature"]["value"]=signature_b64
        registry={
            "schema_version":"1.0.0","registry_id":"NCGS-TRUSTED-REVIEWERS","revision":"1.0.0",
            "generated_at":"2026-12-14T19:00:00Z",
            "reviewers":[{
                "reviewer_id":"reviewer-1","identity_ref":"identity://reviewer-1","key_ids":["review-key-1"],
                "scopes":["NCGS_REVIEW"],"valid_from":"2026-01-01T00:00:00Z","valid_until":"2027-01-01T00:00:00Z",
                "revoked":False,"keys":[{
                    "key_id":"review-key-1","algorithm":"Ed25519","public_key_b64":public_key_b64,
                    "valid_from":"2026-01-01T00:00:00Z","valid_until":"2027-01-01T00:00:00Z","revoked":False
                }]
            }]
        }
        identity={"contract_id":"NCGS-001","contract_revision":"0.3.2","spec_hash":"a"*64,"reviewed_diff_sha256":"b"*64}
        registry_raw=json.dumps(registry,sort_keys=True,separators=(",",":")).encode()
        attestation_raw=json.dumps(attestation,sort_keys=True,separators=(",",":")).encode()
        pin=hashlib.sha256(rfc8785.dumps(registry)).hexdigest()
        return attestation,registry,attestation_raw,registry_raw,identity,pin

    def verify(self, fixture, **overrides):
        _,_,att_raw,registry_raw,identity,pin=fixture
        args={"attestation_raw":att_raw,"trusted_registry_raw":registry_raw,"expected_identity":identity,
              "trusted_registry_sha256":pin,"attestation_schema":self.attestation_schema,"registry_schema":self.registry_schema,
              "required_scope":"NCGS_REVIEW","artifact_author_ids":["author-1"],"independent_review_required":True,
              "at_time":"2026-12-14T20:00:00Z"}
        args.update(overrides)
        return verify_human_review_attestation_signature(**args)

    def repin(self, registry):
        return hashlib.sha256(rfc8785.dumps(registry)).hexdigest()

    def test_valid_review_signature_verifies_against_pinned_key_registry(self):
        self.assertEqual(self.verify(self.fixture()),())

    def test_rfc8032_known_vector_verifies(self):
        public=bytes.fromhex(RFC_PUBLIC_HEX)
        signature=bytes.fromhex("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
        self.assertEqual(verify_ed25519_signature(b"",base64.b64encode(public).decode(),base64.b64encode(signature).decode()),())

    def test_tampered_attestation_payload_fails_signature(self):
        f=list(self.fixture());a=copy.deepcopy(f[0]);a["findings"]=["tampered"];f[2]=json.dumps(a,sort_keys=True,separators=(",",":")).encode()
        self.assertIn("REVIEW_SIGNATURE_INVALID",self.verify(tuple(f)))

    def test_other_domain_context_signature_is_rejected(self):
        f=list(self.fixture());a=copy.deepcopy(f[0]);payload=build_human_review_signature_payload(a,context="NCGS/DELEGATION-RECORD/v1")
        _,sig=sign_fixture(payload);a["signature"]["value"]=sig;f[2]=json.dumps(a,sort_keys=True,separators=(",",":")).encode()
        self.assertIn("REVIEW_SIGNATURE_INVALID",self.verify(tuple(f)))

    def test_missing_registry_pin_fails_closed(self):
        self.assertIn("TRUSTED_KEY_REGISTRY_HASH_REQUIRED",self.verify(self.fixture(),trusted_registry_sha256=None))

    def test_registry_pin_mismatch_fails_closed(self):
        self.assertIn("TRUSTED_KEY_REGISTRY_PIN_MISMATCH",self.verify(self.fixture(),trusted_registry_sha256="0"*64))

    def test_revoked_reviewer_or_key_is_rejected(self):
        f=list(self.fixture());r=copy.deepcopy(f[1]);r["reviewers"][0]["revoked"]=True;r["reviewers"][0]["keys"][0]["revoked"]=True
        f[1]=r;f[3]=json.dumps(r,sort_keys=True,separators=(",",":")).encode();f[5]=self.repin(r)
        self.assertTrue(any("REVOKED" in e for e in self.verify(tuple(f))))

    def test_expired_key_is_rejected(self):
        f=list(self.fixture());r=copy.deepcopy(f[1]);r["reviewers"][0]["keys"][0]["valid_until"]="2026-12-13T23:59:59Z"
        f[1]=r;f[3]=json.dumps(r,sort_keys=True,separators=(",",":")).encode();f[5]=self.repin(r)
        self.assertIn("REVIEW_KEY_OUTSIDE_VALIDITY_INTERVAL",self.verify(tuple(f)))

    def test_wrong_scope_is_rejected(self):
        f=list(self.fixture());r=copy.deepcopy(f[1]);r["reviewers"][0]["scopes"]=["OTHER_SCOPE"]
        f[1]=r;f[3]=json.dumps(r,sort_keys=True,separators=(",",":")).encode();f[5]=self.repin(r)
        self.assertIn("REVIEWER_SCOPE_NOT_AUTHORIZED",self.verify(tuple(f)))

    def test_identity_reference_mismatch_is_rejected(self):
        f=list(self.fixture());r=copy.deepcopy(f[1]);r["reviewers"][0]["identity_ref"]="identity://other"
        f[1]=r;f[3]=json.dumps(r,sort_keys=True,separators=(",",":")).encode();f[5]=self.repin(r)
        self.assertIn("REVIEWER_IDENTITY_BINDING_MISMATCH",self.verify(tuple(f)))

    def test_reviewer_cannot_attest_own_artifact_when_independence_required(self):
        self.assertIn("INDEPENDENT_REVIEWER_MUST_NOT_BE_ARTIFACT_AUTHOR",self.verify(self.fixture(),artifact_author_ids=["reviewer-1"]))

    def test_unknown_signing_key_is_rejected(self):
        f=list(self.fixture());a=copy.deepcopy(f[0]);a["signature"]["key_id"]="unknown-key"
        f[0]=a;f[2]=json.dumps(a,sort_keys=True,separators=(",",":")).encode()
        self.assertIn("REVIEW_SIGNING_KEY_NOT_AUTHORIZED",self.verify(tuple(f)))

    def test_invalid_signature_base64_is_rejected(self):
        f=list(self.fixture());a=copy.deepcopy(f[0]);a["signature"]["value"]="%%%not-base64%%%"
        f[0]=a;f[2]=json.dumps(a,sort_keys=True,separators=(",",":")).encode()
        self.assertIn("REVIEW_SIGNATURE_BASE64_INVALID",self.verify(tuple(f)))

    def test_invalid_public_key_length_is_rejected(self):
        f=list(self.fixture());r=copy.deepcopy(f[1]);r["reviewers"][0]["keys"][0]["public_key_b64"]=base64.b64encode(b"x"*31).decode()
        f[1]=r;f[3]=json.dumps(r,sort_keys=True,separators=(",",":")).encode();f[5]=self.repin(r)
        self.assertIn("REVIEW_PUBLIC_KEY_BYTES_INVALID",self.verify(tuple(f)))

    def test_duplicate_key_ids_are_rejected(self):
        f=list(self.fixture());r=copy.deepcopy(f[1]);dup=copy.deepcopy(r["reviewers"][0]["keys"][0]);dup["public_key_b64"]=base64.b64encode(b"x"*32).decode()
        r["reviewers"][0]["keys"].append(dup);f[1]=r;f[3]=json.dumps(r,sort_keys=True,separators=(",",":")).encode();f[5]=self.repin(r)
        self.assertIn("REVIEWER_KEY_IDS_NOT_UNIQUE",self.verify(tuple(f)))

    def test_duplicate_json_property_in_registry_is_rejected(self):
        f=self.fixture();raw=b'{"registry_id":"first","registry_id":"shadow"}'
        self.assertTrue(any(e.startswith("TRUSTED_KEY_REGISTRY_INVALID:") for e in self.verify(f,trusted_registry_raw=raw)))

    def test_wrong_expected_contract_identity_is_rejected(self):
        f=self.fixture();wrong=dict(f[4],contract_revision="0.3.1")
        self.assertIn("ATTESTATION_CONTRACT_REVISION_MISMATCH",self.verify(f,expected_identity=wrong))

    def test_unavailable_node_runtime_fails_closed(self):
        self.assertIn("NODE_CRYPTO_RUNTIME_UNAVAILABLE",self.verify(self.fixture(),node_executable="node-not-installed"))
