#!/usr/bin/env python3
"""Build a source-pinned forensic inventory. Never issues semantic verdicts."""
from __future__ import annotations
import argparse, csv, hashlib, json
from collections import Counter
from pathlib import Path
from typing import Any

FIELDS = [
    "CASE_ID","requirement_id","register_revision","register_blob_sha","source_commit_sha",
    "source_bindings","source_anchor","execution_class","execution_scope","adapter_identity",
    "fixture_authority_sha256","fixture_path","fixture_sha256","SUT_execution_identity",
    "expected_result","actual_result_summary","comparison_result","oracle_identity",
    "oracle_implementation_revision","oracle_independence_classification","semantic_verdict",
    "evidence_path","evidence_sha256","related_defect_ids","dependencies",
    "unresolved_assumptions","acceptance_status",
]

def canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def read_json(path: Path):
    raw = path.read_bytes()
    try:
        return json.loads(raw.decode("utf-8")), raw
    except Exception as exc:
        raise ValueError(f"invalid JSON {path}: {exc}") from exc

def unique_index(items, label):
    result = {}
    duplicates = []
    for item in items:
        key = item.get("test_id")
        if not isinstance(key, str) or not key:
            raise ValueError(f"{label}: missing test_id")
        if key in result:
            duplicates.append(key)
        result[key] = item
    if duplicates:
        raise ValueError(f"{label}: duplicate test IDs {sorted(set(duplicates))}")
    return result

def resolve_file(root: Path, relative: str, label: str) -> Path:
    p = Path(relative)
    if p.is_absolute():
        raise ValueError(f"{label}: absolute path forbidden")
    base, resolved = root.resolve(), (root / p).resolve()
    if resolved != base and base not in resolved.parents:
        raise ValueError(f"{label}: path escapes root: {relative}")
    if not resolved.is_file():
        raise ValueError(f"{label}: missing file {relative}")
    return resolved

def observation_summary(evidence, result):
    obs = evidence.get("observation") or {}
    oracle = evidence.get("oracle_result") or {}
    keys = (
        "observation_scope","execution_scope","scope","semantic_verdict",
        "independent_verification","source_line","source_line_start","source_line_end",
        "source_line_exact_match","source_blob_sha_verified","atomization_blob_sha_verified",
        "locator_blob_sha_verified","crosswalk_blob_sha_verified","scenario_exact_match",
        "candidate_disposition_observed","atom_ids_observed","atomization_status_observed",
        "ambiguity_flag_observed","actor_status_observed","applicability_status_observed",
        "engineering_semantic_support","semantic_support_verified","phase_acceptance",
        "blockers","non_claims","output_sha256","sut_outputs","persistence_observation",
        "adapter_assessment","adversarial_control_observation",
    )
    detail = {k: obs[k] for k in keys if k in obs}
    oracle_detail = {k: oracle[k] for k in (
        "oracle_id","oracle_type","algorithm","decision","graph_verdict",
        "independence_scope","authority_gaps","errors","common_mode_risks",
    ) if k in oracle}
    return {
        "functional_execution": result.get("functional_execution"),
        "execution_class": result.get("execution_class"),
        "execution_scope": result.get("execution_scope") or "UNDECLARED",
        "observation_type": result.get("observation_type"),
        "case_decision": result.get("case_decision"),
        "oracle_status": result.get("oracle_status"),
        "oracle_decision": result.get("oracle_decision"),
        "reason": result.get("reason"),
        "observation": detail,
        "engineering_reference_oracle": oracle_detail or None,
    }

