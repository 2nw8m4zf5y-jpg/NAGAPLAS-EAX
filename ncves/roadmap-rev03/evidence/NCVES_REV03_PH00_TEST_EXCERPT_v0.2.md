# PH-00 Regression Assertion Excerpt v0.2

**NON-NORMATIVE VERBATIM TEST EXCERPT / READ-ONLY.**
Source: `ncves/roadmap-rev03/test_remaining_adapters.py`; blob `2815fe87b525db2e38553f70fae1d182ccc2a5d5`; lines 52-84.
The excerpt starts at the fixture execution loop and ends after the PH-00-specific assertions, before the next case branch.

```python
   for path in paths:
    fixture=json.loads(path.read_text());tid=fixture["test_id"];record=records[tid];runner.validate_fixture(record,fixture)
    adapter_evidence_root=Path(directory)/"adapter-evidence"
    observation=observe_remaining(record,fixture,execution_context={"evidence_root":str(adapter_evidence_root),"execution_id":tid})
    if tid=="NCVES-RM-PHASE-00":
     self.assertEqual(observation["scope"],"PH-00_SOURCE_RECOVERY_AND_FAIL_CLOSED_CLOSURE_PROBE")
     self.assertEqual(observation["case_decision"],"PASS")
     self.assertEqual(observation["phase_acceptance"],"BLOCKED")
     self.assertEqual(observation["source_baseline"]["source_record_count"],10)
     self.assertEqual(observation["source_baseline"]["retrieval_verified_count"],10)
     self.assertEqual(observation["evidence_intake"]["lifecycle_records"]["status"],"UNKNOWN / NOT VERIFIED")
     self.assertEqual(observation["drift_report"]["source_set_reconciliation"]["status"],"UNDERSPECIFIED")
     self.assertEqual(observation["phase_gate_closure_attempt"]["actual"]["decision"],"BLOCKED")
     self.assertTrue(observation["phase_gate_closure_attempt"]["assertion_passed"])
     self.assertEqual(observation["evidence_persistence"],"READ_BACK_VERIFIED")
     self.assertEqual(len(observation["output_artifacts"]),5)
     for artifact in observation["output_artifacts"]:
      artifact_path=adapter_evidence_root/artifact["path"]
      self.assertTrue(artifact_path.is_file(),msg=artifact["path"])
      artifact_bytes=artifact_path.read_bytes()
      self.assertEqual(hashlib.sha256(artifact_bytes).hexdigest(),artifact["sha256"])
      self.assertEqual(git_blob_sha(artifact_bytes),artifact["git_blob_sha"])
     self.assertEqual(observation["output_sha256"],{x["path"].split("/")[-1]:x["sha256"] for x in observation["output_artifacts"] if x["kind"]=="PHASE_OUTPUT"})
     self.assertIn("PR162_BASE_SHA_DRIFT",observation["blockers"])
     self.assertIn("LIFECYCLE_RECORDS_UNKNOWN",observation["blockers"])
     self.assertEqual({x["number"] for x in observation["evidence_intake"]["pull_requests"]},{8,162,163})
     self.assertTrue(next(x for x in observation["evidence_intake"]["pull_requests"] if x["number"]==8)["base_matches"])
     self.assertFalse(next(x for x in observation["evidence_intake"]["pull_requests"] if x["number"]==162)["base_matches"])
     self.assertTrue(next(x for x in observation["evidence_intake"]["pull_requests"] if x["number"]==163)["base_matches"])
     corrupted=json.loads(json.dumps(fixture))
     corrupted["payload"]["phase_recovery_snapshot"]["source_records"][0]["observed_blob_sha"]="0"*40
     with self.assertRaisesRegex(ValueError,"fixture snapshot differs from its pinned source artifact"):
      observe_remaining(record,corrupted,execution_context={"evidence_root":str(adapter_evidence_root),"execution_id":"PH00-TAMPERED-SNAPSHOT"})
```
