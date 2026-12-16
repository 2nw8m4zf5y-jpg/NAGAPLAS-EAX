# HRA-037 — Semantic revision-diff and migration-evidence candidate

Date: 2026-12-16  
Mission: NAGAPLAS-NCGS-AUDIT-001  
Finding: NCGS-F-029 (Issue #156)  
Test: NCGS-T-326  
Source clauses: §§13, 13.1, 14.1, 14.2, 24.6  
Related: T-315 / E-109; T-327 / AC-018  
Status: EAX RESEARCH CANDIDATE / EXACT-HEAD CI VERIFIED / REAL REVISION DIFF NOT VERIFIED

## 1. Canonical source and revision availability

Canonical source remains Documents main:
- Repository: `2nw8m4zf5y-jpg/Documents`
- Path: `contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`
- Documents main commit: `32c829fca9c33a6fcc44867ee819f3586f3a6679`
- Canonical Markdown blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`

The EAX source manifest `docs/ncgs/source/revisions/Rev0.3.2-canonical-main/source-manifest.json` (blob `7780aed4c89b6451d8c56e8e04188c40af539053`) points to an immutable EAX research snapshot whose blob is exactly `2eab2b84e087d60aba96e736aa000d7ae119d95d`. Documents main contains no prior canonical NCGS revision file to serve as a real predecessor. Therefore this work cannot claim an actual Rev0.3.1 → Rev0.3.2 or earlier revision diff.

## 2. Candidate implementation

Added:
- `.github/scripts/ncgs_semantic_revision_diff_oracle.py` — blob `150babfa046fbf86d951aaf6b43fda37cd530983`.
- `.github/scripts/test_ncgs_semantic_revision_diff.py` — final blob `a7192931faa1326cfa7ab1a32f47cb06e06969b0`.
- `docs/ncgs/candidate/semantic-revision-diff-candidate.schema.json` — blob `42580d78fa100ff11917724a6c4918a98c833d90`.

The candidate:
1. hashes exact before/after source bytes with SHA-256;
2. extracts numbered Markdown clause blocks and the preamble, ignoring headings inside fenced code blocks;
3. computes the actual changed-section set and requires the manifest to list every changed section exactly once;
4. checks per-section before/after hashes and rejects invented unchanged sections;
5. rejects unknown or malformed semantic-impact declarations;
6. maps BREAKING → MAJOR, BACKWARD_COMPATIBLE → MINOR, and exclusively NON_NORMATIVE changes → PATCH, with BREAKING taking precedence in mixed change sets;
7. checks the SemVer increment against the derived class, consistent with the existing T-315 lineage candidate;
8. requires migration strategy, consumer inventory, regression/compatibility tests and an Owner-approval reference for MAJOR; compatibility-impact and compatibility-test references for MINOR; and an explicit no-semantic-change review reference for PATCH;
9. requires change-record, approval-decision, reviewer and transitive-impact references.

The parser was tested against the exact pinned current Rev0.3.2 source snapshot: Git blob SHA-1 matches the source manifest, and parsed sections include 13.1, 14.1 and 24.6.

## 3. Regression coverage

Twenty-four tests cover:
- valid MAJOR, MINOR and PATCH declarations;
- breaking precedence in mixed change sets;
- class/impact mismatches;
- missing or unlisted changed sections;
- invented unchanged sections;
- source and section hash mismatch;
- unresolved semantic impact;
- missing migration, consumer inventory, tests or Owner-approval reference;
- version-increment and predecessor mismatch;
- duplicate section identifiers;
- fenced-code heading exclusion;
- preamble change coverage;
- schema strictness and malformed/unhashable values;
- exact pinned current canonical source snapshot identity and section parsing.

The semantic impact itself remains a reviewer/Owner declaration. This oracle does not infer meaning from natural-language prose. It validates consistency and presence of references; it does not authenticate or resolve those references.

## 4. Exact-head CI

Implementation/test branch HEAD: `214efd908d5897e14545d802739d223f8c42e7ee`.

- Push run [49739027996](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49739027996), job 153223000228: SUCCESS; 847 tests; checked-out SHA equals exact branch HEAD.
- NCGS PR run [49739034564](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49739034564), job 153223019428: SUCCESS; 875 tests; PR head equals exact branch HEAD; merge checkout `67c2c8fb02fee01d47043555695f55c3ee86dee0`, parents EAX main `65627f204275f984e2b133f7a7e912062b7a4a4c` and tested branch HEAD.
- GigaChat validation [49739034354](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49739034354), job 153223018908: SUCCESS; 875 tests; 2 skipped; analyze SKIPPED.

## 5. Remaining gaps and disposition

T-326 remains PARTIAL and F-029 remains OPEN. No actual predecessor revision is available in Documents main, so no real revision-to-revision semantic diff, affected-consumer inventory, migration rollout or compatibility result was verified. The current source snapshot test validates parser coverage only, not a historical diff. References are nonempty structural identifiers; their external records, signatures and authority are not resolved/authenticated here. A PATCH declaration's no-semantic-change assertion requires independent human review.

T-315 remains PARTIAL. No canonical source, metadata, event chain, approval record or lifecycle state was modified. No Owner approval, independent audit closure, acceptance closure or activation is claimed. MTR remains DRAFT / NOT FROZEN.
