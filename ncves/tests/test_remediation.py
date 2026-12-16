from __future__ import annotations
import copy
import hashlib
import io
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch
from pathlib import Path
from ncves.engine.integrity import verify_artifact_bytes, GitHubArtifactBytesResolver
from ncves.engine.registry import load_json, validate_registry
from ncves.engine.test_gate import main as gate_main

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "fixtures" / "valid" / "registry.json"


class FakeSuite:
    def __init__(self, count): self.count = count
    def countTestCases(self): return self.count


class FakeLoader:
    def __init__(self, count): self.count = count
    def discover(self, *args, **kwargs): return FakeSuite(self.count)


class FakeResult:
    def __init__(self, *, tests_run=1, skipped=(), expected=(), unexpected=(), failures=(), errors=(), successful=True):
        self.testsRun = tests_run
        self.skipped = list(skipped)
        self.expectedFailures = list(expected)
        self.unexpectedSuccesses = list(unexpected)
        self.failures = list(failures)
        self.errors = list(errors)
        self._successful = successful
    def wasSuccessful(self): return self._successful


class FakeRunner:
    def __init__(self, result, *, emit=True, exception=None, **kwargs):
        self.result, self.emit, self.exception = result, emit, exception
        self.stream = kwargs["stream"]
    def run(self, suite):
        if self.exception: raise self.exception
        if self.emit: self.stream.write("Ran synthetic tests\\nOK\\n")
        return self.result


