# HRA-034 — Live GitHub exact-pin resolver for baseline provenance

Date: 2026-12-16
Finding: NCGS-F-026 (Issue #153, HIGH / OPEN)
Test: NCGS-T-320
Change: NCGS-CHG-068
Evidence: NCGS-E-128
Status: PARTIAL / EAX RESEARCH ONLY / NO NORMATIVE CHANGE

## 1. Scope

Implement a read-only GitHub Git-object resolver for the existing `verify_baseline_provenance_artifacts` callback contract. The resolver accepts only an exact GitHub repository URL, full 40-character commit SHA and repository-relative path. It does not resolve branch/tag names.

## 2. Implementation

Added:
- `.github/scripts/ncgs_github_exact_pin_resolver.py`
- `.github/scripts/test_ncgs_github_exact_pin_resolver.py`

The resolver traverses the commit's Git tree by path components, resolves the exact blob object, decodes its base64 content, validates reported size and independently recomputes Git blob SHA-1 before returning bytes. It rejects malformed repository URLs, short commit SHAs, absolute/traversal paths, missing read tokens, truncated tree responses, malformed blobs, size mismatch and blob SHA mismatch. It uses read-only GitHub API calls and caches Git objects within one resolver instance.

The NCGS audit workflow now injects the workflow-scoped `github.token` as `GH_TOKEN` only into the regression-test step, with repository permission `contents: read`. No PAT, repository secret, credential or access-control setting was created or modified.

## 3. Tests and live integration

Nine new unit tests cover exact pin resolution, Git object caching, missing paths, invalid repository URL, short commit SHA, traversal path, truncated trees, blob-content mismatch and missing-token fail-closed behavior.

One live integration test ran in GitHub Actions against private EAX repository content pinned to immutable commit `cbcfe9a1ea94942fda8f8e05c5c9301403479b14`. It resolved:
- source artifact `.github/scripts/ncgs_baseline_manifest.py`, expected Git blob SHA-1 `eb5e96f130b6ffb893234d6fc100474d92ebc93f`;
- evidence artifact `docs/ncgs/reports/NCGS_HRA_026_BASELINE_PROVENANCE_EXACT_PIN_RESOLVER.md`.

It then passed those exact bytes through `verify_baseline_provenance_artifacts`. This is a live same-repository sample, not the complete real NCGS evidence set.

Final code HEAD: `e9a3df468c57ff42d3d1f3884377d63948d393e7`.
- Push run 49729228858/job 153191079513: 810 tests, SUCCESS; exact checkout SHA equals code HEAD; live test PASS.
- NCGS PR run 49729235203/job 153191099261: 838 tests, SUCCESS; PR head SHA equals code HEAD; merge checkout `7459064e5881d10c66602841fef1559f0229b0b2`, parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + code HEAD; live test PASS.
- GigaChat validation 49729235210/job 153191099806: 838 tests, SUCCESS; live test SKIPPED because that runner has no read token; analyze job 153191101570 SKIPPED.

## 4. Failure preservation and correction

Initial adapter run failed:
- Push 49729094502/job 153190638343: 810 tests, failures=2, errors=7.
- NCGS PR 49729100447/job 153190657762: 838 tests, failures=2, errors=6, skipped=1.
- GigaChat validation 49729100477/job 153190657917: same suite failure, live test skipped.

Root causes were a double-escaped dot in the GitHub repository URL regex and a missing-token test that inherited the workflow token. The regex and test isolation were corrected in the next commit; all checks were rerun. No assertion was weakened or test filtered.

## 5. Hard access boundary and remaining work

Both Documents and NAGAPLAS-EAX are private repositories. The EAX workflow's `GITHUB_TOKEN` is scoped to EAX and cannot read the private Documents repository. No cross-repository PAT or secret was created. Therefore:
- live EAX same-repository source/evidence resolution is VERIFIED;
- live cross-repository Documents resolution is BLOCKED by credential scope;
- complete real source-artifact/test-evidence set resolution is NOT EXECUTED;
- the source baseline-manifest schema still does not represent the §14.3 provenance object;
- approved-exception/conflict references remain unresolved;
- no actual Rev0.2.0 bootstrap or pilot baseline was generated.

T-320 remains PARTIAL. F-026 remains HIGH / OPEN. HRA-033's missing Documents metadata/event/schema source package is a separate blocker. No normative Documents source/schema, secret, credential or access control was changed. No NCGS acceptance criterion is closed.

## 6. Owner-controlled next step

If cross-repository live verification is required, the Owner must provision a narrowly scoped, read-only credential for Documents to the EAX workflow through the repository's approved secret-management process. The Engineering Assistant must not create, expose or modify that credential. After authorization, rerun the same exact-pin tests against the Documents canonical source and the complete real evidence set.
