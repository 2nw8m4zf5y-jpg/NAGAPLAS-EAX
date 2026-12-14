# HRA-017 — NCGS normative source spec_hash computation

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Related: §24.4, §27, NCGS-AC-016, EAX-SRC-001
Normative source: Documents PR #4 source blob 2eab2b84e087d60aba96e736aa000d7ae119d95d
Exact EAX mirror: docs/ncgs/source/revisions/Rev0.3.2-candidate-02/NCGS_Contract_Governance_Standard_Rev0.3.2.md
Status: CANONICALIZATION ORACLE ADDED / CI PENDING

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
