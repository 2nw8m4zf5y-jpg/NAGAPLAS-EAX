# NCVES Bootstrap — Engineering Remediation Handoff v0.1

**Status:** PARTIALLY REMEDIATED  
**Prepared by:** NAGAPLAS Engineering Assistant  
**Scope:** NCVES Bootstrap Phase A only  
**No independent audit acceptance is claimed.**

## 1. Authoritative inputs and baseline

- Historical independent report: [NCVES_BOOTSTRAP_INDEPENDENT_AUDIT_REPORT_v0.1.md](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/blob/research/ncves-bootstrap/ncves/%D0%BE%D1%82%D1%87%D0%B5%D1%82%20%D0%B0%D1%83%D0%B4%D0%B8%D1%82%D0%BE%D1%80%D0%B0/NCVES_BOOTSTRAP_INDEPENDENT_AUDIT_REPORT_v0.1.md)
- Historical report Git blob SHA: `3f134dd8131e8274b8f2e716476b6ac654b519ed`. The report file was not modified.
- Audit Request v0.2 blob SHA: `231cf9779b8f0eadf944d49d1aa985418061b481`.
- Reported audit target: `620fad5c7006509e83d0be55a7770f472ffacd9`.
- Original CI run #49825613577 confirms `head_sha=620fad5c7006509e83d0be55a7770f472ffacd9`.
- The target commit object itself is no longer retrievable through the GitHub commit API (the API returns 422/unavailable). This is a baseline evidence limitation, not silently treated as a successful source read-back.
- The reported later commit `8fcf16c1ebda950f6272361fc22c88e29bee1f0f` is a child of the target SHA. Its GitHub commit diff contains only:
  - `ncves/architecture/NCVES_DELIVERABLE_TRACEABILITY_v0.1.md`
  - `ncves/audit/NCVES_BOOTSTRAP_AUDIT_REQUEST_v0.2.md`
- The subsequent research head `ef9ae7f8a6e13702394ac4b6df86fe68ac70457d` adds only the independent audit report. Therefore the in-scope Bootstrap source tree at the remediation base is code-equivalent to the audited target according to the available descendant diffs, but direct retrieval of the target tree/blob remains unavailable.
- Research branch at remediation start: `research/ncves-bootstrap` @ `ef9ae7f8a6e13702394ac4b6df86fe68ac70457d`.
- Existing PR #161 remains OPEN and DRAFT, head `ef9ae7f8a6e13702394ac4b6df86fe68ac70457d`, base `main`. It was not changed.
- Remediation branch: `feature/ncves-bootstrap-audit-remediation`.
- Earlier implementation SHA: `d30bee064b33ce109aadea866a8c428742402173`. The run #81 artifact-producing SHA was `f7c2b394b6763c09f48cf3c1820d1b0d4e01d597`; the latest verified branch head is `df2a627db6d719209b013e6444e82d631ee67bee`.

## 2. Execution summary

Implemented and tested:
- typed reference resolution across source, requirement, dependency, finding, test, evidence, audit, decision and nested history/lineage links;
- authenticated GitHub Actions actor/role resolution for OWNER, ENGINEERING and VERIFICATION, with AUDITOR remaining fail-closed;
- authority evidence binding to exact commit SHA and duplicate workflow-run replay rejection;
- actual downloaded GitHub artifact archive-byte SHA-256 verification against GitHub artifact metadata, run identity, workflow identity and source revision;
- a manual digest comparison command that explicitly returns `MATCHED_INPUT_DIGEST`, never `VERIFIED`;
- public-entry-point fail-closed test gate;
- independent expected-value, reference-inventory and standard-library SHA-256 test oracles;
- unique test-definition check and catalog-to-discovery equality;
- exact mapping of all 20 deliverable IDs/titles to Architecture Mandate v2.2;
- structured cycle justification with current evidence binding;
- exact-commit read-only GitHub source adapter;
- dependency-aware evidence freshness recomputation;
- read-only EAX archive record/schema/predecessor read-back verifier;
- security-safe cross-host artifact redirect handling that strips GitHub bearer credentials;
- synchronized README, traceability and architecture review.