class RemediationVerificationTests(unittest.TestCase):
    def setUp(self): self.registry = load_json(FIXTURE)

    def _current_evidence(self, candidate):
        candidate["records"]["evidence"][0].update(
            maturity_status="SUPPORTED_BY_EVIDENCE", execution_status="PASS", freshness_status="CURRENT"
        )

    def test_reference_resolver_rejects_dangling_history_evidence(self):
        candidate=copy.deepcopy(self.registry)
        candidate["records"]["sources"][0]["history"][0]["evidence_refs"]=["EVD-MISSING-001"]
        self.assertTrue(any("DANGLING_REFERENCE" in e and "history.evidence_refs" in e for e in validate_registry(candidate)))

    def test_reference_resolver_rejects_wrong_type_predecessor(self):
        candidate=copy.deepcopy(self.registry)
        candidate["records"]["requirements"][0]["revision_lineage"]=[{
            "revision":{"kind":"SYNTHETIC","value":"synthetic-next"},"change_class":"MODIFIED",
            "predecessor_ids":["EVD-SYNTHETIC-001"]}]
        self.assertTrue(any("REFERENCE_TYPE_MISMATCH" in e and "predecessor_ids" in e for e in validate_registry(candidate)))

    def test_reference_resolver_rejects_superseded_source_for_active_requirement(self):
        candidate=copy.deepcopy(self.registry)
        candidate["records"]["sources"][0]["source_status"]="SUPERSEDED"
        self.assertTrue(any("INVALID_REFERENCE_TARGET" in e for e in validate_registry(candidate)))

    def test_reference_resolver_checks_source_supersession_and_dependency_evidence(self):
        candidate=copy.deepcopy(self.registry)
        candidate["records"]["sources"][0]["supersession_links"]=["SRC-MISSING-001"]
        candidate["records"]["dependencies"][0]["evidence_refs"]=["EVD-MISSING-002"]
        errors=validate_registry(candidate)
        self.assertTrue(any("supersession_links" in e and "DANGLING_REFERENCE" in e for e in errors))
        self.assertTrue(any("DANGLING_REFERENCE" in e and "evidence_refs" in e for e in errors))

    def test_reference_resolver_checks_finding_test_audit_and_decision_links(self):
        candidate=copy.deepcopy(self.registry)
        candidate["records"]["findings"][0]["evidence_refs"]=["EVD-MISSING-003"]
        candidate["records"]["tests"][0]["evidence_refs"]=["EVD-MISSING-004"]
        candidate["records"]["audits"][0]["evidence_refs"]=["EVD-MISSING-005"]
        candidate["records"]["decisions"][0]["subject_refs"]=["REQ-MISSING-006"]
        errors=validate_registry(candidate)
        self.assertGreaterEqual(sum("DANGLING_REFERENCE" in e for e in errors),4)

    def test_authority_promotion_requires_authenticated_identity(self):
        candidate=copy.deepcopy(self.registry); self._current_evidence(candidate)
        req=candidate["records"]["requirements"][0]; req["maturity_status"]="VERIFIED"
        req["history"].append({"event_id":"EVT-VERIFIED-001","event_type":"VERIFIED","actor":"VERIFICATION",
            "timestamp":"2026-12-16T00:01:00Z","evidence_refs":["EVD-SYNTHETIC-001"],"previous_event_hash":None})
        self.assertTrue(any("VERIFICATION_AUTHORITY_UNVERIFIED" in e for e in validate_registry(candidate)))

    def test_forged_auditor_role_is_not_authenticated_by_label(self):
        candidate=copy.deepcopy(self.registry); self._current_evidence(candidate)
        audit=candidate["records"]["audits"][0]; audit["maturity_status"]="INDEPENDENTLY_VERIFIED"
        audit["history"].append({"event_id":"EVT-AUDIT-001","event_type":"INDEPENDENTLY_VERIFIED","actor":"AUDITOR",
            "timestamp":"2026-12-16T00:01:00Z","evidence_refs":["EVD-SYNTHETIC-001"],"previous_event_hash":None})
        self.assertTrue(any("AUDITOR_AUTHORITY_UNVERIFIED" in e for e in validate_registry(candidate)))

    def test_forged_owner_identity_is_rejected(self):
        candidate=copy.deepcopy(self.registry); self._current_evidence(candidate)
        candidate["records"]["evidence"][0]["commit_bindings"]=[{"repository":"owner/repo","commit_sha":"a"*40}]
        req=candidate["records"]["requirements"][0]; req["maturity_status"]="OWNER_APPROVED"
        req["history"].append({"event_id":"EVT-OWNER-001","event_type":"OWNER_APPROVED","actor":"OWNER",
            "timestamp":"2026-12-16T00:01:00Z","evidence_refs":["EVD-SYNTHETIC-001"],"previous_event_hash":None,
            "actor_identity":{"provider":"GITHUB_ACTIONS","repository":"owner/repo","run_id":7,"run_attempt":1,
            "actor_login":"forged","actor_id":"999","head_sha":"a"*40,"workflow_path":".github/workflows/ncves-bootstrap.yml","event_name":"push"}})
        resolver=lambda actor, identity, record, event: False
        self.assertTrue(any("OWNER_AUTHORITY_UNVERIFIED" in e for e in validate_registry(candidate,authority_resolver=resolver)))

    def test_valid_owner_identity_is_accepted_by_authority_resolver(self):
        candidate=copy.deepcopy(self.registry); self._current_evidence(candidate)
        candidate["records"]["evidence"][0]["commit_bindings"]=[{"repository":"owner/repo","commit_sha":"a"*40}]
        req=candidate["records"]["requirements"][0]; req["maturity_status"]="OWNER_APPROVED"
        req["history"].append({"event_id":"EVT-OWNER-002","event_type":"OWNER_APPROVED","actor":"OWNER",
            "timestamp":"2026-12-16T00:01:00Z","evidence_refs":["EVD-SYNTHETIC-001"],"previous_event_hash":None,
            "actor_identity":{"provider":"GITHUB_ACTIONS","repository":"owner/repo","run_id":7,"run_attempt":1,
            "actor_login":"repo-owner","actor_id":"100","head_sha":"a"*40,"workflow_path":".github/workflows/ncves-bootstrap.yml","event_name":"push"}})
        resolver=lambda actor, identity, record, event: actor=="OWNER" and identity["actor_id"]=="100"
        errors=validate_registry(candidate,authority_resolver=resolver)
        self.assertFalse(any("OWNER_AUTHORITY_UNVERIFIED" in e for e in errors))

    def test_artifact_bytes_match_independent_sha256_oracle(self):
        payload=b"NCVES artifact bytes"
        expected=hashlib.sha256(payload).hexdigest()
        result=verify_artifact_bytes(payload,expected,source_revision="rev-A",expected_source_revision="rev-A")
        self.assertEqual(result["status"],"MATCHED_INPUT_DIGEST")
        self.assertEqual(result["actual_sha256"],expected)

    def test_modified_artifact_bytes_are_rejected(self):
        expected=hashlib.sha256(b"original").hexdigest()
        result=verify_artifact_bytes(b"modified",expected)
        self.assertEqual(result["status"],"FAILED")
        self.assertNotEqual(result["actual_sha256"],expected)

    def test_digest_strings_without_artifact_bytes_are_not_verified(self):
        self.assertEqual(verify_artifact_bytes(None,"a"*64)["status"],"NOT_VERIFIED")

    def test_artifact_verification_rejects_source_revision_mismatch(self):
        result=verify_artifact_bytes(b"bytes",hashlib.sha256(b"bytes").hexdigest(),
                                     source_revision="rev-A",expected_source_revision="rev-B")
        self.assertEqual(result["status"],"NOT_VERIFIED")
        self.assertEqual(result["reason"],"SOURCE_REVISION_MISMATCH")

    def test_artifact_verification_rejects_invalid_expected_digest(self):
        self.assertEqual(verify_artifact_bytes(b"bytes","not-a-digest")["status"],"NOT_VERIFIED")

    def test_cycle_justification_requires_structured_evidence(self):
        candidate=copy.deepcopy(self.registry); first=candidate["records"]["dependencies"][0]
        first["cycle_policy"]="JUSTIFICATION_REQUIRED"
        reverse=copy.deepcopy(first); reverse.update(id="DEP-SYNTHETIC-002",source_node="REQ-SYNTHETIC-002",
            target_node="REQ-SYNTHETIC-001",cycle_justification="xxxxxxxxxxxx meaningless filler")
        candidate["records"]["dependencies"].append(reverse)
        self.assertTrue(any("UNJUSTIFIED_CYCLE" in e for e in validate_registry(candidate)))

    def test_independent_oracle_rejects_dangling_and_wrong_typed_lineage(self):
        candidate=copy.deepcopy(self.registry)
        candidate["records"]["sources"][0]["history"][0]["evidence_refs"]=["EVD-ABSENT-001"]
        candidate["records"]["requirements"][0]["revision_lineage"]=[{
            "revision":{"kind":"SYNTHETIC","value":"synthetic-r2"},"change_class":"MODIFIED",
            "predecessor_ids":["EVD-SYNTHETIC-001"]}]
        groups={"sources":"SOURCE","requirements":"REQUIREMENT","dependencies":"DEPENDENCY",
                "findings":"FINDING","tests":"TEST_SPEC","evidence":"EVIDENCE","audits":"AUDIT","decisions":"DECISION"}
        objects={item["id"]:kind for group,kind in groups.items() for item in candidate["records"][group]}
        oracle=[]
        for ref in candidate["records"]["sources"][0]["history"][0]["evidence_refs"]:
            if objects.get(ref)!="EVIDENCE": oracle.append(("EVIDENCE",ref))
        for ref in candidate["records"]["requirements"][0]["revision_lineage"][0]["predecessor_ids"]:
            if objects.get(ref)!="REQUIREMENT": oracle.append(("REQUIREMENT",ref))
        self.assertEqual(set(oracle),{("EVIDENCE","EVD-ABSENT-001"),("REQUIREMENT","EVD-SYNTHETIC-001")})
        errors=validate_registry(candidate)
        self.assertTrue(any("DANGLING_REFERENCE" in e for e in errors))
        self.assertTrue(any("REFERENCE_TYPE_MISMATCH" in e for e in errors))

    def _run_gate(self,result,*,discovered=1,emit=True,exception=None):
        output,errors=io.StringIO(),io.StringIO()
        with patch("ncves.engine.test_gate.unittest.TestLoader",lambda:FakeLoader(discovered)), patch(
            "ncves.engine.test_gate.unittest.TextTestRunner",
            lambda **kw:FakeRunner(result,emit=emit,exception=exception,**kw)), redirect_stdout(output), redirect_stderr(errors):
            code=gate_main()
        return code,output.getvalue(),errors.getvalue()

    def test_gate_main_rejects_empty_suite(self):
        output,errors=io.StringIO(),io.StringIO()
        with patch("ncves.engine.test_gate.unittest.TestLoader",lambda:FakeLoader(0)),redirect_stdout(output),redirect_stderr(errors):
            code=gate_main()
        self.assertEqual(code,2); self.assertIn("empty",errors.getvalue())

    def test_gate_main_rejects_skipped_tests(self):
        code,_,errors=self._run_gate(FakeResult(skipped=[("case","reason")]))
        self.assertEqual(code,1); self.assertIn("skipped=1",errors)

    def test_gate_main_rejects_expected_failures_and_unexpected_successes(self):
        for result in (FakeResult(expected=[("case","reason")]),FakeResult(unexpected=[("case","reason")])):
            self.assertEqual(self._run_gate(result)[0],1)

    def test_gate_main_rejects_discovered_executed_mismatch_and_malformed_result(self):
        self.assertEqual(self._run_gate(FakeResult(tests_run=0),discovered=1)[0],1)
        code,_,errors=self._run_gate(object())
        self.assertEqual(code,2); self.assertIn("malformed",errors)

    def test_gate_main_rejects_missing_output_and_interrupted_execution(self):
        code,_,errors=self._run_gate(FakeResult(),emit=False)
        self.assertEqual(code,2); self.assertIn("missing test output",errors)
        code,_,errors=self._run_gate(FakeResult(),exception=KeyboardInterrupt())
        self.assertEqual(code,130); self.assertIn("interrupted",errors)

    def test_gate_main_rejects_runner_failures_and_runner_exceptions(self):
        self.assertEqual(self._run_gate(FakeResult(successful=False,failures=[("case","failure")]))[0],1)
        code,_,errors=self._run_gate(FakeResult(),exception=RuntimeError("runner failed"))
        self.assertEqual(code,2); self.assertIn("runner failed",errors)

    def test_traceability_ids_and_audited_mappings_are_consistent(self):
        import re
        trace=(ROOT/"architecture"/"NCVES_DELIVERABLE_TRACEABILITY_v0.1.md").read_text(encoding="utf-8")
        mandate=(ROOT/"NCVES_Architecture_Mandate_v2.2.md").read_text(encoding="utf-8")
        mandate_map={}
        for line in mandate.splitlines():
            match=re.match(r"^(NCVES-[0-9]{3}) — (.+)$",line.strip())
            if match: mandate_map[match.group(1)]=match.group(2)
        trace_map={}
        for line in trace.splitlines():
            if line.startswith("| NCVES-"):
                parts=[part.strip() for part in line.split("|")]
                trace_map[parts[1]]=parts[2]
        self.assertEqual(set(mandate_map),{f"NCVES-{i:03d}" for i in range(1,21)})
        self.assertEqual(trace_map,mandate_map)

 
    def test_source_adapter_returns_exact_commit_and_blob_identity(self):
        import base64
        from ncves.engine.sources import GitHubReadOnlySourceAdapter
        class FakeAdapter(GitHubReadOnlySourceAdapter):
            def _get_json(self,path):
                self.requested=path
                return {"type":"file","path":"contracts/canonical/sample.md","encoding":"base64",
                        "sha":"b"*40,"content":base64.b64encode(b"canonical bytes").decode()}
        result=FakeAdapter("owner/Documents","read-token").read_source("contracts/canonical/sample.md","a"*40)
        self.assertEqual(result["commit_sha"],"a"*40)
        self.assertEqual(result["blob_sha"],"b"*40)
        self.assertEqual(result["content_bytes"],b"canonical bytes")

    def test_source_adapter_rejects_non_commit_refs_and_path_traversal(self):
        from ncves.engine.sources import GitHubReadOnlySourceAdapter
        adapter=GitHubReadOnlySourceAdapter("owner/repo","read-token")
        with self.assertRaises(ValueError): adapter.read_source("file.md","main")
        with self.assertRaises(ValueError): adapter.read_source("../secret.md","a"*40)

    def test_source_adapter_rejects_non_file_or_mismatched_response(self):
        from ncves.engine.sources import GitHubReadOnlySourceAdapter
        class FakeAdapter(GitHubReadOnlySourceAdapter):
            def _get_json(self,path): return {"type":"dir","path":"other","encoding":"none"}
        with self.assertRaises(ValueError): FakeAdapter("owner/repo","token").read_source("file.md","a"*40)

    def test_freshness_recomputation_marks_revision_and_blob_changes_stale(self):
        from ncves.engine.freshness import compute_evidence_freshness
        candidate=copy.deepcopy(self.registry)
        candidate["records"]["sources"][0]["source_revision"]={"kind":"SYNTHETIC","value":"synthetic-new-revision"}
        self.assertEqual(compute_evidence_freshness(candidate)["EVD-SYNTHETIC-001"],"STALE")

    def test_freshness_recomputation_invalidates_missing_or_superseded_source(self):
        from ncves.engine.freshness import compute_evidence_freshness
        candidate=copy.deepcopy(self.registry)
        candidate["records"]["sources"][0]["source_status"]="SUPERSEDED"
        self.assertEqual(compute_evidence_freshness(candidate)["EVD-SYNTHETIC-001"],"INVALIDATED")

    def test_freshness_recomputation_preserves_unaffected_evidence(self):
        from ncves.engine.freshness import compute_evidence_freshness, apply_evidence_freshness
        candidate=copy.deepcopy(self.registry)
        statuses=compute_evidence_freshness(candidate)
        self.assertEqual(statuses["EVD-SYNTHETIC-001"],"CURRENT")
        updated=apply_evidence_freshness(candidate)
        self.assertEqual(updated["records"]["evidence"][0]["freshness_status"],"CURRENT")
        self.assertEqual(candidate["records"]["evidence"][0]["freshness_status"],"UNBOUND")

    def test_freshness_without_source_bindings_is_unbound(self):
        from ncves.engine.freshness import compute_evidence_freshness
        candidate=copy.deepcopy(self.registry)
        candidate["records"]["evidence"][0]["source_bindings"]=[]
        self.assertEqual(compute_evidence_freshness(candidate)["EVD-SYNTHETIC-001"],"UNBOUND")


    def test_github_artifact_resolver_binds_run_sha_and_archive_digest(self):
        import hashlib
        from ncves.engine.integrity import GitHubArtifactBytesResolver
        archive=b"verified GitHub artifact archive"
        digest=hashlib.sha256(archive).hexdigest()
        class FakeResolver(GitHubArtifactBytesResolver):
            def _get_json(self,path):
                if path.endswith("/actions/runs/77"):
                    return {"id":77,"run_attempt":1,"repository":{"full_name":"owner/repo"},
                            "head_sha":"a"*40,"status":"completed","conclusion":"success","name":"NCVES Bootstrap Verification (Research)", "workflow_id":456638143,"path":".github/workflows/ncves-bootstrap.yml"}
                return {"artifacts":[{"id":9,"name":"bundle.zip","digest":"sha256:"+digest,
                    "expired":False,"size_in_bytes":len(archive),"archive_download_url":"https://api.github.com/archive"}]}
            def _get_bytes(self,url): return archive
        result=FakeResolver("owner/repo","read-token").verify(77,1,"bundle.zip","a"*40,"NCVES Bootstrap Verification (Research)")
        self.assertEqual(result["status"],"VERIFIED")
        self.assertEqual(result["actual_sha256"],digest)

    def test_github_artifact_resolver_rejects_wrong_source_sha(self):
        from ncves.engine.integrity import GitHubArtifactBytesResolver
        class FakeResolver(GitHubArtifactBytesResolver):
            def _get_json(self,path):
                return {"id":77,"run_attempt":1,"repository":{"full_name":"owner/repo"},
                        "head_sha":"b"*40,"status":"completed","conclusion":"success","name":"NCVES Bootstrap Verification (Research)", "workflow_id":456638143,"path":".github/workflows/ncves-bootstrap.yml"}
        result=FakeResolver("owner/repo","read-token").verify(77,1,"bundle.zip","a"*40,"NCVES Bootstrap Verification (Research)")
        self.assertEqual(result["status"],"NOT_VERIFIED")
        self.assertEqual(result["reason"],"RUN_IDENTITY_OR_SOURCE_REVISION_MISMATCH")

    def test_replayed_authority_run_is_rejected(self):
        candidate=copy.deepcopy(self.registry); self._current_evidence(candidate)
        evidence=candidate["records"]["evidence"][0]
        evidence["commit_bindings"]=[{"repository":"owner/repo","commit_sha":"a"*40}]
        identity={"provider":"GITHUB_ACTIONS","repository":"owner/repo","run_id":77,"run_attempt":1,
            "actor_login":"repo-owner","actor_id":"100","head_sha":"a"*40,
            "workflow_path":".github/workflows/ncves-bootstrap.yml","event_name":"push"}
        req=candidate["records"]["requirements"][0]
        for n in (1,2):
            req["history"].append({"event_id":f"EVT-OWNER-{n}","event_type":"OWNER_APPROVED","actor":"OWNER",
                "timestamp":f"2026-12-16T00:0{n}:00Z","evidence_refs":["EVD-SYNTHETIC-001"],
                "previous_event_hash":None,"actor_identity":identity})
        req["maturity_status"]="OWNER_APPROVED"
        errors=validate_registry(candidate,authority_resolver=lambda *args: True)
        self.assertTrue(any("AUTHORITY_EVENT_REPLAY" in e for e in errors))

 
    def test_eax_archive_adapter_verifies_exact_record_schema_and_chain(self):
        import json
        from ncves.engine.eax_archive import EAXArchiveAdapter
        record={"protocol_version":"0.1.0","record_id":"rec-test-0001","conversation_id":"conv-test",
                "sequence":1,"previous_record_id":None,"previous_record_blob_sha":None}
        schema={"type":"object","required":["protocol_version","record_id","conversation_id","sequence",
                "previous_record_id","previous_record_blob_sha"],"properties":{
                "protocol_version":{"type":"string"},"record_id":{"type":"string"},"conversation_id":{"type":"string"},
                "sequence":{"type":"integer"},"previous_record_id":{"type":["string","null"]},
                "previous_record_blob_sha":{"type":["string","null"]}}}
        class FakeSource:
            repository="owner/repo"
            def _get_json(self,path): return {"object":{"sha":"a"*40}}
            def read_source(self,path,sha):
                if path=="conversation-archive/protocol/conversation-record.schema.json": return {"blob_sha":"b"*40,"content_bytes":json.dumps(schema).encode()}
                return {"blob_sha":"c"*40,"content_bytes":json.dumps(record).encode()}
        binding={"repository":"owner/repo","branch":"conversation-archive/bootstrap","path":"conversation-archive/messages/conv-test/000000000001-rec-test-0001.json",
                 "record_id":"rec-test-0001","blob_sha":"c"*40,"schema_path":"conversation-archive/protocol/conversation-record.schema.json",
                 "schema_blob_sha":"b"*40,"sequence":1,"conversation_id":"conv-test",
                 "previous_record_id":None,"previous_record_blob_sha":None}
        result=EAXArchiveAdapter(FakeSource()).verify_binding(binding)
        self.assertEqual(result["status"],"VERIFIED")
        self.assertEqual(result["record_blob_sha"],"c"*40)

    def test_eax_archive_adapter_rejects_record_blob_or_chain_mismatch(self):
        from ncves.engine.eax_archive import EAXArchiveAdapter
        class FakeSource:
            repository="owner/repo"
            def _get_json(self,path): return {"object":{"sha":"a"*40}}
            def read_source(self,path,sha):
                if path.endswith("conversation-record.schema.json"):
                    return {"blob_sha":"b"*40,"content_bytes":b'{"type":"object"}'}
                return {"blob_sha":"c"*40,"content_bytes":b'{"record_id":"wrong"}'}
        binding={"repository":"owner/repo","branch":"conversation-archive/bootstrap","path":"conversation-archive/messages/conv-test/000000000001-rec-test-0001.json",
                 "record_id":"rec-test-0001","blob_sha":"x"*40,"schema_path":"conversation-archive/protocol/conversation-record.schema.json",
                 "schema_blob_sha":"b"*40,"sequence":1,"conversation_id":"conv-test",
                 "previous_record_id":None,"previous_record_blob_sha":None}
        result=EAXArchiveAdapter(FakeSource()).verify_binding(binding)
        self.assertEqual(result["status"],"NOT_VERIFIED")
        self.assertEqual(result["reason"],"EAX_RECORD_BLOB_MISMATCH")


    def test_registry_rejects_eax_archive_binding_without_readback_resolver(self):
        candidate=copy.deepcopy(self.registry)
        candidate["records"]["evidence"][0]["archive_bindings"]=[{
            "repository":"owner/repo","branch":"conversation-archive/bootstrap",
            "path":"conversation-archive/messages/conv-test/000000000001-rec-test-0001.json",
            "record_id":"rec-test-0001","blob_sha":"a"*40,
            "schema_path":"conversation-archive/protocol/conversation-record.schema.json","schema_blob_sha":"b"*40,
            "sequence":1,"conversation_id":"conv-test","previous_record_id":None,"previous_record_blob_sha":None}]
        self.assertTrue(any("EAX_ARCHIVE_UNVERIFIED" in e for e in validate_registry(candidate)))


    def test_eax_archive_adapter_reads_back_predecessor_blob(self):
        import json
        from ncves.engine.eax_archive import EAXArchiveAdapter
        schema={"type":"object","required":["record_id","conversation_id","sequence","previous_record_id","previous_record_blob_sha"],
                "properties":{"record_id":{"type":"string"},"conversation_id":{"type":"string"},"sequence":{"type":"integer"},
                "previous_record_id":{"type":["string","null"]},"previous_record_blob_sha":{"type":["string","null"]}}}
        previous={"record_id":"rec-prev","conversation_id":"conv-test","sequence":1,
                  "previous_record_id":None,"previous_record_blob_sha":None}
        current={"record_id":"rec-current","conversation_id":"conv-test","sequence":2,
                 "previous_record_id":"rec-prev","previous_record_blob_sha":"c"*40}
        class FakeSource:
            repository="owner/repo"
            def _get_json(self,path): return {"object":{"sha":"a"*40}}
            def read_source(self,path,sha):
                if path.endswith("conversation-record.schema.json"):
                    return {"blob_sha":"b"*40,"content_bytes":json.dumps(schema).encode()}
                if path.endswith("000000000001-rec-prev.json"):
                    return {"blob_sha":"c"*40,"content_bytes":json.dumps(previous).encode()}
                return {"blob_sha":"d"*40,"content_bytes":json.dumps(current).encode()}
        binding={"repository":"owner/repo","branch":"conversation-archive/bootstrap",
            "path":"conversation-archive/messages/conv-test/000000000002-rec-current.json",
            "record_id":"rec-current","blob_sha":"d"*40,"schema_path":"conversation-archive/protocol/conversation-record.schema.json",
            "schema_blob_sha":"b"*40,"sequence":2,"conversation_id":"conv-test",
            "previous_record_id":"rec-prev","previous_record_blob_sha":"c"*40}
        self.assertEqual(EAXArchiveAdapter(FakeSource()).verify_binding(binding)["status"],"VERIFIED")


    def test_gate_main_rejects_runner_system_exit_as_invalid_exit(self):
        code,_,errors=self._run_gate(FakeResult(),exception=SystemExit(17))
        self.assertEqual(code,2)
        self.assertIn("SystemExit(17)",errors)


    def test_github_artifact_resolver_rejects_workflow_identity_mismatch(self):
        from ncves.engine.integrity import GitHubArtifactBytesResolver
        class FakeResolver(GitHubArtifactBytesResolver):
            def _get_json(self,path):
                return {"id":77,"run_attempt":1,"repository":{"full_name":"owner/repo"},
                        "head_sha":"a"*40,"status":"completed","conclusion":"success",
                        "name":"Different Workflow","workflow_id":99,"path":".github/workflows/other.yml"}
        result=FakeResolver("owner/repo","read-token").verify(
            77,1,"bundle.zip","a"*40,"NCVES Bootstrap Verification (Research)")
        self.assertEqual(result["status"],"NOT_VERIFIED")



    def test_github_authority_resolver_accepts_authenticated_repository_owner(self):
        from ncves.engine.authority import GitHubActionsAuthorityResolver
        class FakeResolver(GitHubActionsAuthorityResolver):
            def _get(self,path):
                if path.endswith("/actions/runs/99"):
                    return {"id":99,"run_attempt":1,"repository":{"full_name":"owner/repo"},
                        "actor":{"login":"repo-owner","id":100},"head_sha":"a"*40,
                        "path":".github/workflows/ncves-bootstrap.yml@refs/heads/feature/test","event":"push"}
                return {"owner":{"id":100}}
        identity={"provider":"GITHUB_ACTIONS","repository":"owner/repo","run_id":99,"run_attempt":1,
            "actor_login":"repo-owner","actor_id":"100","head_sha":"a"*40,
            "workflow_path":".github/workflows/ncves-bootstrap.yml","event_name":"push"}
        self.assertTrue(FakeResolver("owner/repo","token")("OWNER",identity,{},{}))

    def test_github_authority_resolver_rejects_forged_owner_identity(self):
        from ncves.engine.authority import GitHubActionsAuthorityResolver
        class FakeResolver(GitHubActionsAuthorityResolver):
            def _get(self,path):
                if path.endswith("/actions/runs/99"):
                    return {"id":99,"run_attempt":1,"repository":{"full_name":"owner/repo"},
                        "actor":{"login":"repo-owner","id":100},"head_sha":"a"*40,
                        "path":".github/workflows/ncves-bootstrap.yml@refs/heads/feature/test","event":"push"}
                return {"owner":{"id":100}}
        identity={"provider":"GITHUB_ACTIONS","repository":"owner/repo","run_id":99,"run_attempt":1,
            "actor_login":"repo-owner","actor_id":"999","head_sha":"a"*40,
            "workflow_path":".github/workflows/ncves-bootstrap.yml","event_name":"push"}
        self.assertFalse(FakeResolver("owner/repo","token")("OWNER",identity,{},{}))

    def test_github_authority_resolver_accepts_authenticated_engineering_push(self):
        from ncves.engine.authority import GitHubActionsAuthorityResolver
        class FakeResolver(GitHubActionsAuthorityResolver):
            def _get(self,path):
                return {"id":100,"run_attempt":1,"repository":{"full_name":"owner/repo"},
                    "actor":{"login":"engineer","id":200},"head_sha":"a"*40,
                    "head_branch":"feature/ncves-bootstrap-audit-remediation",
                    "path":".github/workflows/ncves-bootstrap.yml@refs/heads/feature/test","event":"push"}
        identity={"provider":"GITHUB_ACTIONS","repository":"owner/repo","run_id":100,"run_attempt":1,
            "actor_login":"engineer","actor_id":"200","head_sha":"a"*40,
            "workflow_path":".github/workflows/ncves-bootstrap.yml","event_name":"push"}
        self.assertTrue(FakeResolver("owner/repo","token")("ENGINEERING",identity,{},{}))

    def test_github_authority_resolver_keeps_auditor_role_blocked_without_mapping(self):
        from ncves.engine.authority import GitHubActionsAuthorityResolver
        resolver=GitHubActionsAuthorityResolver("owner/repo","token")
        self.assertFalse(resolver("AUDITOR",{"provider":"GITHUB_ACTIONS"}, {}, {}))

    def test_github_artifact_resolver_rejects_missing_artifact(self):
        from ncves.engine.integrity import GitHubArtifactBytesResolver
        class FakeResolver(GitHubArtifactBytesResolver):
            def _get_json(self,path):
                if path.endswith("/actions/runs/77"):
                    return {"id":77,"run_attempt":1,"repository":{"full_name":"owner/repo"},
                        "head_sha":"a"*40,"status":"completed","conclusion":"success",
                        "name":"NCVES Bootstrap Verification (Research)","workflow_id":456638143,
                        "path":".github/workflows/ncves-bootstrap.yml"}
                return {"artifacts":[]}
        result=FakeResolver("owner/repo","token").verify(77,1,"bundle.zip","a"*40,"NCVES Bootstrap Verification (Research)")
        self.assertEqual(result["status"],"NOT_VERIFIED")
        self.assertEqual(result["reason"],"ARTIFACT_MISSING_OR_AMBIGUOUS")

    def test_github_artifact_resolver_rejects_expired_artifact(self):
        from ncves.engine.integrity import GitHubArtifactBytesResolver
        class FakeResolver(GitHubArtifactBytesResolver):
            def _get_json(self,path):
                if path.endswith("/actions/runs/77"):
                    return {"id":77,"run_attempt":1,"repository":{"full_name":"owner/repo"},
                        "head_sha":"a"*40,"status":"completed","conclusion":"success",
                        "name":"NCVES Bootstrap Verification (Research)","workflow_id":456638143,
                        "path":".github/workflows/ncves-bootstrap.yml"}
                return {"artifacts":[{"id":9,"name":"bundle.zip","digest":"sha256:"+"a"*64,
                    "expired":True,"size_in_bytes":3,"archive_download_url":"https://api.github.com/archive"}]}
        result=FakeResolver("owner/repo","token").verify(77,1,"bundle.zip","a"*40,"NCVES Bootstrap Verification (Research)")
        self.assertEqual(result["status"],"NOT_VERIFIED")
        self.assertEqual(result["reason"],"ARTIFACT_EXPIRED_OR_TRUSTED_DIGEST_UNAVAILABLE")

    def test_github_artifact_resolver_rejects_downloaded_byte_digest_mismatch(self):
        from ncves.engine.integrity import GitHubArtifactBytesResolver
        class FakeResolver(GitHubArtifactBytesResolver):
            def _get_json(self,path):
                if path.endswith("/actions/runs/77"):
                    return {"id":77,"run_attempt":1,"repository":{"full_name":"owner/repo"},
                        "head_sha":"a"*40,"status":"completed","conclusion":"success",
                        "name":"NCVES Bootstrap Verification (Research)","workflow_id":456638143,
                        "path":".github/workflows/ncves-bootstrap.yml"}
                return {"artifacts":[{"id":9,"name":"bundle.zip","digest":"sha256:"+"a"*64,
                    "expired":False,"size_in_bytes":4,"archive_download_url":"https://api.github.com/archive"}]}
            def _get_bytes(self,url): return b"data"
        result=FakeResolver("owner/repo","token").verify(77,1,"bundle.zip","a"*40,"NCVES Bootstrap Verification (Research)")
        self.assertEqual(result["status"],"FAILED")
        self.assertEqual(result["reason"],"DOWNLOADED_ARCHIVE_BYTES_MISMATCH")

    def test_authority_promotion_rejects_stale_evidence(self):
        candidate=copy.deepcopy(self.registry)
        evidence=candidate["records"]["evidence"][0]
        evidence.update(freshness_status="STALE",execution_status="PASS")
        req=candidate["records"]["requirements"][0]
        req["maturity_status"]="VERIFIED"
        req["history"].append({"event_id":"EVT-STALE-001","event_type":"VERIFIED","actor":"VERIFICATION",
            "timestamp":"2026-12-16T00:01:00Z","evidence_refs":["EVD-SYNTHETIC-001"],"previous_event_hash":None})
        errors=validate_registry(candidate)
        self.assertTrue(any("INVALID_AUTHORITY_EVIDENCE" in e for e in errors))


    def test_artifact_download_redirect_strips_github_token_cross_host(self):
        import urllib.request
        from ncves.engine.integrity import _GitHubSafeRedirectHandler
        request=urllib.request.Request("https://api.github.com/archive",headers={"Authorization":"Bearer secret"})
        redirected=_GitHubSafeRedirectHandler().redirect_request(
            request,None,302,"Found",{},"https://objects.githubusercontent.com/archive")
        self.assertIsNotNone(redirected)
        self.assertFalse(redirected.has_header("Authorization"))

    def test_artifact_download_redirect_preserves_same_host_authentication(self):
        import urllib.request
        from ncves.engine.integrity import _GitHubSafeRedirectHandler
        request=urllib.request.Request("https://api.github.com/archive",headers={"Authorization":"Bearer secret"})
        redirected=_GitHubSafeRedirectHandler().redirect_request(
            request,None,302,"Found",{},"https://api.github.com/archive/redirected")
        self.assertTrue(redirected.has_header("Authorization"))


    def test_github_artifact_resolver_verifies_previous_completed_run(self):
        import hashlib
        from ncves.engine.integrity import GitHubArtifactBytesResolver
        archive=b"previous completed GitHub Actions artifact"
        digest=hashlib.sha256(archive).hexdigest()
        current={"id":100,"run_number":85,"created_at":"2026-12-16T21:49:00Z",
                 "repository":{"full_name":"owner/repo"},"head_branch":"feature/ncves",
                 "name":"NCVES Bootstrap Verification (Research)","workflow_id":456,
                 "status":"in_progress"}
        previous={"id":99,"run_number":84,"created_at":"2026-12-16T21:46:46Z","run_attempt":1,
                  "repository":{"full_name":"owner/repo"},"head_branch":"feature/ncves",
                  "name":"NCVES Bootstrap Verification (Research)","workflow_id":456,
                  "status":"completed","conclusion":"success","head_sha":"a"*40}
        other_branch={**previous,"id":98,"run_number":100,"head_branch":"main","head_sha":"b"*40}
        other_workflow={**previous,"id":97,"run_number":101,"workflow_id":999,"head_sha":"c"*40}
        future_run={**previous,"id":96,"run_number":86,"created_at":"2026-12-16T21:50:00Z","head_sha":"d"*40}
        class FakeResolver(GitHubArtifactBytesResolver):
            def _get_json(self,path):
                if path.endswith("/actions/runs/100"): return current
                if "/actions/workflows/456/runs?" in path:
                    return {"workflow_runs":[current,other_branch,other_workflow,future_run,previous]}
                if path.endswith("/actions/runs/99"):
                    return {"id":99,"run_attempt":1,"repository":{"full_name":"owner/repo"},
                            "head_sha":"a"*40,"status":"completed","conclusion":"success",
                            "name":"NCVES Bootstrap Verification (Research)","workflow_id":456,
                            "path":".github/workflows/ncves-bootstrap.yml"}
                if path.endswith("/actions/runs/99/artifacts?per_page=100"):
                    return {"artifacts":[{"id":7,"name":"ncves-bootstrap-evidence","digest":"sha256:"+digest,
                        "expired":False,"size_in_bytes":len(archive),
                        "archive_download_url":"https://api.github.com/archive"}]}
                raise AssertionError(path)
            def _get_bytes(self,url): return archive
        result=FakeResolver("owner/repo","read-token").verify_previous_completed_run(
            100,"feature/ncves","ncves-bootstrap-evidence","NCVES Bootstrap Verification (Research)")
        self.assertEqual(result["status"],"VERIFIED")
        self.assertEqual(result["previous_run_id"],99)
        self.assertEqual(result["source_sha"],"a"*40)
        self.assertEqual(result["artifact_id"],7)

if __name__=="__main__": unittest.main()
