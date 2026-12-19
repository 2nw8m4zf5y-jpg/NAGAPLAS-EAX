                    errors.append(f"{p}: invalid/non-monotonic lifecycle transition")
                else: stage_index += 1; stages.append(stage)
                if stage == "VERDICT_ISSUED": verdict = event.get("verdict")
                if stage == "INDEPENDENTLY_ACCEPTED" and verdict != "PASS":
                    errors.append(f"{p}: independent acceptance requires prior PASS")
            try: prev = event_hash(event)
            except TrustValidationError as exc: errors.append(f"{p}: event hash invalid: {exc}")
            seq += 1
        case_stages[case], heads[case] = stages, prev
    if errors: return empty_lifecycle(len(assigned), "REJECTED_FAIL_CLOSED", errors, len(events))
    counts = {key:0 for key in COUNTER_KEYS}
    mapping = dict(zip(AUDITOR_STAGES, COUNTER_KEYS))
    for stages in case_stages.values():
        for stage in stages: counts[mapping[stage]] += 1
    return {"cases_assigned_to_auditor_oracle_authority_count":len(assigned), **counts,
            "auditor_trust_model_status":"VERIFIED_EXTERNAL_ATTESTATION" if events else "CONFIGURED_NO_EVIDENCE",
            "auditor_evidence_errors":[],"auditor_evidence_record_count":len(events),
            "owner_acceptance_count":owner_count,"case_chain_heads":heads}

def load_production_context(repo_root: Path):
    raw, pinned, registry_path = (os.environ.get("NCVES_AUDITOR_TRUST_ROOT_JSON"),
        os.environ.get("NCVES_AUDITOR_TRUST_ROOT_SHA256",""), os.environ.get("NCVES_AUDITOR_EVIDENCE_REGISTRY_PATH"))
    if not raw or not pinned: return None, [], {}, "UNAVAILABLE_FAIL_CLOSED", ["protected Auditor trust root is not provisioned"]
    try: root = load_trust_root(raw, pinned)
    except TrustValidationError as exc: return None, [], {}, "INVALID_TRUST_ROOT_FAIL_CLOSED", [str(exc)]
    if not registry_path: return root, [], {}, "REGISTRY_UNAVAILABLE_FAIL_CLOSED", ["separate Auditor registry path is not provisioned"]
    try:
        registry = Path(registry_path).resolve(strict=True); checkout = repo_root.resolve(strict=True)
        if not registry.is_dir() or registry == checkout or registry.is_relative_to(checkout):
            raise TrustValidationError("Auditor registry must be an existing directory outside Engineering checkout")
        events_file = (registry/"events.json").resolve(strict=True)
        if not events_file.is_relative_to(registry) or not events_file.is_file():
            raise TrustValidationError("registry events.json missing or outside registry")
        events = json.loads(events_file.read_text(encoding="utf-8"))
        if not isinstance(events, list): raise TrustValidationError("registry events.json must be an array")
        artifacts = {}
        for event in events:
            digest, locator = event.get("evidence_sha256"), event.get("evidence_locator")
            if not isinstance(digest, str) or not HEX64.fullmatch(digest) or locator != f"artifacts/{digest}":
                raise TrustValidationError("registry evidence locator must be artifacts/<sha256>")
            path = (registry/"artifacts"/digest).resolve(strict=True)
            if not path.is_relative_to(registry) or not path.is_file(): raise TrustValidationError("evidence artifact missing/outside registry")
            artifacts[locator] = path.read_bytes()
        return root, events, artifacts, "CONFIGURED", []
    except (OSError, json.JSONDecodeError, TrustValidationError) as exc:
        return root, [], {}, "INVALID_REGISTRY_FAIL_CLOSED", [str(exc)]

def lifecycle_from_environment(tests, repo_root: Path, *, source_commit_sha, manifest_revision,
                               manifest_blob_sha, register_blob_sha):
    root, events, artifacts, status, load_errors = load_production_context(repo_root)
    if root is None:
        assigned = sum(x.get("independent_oracle_required") is True and x.get("oracle_author") == EXPECTED_ORACLE_AUTHOR for x in tests)
        return empty_lifecycle(assigned, status, load_errors)
    result = validate_auditor_events(tests, events, expected_source_commit_sha=source_commit_sha,
        expected_manifest_revision=manifest_revision, expected_manifest_blob_sha=manifest_blob_sha,
        expected_register_blob_sha=register_blob_sha, trust_root=root, artifact_bytes_by_locator=artifacts)
    if load_errors:
        result["auditor_evidence_errors"] = load_errors + result["auditor_evidence_errors"]
        result["auditor_trust_model_status"] = status
        for key in COUNTER_KEYS: result[key] = 0
        result["owner_acceptance_count"] = 0
    return result