No production write permissions were added. Workflow permissions remain read-only: repository contents read at workflow level and Actions read at the verification job. No secret, ruleset, branch protection, repository security setting, release, merge or deployment was changed.

## 3. Findings remediation matrix

| Finding | Engineering change | Key implementation / test locations | Engineering status | Remaining limitation |
|---|---|---|---|---|
| NCVES-AUD-001 — Incomplete Reference Integrity | Added typed resolution, target-type checks, dangling-reference rejection, superseded-source handling, historical-link semantics and evidence freshness checks. | `ncves/engine/registry.py`, `ncves/schemas/registry.schema.json`, `ncves/tests/test_remediation.py` | VERIFIED by the current 81-test CI for covered reference classes | Independent auditor must review schema-wide completeness and historical semantics. |
| NCVES-AUD-002 — Actor Identity and Authority | Added GitHub Actions API resolver, identity/role separation, OWNER ID check, engineering push check, verification workflow check, run replay rejection and evidence commit binding. Removed caller-supplied identity boolean from lifecycle transitions. | `ncves/engine/authority.py`, `ncves/engine/lifecycle.py`, `ncves/engine/registry.py`, schema and adversarial tests | BLOCKED for full closure | AUDITOR authority is deliberately rejected until an independently controlled, owner-approved auditor identity mapping exists. Live owner/auditor events were not exercised in this CI fixture. |
| NCVES-AUD-003 — Actual SHA-256 Artifact Verification | Added actual archive-byte hashing and comparison with GitHub Actions artifact API digest, run attempt, workflow identity, source SHA and artifact size. Added a real CI evidence artifact and verified its downloaded ZIP bytes against GitHub's authenticated artifact metadata. | `ncves/engine/integrity.py`, `ncves/engine/cli.py`, `.github/workflows/ncves-bootstrap.yml`, adversarial tests | LIVE ARTIFACT BYTE DIGEST VERIFIED; PYTHON RESOLVER LIVE API PATH NOT EXECUTED | Run #81's actual archive bytes match GitHub's reported SHA-256 and size for the exact run/source SHA. The Python resolver's own live API call path remains unexecuted; independent auditor should exercise it. |
| NCVES-AUD-004 — Fail-Closed Test Gate | Public gate rejects empty suites, skipped tests, expected failures, unexpected successes, count mismatch, malformed results, missing output, interrupted execution, runner exceptions and SystemExit. | `ncves/engine/test_gate.py`, `ncves/tests/test_remediation.py` | VERIFIED by current 81-test CI | Independent auditor should reproduce the public CLI gate on its own environment. |
| NCVES-AUD-005 — Independent Test Oracle | Added explicit reference inventories, direct expected SHA-256 values, source/blob comparisons and independent expected-value assertions. | `ncves/tests/test_remediation.py` | IMPLEMENTED_NOT_VERIFIED | Independence is bounded; common-mode risk remains for broader lifecycle and architecture invariants. |
| NCVES-AUD-006 — Duplicate Test Definition | Removed the shadowed duplicate; added AST-based uniqueness test and exact catalog/discovery equality. | `ncves/tests/test_registry.py`, `ncves/tests/TEST_CATALOG_v0.1.json` | VERIFIED by current 81-test CI | None known within the tested Python test-method scope. |
| NCVES-AUD-007 — Stale README | Updated Audit Request reference to v0.2, immutable report link, source adapter, evidence freshness, EAX integration and current 81-test suite description. | `ncves/README.md`, test catalog checks | VERIFIED by source read-back and current CI | README describes the current implementation boundary; architecture blockers remain in the architecture review. |
| NCVES-AUD-008 — Traceability ID Mapping | Corrected all 20 titles and added a test that parses the canonical Mandate v2.2 list and compares every ID/title to the traceability matrix. | `ncves/architecture/NCVES_DELIVERABLE_TRACEABILITY_v0.1.md`, `ncves/tests/test_remediation.py` | VERIFIED by current 81-test CI | Implementation/evidence maturity for some deliverables remains partial, as shown in the matrix. |

