# HRA-017 — NCGS normative source spec_hash computation

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Related: §24.4, §27, NCGS-AC-016, EAX-SRC-001
Normative source: Documents PR #4 source blob 2eab2b84e087d60aba96e736aa000d7ae119d95d
Exact EAX mirror: docs/ncgs/source/revisions/Rev0.3.2-candidate-02/NCGS_Contract_Governance_Standard_Rev0.3.2.md
Status: CANONICALIZATION ORACLE ADDED / VERIFIED BY E-073

## 1. Normative rule

NCGS §24.4 defines spec_hash as SHA-256 of the normative Markdown after:
1. requiring UTF-8 without BOM;
2. rejecting invalid UTF-8;
3. normalizing CRLF and bare CR line endings to LF;
4. preserving all other code points, trailing spaces, indentation, blank lines, tabs and Unicode normalization form;
5. encoding the resulting text as UTF-8 and computing SHA-256.

The Git blob SHA is a repository identity and MUST NOT substitute for spec_hash.

## 2. Source identity

Documents PR #4 source blob 2eab2b84e087d60aba96e736aa000d7ae119d95d is byte-text-identical to the EAX candidate-02 mirror. The EAX Rev0.3.2 historical snapshot is not used because it differs at line 1004.

## 3. Executable verification

Added:
- .github/scripts/ncgs_spec_hash.py
- .github/scripts/test_ncgs_spec_hash.py

Tests cover CRLF/bare-CR normalization, preservation of trailing spaces/tabs/blank lines, preservation of Unicode normalization form, BOM rejection, invalid UTF-8 rejection, type strictness, and exact spec_hash computation for the source mirror.

The test prints spec_hash, raw SHA-256, byte count and line count. Since the EAX candidate-02 file has the same Git blob SHA as the Documents source, its computed spec_hash applies to the Documents source bytes under §24.4.

## 4. Limits

The computed spec_hash is an immutable revision identifier only. It does not create the missing metadata sidecar, event chain, approval decision or lifecycle state. Documents/main still lacks the source; PR #4 remains DRAFT / OPEN / UNMERGED. NCGS remains PROPOSED / NOT OWNER-APPROVED.

No Documents normative source is modified.


## 5. Exact-head CI result — E-073

EAX HEAD 4331c627d461bc30343b821e1c04d1a6b8a51228: push run 49257253705/job 151541969284 SUCCESS, 473 tests; NCGS PR run 49257264703/job 151542006426 SUCCESS, 501 tests; GigaChat Runner PR run 49257264539/job 151542005775 SUCCESS, 501 tests. All seven source-hash tests passed and all three runs emitted the same digest:

`spec_hash = 75bee5d0a8d94878eea32b777e0dfadab545b67a2372878bf3bd92f8f756926a`

Raw SHA-256 equals canonical SHA-256. The source has 76,574 raw bytes and 1,067 split lines. The digest is recorded in EAX evidence only; the Documents metadata sidecar is absent.
