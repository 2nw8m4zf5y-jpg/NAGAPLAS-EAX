# PH-00 GigaChat Audit Trigger and Input-Fidelity Record 002

**Classification:** NON-NORMATIVE AUDIT-TRANSPORT EVIDENCE / NOT ACCEPTANCE  
**Target:** NCVES Rev0.3 / PH-00, PR #165  
**Working branch:** `engineering/ncves-ph00-runner-fix-20261219`  
**Prior branch HEAD:** `502717e81e6a0cfa12d8956cc74e5b66924ecce6`

## 1. Observed GigaChat attempts

- Issue #166 / GigaChat Issue Runner #1343 / run ID `50445624714`: workflow SUCCESS, but only five Markdown/JSON evidence documents were passed. All requested Python implementation and test files were excluded. The response nevertheless described the implementation without receiving its source. It is not a code audit.
- Issue #167 / run #1344 failed with a bridge `ValueError` before a report was accepted.
- Issue #167 retry / run #1348 / run ID `50445800528`: workflow SUCCESS. One Markdown evidence file was transmitted. The response claimed adapter implementations were verified, but the actual source-code files were not in the file manifest. The claims about adapter correctness and tests are unsupported.
- Issue #171 / run #1349 / run ID `50445879907`: workflow SUCCESS. One Markdown evidence file was transmitted. The response reported a missing `observation_type` validation at `functional_runner.py:30-33`. This is contradicted by the source: `EXECUTION_OBSERVATION_TYPES` maps each execution class, and `validate_execution_classification` compares `observation.get("observation_type")` with the expected type. This GigaChat finding is rejected as factually false.
- Runs #1345 and #1346 were cancelled by the workflow concurrency queue. Run #1347 failed. No result from those runs is accepted as an audit verdict.

## 2. Confirmed bridge defect and bounded correction

At branch HEAD `502717e81e6a0cfa12d8956cc74e5b66924ecce6`, `.github/scripts/gigachat_issue_runner.py::allowed` did not include the `.py` suffix. Consequently the NCVES Python runner, adapters, preflight and regression tests could not be selected by the source reader.

At commit `8406292e8f1cdd4ca3408a87d1d52ea93af455ab` the bridge was changed on this feature branch only:

- `.github/scripts/gigachat_issue_runner.py`: added `.py` to the permitted source suffixes.
- `.github/scripts/gigachat_issue_runner.py`: raised the per-file numbered-text cap from 16,000 to 30,000 characters so the 23,905-character `functional_runner.py` can be passed without per-file truncation.
- `.github/scripts/test_gigachat_issue_runner.py`: added regression checks that an NCVES Python source path is allowed and the per-file limit can carry the full runner.

Blob identities:
- bridge source: `762b58ece484b53691c564c171d65739f73a1d3f`
- bridge regression tests: `e7f26fb552c321184b9cfd9345478aaea724f7a7`

This change is IMPLEMENTED / NOT YET VERIFIED. It does not modify NCVES runtime files, frozen register v0.3.2, canonical Documents contracts, or main.

## 3. Corrected audit request

Issue #171 was edited to request only:
- `ncves/roadmap-rev03/functional_runner.py`
- `ncves/roadmap-rev03/NCVES_REV03_250_CASE_ARTIFACT_INTEGRITY_REVIEW_v0.1.md`

The issue body now requires a forensic, source-backed review and explicitly rejects generic claims, unexecuted tests, or unsupported findings.

The normal issue workflow on default branch `main` still uses the old allowlist. The NCVES fallback workflow on the working branch is the required route after a commit with the exact marker `[GIGACHAT-AUDIT #171]`. It validates bridge syntax and regression tests, then invokes the read-only GigaChat runner against the owner-authored Issue.

## 4. Audit status

- External GigaChat API: previously invoked successfully.
- Source-input fidelity: FAILED on prior attempts.
- Prior GigaChat findings: NOT ACCEPTED; at least one is contradicted by the exact source.
- Python allowlist correction: IMPLEMENTED / NOT VERIFIED.
- Corrected fallback invocation: PENDING.
- Independent case verdicts: 0/250.
- Locator semantic verdicts: 0/17.
- PH-00: OPEN / BLOCKED / NOT ACCEPTED.
- PR #165: OPEN / DRAFT / NOT MERGED.

