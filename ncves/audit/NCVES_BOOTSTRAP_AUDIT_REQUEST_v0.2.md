# NCVES Phase A Independent Audit Request v0.2

**Request status:** READY FOR INDEPENDENT REVIEW  
**Normative status:** NOT APPROVED  
**Requested role:** NAGAPLAS Independent Auditor  
**Scope:** NCVES Phase A bootstrap only  
**Supersedes:** NCVES_BOOTSTRAP_AUDIT_REQUEST_v0.1.md

## Exact target and evidence

- Repository: 2nw8m4zf5y-jpg/NAGAPLAS-EAX
- Branch: research/ncves-bootstrap
- Exact target source commit: 620fad5c7006509e83d0dbe55a7770f472ffacd9
- Exact CI run: 49825613577
- CI URL: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49825613577
- CI conclusion: SUCCESS
- Test result: 31 discovered, 31 executed, 31 passed, zero skipped
- CLI fixture result: NCVES_VALIDATION_PASS
- Target scope: every file under ncves/ except ncves/audit/ handoff documents, plus .github/workflows/ncves-bootstrap.yml, exactly as they existed at the target commit above.
- This v0.2 request is a later handoff artifact and is not part of the target commit. The v0.1 request is superseded.

## Explicit exclusions

- Do not inspect, enumerate, fetch, or analyze individual contract content.
- Do not write to Documents or main.
- Do not modify the Engineering Assistant or its files.
- Do not modify Engineering-owned source files, schemas, tests, workflows, registries or evidence.
- Do not merge or approve PR #161.
- Do not activate production enforcement, required checks, rulesets, releases or repository settings.
- Do not claim that engineering self-review or CI is independent audit.

## Required independent work

1. Read the Auditor's mandatory governance and audit skills before substantive review.
2. Recover the exact target commit and read back every in-scope artifact.
3. Independently validate JSON Schema Draft 2020-12 definitions and negative cases.
4. Challenge entity-specific IDs, global uniqueness, typed references, source revision/blob binding and source path matching.
5. Construct independent graph counterexamples, including mixed-policy cycles, self-loops, overlapping cycles and justified cycles.
6. Challenge finding lifecycle transitions, actor separation, owner-only decisions, evidence requirements and history promotion.
7. Verify artifact SHA-256 semantics are separate from Git commit/blob identities and test actual digest binding.
8. Inspect the 31-entry test catalog against the actual discovered test methods. Identify missing, duplicate, weak or unexecutable test specifications.
9. Independently challenge the fail-closed test runner for empty, skipped, expected-failure, unexpected-success and discovery edge cases.
10. Inspect GitHub Actions permissions, pinned action SHAs, triggers, untrusted-input handling and exact run SHA.
11. Challenge common-mode assumptions, test-oracle independence, false-PASS/false-FAIL risks and schema self-consistency.
12. Inspect the explicit limitations: no durable event store, no crash recovery, no source adapter, no automatic freshness invalidation engine, no formal/semantic engine and no actual contract ingestion.
13. Reproduce relevant defects using independent procedures. Preserve exact commands, outputs, environment and evidence.
14. Produce finite findings with exact file/line evidence, severity, reproduction, expected/observed result and disposition.
15. Do not modify Engineering-owned artifacts. Do not close findings on behalf of Engineering or the Owner.

## Required audit output

- Exact target commit SHA and file inventory.
- Independent test/oracle inventory.
- Executed test results and environment.
- Findings and counterexamples.
- Workflow/security review.
- Evidence provenance review.
- Verdict: VERIFIED, PARTIALLY VERIFIED, NOT VERIFIED, or BLOCKED, with explicit scope and limitations.
- Owner decisions required.
- Exact read-back references for the audit report.

This request is a handoff, not an audit result. The NCVES bootstrap remains NOT APPROVED and Phase B remains unauthorized.