### Additional issue — Cycle Justification Quality

The minimum-length-only check was replaced by a structured object requiring rationale, bounded scope, consequence and resolvable current evidence. This is formal structural validation only. The validator does not claim semantic sufficiency; that remains HUMAN-REVIEWED. Status: IMPLEMENTED_NOT_VERIFIED.

## 4. Architecture review and open gates

See [NCVES_BOOTSTRAP_REMEDIATION_ARCHITECTURE_REVIEW_v0.1.md](../architecture/NCVES_BOOTSTRAP_REMEDIATION_ARCHITECTURE_REVIEW_v0.1.md).

The following are REQUIRED BEFORE GATE 9 and remain NOT IMPLEMENTED:
- durable NCVES event store;
- atomic persistence through an NCVES-owned append path;
- concurrent update conflict detection / compare-and-swap;
- crash recovery;
- partial-write recovery and idempotent retry.

The read-only source adapter, freshness recomputation and EAX archive read-back adapter are implemented but not independently verified. Freshness invalidation is computed in memory; durable persistence of invalidation is not implemented. Cross-source verification remains dormant until the owner selects scope. Cycle semantics remain human-reviewed.

## 5. Test and CI evidence

**Latest branch-head verification run:**
- GitHub Actions run: [#49912576193](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49912576193)
- Run number: #83, attempt 1
- Head SHA: `b0dc6b589fed70c1f1117149e025a0caa2c84236`
- Branch: `feature/ncves-bootstrap-audit-remediation`
- Conclusion: SUCCESS
- Discovered / executed / PASS: 81 / 81 / 81
- FAIL: 0; SKIPPED: 0
- Gate output: `NCVES_TEST_GATE_PASS discovered=81 executed=81 skipped=0`
- Registry fixture output: `NCVES_VALIDATION_PASS`
- Evidence artifact: `ncves-bootstrap-evidence`, artifact ID `17050663603`, 2,544 bytes.
- GitHub artifact API digest: `sha256:3347589ec2d9f17919fc6ed3e96582f6733d845279c25a136791061e4623e984`.
- Downloaded ZIP SHA-256, independently recomputed from the actual downloaded bytes: `3347589ec2d9f17919fc6ed3e96582f6733d845279c25a136791061e4623e984` (exact match).
- ZIP contents bind run ID `49912576193`, attempt `1`, branch and exact head SHA `b0dc6b589fed70c1f1117149e025a0caa2c84236`.
- Artifact expires: 2026-12-30T21:45:19Z.
- Runner: GitHub Actions, ubuntu-latest, Python 3.14.

Prior branch-head runs #81 ([49912103791](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49912103791)) and #82 ([49912339857](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49912339857)) also produced evidence artifacts whose downloaded ZIP bytes matched GitHub's SHA-256 metadata.

This establishes live archive-byte integrity for run #83. It does **not** establish that the Python `GitHubArtifactBytesResolver` itself has been executed against the live API; that integration path remains for independent verification.

### Preserved intermediate CI history

Failed runs were not deleted or rewritten:
- [Run #22 / 49876757503](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49876757503), SHA `6c48c3dc6474b82274994554ebdb98e8f51f1437`: first integrated test run exposed catalog variable scope, workflow permission assertion and NCVES-014 mapping issues.
- [Run #61 / 49880147993](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49880147993), SHA `41884c922cfa52ddd05216a35ac88ac5595319d2`: catalog did not yet include two newly added tests; runner SystemExit was not caught.
- [Run #63 / 49880165397](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49880165397), SHA `40a6352430e8c3b1b11ed9c98c0cdb968208ea28`: one remaining catalog omission and SystemExit handling failure.
- [Run #74 / 49881086576](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49881086576), SHA `312ef8d69843e30069db1afd4ce3c9e305945171`: invalid requirement mapping NBR-017 and over-escaped canonical ID regex.
- [Run #75 / 49881427614](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49881427614), SHA `7200e4a0aec40557d63fd112193e26420523a2e6`: remaining invalid NBR-017 catalog mapping.
- Successful intermediate runs include [#25 / 49877009219](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49877009219) and [#65 / 49880547531](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49880547531). They do not replace the final exact-SHA run #76.
- All canceled and intermediate workflow runs remain available in the [branch-filtered Actions history](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions?query=branch%3Afeature%2Fncves-bootstrap-audit-remediation).

## 6. Changed files

The branch comparison from `ef9ae7f8a6e13702394ac4b6df86fe68ac70457d` to the current branch head contains 18 changed files:

- `.github/workflows/ncves-bootstrap.yml`
- `ncves/README.md`
- `ncves/architecture/NCVES_BOOTSTRAP_REMEDIATION_ARCHITECTURE_REVIEW_v0.1.md`
- `ncves/architecture/NCVES_DELIVERABLE_TRACEABILITY_v0.1.md`
- `ncves/engine/authority.py`
- `ncves/engine/cli.py`
- `ncves/engine/eax_archive.py`
- `ncves/engine/freshness.py`
- `ncves/engine/integrity.py`
- `ncves/engine/lifecycle.py`
- `ncves/engine/registry.py`
- `ncves/engine/sources.py`
- `ncves/engine/test_gate.py`
- `ncves/schemas/registry.schema.json`
- `ncves/tests/TEST_CATALOG_v0.1.json`
- `ncves/tests/test_registry.py`
- `ncves/tests/test_remediation.py`
- `ncves/отчет аудитора/NCVES_BOOTSTRAP_REMEDIATION_HANDOFF_v0.1.md`

The branch contains a sequence of individually recorded commits; PR #162 exposes the current commit count and full history. No force-push or history rewrite was used.

## 7. Governance and exclusions

- `main` was not changed.
- No merge, release, deployment or production enforcement occurred.
- `research/ncves-bootstrap` was not changed by remediation.
- PR #161 was not changed.
- The original independent report remains byte-for-byte unchanged.
- `Documents/contracts/canonical/`, ADR-006, NCGS and the Independent Auditor plugin were not modified.
- No individual NAGAPLAS contract was selected or analyzed.
- No repository write permission was added to the workflow.
- No GitHub secrets, rulesets, branch protections or security settings were changed.
- The canonical NAGAPLAS product roadmap was not resolved in the accessible repository state; this task remained limited to the owner-provided NCVES Mandate v2.2.
- The installed completion-control skill's `COMPLETION-STATUS.md` baseline snapshot was unavailable. No 306-item A–Z status was invented or changed.

## 8. Auditor handoff instructions

The Independent Auditor should:
1. Read the immutable original report and Audit Request v0.2.
2. Check out the remediation branch at the final PR head SHA.
3. Reproduce the 81-test gate and registry fixture validation.
4. Independently inspect every AUD-001–008 remediation and the cycle-justification boundary.
5. Independently execute the Python GitHub artifact resolver against a real completed Actions artifact; the run #81 archive bytes have already been downloaded and SHA-256 matched against GitHub artifact API metadata, but the resolver's own live API call path remains unexecuted.
6. Verify OWNER/ENGINEERING/VERIFICATION identity against live GitHub metadata and confirm AUDITOR remains blocked until a trusted mapping is approved.
7. Review the architecture blockers before declaring Gate 9 or Bootstrap acceptance.
8. Issue its own findings and verdict. No finding is pre-accepted by this engineering handoff.

**Final engineering status: PARTIALLY REMEDIATED.**  
The 81-test suite passes on the latest exact branch head, and the actual run #81 artifact archive bytes match GitHub's SHA-256 metadata. AUD-002 auditor identity, live execution of the Python artifact resolver, durable persistence/recovery and independent audit acceptance remain open.
