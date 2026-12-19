        oracle_status_counts[oracle_status or "UNSET"] = oracle_status_counts.get(oracle_status or "UNSET", 0) + 1
        if record.get("oracle_author") != EXPECTED_ORACLE_AUTHOR:
            case_errors.append("frozen register does not assign independent oracle to Independent Auditor")
        if record.get("independent_oracle_required") is not True:
            case_errors.append("frozen register does not require independent oracle")
        if not record.get("independence_boundary"):
            case_errors.append("frozen register independence boundary is missing")
        if row.get("execution_class") != execution_class:
            case_errors.append("report execution class differs from manifest")
        if row.get("independent_verification") is None or "NOT VERIFIED" not in str(row.get("independent_verification")):
            case_errors.append("report promotes or omits independent-verification status")

        evidence_path = safe_file(repo_root, row.get("evidence_path"), f"{test_id} evidence")
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        oracle_result = evidence.get("oracle_result")
        if isinstance(oracle_result, dict) and is_auditor_lifecycle_claim(oracle_result):
            # Preserve the registered row ID as the envelope; never merge nested payload keys over it.
            oracle_results.append({"envelope_test_id": test_id, "payload": oracle_result})
        observation = evidence.get("observation")
        if not isinstance(observation, dict):
            case_errors.append("evidence observation is not an object")
            observation = {}
        if evidence.get("test_id") != test_id:
            case_errors.append("evidence test_id differs")
        if evidence.get("execution_class") != execution_class:
            case_errors.append("evidence execution class differs")
        if evidence.get("oracle_status") != oracle_status:
            case_errors.append("evidence oracle status differs from report")
        if evidence.get("case_decision") != row.get("case_decision"):
            case_errors.append("evidence case decision differs from report")
        if evidence.get("independent_verification") is None or "NOT VERIFIED" not in str(evidence.get("independent_verification")):
            case_errors.append("evidence promotes or omits independent-verification status")
        if observation.get("observation_type") != EXPECTED_CLASS.get(execution_class):
            case_errors.append("observation type differs from execution class")
        if observation.get("semantic_verdict") not in (None, "NOT_ISSUED", "PRELIMINARY_ENGINEERING_ASSESSMENT_ONLY"):
            case_errors.append("observation contains an unapproved semantic verdict")
        if row.get("oracle_decision") is not None:
            oracle = evidence.get("oracle_result")
            if not isinstance(oracle, dict) or oracle.get("decision") != row.get("oracle_decision"):
                case_errors.append("oracle result and report decision differ")
        elif evidence.get("oracle_result") is not None:
            case_errors.append("unregistered case contains an oracle result")

        if execution_class == "SUT_EXECUTED":
            if oracle_status == "ENGINEERING_REFERENCE_EXECUTED":
                engineering_reference_count += 1
                oracle = evidence.get("oracle_result") or {}
                if row.get("oracle_decision") != "PASS" or oracle.get("decision") != "PASS":
                    case_errors.append("engineering reference oracle result is not PASS")
                if oracle.get("owner_authority_authenticated") is not False:
                    case_errors.append("engineering oracle incorrectly authenticates owner authority")
                if not oracle.get("common_mode_risks"):
                    case_errors.append("engineering oracle common-mode risks are not recorded")
                if row.get("independent_verification") is None or "NOT VERIFIED" not in str(row.get("independent_verification")):
                    case_errors.append("engineering reference result was promoted to independent verification")
            elif oracle_status != "NOT_REGISTERED" or row.get("oracle_decision") is not None:
                case_errors.append("SUT case without registered oracle has inconsistent status")
            methods = observation.get("method_results", [])
            if methods:
                method_result_count += len(methods)
                case_errors.extend(validate_method_results(observation))
        elif execution_class == "CONTROL_OBSERVED":
            if oracle_status != "NOT_REGISTERED" or row.get("oracle_decision") is not None:
                case_errors.append("control observation is incorrectly oracle-accepted")
            case_errors.extend(validate_control_observation(observation))
            control_safe_state_count += 1
        elif execution_class == "SOURCE_CAPTURE_ONLY":
            if oracle_status != "NOT_REGISTERED" or row.get("oracle_decision") is not None:
                case_errors.append("source capture is incorrectly oracle-accepted")
            case_errors.extend(validate_source_capture(observation))
            source_structural_count += 1
        else:
            case_errors.append("unknown execution class")

        result = {
            "test_id": test_id,
            "execution_class": execution_class,
            "oracle_status": oracle_status,
            "level3_boundary": "PASS" if not case_errors else "FAIL",
            "errors": case_errors,
        }
        case_results.append(result)
        if case_errors:
            failures.append(result)

    auditor_claim_errors = validate_auditor_evidence_records(
        oracle_results,
        tests,
        report.get("execution_context", {}).get("commit_sha"),
        manifest.get("revision"),
        git_blob_sha(manifest_bytes),
        git_blob_sha(register_bytes),
    )
    if auditor_claim_errors:
        failures.append({
            "test_id": "AUDITOR_EVIDENCE_TRUST_BOUNDARY",
            "level3_boundary": "FAIL",
            "errors": auditor_claim_errors,
        })

    locator_rows = locator.get("locators", [])
    locator_summary = locator.get("summary", {})
    locator_errors = []
    if len(locator_rows) != 17 or locator_summary.get("locator_count") != 17:
        locator_errors.append("locator crosswalk does not contain exactly 17 claims")
    if locator_summary.get("independent_semantic_support_verified") != 0:
        locator_errors.append("locator crosswalk improperly promotes independent semantic support")
    if locator_summary.get("auditor_disposition_pending") != 17:
        locator_errors.append("locator auditor-pending count is not 17")
    for item in locator_rows:
        if item.get("independent_semantic_support_verified") is not False:
            locator_errors.append(f"{item.get('test_id')}: independent semantic support is not explicitly false")
        if item.get("independent_verification") != "PENDING_INDEPENDENT_AUDITOR":
            locator_errors.append(f"{item.get('test_id')}: independent verification is not pending")
        if item.get("auditor_disposition") != "PENDING":
            locator_errors.append(f"{item.get('test_id')}: Auditor disposition is not pending")

    if source_pin_failures:
        failures.append({"test_id": "SOURCE_PINS", "level3_boundary": "FAIL", "errors": source_pin_failures})
    if locator_errors:
        failures.append({"test_id": "LOCATOR_CROSSWALK", "level3_boundary": "FAIL", "errors": locator_errors})
    if counts != manifest.get("execution_class_counts"):
        failures.append({"test_id": "CLASS_COUNTS", "level3_boundary": "FAIL", "errors": ["execution class counts differ from manifest"]})
    if report.get("independently_verified_count") != 0:
        failures.append({"test_id": "INDEPENDENT_ACCEPTANCE_BOUNDARY", "level3_boundary": "FAIL", "errors": ["engineering report contains independent verdicts"]})
    if report.get("oracle_registered_count") != 1 or report.get("oracle_evaluated_count") != 1:
        failures.append({"test_id": "ORACLE_COVERAGE", "level3_boundary": "FAIL", "errors": ["unexpected engineering oracle coverage; inspect individually"]})
    if engineering_reference_count != 1 or method_result_count != 20 or control_safe_state_count != 17 or source_structural_count != 148:
        failures.append({"test_id": "CLASS_SPECIFIC_SUMMARY", "level3_boundary": "FAIL", "errors": ["class-specific observation totals differ from expected evidence"]})

    auditor_lifecycle = lifecycle_from_environment(
        tests,
        repo_root,
        source_commit_sha=report.get("execution_context", {}).get("commit_sha"),
        manifest_revision=manifest.get("revision"),
        manifest_blob_sha=git_blob_sha(manifest_bytes),
        register_blob_sha=git_blob_sha(register_bytes),
    )
    if auditor_lifecycle.get("auditor_trust_model_status") in {
        "INVALID_TRUST_ROOT_FAIL_CLOSED", "INVALID_REGISTRY_FAIL_CLOSED", "REJECTED_FAIL_CLOSED"
    }:
        failures.append({
            "test_id": "AUDITOR_EXTERNAL_LIFECYCLE",
            "level3_boundary": "FAIL",
            "errors": auditor_lifecycle.get("auditor_evidence_errors", ["external Auditor lifecycle rejected"]),
        })
    oracle_coverage = summarize_oracle_coverage(tests, oracle_results, auditor_lifecycle)
    if oracle_coverage["independent_verdicts_issued_count"] > oracle_coverage["cases_assigned_to_auditor_oracle_authority_count"]:
        failures.append({
            "test_id": "INDEPENDENT_VERDICT_COUNT",
            "level3_boundary": "FAIL",
            "errors": ["independent verdict count exceeds Auditor-assigned case count"],
        })

    return {
        "report_id": "NCVES-REV03-LEVEL3-ORACLE-BOUNDARY-VERIFICATION-001",
        "classification": "ENGINEERING_FAIL_CLOSED_AND_ORACLE_BOUNDARY_VERIFICATION_ONLY",
        "level": 3,
        "source_commit": report.get("execution_context", {}).get("commit_sha"),
        "manifest_revision": manifest.get("revision"),
        "manifest_git_blob_sha": git_blob_sha(manifest_bytes),
        "register_git_blob_sha": git_blob_sha(register_bytes),
        "case_count": EXPECTED_CASES,
        "case_pass_count": sum(x["level3_boundary"] == "PASS" for x in case_results),
        "case_fail_count": sum(x["level3_boundary"] == "FAIL" for x in case_results),
        "execution_class_counts": counts,
        "oracle_status_counts": oracle_status_counts,
        "independent_oracle_required_count": sum(x.get("independent_oracle_required") is True for x in tests),
        **oracle_coverage,
        "source_pin_count": len(source_pin_results),
        "source_pin_verified_count": len(source_pin_results) - len(source_pin_failures),
        "source_pin_failures": source_pin_failures,
        "mapped_regression_method_results": method_result_count,
        "control_safe_state_observations": control_safe_state_count,
        "source_structural_analyses": source_structural_count,
        "engineering_reference_oracle_count": engineering_reference_count,
        "locator_claims": len(locator_rows),
        "locator_independent_semantic_verdicts": locator_summary.get("independent_semantic_support_verified"),
        "locator_auditor_dispositions_pending": locator_summary.get("auditor_disposition_pending"),
        "locator_errors": locator_errors,
        "status": "PASS" if not failures else "FAIL",
        "failures": failures,
        "results": case_results,
        "non_claims": [
            "Level 3 checks fail-closed classification, source pins, oracle-authority boundaries and safe-state reporting only.",
            "It does not independently reproduce the 250 semantic oracles.",
            "It does not grant Independent Auditor verdicts, owner acceptance, normative approval or release readiness.",
            "All 250 cases still require the Independent Auditor role assigned by the frozen register.",
            "Auditor lifecycle counters increment only after an externally pinned trust root, Ed25519 signatures, case/source bindings and an external evidence registry are verified; absent these, counters remain zero.",
            "Owner acceptance is a separate OWNER-key event and is never inferred from Engineering or Auditor evidence."
        ]
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--report", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--register", required=True)
    parser.add_argument("--level2-report", required=True)
    parser.add_argument("--locator-crosswalk", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.repo_root).resolve()
    result = verify(
        root,
        safe_file(root, args.report, "functional report"),
        safe_file(root, args.manifest, "active manifest"),
        safe_file(root, args.register, "frozen register"),
        safe_file(root, args.level2_report, "Level-2 report"),
        safe_file(root, args.locator_crosswalk, "locator crosswalk"),
        root / args.output,
    )
    output = root / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    temp = output.with_suffix(output.suffix + ".tmp")
    temp.write_bytes(payload)
    temp.replace(output)
    if output.read_bytes() != payload:
        raise IOError("Level-3 report read-back mismatch")
    print(json.dumps({key: result[key] for key in (
        "report_id", "source_commit", "case_count", "case_pass_count", "case_fail_count",
        "execution_class_counts", "oracle_status_counts", "source_pin_count",
        "source_pin_verified_count", "mapped_regression_method_results",
        "control_safe_state_observations", "source_structural_analyses",
        "engineering_reference_oracle_count", "cases_assigned_to_auditor_oracle_authority_count",
        "independent_oracle_authored_count", "independent_oracle_executed_count",
        "independent_oracle_verified_count", "independent_verdicts_issued_count",
        "independently_accepted_count", "auditor_trust_model_status",
        "untrusted_auditor_claim_count", "auditor_evidence_record_count",
        "auditor_evidence_errors", "owner_acceptance_count",