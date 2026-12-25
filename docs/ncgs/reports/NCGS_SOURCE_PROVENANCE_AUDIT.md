# NCGS Source Provenance Audit

Date: 2026-12-14
Scope: current NCGS normative source and EAX source snapshots
Status: EXACT SOURCE COPY IDENTIFIED / HISTORICAL DRIFT RECORDED

## Documents normative working source

- Repository: 2nw8m4zf5y-jpg/Documents
- Branch: contracts/120-functions-and-ai-copilot-20261213
- PR: #4 OPEN / DRAFT / UNMERGED
- Path: contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
- Git blob SHA: 2eab2b84e087d60aba96e736aa000d7ae119d95d
- Text size: 76,460 characters; 1,068 lines
- Declared revision in heading/table: Rev0.3.2
- Status in README: PROPOSED / NOT OWNER-APPROVED

Documents/main does not contain NCGS. The PR branch is the current normative working source; it is not a merged or owner-approved release.

## EAX source copies

1. docs/ncgs/source/revisions/Rev0.3.2-candidate-02/NCGS_Contract_Governance_Standard_Rev0.3.2.md
   - Blob SHA: 2eab2b84e087d60aba96e736aa000d7ae119d95d
   - Exact text equality with Documents source: YES.

2. docs/ncgs/source/revisions/Rev0.3.2/NCGS_Contract_Governance_Standard_Rev0.3.2.md
   - Blob SHA: ada08305479286482475d92a43a09bcbe681f9d6
   - Exact text equality: NO.
   - Exactly one differing line observed:
     - line 1004, Documents: "## 27. Rev0.3.2 revision identity and external lifecycle record"
     - line 1004, EAX snapshot: "## 27. Rev0.3.1 revision identity and external lifecycle record"

The stale snapshot is retained unchanged to preserve its history. It is not treated as the normative source. The candidate-02 EAX copy is the exact source copy.

## Repository inventory

Documents PR #4 recursive tree: 35 entries. No NCGS metadata sidecar and no lifecycle events directory/records are present. Documents/main lacks the NCGS source entirely.

EAX research tree includes both source snapshots and the audit artifacts. The separate stale snapshot is not silently rewritten.

## Roadmap inventory

No canonical roadmap or A-Z operational ledger path was found in the recursive trees of NAGAPLAS-EAX research or Documents PR #4. No A-Z item is marked complete or changed on this evidence. Product-roadmap linkage remains UNKNOWN until the canonical roadmap source is identified.

## Conclusion

The normative working source is unambiguous: Documents PR #4 source file, blob 2eab2b84e087d60aba96e736aa000d7ae119d95d. EAX candidate-02 is its exact mirror. The other Rev0.3.2 path is a stale one-line snapshot and must not be used for normative claims. No normative source or Documents branch was modified.


## §24.4 spec_hash computation

EAX candidate-02 exact mirror was processed by the §24.4 canonicalizer in CI. Result:

- spec_hash: 75bee5d0a8d94878eea32b777e0dfadab545b67a2372878bf3bd92f8f756926a
- Raw SHA-256: same value.
- Raw bytes: 76,574.
- splitlines count: 1,067.
- UTF-8 BOM: absent (tested).
- CRLF/bare CR: none required for canonicalization (raw and canonical digest identical).

The Git blob SHA remains 2eab2b84e087d60aba96e736aa000d7ae119d95d. Git blob SHA and spec_hash are different identifiers. No metadata sidecar was created in Documents.

## 2026-12-14 — HRA-025 source identity recheck

The Documents working source was read back again before research synchronization:
- Documents PR #4 branch HEAD: 3250d017b83ae67d3f2e97bdfa0fb4641f070054.
- Rev0.3.2 source blob: 2eab2b84e087d60aba96e736aa000d7ae119d95d.
- Historical Rev0.2.0 source blob: d5daba603be0a4a0ee81073b936bedb9f8170b91.
- Rev0.3.2 spec_hash: 75bee5d0a8d94878eea32b777e0dfadab545b67a2372878bf3bd92f8f756926a.
- Documents PR #4 remains OPEN / DRAFT / UNMERGED.

No normative source file or source schema was modified by HRA-025. The EAX research branch adds a separate audit report and candidate-only corrections. A separate non-normative synchronization memo is planned under contracts/NCGS/research/; it must not be mistaken for an approved contract revision.


## 2026-12-14 — Documents research sidecar read-back

The separate HRA-025 note is now persisted at contracts/NCGS/research/NCGS_AUDIT_SYNC_2026-12-14_HRA-025.md, Documents commit 1e97bdd17fc838277fa1d0786ca3ef7811460de3, blob 3b2095e7801859534e553dcbdb446cad3f62194b. Push and PR validation runs 49378877754 and 49378894880 each passed 13 tests. The Rev0.3.2 and Rev0.2.0 source blobs remain identical to the pre-memo read-back. The memo is NON-NORMATIVE and does not amend the contract.
