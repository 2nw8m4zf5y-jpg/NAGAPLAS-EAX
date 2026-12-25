"""NCVES UITS core tests: schema meta-validation, semantic oracles, SQLite and pilot."""
from __future__ import annotations

import json
import hashlib
import tempfile
import unittest
from pathlib import Path

from ncves.uits.core import (
    AllocationDisabled, UITSStore, native_identity_ref, run_read_only_pilot,
    validate_bundle, validate_registry_directory, validate_schema_meta,
)


def sample_bundle():
    commit, blob = "a" * 40, "b" * 40
    binding = {"repository":"fixture/repo","ref":"refs/heads/test","commit_sha":commit,"path":"spec/F001.md","blob_sha":blob}
    native = {
        "source_authority_id":"AUTH-FIXTURE","repository":"fixture/repo","namespace_id":"fixture-functions",
        "object_type":"FUNCTION","scope":"fixture-contract-v1","native_id":"F001","source_binding":binding,
    }
    native["native_identity_ref"] = native_identity_ref(native)
    records = {
        "authorities":[{"authority_id":"AUTH-FIXTURE","repository":"fixture/repo","role":"synthetic test source","write_policy":"read-only"}],
        "namespaces":[{"namespace_id":"fixture-functions","object_type":"FUNCTION","native_id_pattern":"^F[0-9]{3}$","authority":"synthetic test","authority_class":"EXTERNAL_NATIVE"}],
        "snapshots":[{"snapshot_key":"SNAP-FIXTURE","repository":"fixture/repo","ref":"refs/heads/test","commit_sha":commit,"objects":[{"path":"spec/F001.md","blob_sha":blob},{"path":"audit/NCVES-AUDIT-TEST.md","blob_sha":"d"*40}]}],
        "native_identities":[native],
        "uits_identities":[{"uits_id":"UITS-TEST-00000001","namespace":"TEST","identity_key_sha256":native_identity_ref(native).split(":")[-1],"created_at":"2026-01-01T00:00:00Z","status":"ACTIVE","allocation_mode":"TEST"}],
        "mappings":[{"mapping_id":"MAP-FIXTURE-001","native_identity_ref":native["native_identity_ref"],"mapping_status":"PROBABLE_MATCH","candidate_uits_identity":"UITS-TEST-00000001","source_bindings":[binding],"evidence_refs":["EVD-FIXTURE-001"],"common_mode_dependencies":[],"review":{"schema_version":"0.1.0","status":"PENDING_INDEPENDENT_REVIEW","review_id":None,"reviewer_identity":None,"verdict":None,"target_native_identity_ref":native["native_identity_ref"],"target_identity_key_sha256":native_identity_ref(native).split(":")[-1],"target_source_binding":binding,"review_source_binding":None,"evidence_sha256":None,"report_blob_sha":None,"decision_scope":"NATIVE_IDENTITY_EQUIVALENCE","trust_binding_ref":None,"auto_promoted":False}}],
        "relationships":[{"relationship_id":"REL-FIXTURE-001","type":"DERIVED_FROM","source_ref":native["native_identity_ref"],"target_ref":"uits:UITS-TEST-00000001","authority_class":"UITS_MAPPING_OWNED","source_binding":binding,"review_status":"PENDING"}],
        "revision_bindings":[{"binding_id":"BIND-FIXTURE-001","identity_ref":native["native_identity_ref"],"source_binding":binding,"valid_from":"2026-01-01T00:00:00Z","supersedes_binding_id":None,"status":"CURRENT"}],
        "events":[],
    }
    return {"schema_version":"0.1.0","registry_id":"NAGAPLAS-NCVES-CORE-REGISTRY-001","revision":"0.1.0","status":"TEST_FIXTURE","records":records}


def validation_context(bundle):
    records = bundle["records"]
    return {key: records[key] for key in ("authorities", "namespaces", "snapshots")}