def build_matrix(repo_root, fixture_root, register_path, manifest_path, report_path,
                 authority_path, expected_commit, expected_count=250):
    register, register_raw = read_json(register_path)
    manifest, manifest_raw = read_json(manifest_path)
    report, _ = read_json(report_path)
    authority, authority_raw = read_json(authority_path)
    reg_sha, manifest_sha, authority_sha = (
        git_blob_sha(register_raw), git_blob_sha(manifest_raw), sha256(authority_raw)
    )
    if register.get("revision") != "0.3.2":
        raise ValueError("Frozen Master Test Register revision is not 0.3.2")
    if report.get("register_blob_sha") != reg_sha or authority.get("register_blob_sha") != reg_sha:
        raise ValueError("frozen register blob binding mismatch")
    if report.get("adapter_manifest_blob_sha") != manifest_sha or authority.get("adapter_manifest_blob_sha") != manifest_sha:
        raise ValueError("adapter manifest blob binding mismatch")
    if report.get("fixture_authority_manifest_sha256") != authority_sha:
        raise ValueError("fixture authority manifest SHA-256 mismatch")
    ctx = report.get("execution_context") or {}
    if ctx.get("commit_sha") != expected_commit:
        raise ValueError("functional report is not bound to expected exact source SHA")
    if (authority.get("execution_context") or {}).get("commit_sha") != expected_commit:
        raise ValueError("fixture authority is not bound to expected exact source SHA")
    if ctx.get("repository") != "2nw8m4zf5y-jpg/NAGAPLAS-EAX":
        raise ValueError("unexpected execution repository")
    if report.get("register_revision") != register.get("revision"):
        raise ValueError("report/register revision mismatch")
    if manifest.get("revision") != "4.32":
        raise ValueError("active execution adapter manifest is not v4.32")
    if report.get("test_count") != expected_count or authority.get("fixture_count") != expected_count:
        raise ValueError("report or fixture authority declared case count mismatch")
    if report.get("independent_verdicts_issued_count", 0) != 0:
        raise ValueError("engineering runner must not issue Independent Auditor verdicts")
    if report.get("independently_accepted_count", 0) != 0 or report.get("owner_acceptance_count", 0) != 0:
        raise ValueError("engineering runner must not issue Auditor or Owner acceptance")

    arrays = [
        (register.get("tests"), "register"),
        (manifest.get("bindings"), "manifest"),
        (report.get("results"), "functional report"),
        (authority.get("fixtures"), "fixture authority"),
    ]
    for items, label in arrays:
        if not isinstance(items, list) or len(items) != expected_count:
            raise ValueError(f"{label}: expected exactly {expected_count} records")
    indexes = [unique_index(items, label) for items, label in arrays]
    specs, bindings, results, fixtures = indexes
    ids = set(specs)
    for label, index in zip(("manifest","functional report","fixture authority"), indexes[1:]):
        if set(index) != ids:
            raise ValueError(f"{label}: CASE_ID set differs from frozen register")

    rows, classes, scopes, oracles, decisions = [], Counter(), Counter(), Counter(), Counter()
    for test_id in sorted(ids):
        spec, binding, result, authority_entry = (
            specs[test_id], bindings[test_id], results[test_id], fixtures[test_id]
        )
        evidence_rel, fixture_rel = result.get("evidence_path"), result.get("fixture_path_used")
        if not isinstance(evidence_rel, str) or not isinstance(fixture_rel, str):
            raise ValueError(f"{test_id}: missing evidence/fixture path")
        if fixture_rel != authority_entry.get("fixture_path"):
            raise ValueError(f"{test_id}: fixture path differs from authority manifest")
        if result.get("fixture_file_sha256") != authority_entry.get("fixture_file_sha256"):
            raise ValueError(f"{test_id}: fixture digest differs from authority manifest")

        evidence_file = resolve_file(repo_root, evidence_rel, f"{test_id} evidence")
        fixture_file = resolve_file(fixture_root, fixture_rel, f"{test_id} fixture")
        evidence_raw, fixture_raw = evidence_file.read_bytes(), fixture_file.read_bytes()
        evidence_sha, fixture_sha = sha256(evidence_raw), sha256(fixture_raw)
        if evidence_sha != result.get("evidence_sha256"):
            raise ValueError(f"{test_id}: evidence SHA-256 mismatch")
        if fixture_sha != result.get("fixture_file_sha256") or fixture_sha != authority_entry.get("fixture_file_sha256"):
            raise ValueError(f"{test_id}: fixture SHA-256 mismatch")
        evidence = json.loads(evidence_raw.decode("utf-8"))
        evidence_ctx = evidence.get("execution_context") or {}
        checks = {
            "test_id": test_id,
            "execution_class": result.get("execution_class"),
            "execution_scope": result.get("execution_scope"),
            "fixture_path_used": fixture_rel,
            "fixture_file_sha256": fixture_sha,
            "register_blob_sha": reg_sha,
            "adapter_manifest_blob_sha": manifest_sha,
            "fixture_authority_manifest_sha256": authority_sha,
            "run_id": result.get("run_id"),
        }
        for key, expected in checks.items():
            if evidence.get(key) != expected:
                raise ValueError(f"{test_id}: evidence {key} mismatch")
        if evidence_ctx.get("commit_sha") != expected_commit:
            raise ValueError(f"{test_id}: evidence source SHA mismatch")
        if binding.get("execution_class") != result.get("execution_class"):
            raise ValueError(f"{test_id}: manifest/report execution class mismatch")
        scopes_non_null = {v for v in (
            binding.get("execution_scope"), result.get("execution_scope"), evidence.get("execution_scope")
        ) if v is not None}
        if len(scopes_non_null) > 1:
            raise ValueError(f"{test_id}: execution scope mismatch")
        scope = next(iter(scopes_non_null)) if scopes_non_null else "UNDECLARED"

        adapter = binding.get("adapter") or {}
        oracle_binding = binding.get("oracle") or {}
        oracle_result = evidence.get("oracle_result") or {}
        oracle_id = oracle_result.get("oracle_id") or oracle_binding.get("oracle_id") or "NOT_REGISTERED"
        oracle_type = oracle_result.get("oracle_type") or oracle_binding.get("oracle_type") or "NOT_REGISTERED"
        if oracle_type == "ENGINEERING_REFERENCE_ORACLE":
            independence, comparison = "ENGINEERING_REFERENCE_ONLY_NOT_ROLE_INDEPENDENT", "ENGINEERING_REFERENCE_ONLY"
        elif oracle_id == "NOT_REGISTERED":
            independence, comparison = "NOT_REGISTERED", "NOT_INDEPENDENTLY_COMPARED"
        else:
            independence, comparison = "REGISTERED_NOT_INDEPENDENTLY_VERIFIED", "NOT_INDEPENDENTLY_COMPARED"

        obs = evidence.get("observation") or {}
        source_anchor = {
            "source_bindings": spec.get("source_bindings") or [],
            "source_line": obs.get("source_line"),
            "source_line_start": obs.get("source_line_start"),
            "source_line_end": obs.get("source_line_end"),
            "principle_id": obs.get("principle_id"),
            "control_id": obs.get("control_id"),
        }
        unresolved = list(spec.get("assumptions") or [])
        if scope == "UNDECLARED":
            unresolved.append("EXECUTION_SCOPE_UNDECLARED_IN_REGISTER_AND_MANIFEST")
        if oracle_id == "NOT_REGISTERED":
            unresolved.append("INDEPENDENT_ORACLE_NOT_REGISTERED")
        unresolved.append("INDEPENDENT_SEMANTIC_VERDICT_NOT_ISSUED")
        if spec.get("independent_oracle_required") is True:
            unresolved.append("FROZEN_REGISTER_ASSIGNMENT_REQUIRES_INDEPENDENT_AUDITOR_AUTHORED_ORACLE")
        expected = {
            "expected_output": spec.get("expected_output"),
            "pass_oracle": spec.get("pass_oracle"),
            "fail_oracle": spec.get("fail_oracle"),
            "blocked_condition": spec.get("blocked_condition"),
        }
        identity = {
            "repository": ctx.get("repository"), "ref": ctx.get("ref"),
            "source_commit_sha": expected_commit, "workflow_run_id": ctx.get("host_run_id"),
            "run_attempt": ctx.get("run_attempt"), "runner_id": report.get("runner_id"),
            "runner_version": report.get("runner_version"), "execution_id": result.get("execution_id"),
            "case_run_id": result.get("run_id"),
        }
        rows.append({
            "CASE_ID": test_id,
            "requirement_id": str(spec.get("requirement_id") or ""),
            "register_revision": str(register.get("revision") or ""),
            "register_blob_sha": reg_sha,
            "source_commit_sha": expected_commit,
            "source_bindings": canonical(spec.get("source_bindings") or []),
            "source_anchor": canonical(source_anchor),
            "execution_class": str(result.get("execution_class") or ""),
            "execution_scope": scope,
            "adapter_identity": canonical({
                "module": adapter.get("module"), "callable": adapter.get("callable"),
                "execution_class": binding.get("execution_class"), "execution_scope": scope,
            }),
            "fixture_authority_sha256": authority_sha,
            "fixture_path": fixture_rel,
            "fixture_sha256": fixture_sha,
            "SUT_execution_identity": canonical(identity),
            "expected_result": canonical(expected),
            "actual_result_summary": canonical(observation_summary(evidence, result)),
            "comparison_result": comparison,
            "oracle_identity": canonical({
                "oracle_id": oracle_id, "oracle_type": oracle_type,
                "module": oracle_binding.get("module"), "callable": oracle_binding.get("callable"),
                "authorized_oracle_author": spec.get("oracle_author"),
                "independence_method": oracle_binding.get("independence_method"),
            }),
            "oracle_implementation_revision": expected_commit if oracle_id != "NOT_REGISTERED" else "NOT_REGISTERED",
            "oracle_independence_classification": independence,
            "semantic_verdict": "NOT_ISSUED",
            "evidence_path": evidence_rel,
            "evidence_sha256": evidence_sha,
            "related_defect_ids": canonical(spec.get("related_defect_ids") or spec.get("defect_ids") or []),
            "dependencies": canonical(spec.get("dependencies") or []),
            "unresolved_assumptions": canonical(unresolved),
            "acceptance_status": "NOT_INDEPENDENTLY_ACCEPTED",
        })
        classes[result.get("execution_class") or "MISSING"] += 1
        scopes[scope] += 1
        oracles[result.get("oracle_status") or "MISSING"] += 1
        decisions[result.get("case_decision") or "NONE"] += 1

    summary = {
        "matrix_version": "0.1",
        "classification": "ENGINEERING_FORENSIC_INVENTORY_NOT_SEMANTIC_ACCEPTANCE",
        "source_commit_sha": expected_commit,
        "repository": ctx.get("repository"), "ref": ctx.get("ref"),
        "workflow_run_id": ctx.get("host_run_id"), "run_attempt": ctx.get("run_attempt"),
        "register_revision": register.get("revision"), "register_blob_sha": reg_sha,
        "adapter_manifest_revision": manifest.get("revision"), "adapter_manifest_blob_sha": manifest_sha,
        "fixture_authority_manifest_sha256": authority_sha,
        "case_count": len(rows), "unique_case_ids": len({r["CASE_ID"] for r in rows}),
        "execution_class_counts": dict(sorted(classes.items())),
        "execution_scope_counts": dict(sorted(scopes.items())),
        "oracle_status_counts": dict(sorted(oracles.items())),
        "case_decision_counts": dict(sorted(decisions.items())),
        "evidence_hashes_verified": len(rows), "fixture_hashes_verified": len(rows),
        "independent_oracle_verdicts_issued": report.get("independent_verdicts_issued_count", 0),
        "independently_accepted_count": report.get("independently_accepted_count", 0),
        "owner_acceptance_count": report.get("owner_acceptance_count", 0),
        "semantic_verdicts_in_matrix": 0,
        "non_claims": [
            "The matrix does not issue independent semantic verdicts.",
            "SUT case_decision is an observation, not independent acceptance.",
            "An ENGINEERING_REFERENCE_ORACLE is not role-independent Auditor verification.",
            "Hash agreement proves byte integrity against declared authority, not normative correctness.",
        ],
    }
    return rows, summary

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo-root", type=Path, default=Path("."))
    p.add_argument("--fixture-root", type=Path, required=True)
    p.add_argument("--register", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--fixture-authority-manifest", type=Path, required=True)
    p.add_argument("--expected-commit", required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--summary-output", type=Path, required=True)
    a = p.parse_args()
    rows, summary = build_matrix(a.repo_root, a.fixture_root, a.register, a.manifest,
                                 a.report, a.fixture_authority_manifest, a.expected_commit)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.summary_output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    summary["matrix_csv_sha256"] = sha256(a.output.read_bytes())
    a.summary_output.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
