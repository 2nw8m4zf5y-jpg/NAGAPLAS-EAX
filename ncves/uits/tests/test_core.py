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
        "snapshots":[{"snapshot_key":"SNAP-FIXTURE","repository":"fixture/repo","ref":"refs/heads/test","commit_sha":commit,"objects":[{"path":"spec/F001.md","blob_sha":blob}]}],
        "native_identities":[native],
        "uits_identities":[{"uits_id":"UITS-TEST-00000001","namespace":"TEST","identity_key_sha256":native_identity_ref(native).split(":")[-1],"created_at":"2026-01-01T00:00:00Z","status":"ACTIVE","allocation_mode":"TEST"}],
        "mappings":[{"mapping_id":"MAP-FIXTURE-001","native_identity_ref":native["native_identity_ref"],"mapping_status":"PROBABLE_MATCH","candidate_uits_identity":"UITS-TEST-00000001","source_bindings":[binding],"evidence_refs":["EVD-FIXTURE-001"],"common_mode_dependencies":[],"review":{"independent_review_ref":None}}],
        "relationships":[{"relationship_id":"REL-FIXTURE-001","type":"DERIVED_FROM","source_ref":native["native_identity_ref"],"target_ref":"uits:UITS-TEST-00000001","authority_class":"UITS_MAPPING_OWNED","source_binding":binding,"review_status":"PENDING"}],
        "revision_bindings":[{"binding_id":"BIND-FIXTURE-001","identity_ref":native["native_identity_ref"],"source_binding":binding,"valid_from":"2026-01-01T00:00:00Z","supersedes_binding_id":None,"status":"CURRENT"}],
        "events":[],
    }
    return {"schema_version":"0.1.0","registry_id":"NAGAPLAS-NCVES-CORE-REGISTRY-001","revision":"0.1.0","status":"TEST_FIXTURE","records":records}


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
        sha_files[path.name]=hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\\0"+data).hexdigest()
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
        self.assertTrue(any(e.startswith("VERIFIED_MATCH_WITHOUT_INDEPENDENT_REVIEW") for e in validate_bundle(b)))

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
            with UITSStore(Path(tmp)/"registry.sqlite") as store:
                store.register_native(key)
                with self.assertRaises(AllocationDisabled): store.allocate(key)

    def test_test_allocator_is_atomic_idempotent_and_persistent(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"registry.sqlite"; key=sample_bundle()["records"]["native_identities"][0]
            with UITSStore(path) as store:
                store.register_native(key)
                first=store.allocate(key,enabled=True)
                second=store.allocate(key,enabled=True)
                self.assertEqual(first,"UITS-TEST-00000001")
                self.assertEqual(first,second)
                self.assertEqual(store.verify_events(),[])
                self.assertEqual(store.counts()["uits_identities"],1)
            with UITSStore(path) as reopened:
                self.assertEqual(reopened.counts()["uits_identities"],1)
                self.assertEqual(reopened.verify_events(),[])

    def test_production_allocator_requires_trusted_owner_verifier(self):
        with tempfile.TemporaryDirectory() as tmp:
            key=sample_bundle()["records"]["native_identities"][0]
            with UITSStore(Path(tmp)/"registry.sqlite") as store:
                store.register_native(key)
                with self.assertRaises(AllocationDisabled):
                    store.allocate(key,namespace="PROD",enabled=True,production_enabled=True,owner_approval_ref="ODR-FAKE")
            with UITSStore(Path(tmp)/"registry2.sqlite",owner_approval_verifier=lambda _: False) as store:
                store.register_native(key)
                with self.assertRaises(AllocationDisabled):
                    store.allocate(key,namespace="PROD",enabled=True,production_enabled=True,owner_approval_ref="ODR-FAKE")


    def test_pinned_documents_registry_snapshot_passes_read_only_pilot(self):
        fixture_root=Path(__file__).parent/"fixtures"/"documents-registry-snapshot-20261222"
        root=fixture_root/"registry"
        manifest=json.loads((fixture_root/"source_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["commit_sha"],"8b8b30d21953ba09507984d77fdb70b690b41a8f")
        for name, binding in manifest["files"].items():
            data=(root/name).read_bytes()
            git_blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\\0"+data).hexdigest()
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
            with UITSStore(Path(tmp)/"registry.sqlite") as store:
                store.append_event("TEST_EVENT","test:one",{"state":"created"},"test")
                with self.assertRaises(Exception):
                    store.db.execute("UPDATE events SET event_json='{}' WHERE sequence=1")
                with self.assertRaises(Exception):
                    store.db.execute("DELETE FROM events WHERE sequence=1")
                self.assertEqual(store.verify_events(),[])


if __name__=="__main__": unittest.main()