def review_record(native, binding):
    return {
        "schema_version": "0.1.0",
        "status": "PENDING_INDEPENDENT_REVIEW",
        "review_id": None,
        "reviewer_identity": None,
        "verdict": None,
        "target_native_identity_ref": native["native_identity_ref"],
        "target_identity_key_sha256": native_identity_ref(native).split(":")[-1],
        "target_source_binding": binding,
        "review_source_binding": None,
        "evidence_sha256": None,
        "report_blob_sha": None,
        "decision_scope": "NATIVE_IDENTITY_EQUIVALENCE",
        "trust_binding_ref": None,
        "auto_promoted": False,
    }


def operational_fixture_bundle():
    """Synthetic non-production fixture with ambiguity, conflict and revision history."""
    bundle = sample_bundle()
    records = bundle["records"]
    native_one = records["native_identities"][0]
    binding_two = {
        "repository": "fixture/repo",
        "ref": "refs/heads/test",
        "commit_sha": "a" * 40,
        "path": "spec/F002.md",
        "blob_sha": "f" * 40,
    }
    records["snapshots"][0]["objects"].append({"path": binding_two["path"], "blob_sha": binding_two["blob_sha"]})
    native_two = {**native_one, "native_id": "F002", "source_binding": binding_two}
    native_two["native_identity_ref"] = native_identity_ref(native_two)
    records["native_identities"].append(native_two)
    uits_two = {
        "uits_id": "UITS-TEST-00000002",
        "namespace": "TEST",
        "identity_key_sha256": native_two["native_identity_ref"].split(":")[-1],
        "created_at": "2026-01-02T00:00:00Z",
        "status": "ACTIVE",
        "allocation_mode": "TEST",
    }
    records["uits_identities"].append(uits_two)
    records["mappings"].extend([
        {
            "mapping_id": "MAP-FIXTURE-AMBIGUOUS",
            "native_identity_ref": native_two["native_identity_ref"],
            "mapping_status": "AMBIGUOUS",
            "candidate_uits_identity": None,
            "source_bindings": [binding_two],
            "evidence_refs": ["EVD-AMBIGUITY-001"],
            "common_mode_dependencies": ["synthetic fixture"],
            "review": review_record(native_two, binding_two),
        },
        {
            "mapping_id": "MAP-FIXTURE-CONFLICT",
            "native_identity_ref": native_two["native_identity_ref"],
            "mapping_status": "CONFLICT",
            "candidate_uits_identity": "UITS-TEST-00000001",
            "source_bindings": [binding_two],
            "evidence_refs": ["EVD-CONFLICT-001"],
            "common_mode_dependencies": ["synthetic fixture"],
            "review": review_record(native_two, binding_two),
        },
    ])
    records["relationships"].append({
        "relationship_id": "REL-FIXTURE-CONFLICT",
        "type": "ALIASES_CANDIDATE",
        "source_ref": native_one["native_identity_ref"],
        "target_ref": native_two["native_identity_ref"],
        "authority_class": "SOURCE_OWNED_READ_ONLY",
        "source_binding": native_one["source_binding"],
        "review_status": "DISPUTED",
    })
    records["revision_bindings"].extend([
        {
            "binding_id": "BIND-FIXTURE-SUCCESSOR",
            "identity_ref": native_one["native_identity_ref"],
            "source_binding": native_one["source_binding"],
            "valid_from": "2026-01-02T00:00:00Z",
            "supersedes_binding_id": "BIND-FIXTURE-001",
            "status": "CURRENT",
        },
        {
            "binding_id": "BIND-FIXTURE-NATIVE-002",
            "identity_ref": native_two["native_identity_ref"],
            "source_binding": binding_two,
            "valid_from": "2026-01-02T00:00:00Z",
            "supersedes_binding_id": None,
            "status": "CURRENT",
        },
    ])
    def add_event(sequence, previous_hash, event_type, target_ref):
        body = {
            "event_id": f"UITS-EVT-{sequence:08d}",
            "sequence": sequence,
            "event_type": event_type,
            "target_ref": target_ref,
            "actor": "claimed-auditor-fixture",
            "actor_role": "AUDITOR",
            "timestamp": "2026-01-02T00:00:00Z",
            "previous_event_hash": previous_hash,
            "after_state": {"fixture": True},
            "reason": "synthetic non-production coverage fixture",
        }
        digest = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()
        records["events"].append({**body, "event_hash": digest})
        return digest
    first_hash = add_event(1, None, "FIXTURE_SEEDED", native_one["native_identity_ref"])
    add_event(2, first_hash, "FIXTURE_CONFLICT_RECORDED", native_two["native_identity_ref"])
    return bundle

