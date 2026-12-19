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

if __name__=="__main__": unittest.main()
