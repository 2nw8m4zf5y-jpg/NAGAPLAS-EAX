# HRA-026 — Baseline Provenance Exact-Pin Resolver

Date: 2026-12-14  
Status: PARTIALLY COMPLETE / EAX RESEARCH ONLY  
Finding: NCGS-F-026  
Test: NCGS-T-320  
Change: NCGS-CHG-058  
Evidence: NCGS-E-117

## 1. Scope and authority

This tranche addresses the gap between provenance shape validation and actual content identity resolution for source artifacts and test-evidence baseline entries. Work is confined to the EAX research branch `research/ncgs-governance-audit-20261213`. No normative Documents source/schema change, production implementation, owner approval, NCGS acceptance closure, merge or release is claimed.

Normative source: Documents PR #4 branch `contracts/120-functions-and-ai-copilot-20261213`, HEAD `1e97bdd17fc838277fa1d0786ca3ef7811460de3`. Rev0.3.2 source blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`; historical Rev0.2.0 blob: `d5daba603be0a4a0ee81073b936bedb9f8170b91`. The current Rev0.3.2 source content was read back at its pinned commit and its blob SHA matched the recorded source identity.

## 2. Normative basis and gap

NCGS §14.3 requires an immutable baseline to identify exact contract IDs/revisions, repository and branch/tag/commit SHA, source-artifact identities, approved exceptions/conflicts and associated test/evidence baseline. A branch name alone is not an immutable baseline. §24.6 separately defines deterministic manifest and registry hashing.

The current source baseline-manifest schema still does not represent the §14.3 provenance object. The EAX immutable candidate adds that object but previously stored only path/blob SHA for source files and opaque ref/SHA-256 pairs for test evidence. That was insufficient to resolve entries when source documents and test evidence lived in different repositories or commits.

## 3. Candidate correction

The EAX candidate schemas now require each source-artifact entry to carry:
- repository URL;
- full 40-character Git commit SHA;
- repository-relative path;
- Git blob SHA-1.

Each test-evidence entry now carries:
- stable evidence ref;
- repository URL;
- full 40-character Git commit SHA;
- repository-relative path;
- SHA-256 of exact file bytes.

This removes the implicit single-repository/single-commit assumption. Branch/tag labels remain descriptive only and are never used as content-resolution pins.

The new `verify_baseline_provenance_artifacts` function accepts a resolver callback with the exact signature `(repository_url, full_commit_sha, path) -> bytes | None`. It:
1. validates the complete provenance shape and canonical ordering;
2. rejects non-canonical paths and malformed repository/commit identities before calling the resolver;
3. fails closed on resolver exceptions, missing objects and non-byte results;
4. computes Git blob SHA-1 over `b"blob " + decimal_length + NUL + exact_bytes` for source artifacts;
5. computes SHA-256 over exact bytes for test evidence;
6. reports every digest mismatch.

The callback contract makes the pin explicit. It does not itself implement a live GitHub API client.

## 4. Regression tests

Seven new tests cover:
- successful resolution of source and evidence bytes at exact repo/commit/path tuples;
- missing source artifact;
- source Git blob digest mismatch;
- test-evidence SHA-256 mismatch;
- non-byte resolver output;
- resolver exception;
- invalid path rejection before any resolver call.

All seven are visible as passing in the exact push log.

## 5. Exact CI evidence

EAX code/test HEAD: `a338240a3ba1dda9f90267edbf8c758c8d24a191`.

| Workflow | Run / job | Checkout | Tests | Result |
|---|---|---|---:|---|
| Push NCGS audit | 49385276122 / 151994532887 | Exact HEAD `a338240a3ba1dda9f90267edbf8c758c8d24a191` | 703 | SUCCESS |
| NCGS PR audit | 49385291216 / 151994587912 | Merge checkout `083027f3d1da897b6d5386853d8f858b0b77c636`; parents main `65627f204275f984e2b133f7a7e912062b7a4a4c` + branch HEAD | 731 | SUCCESS |
| GigaChat validation | 49385291200 / 151994585665 | PR validation | 731 | SUCCESS |
| GigaChat analyze | 49385291200 / 151994588877 | N/A | N/A | SKIPPED |

The 28-test difference between push and PR/GigaChat is due to the PR merge checkout including tests from base main. Results remain tied to their respective checkouts. GigaChat analyze was skipped and is not reported as passed.

## 6. Failure preservation and correction

The following intermediate push runs failed and remain preserved in GitHub Actions:
- 49384500205 on `b10e6e8`: repository URL regex escaping defect;
- 49384671730 on `e05e257`: invalid JSON escape in schema patterns;
- 49384987798 on `a98c8e4`: test-evidence schema block was applied to the wrong provenance member;
- 49385097555 on `305e67f`: JSON Schema regex value had an extra escape.

Each failure was inspected, corrected in a subsequent commit and rerun. None was deleted or treated as a successful result.

## 7. Limitations and verdict

T-320 is PARTIAL, not complete. The resolver is a tested callback contract, but:
- no live GitHub API resolver adapter has been implemented or executed;
- the full real source-artifact and test-evidence set has not been resolved through that adapter;
- the source baseline-manifest schema still lacks the provenance object;
- approved-exception/conflict references are not resolved by this T-320 resolver;
- no actual Rev0.2.0 bootstrap or pilot baseline was generated.

F-026 remains OPEN / PARTIALLY MITIGATED in the EAX candidate. T-320 remains PARTIAL. The Master Test Register remains DRAFT / NOT FROZEN. No NCGS acceptance criterion is closed. No normative Documents file/schema was changed. Documents PR #4 and EAX PR #96 remain OPEN / DRAFT / UNMERGED.

## 8. Next bounded operation

Proceed to T-321: authenticate `guard_context` provenance against exact contract metadata and event identity. Caller-supplied context must remain untrusted until those bindings are verified.

## 9. Documents synchronization

A separate NON-NORMATIVE memo is persisted in Documents PR #4:
- Path: `contracts/NCGS/research/NCGS_AUDIT_SYNC_2026-12-14_HRA-026.md`.
- Documents commit `67fedf396a6befb6e3ae4175267362ec724202de`.
- Memo blob `d324af33ac43f909be4c79960f898092a129a179`; exact read-back verified.
- Documents push run 49386147185/job 151997619065 and PR run 49386162312/job 151997668903: 13 tests each, SUCCESS.
- Rev0.3.2 source blob `2eab2b84e087d60aba96e736aa000d7ae119d95d` and historical Rev0.2.0 source blob `d5daba603be0a4a0ee81073b936bedb9f8170b91` remain unchanged.
- Documents PR #4 remains OPEN / DRAFT / UNMERGED.

This sidecar is not a normative amendment or approval.