This record does not claim GigaChat has independently verified NCVES.

## 5. GigaChat core-runner source review

- Issue #171 was re-scoped to explicit `functional_runner.py` and the small artifact-integrity review document.
- NCVES fallback Run #38 / ID `50446188070` completed SUCCESS on branch commit `31999d326e33b11faa0eac276e2c9a81c07e1491`.
- Bridge syntax and full `.github/scripts` regression suite passed in the fallback workflow before the GigaChat call.
- GigaChat received `functional_runner.py` in full (local numbered lines 0001–0341) and the artifact-integrity review document. It returned NO FINDINGS for the core runner review.
- Runtime tests were NOT EXECUTED by GigaChat; no per-case oracle verdicts were issued. This is a bounded source review only, not functional acceptance or 250-case independent verification.


## 6. Correction: branch allowlist versus default-branch control plane

The earlier statement in §2 that commit 8406292 added Python support to the working-branch allowlist was inaccurate. Exact source comparison establishes:

- At prior branch HEAD `502717e81e6a0cfa12d8956cc74e5b66924ecce6`, the feature-branch `allowed()` already included `.py`.
- The default-branch `main` runner at control-plane SHA `65627f204275f984e2b133f7a7e912062b7a4a4c` did not include `.py`.
- Normal Issue workflows execute the runner from `main`; the fallback workflow checks out the selected NCVES working branch. The default workflow therefore excluded Python files even though the feature-branch runner allowed them.
- Commit `8406292e8f1cdd4ca3408a87d1d52ea93af455ab` added a redundant duplicate `.py` suffix and regression coverage, while the meaningful input-capacity change was raising `MAX_FILE_CHARS` from 16,000 to 30,000.
- Commit `a89ca2cd276c8201b7d04c0387c5cfc72e6322d7` raised the per-file cap to 60,000, sufficient for the 56,790-character numbered source of `adapters/remaining.py`.

The redundant trailing `.py` entry is removed in this successor commit. The original source-transport issue is attributed to the default-main versus feature-branch runner difference, not absence of `.py` in the feature branch.

## 7. GigaChat remaining-adapter attempt

- Fallback Run #39 / ID `50446319870` executed on branch commit `a89ca2cd276c8201b7d04c0387c5cfc72e6322d7`.
- The workflow transmitted both `adapters/remaining.py` and the artifact-integrity review document. The numbered Python source fit under the 60,000-character per-file cap.
- GigaChat-2 returned a generic 317-token response without any exact source citation. The quality gate rejected it with `NO_EXACT_SOURCE_CITATIONS`; no report was accepted.
- Diagnostic artifact ID `17292752151`, ZIP SHA-256 `e199cd990731bf47c12bcd4b4d7764bc19e9d3e1e7035c49ccda6d3d43c74d55`.
- No findings or no-findings verdict from this attempt are accepted. Runtime tests and independent per-case verdicts remain NOT ISSUED by GigaChat.


## 8. GigaChat specialized-adapter review

- Issue #172 / NCVES fallback Run #40 / ID `50446708380` completed SUCCESS on branch commit `a862442aa529b6b7bbce9380a5b9f595f770ec6d`.
- Bridge syntax and regression tests: **272 tests passed**, 0 failures.
- GigaChat-2 received four files: `adapters/dep01.py`, `adapters/ncgs_obligation.py`, `adapters/ncgs_review.py`, and the artifact-integrity review document.
- GigaChat returned NO FINDINGS for the three specialized adapter modules. This is a bounded source review only; its response did not provide detailed per-function line citations. Runtime tests were not run by GigaChat and no per-case oracle verdicts were issued.
- The default-main Issue Runner #1353 on the same Issue did not pass Python source files; the fallback Run #40 did pass all four requested files from the feature branch.