def write_registry(root: Path, bundle):
    r=bundle["records"]
    wrappers={
        "source_authority_registry.json":{"authorities":r["authorities"]},
        "namespace_catalogue.json":{"namespaces":r["namespaces"]},
        "source_snapshot_registry.json":{"snapshots":r["snapshots"]},
        "native_identity_registry.json":{"records":r["native_identities"]},
        "uits_identity_registry.json":{"records":r["uits_identities"]},
        "identity_mapping_registry.json":{"records":r["mappings"]},
        "relationship_registry.json":{"records":r["relationships"]},
        "revision_binding_registry.json":{"records":r["revision_bindings"]},
        "registry_schemas.json":{"schema_version":"0.1.0","draft":"2020-12","schemas":{"fixture":{"$schema":"https://json-schema.org/draft/2020-12/schema","$id":"urn:nagaplas:test:fixture:0.1.0","type":"object"}}},
    }
    root.mkdir(parents=True,exist_ok=True)
    for name,value in wrappers.items():
        (root/name).write_text(json.dumps(value,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    (root/"event_log.jsonl").write_text("".join(json.dumps(e,sort_keys=True)+"\n" for e in r["events"]),encoding="utf-8")
    manifest={"artifact_id":"NAGAPLAS-NCVES-CORE-REGISTRY-001","revision":"0.1.0",
              "production_allocation_enabled":False,"source_writeback_enabled":False,
              "runtime_consumption_enabled":False,"read_only_pilot_enabled":True}
    (root/"registry_manifest.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    (root/"README.md").write_text("synthetic registry fixture\n",encoding="utf-8")
    (root/"VALIDATION_AND_SYNC.md").write_text("synthetic validation fixture\n",encoding="utf-8")
    names=sorted(p.name for p in root.iterdir() if p.is_file())
    names.append("GIT_BLOB_SHA_INDEX.json")
    index={"files":[{"path":name,"role":"FIXTURE"} for name in sorted(names)]}
    (root/"INDEX.json").write_text(json.dumps(index,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    sha_files={}
    for path in sorted(p for p in root.iterdir() if p.is_file()):
        data=path.read_bytes()
        sha_files[path.name]=hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()
    sha_index={"algorithm":"Git blob SHA-1","excludes":["GIT_BLOB_SHA_INDEX.json"],"files":sha_files}
    (root/"GIT_BLOB_SHA_INDEX.json").write_text(json.dumps(sha_index,sort_keys=True,indent=2)+"\n",encoding="utf-8")


class UITSCoreTests(unittest.TestCase):
    def test_all_core_schemas_pass_draft_2020_12_meta_validation(self):
        self.assertEqual(validate_schema_meta(), [])

    def test_valid_fixture_passes_schema_and_semantic_validation(self):
        self.assertEqual(validate_bundle(sample_bundle()), [])

    def test_same_native_text_in_different_namespace_is_not_a_collision(self):
        b=sample_bundle(); base=b["records"]["native_identities"][0]
        other={**base,"namespace_id":"another-functions"}
        other["native_identity_ref"]=native_identity_ref(other)
        b["records"]["namespaces"].append({"namespace_id":"another-functions","object_type":"FUNCTION","native_id_pattern":".*","authority":"fixture","authority_class":"EXTERNAL_NATIVE"})
        b["records"]["native_identities"].append(other)
        self.assertNotIn("DUPLICATE_QUALIFIED_NATIVE_IDENTITY:"+other["native_identity_ref"],validate_bundle(b))

    def test_duplicate_qualified_identity_is_rejected(self):
        b=sample_bundle(); b["records"]["native_identities"].append(dict(b["records"]["native_identities"][0]))
        self.assertTrue(any("DUPLICATE_NATIVE_IDENTITY_REF" in e or "DUPLICATE_QUALIFIED_NATIVE_IDENTITY" in e for e in validate_bundle(b)))

    def test_source_revision_not_pinned_in_snapshot_is_rejected(self):
        b=sample_bundle(); b["records"]["native_identities"][0]["source_binding"]["commit_sha"]="c"*40
        self.assertTrue(any(e.startswith("SOURCE_BINDING_NOT_IN_SNAPSHOT") for e in validate_bundle(b)))

    def test_mapping_cannot_reference_unknown_native_identity(self):
        b=sample_bundle(); b["records"]["mappings"][0]["native_identity_ref"]="native:sha256:"+"0"*64
        self.assertTrue(any(e.startswith("MAPPING_DANGLING_NATIVE") for e in validate_bundle(b)))

    def test_verified_mapping_requires_independent_review_reference(self):
        b=sample_bundle(); b["records"]["mappings"][0]["mapping_status"]="VERIFIED_MATCH"
        self.assertTrue(any(e.startswith("VERIFIED_MATCH_REVIEW_NOT_VERIFIED") for e in validate_bundle(b)))

    def test_read_only_pilot_does_not_change_input_and_writes_external_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"registry"; out=Path(tmp)/"out"/"pilot.json"
            write_registry(root,sample_bundle())
            before={p.name:p.read_bytes() for p in root.iterdir()}
            report=run_read_only_pilot(root,out)
            after={p.name:p.read_bytes() for p in root.iterdir()}
            self.assertEqual(report["status"],"PASS")
            self.assertTrue(report["input_unchanged"])
            self.assertEqual(before,after)
            self.assertTrue(out.is_file())
            self.assertEqual(report["production_id_allocation"],"DISABLED")
            self.assertEqual(report["database_mutation"],"NOT_PERFORMED")

    def test_pilot_rejects_output_inside_source_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"registry"; write_registry(root,sample_bundle())
            with self.assertRaises(ValueError): run_read_only_pilot(root,root/"report.json")

    def test_allocator_is_disabled_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            key=sample_bundle()["records"]["native_identities"][0]
            with UITSStore(Path(tmp)/"registry.sqlite", validation_context=validation_context(sample_bundle())) as store:
                store.register_native(key)
                with self.assertRaises(AllocationDisabled): store.allocate(key)

    def test_test_allocator_is_atomic_idempotent_and_persistent(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"registry.sqlite"; key=sample_bundle()["records"]["native_identities"][0]
            with UITSStore(path, validation_context=validation_context(sample_bundle())) as store:
                store.register_native(key)
                first=store.allocate(key,enabled=True)
                second=store.allocate(key,enabled=True)
                self.assertEqual(first,"UITS-TEST-00000001")
                self.assertEqual(first,second)
                self.assertEqual(store.verify_events(),[])
                self.assertEqual(store.counts()["uits_identities"],1)
            with UITSStore(path, validation_context=validation_context(sample_bundle())) as reopened:
                self.assertEqual(reopened.counts()["uits_identities"],1)
                self.assertEqual(reopened.verify_events(),[])

    def test_production_allocator_requires_trusted_owner_verifier(self):
        with tempfile.TemporaryDirectory() as tmp:
            key=sample_bundle()["records"]["native_identities"][0]
            with UITSStore(Path(tmp)/"registry.sqlite", validation_context=validation_context(sample_bundle())) as store:
                store.register_native(key)
                with self.assertRaises(AllocationDisabled):
                    store.allocate(key,namespace="PROD",enabled=True,production_enabled=True,owner_approval_ref="ODR-FAKE")
            with UITSStore(Path(tmp)/"registry2.sqlite",validation_context=validation_context(sample_bundle()),owner_approval_verifier=lambda _: False) as store:
                store.register_native(key)
                with self.assertRaises(AllocationDisabled):
                    store.allocate(key,namespace="PROD",enabled=True,production_enabled=True,owner_approval_ref="ODR-FAKE")


    def test_pinned_documents_registry_snapshot_passes_read_only_pilot(self):
        fixture_root=Path(__file__).parent/"fixtures"/"documents-registry-snapshot-20261222"
        root=fixture_root/"registry"
        manifest=json.loads((fixture_root/"source_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["commit_sha"],"8de43ebe060ec3a2bcf4ab059b2b78bd7439d93c")
        for name, binding in manifest["files"].items():
            data=(root/name).read_bytes()
            git_blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
            self.assertEqual(git_blob,binding["blob_sha"],name)
        with tempfile.TemporaryDirectory() as tmp:
            report=run_read_only_pilot(root,Path(tmp)/"documents-registry-pilot.json")
            self.assertEqual(report["status"],"PASS",report["validation_errors"])
            self.assertTrue(report["input_unchanged"])
            self.assertEqual(report["record_counts"]["authorities"],6)
            self.assertEqual(report["record_counts"]["namespaces"],13)
            self.assertEqual(report["record_counts"]["snapshots"],3)
            self.assertEqual(report["record_counts"]["native_identities"],0)
            self.assertEqual(report["record_counts"]["uits_identities"],0)

    def test_event_log_is_append_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            with UITSStore(Path(tmp)/"registry.sqlite", validation_context=validation_context(sample_bundle())) as store:
                store.append_event("TEST_EVENT","test:one",{"state":"created"},"test")
                with self.assertRaises(Exception):
                    store.db.execute("UPDATE events SET event_json='{}' WHERE sequence=1")
                with self.assertRaises(Exception):
                    store.db.execute("DELETE FROM events WHERE sequence=1")
                self.assertEqual(store.verify_events(),[])


    def test_native_id_pattern_fullmatch_and_malformed_pattern_fail_closed(self):
        bundle=sample_bundle()
        bundle["records"]["namespaces"][0]["native_id_pattern"]="F[0-9]{3}"
        self.assertEqual(validate_bundle(bundle),[])
        bundle["records"]["native_identities"][0]["native_id"]="prefix-F001"
        self.assertTrue(any(e.startswith("NATIVE_ID_PATTERN_MISMATCH") for e in validate_bundle(bundle)))
        bundle["records"]["namespaces"][0]["native_id_pattern"]="["
        self.assertTrue(any(e.startswith("NATIVE_ID_PATTERN_INVALID") for e in validate_bundle(bundle)))

    def test_verified_match_requires_digest_active_namespace_and_trusted_review(self):
        b=sample_bundle()
        native=b["records"]["native_identities"][0]
        review_binding={"repository":"fixture/repo","ref":"refs/heads/test","commit_sha":"a"*40,"path":"audit/NCVES-AUDIT-TEST.md","blob_sha":"d"*40}
        review={"schema_version":"0.1.0","status":"VERIFIED","review_id":"REV-001","reviewer_identity":"auditor-fixture","verdict":"VERIFIED_MATCH","target_native_identity_ref":native["native_identity_ref"],"target_identity_key_sha256":native["native_identity_ref"].split(":")[-1],"target_source_binding":native["source_binding"],"review_source_binding":review_binding,"evidence_sha256":"e"*64,"report_blob_sha":"d"*40,"decision_scope":"NATIVE_IDENTITY_EQUIVALENCE","trust_binding_ref":"TRUST-TEST","auto_promoted":False}
        mapping=b["records"]["mappings"][0]
        mapping["mapping_status"]="VERIFIED_MATCH"
        mapping["review"]=review
        self.assertEqual(validate_bundle(b,review_verifier=lambda _:True),[])
        b["records"]["uits_identities"][0]["identity_key_sha256"]="0"*64
        self.assertTrue(any(e.startswith("VERIFIED_MATCH_IDENTITY_DIGEST_MISMATCH") for e in validate_bundle(b,review_verifier=lambda _:True)))
        b["records"]["uits_identities"][0]["identity_key_sha256"]=native["native_identity_ref"].split(":")[-1]
        b["records"]["uits_identities"][0]["namespace"]="OTHER"
        self.assertTrue(any(e.startswith("VERIFIED_MATCH_NAMESPACE_MISMATCH") for e in validate_bundle(b,review_verifier=lambda _:True)))
        b["records"]["uits_identities"][0]["namespace"]="TEST"
        self.assertTrue(any(e.startswith("VERIFIED_MATCH_REVIEW_REJECTED") for e in validate_bundle(b,review_verifier=lambda _:False)))
        b["records"]["uits_identities"][0]["status"]="RETIRED"
        self.assertTrue(any(e.startswith("VERIFIED_MATCH_CANDIDATE_NOT_ACTIVE") for e in validate_bundle(b,review_verifier=lambda _:True)))
        b["records"]["uits_identities"][0]["status"]="ACTIVE"
        self.assertTrue(any(e.startswith("VERIFIED_MATCH_REVIEW_VERIFIER_UNAVAILABLE") for e in validate_bundle(b)))

    def test_store_rejects_write_without_context_and_rolls_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            native=sample_bundle()["records"]["native_identities"][0]
            with UITSStore(Path(tmp)/"no-context.sqlite") as store:
                with self.assertRaisesRegex(ValueError,"REGISTRY_VALIDATION_CONTEXT_REQUIRED"):
                    store.register_native(native)
                self.assertEqual(store.counts()["native_identities"],0)

    def test_store_rejects_unbound_native_and_rolls_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            b=sample_bundle()
            native=dict(b["records"]["native_identities"][0])
            native["source_binding"]={**native["source_binding"],"commit_sha":"c"*40}
            with UITSStore(Path(tmp)/"unbound.sqlite",validation_context=validation_context(b)) as store:
                with self.assertRaisesRegex(ValueError,"SOURCE_BINDING_NOT_IN_SNAPSHOT"):
                    store.register_native(native)
                self.assertEqual(store.counts()["native_identities"],0)

    def test_store_rejects_verified_mapping_without_trusted_verifier_and_rolls_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            b=sample_bundle()
            native=b["records"]["native_identities"][0]
            with UITSStore(Path(tmp)/"mapping.sqlite",validation_context=validation_context(b)) as store:
                store.register_native(native)
                candidate=store.allocate(native,enabled=True)
                mapping=dict(b["records"]["mappings"][0])
                mapping["mapping_id"]="MAP-STORE-VERIFIED"
                mapping["mapping_status"]="VERIFIED_MATCH"
                mapping["candidate_uits_identity"]=candidate
                with self.assertRaises(ValueError):
                    store.append_mapping(mapping)
                self.assertEqual(store.counts()["mappings"],0)

    def test_store_rejects_unbound_relationship_and_bad_revision_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            b=sample_bundle()
            native=b["records"]["native_identities"][0]
            with UITSStore(Path(tmp)/"semantic.sqlite",validation_context=validation_context(b)) as store:
                store.register_native(native)
                candidate=store.allocate(native,enabled=True)
                relationship={"relationship_id":"REL-BAD","type":"DERIVED_FROM","source_ref":native["native_identity_ref"],"target_ref":"uits:"+candidate,"authority_class":"UITS_MAPPING_OWNED","source_binding":{**native["source_binding"],"commit_sha":"e"*40},"review_status":"PENDING"}
                with self.assertRaisesRegex(ValueError,"RELATIONSHIP_UNBOUND_SOURCE"):
                    store.append_relationship(relationship)
                self.assertEqual(store.counts()["relationships"],0)
                revision={"binding_id":"BIND-BAD","identity_ref":native["native_identity_ref"],"source_binding":native["source_binding"],"valid_from":"2026-01-02T00:00:00Z","supersedes_binding_id":"BIND-MISSING","status":"CURRENT"}
                with self.assertRaisesRegex(ValueError,"REVISION_BINDING_DANGLING_PREDECESSOR"):
                    store.append_revision_binding(revision)
                self.assertEqual(store.counts()["revision_bindings"],0)

    def test_public_write_paths_validate_and_reopened_state_revalidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            b=sample_bundle()
            native=b["records"]["native_identities"][0]
            context=validation_context(b)
            path=Path(tmp)/"roundtrip.sqlite"
            with UITSStore(path,validation_context=context) as store:
                native_ref=store.register_native(native)
                candidate=store.allocate(native,enabled=True)
                store.append_mapping({"mapping_id":"MAP-ROUNDTRIP","native_identity_ref":native_ref,"mapping_status":"NOT_REVIEWED","candidate_uits_identity":candidate,"source_bindings":[native["source_binding"]],"evidence_refs":["EVD-ROUNDTRIP"],"common_mode_dependencies":[],"review":b["records"]["mappings"][0]["review"]})
                store.append_relationship({"relationship_id":"REL-ROUNDTRIP","type":"DERIVED_FROM","source_ref":native_ref,"target_ref":"uits:"+candidate,"authority_class":"UITS_MAPPING_OWNED","source_binding":native["source_binding"],"review_status":"PENDING"})
                store.append_revision_binding({"binding_id":"BIND-ROUNDTRIP","identity_ref":native_ref,"source_binding":native["source_binding"],"valid_from":"2026-01-01T00:00:00Z","supersedes_binding_id":None,"status":"CURRENT"})
                store.append_event("STORE_TESTED",native_ref,{"state":"valid"},"round-trip validation")
                self.assertEqual(store.validate_current_state(),[])
            with UITSStore(path,validation_context=context) as reopened:
                self.assertEqual(reopened.validate_current_state(),[])
                self.assertEqual(reopened.counts(),{"native_identities":1,"uits_identities":1,"mappings":1,"relationships":1,"revision_bindings":1,"events":2})


    def test_nonproduction_fixture_covers_ambiguity_conflict_relationship_revisions_and_events(self):
        bundle = operational_fixture_bundle()
        self.assertEqual(validate_bundle(bundle), [])
        records = bundle["records"]
        self.assertEqual(len(records["native_identities"]), 2)
        self.assertEqual({item["mapping_status"] for item in records["mappings"]}, {"PROBABLE_MATCH", "AMBIGUOUS", "CONFLICT"})
        self.assertEqual(len(records["relationships"]), 2)
        self.assertEqual(len(records["revision_bindings"]), 3)
        self.assertEqual(len(records["events"]), 2)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "registry"
            write_registry(root, bundle)
            report = run_read_only_pilot(root, Path(tmp) / "pilot.json")
            self.assertEqual(report["status"], "PASS")
            self.assertEqual(report["record_counts"]["native_identities"], 2)
            self.assertEqual(report["record_counts"]["mappings"], 3)
            self.assertEqual(report["record_counts"]["revision_bindings"], 3)

    def test_atomic_batch_rolls_back_all_writes_when_final_validation_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = sample_bundle()
            native = bundle["records"]["native_identities"][0]
            with UITSStore(Path(tmp) / "batch.sqlite", validation_context=validation_context(bundle)) as store:
                with self.assertRaisesRegex(ValueError, "RELATIONSHIP_UNBOUND_SOURCE"):
                    with store.atomic_batch():
                        store.register_native(native)
                        store.append_relationship({
                            "relationship_id": "REL-BATCH-INVALID",
                            "type": "DERIVED_FROM",
                            "source_ref": native["native_identity_ref"],
                            "target_ref": "missing:target",
                            "authority_class": "UITS_MAPPING_OWNED",
                            "source_binding": {**native["source_binding"], "commit_sha": "e" * 40},
                            "review_status": "PENDING",
                        })
                self.assertEqual(store.counts()["native_identities"], 0)
                self.assertEqual(store.counts()["relationships"], 0)


    def test_revision_predecessor_must_belong_to_same_identity(self):
        bundle = operational_fixture_bundle()
        native_two = bundle["records"]["native_identities"][1]
        bundle["records"]["revision_bindings"].append({
            "binding_id": "BIND-CROSS-IDENTITY",
            "identity_ref": native_two["native_identity_ref"],
            "source_binding": native_two["source_binding"],
            "valid_from": "2026-01-03T00:00:00Z",
            "supersedes_binding_id": "BIND-FIXTURE-001",
            "status": "CURRENT",
        })
        self.assertTrue(any(
            e.startswith("REVISION_BINDING_PREDECESSOR_IDENTITY_MISMATCH")
            for e in validate_bundle(bundle)
        ))

    def test_native_id_pattern_rejects_out_of_range_length(self):
        bundle = sample_bundle()
        bundle["records"]["native_identities"][0]["native_id"] = "F1000"
        self.assertTrue(any(e.startswith("NATIVE_ID_PATTERN_MISMATCH") for e in validate_bundle(bundle)))


    def test_verified_match_rejects_stale_review_source(self):
        bundle = sample_bundle()
        native = bundle["records"]["native_identities"][0]
        mapping = bundle["records"]["mappings"][0]
        review_binding = {"repository":"fixture/repo","ref":"refs/heads/test","commit_sha":"a"*40,"path":"audit/NCVES-AUDIT-TEST.md","blob_sha":"d"*40}
        mapping["mapping_status"] = "VERIFIED_MATCH"
        mapping["review"] = {
            "schema_version":"0.1.0","status":"VERIFIED","review_id":"REV-STALE",
            "reviewer_identity":"claimed-reviewer","verdict":"VERIFIED_MATCH",
            "target_native_identity_ref":native["native_identity_ref"],
            "target_identity_key_sha256":native["native_identity_ref"].split(":")[-1],
            "target_source_binding":native["source_binding"],
            "review_source_binding":{**review_binding,"commit_sha":"f"*40},
            "evidence_sha256":"e"*64,"report_blob_sha":"d"*40,
            "decision_scope":"NATIVE_IDENTITY_EQUIVALENCE","trust_binding_ref":"TRUST-TEST",
            "auto_promoted":False
        }
        errors = validate_bundle(bundle, review_verifier=lambda _: True)
        self.assertTrue(any(e.startswith("VERIFIED_MATCH_REVIEW_SOURCE_UNBOUND") for e in errors))

    def test_event_actor_role_claim_does_not_authorize_verified_mapping(self):
        bundle = operational_fixture_bundle()
        native = bundle["records"]["native_identities"][0]
        mapping = bundle["records"]["mappings"][0]
        mapping["mapping_status"] = "VERIFIED_MATCH"
        mapping["review"] = {
            "schema_version":"0.1.0","status":"VERIFIED","review_id":"REV-CLAIM",
            "reviewer_identity":"claimed-auditor-fixture","verdict":"VERIFIED_MATCH",
            "target_native_identity_ref":native["native_identity_ref"],
            "target_identity_key_sha256":native["native_identity_ref"].split(":")[-1],
            "target_source_binding":native["source_binding"],
            "review_source_binding":{"repository":"fixture/repo","ref":"refs/heads/test","commit_sha":"a"*40,"path":"audit/NCVES-AUDIT-TEST.md","blob_sha":"d"*40},
            "evidence_sha256":"e"*64,"report_blob_sha":"d"*40,
            "decision_scope":"NATIVE_IDENTITY_EQUIVALENCE","trust_binding_ref":"CLAIMED-TRUST",
            "auto_promoted":False
        }
        self.assertEqual(bundle["records"]["events"][0]["actor_role"], "AUDITOR")
        errors = validate_bundle(bundle)
        self.assertTrue(any(e.startswith("VERIFIED_MATCH_REVIEW_VERIFIER_UNAVAILABLE") for e in errors))

if __name__=="__main__": unittest.main()
