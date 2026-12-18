# PH-00 Source Provenance Excerpts v0.2

**NON-NORMATIVE VERBATIM JSON EXCERPTS / READ-ONLY.** All excerpts are exact slices from the identified source blobs. They are PH-00 source-recovery inputs, not a broader NCGS or lifecycle audit.

## Recovery snapshot

Source: `ncves/roadmap-rev03/sources/NCVES_RM_PHASE00_SOURCE_RECOVERY_SNAPSHOT_v0.1.json`; blob `2d62690f9e06d86066db275ee783c681de45a3d2`.

### Captured target identity, lines 8-12
```json
{
    "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
    "branch": "engineering/ncves-supreme-remediation-20261218",
    "head_sha": "3b3e1dfefcf33fdedab112fb096e92da4f048650"
  }
```

### Governing PH-00 specification identity, lines 13-20
```json
{
    "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
    "path": "ncves/roadmap-rev03/sources/SRC-NCVES-PHASE-GATE-SPEC-v0.2.md",
    "source_commit_sha": "c8e2655b1bdcfde2eec54f4d8671d011a280a33c",
    "blob_sha": "9c203d4d1f5612e6d57e73712152ca579c88affd",
    "phase_id": "PH-00",
    "required_document_count": 9
  }
```

### Source baseline identity, lines 21-27
```json
{
    "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
    "path": "ncves/roadmap-rev02/NCVES_RM_SOURCE_BASELINE_v0.3.json",
    "observed_commit_sha": "3b3e1dfefcf33fdedab112fb096e92da4f048650",
    "blob_sha": "d6afa98f967a3fe2fa60ba14df8ce8f62b092217",
    "captured_at_utc": "2026-12-17T08:30:09.250Z"
  }
```

### PH-00 source records, lines 28-141
```json
[
    {
      "id": "NCGS",
      "repository": "2nw8m4zf5y-jpg/Documents",
      "path": "contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md",
      "observed_ref": "ecbdbd8784aa63882b3ae900c39596fce8a330b3",
      "observed_commit_sha": "ecbdbd8784aa63882b3ae900c39596fce8a330b3",
      "expected_blob_sha": "2eab2b84e087d60aba96e736aa000d7ae119d95d",
      "observed_blob_sha": "2eab2b84e087d60aba96e736aa000d7ae119d95d",
      "retrieval_status": "VERIFIED",
      "approval": "UNKNOWN / NOT VERIFIED",
      "activation": "UNKNOWN / NOT VERIFIED"
    },
    {
      "id": "Mandate_v1",
      "repository": "2nw8m4zf5y-jpg/Documents",
      "path": "Prompts/002_NCVES.md",
      "observed_ref": "ecbdbd8784aa63882b3ae900c39596fce8a330b3",
      "observed_commit_sha": "ecbdbd8784aa63882b3ae900c39596fce8a330b3",
      "expected_blob_sha": "cdd575404e3501025fb6ebb32f206177e1c6e140",
      "observed_blob_sha": "cdd575404e3501025fb6ebb32f206177e1c6e140",
      "retrieval_status": "VERIFIED",
      "status": "PROPOSED / NOT APPROVED"
    },
    {
      "id": "Mandate_v2_2",
      "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
      "path": "ncves/NCVES_Architecture_Mandate_v2.2.md",
      "observed_ref": "aa98dde2e23dda5b1445743da411542540d57934",
      "observed_commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "expected_blob_sha": "ca403eef0038da3d074d17f020893925d98ba2b2",
      "observed_blob_sha": "ca403eef0038da3d074d17f020893925d98ba2b2",
      "retrieval_status": "VERIFIED",
      "status": "PROPOSED / NOT APPROVED"
    },
    {
      "id": "Roadmap_v0_1",
      "repository": "2nw8m4zf5y-jpg/Documents",
      "path": "дорожные карты контрактов/NCVES_Contract_Roadmap_Rev0.1.md",
      "baseline_commit_sha": "4b31f6ac68ace5670d7766883849a557c64b19f3",
      "observed_ref": "f0c25332fbb29bcbea381e39d7840e3740464ab7",
      "observed_commit_sha": "f0c25332fbb29bcbea381e39d7840e3740464ab7",
      "expected_blob_sha": "57ac3a1b873e8aff555ae500aa503398c8b1dc51",
      "observed_blob_sha": "57ac3a1b873e8aff555ae500aa503398c8b1dc51",
      "retrieval_status": "VERIFIED_ON_OPEN_PR8_HEAD_NOT_DOCUMENTS_MAIN",
      "status": "DRAFT / NOT APPROVED"
    },
    {
      "id": "Roadmap_audit_v1",
      "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
      "path": "ncves/отчет аудитора/NCVES_RM_AUDIT_001_Independent_Audit_Report_v1.0.md",
      "observed_ref": "aa98dde2e23dda5b1445743da411542540d57934",
      "observed_commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "expected_blob_sha": "dbd076dd15215aa0b0efd5c434ae1be32c0c7970",
      "observed_blob_sha": "dbd076dd15215aa0b0efd5c434ae1be32c0c7970",
      "retrieval_status": "VERIFIED",
      "status": "INDEPENDENT AUDIT / CORRECTIONS REQUIRED"
    },
    {
      "id": "Bootstrap_Audit_v0_1",
      "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
      "path": "ncves/отчет аудитора/NCVES_BOOTSTRAP_INDEPENDENT_AUDIT_REPORT_v0.1.md",
      "observed_ref": "aa98dde2e23dda5b1445743da411542540d57934",
      "observed_commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "expected_blob_sha": "3f134dd8131e8274b8f2e716476b6ac654b519ed",
      "observed_blob_sha": "3f134dd8131e8274b8f2e716476b6ac654b519ed",
      "retrieval_status": "VERIFIED",
      "status": "HISTORICAL AUDIT / FAIL AT HISTORICAL TARGET SHA"
    },
    {
      "id": "Persistence_Audit_v0_1",
      "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
      "path": "ncves/отчет аудитора/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.1.md",
      "observed_ref": "aa98dde2e23dda5b1445743da411542540d57934",
      "observed_commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "expected_blob_sha": "b31eb5d980f7105925d6c8f120053ebb6057f844",
      "observed_blob_sha": "b31eb5d980f7105925d6c8f120053ebb6057f844",
      "retrieval_status": "VERIFIED",
      "status": "HISTORICAL / RETAINED"
    },
    {
      "id": "Persistence_Audit_v0_2",
      "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
      "path": "ncves/отчет аудитора/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.2.md",
      "observed_ref": "aa98dde2e23dda5b1445743da411542540d57934",
      "observed_commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "expected_blob_sha": "79f15b00e1cc6d0a21b3eab32277961b1a59cb15",
      "observed_blob_sha": "79f15b00e1cc6d0a21b3eab32277961b1a59cb15",
      "retrieval_status": "VERIFIED",
      "status": "INDEPENDENT AUDIT / F-007 F-008 HIGH OPEN; GATE 9 BLOCKED"
    },
    {
      "id": "Deliverable_Traceability_v0_1",
      "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
      "path": "ncves/architecture/NCVES_DELIVERABLE_TRACEABILITY_v0.1.md",
      "observed_ref": "aa98dde2e23dda5b1445743da411542540d57934",
      "observed_commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "expected_blob_sha": "7d4baf5b17305e2aae8640d33c4f95ecf66e3e17",
      "observed_blob_sha": "7d4baf5b17305e2aae8640d33c4f95ecf66e3e17",
      "retrieval_status": "VERIFIED",
      "status": "RESEARCH INVENTORY / NOT APPROVED"
    },
    {
      "id": "Test_Catalog_v0_1",
      "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
      "path": "ncves/tests/TEST_CATALOG_v0.1.json",
      "observed_ref": "aa98dde2e23dda5b1445743da411542540d57934",
      "observed_commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "expected_blob_sha": "0ee4a83b72d0264171e3ceab4a203afc3423ca7a",
      "observed_blob_sha": "0ee4a83b72d0264171e3ceab4a203afc3423ca7a",
      "retrieval_status": "VERIFIED",
      "status": "TEST SPECIFICATION"
    }
  ]
```

### Source-set reconciliation, lines 239-245
```json
{
    "spec_required_document_count": 9,
    "baseline_source_record_count": 10,
    "verified_baseline_source_records": 10,
    "status": "UNDERSPECIFIED",
    "blocker": "The PH-00 specification says nine required documents, while the pinned Rev02 source baseline contains ten source_records. No authoritative exclusion/inclusion rule was found; do not silently choose nine."
  }
```

### Drift findings, lines 246-267
```json
[
    {
      "id": "PH00-DRIFT-001",
      "status": "CONFIRMED",
      "detail": "The prior source baseline records Documents PR #8 head 901a54b09d0f33e7456327988ea117c849efc188; live PR #8 head is f0c25332fbb29bcbea381e39d7840e3740464ab7. The current head is independently read back and the PR branch is still open/draft."
    },
    {
      "id": "PH00-DRIFT-002",
      "status": "CONFIRMED",
      "detail": "The prior source baseline records EAX PR #163 head 2e3fd39e50e26bdf771824269fb3a9886878050c; live PR #163 head is 05b0d795640a71160c3808cc0306a2565430d502. The current PR head branch matches the live PR metadata."
    },
    {
      "id": "PH00-DRIFT-003",
      "status": "CONFIRMED",
      "detail": "EAX PR #162 base SHA ef9ae7f8a6e13702394ac4b6df86fe68ac70457d differs from live research/ncves-bootstrap HEAD aa98dde2e23dda5b1445743da411542540d57934. No rebase/retarget was performed."
    },
    {
      "id": "PH00-DRIFT-004",
      "status": "CONFIRMED",
      "detail": "Documents main contains the canonical NCGS and Mandate v1 source files but not the Roadmap Rev0.1 path; the same Roadmap Rev0.1 file is present on open draft PR #8 with the pinned blob SHA."
    }
  ]
```

## Rev0.2 source baseline

Source: `ncves/roadmap-rev02/NCVES_RM_SOURCE_BASELINE_v0.3.json`; blob `d6afa98f967a3fe2fa60ba14df8ce8f62b092217`.

### Source records, lines 36-131
```json
{
    "NCGS": {
      "path": "Documents/contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md",
      "commit_sha": "ecbdbd8784aa63882b3ae900c39596fce8a330b3",
      "blob_sha": "2eab2b84e087d60aba96e736aa000d7ae119d95d",
      "revision": "0.3.2",
      "approval": "UNKNOWN / NOT VERIFIED",
      "activation": "UNKNOWN / NOT VERIFIED"
    },
    "Mandate_v1": {
      "path": "Documents/Prompts/002_NCVES.md",
      "commit_sha": "ecbdbd8784aa63882b3ae900c39596fce8a330b3",
      "blob_sha": "cdd575404e3501025fb6ebb32f206177e1c6e140",
      "revision": "v1.0",
      "status": "PROPOSED / NOT APPROVED"
    },
    "Mandate_v2_2": {
      "path": "NAGAPLAS-EAX/ncves/NCVES_Architecture_Mandate_v2.2.md",
      "commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "blob_sha": "ca403eef0038da3d074d17f020893925d98ba2b2",
      "revision": "v2.2",
      "status": "PROPOSED / NOT APPROVED"
    },
    "Roadmap_v0_1": {
      "path": "Documents/дорожные карты контрактов/NCVES_Contract_Roadmap_Rev0.1.md",
      "commit_sha": "4b31f6ac68ace5670d7766883849a557c64b19f3",
      "blob_sha": "57ac3a1b873e8aff555ae500aa503398c8b1dc51",
      "status": "DRAFT / NOT APPROVED"
    },
    "Roadmap_audit_v1": {
      "path": "NAGAPLAS-EAX/ncves/отчет аудитора/NCVES_RM_AUDIT_001_Independent_Audit_Report_v1.0.md",
      "commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "blob_sha": "dbd076dd15215aa0b0efd5c434ae1be32c0c7970",
      "status": "INDEPENDENT AUDIT / CORRECTIONS REQUIRED"
    },
    "Bootstrap_Audit_v0_1": {
      "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
      "path": "ncves/отчет аудитора/NCVES_BOOTSTRAP_INDEPENDENT_AUDIT_REPORT_v0.1.md",
      "ref": "research/ncves-bootstrap",
      "commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "blob_sha": "3f134dd8131e8274b8f2e716476b6ac654b519ed",
      "revision": "0.1",
      "approval_status": "HISTORICAL AUDIT",
      "lifecycle_status": "FAIL AT HISTORICAL TARGET SHA",
      "retrieved_at_utc": "UNKNOWN / NOT EXPOSED",
      "verification_status": "VERIFIED"
    },
    "Persistence_Audit_v0_1": {
      "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
      "path": "ncves/отчет аудитора/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.1.md",
      "ref": "research/ncves-bootstrap",
      "commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "blob_sha": "b31eb5d980f7105925d6c8f120053ebb6057f844",
      "revision": "0.1",
      "approval_status": "HISTORICAL AUDIT",
      "lifecycle_status": "HISTORICAL / RETAINED",
      "retrieved_at_utc": "UNKNOWN / NOT EXPOSED",
      "verification_status": "VERIFIED"
    },
    "Persistence_Audit_v0_2": {
      "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
      "path": "ncves/отчет аудитора/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.2.md",
      "ref": "research/ncves-bootstrap",
      "commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "blob_sha": "79f15b00e1cc6d0a21b3eab32277961b1a59cb15",
      "revision": "0.2",
      "approval_status": "INDEPENDENT AUDIT",
      "lifecycle_status": "F-007/F-008 HIGH OPEN; GATE 9 BLOCKED",
      "retrieved_at_utc": "UNKNOWN / NOT EXPOSED",
      "verification_status": "VERIFIED"
    },
    "Deliverable_Traceability_v0_1": {
      "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
      "path": "ncves/architecture/NCVES_DELIVERABLE_TRACEABILITY_v0.1.md",
      "ref": "research/ncves-bootstrap",
      "commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "blob_sha": "7d4baf5b17305e2aae8640d33c4f95ecf66e3e17",
      "revision": "0.1",
      "approval_status": "RESEARCH INVENTORY / NOT APPROVED",
      "lifecycle_status": "V2.2 PHASE A",
      "retrieved_at_utc": "UNKNOWN / NOT EXPOSED",
      "verification_status": "VERIFIED"
    },
    "Test_Catalog_v0_1": {
      "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
      "path": "ncves/tests/TEST_CATALOG_v0.1.json",
      "ref": "research/ncves-bootstrap",
      "commit_sha": "aa98dde2e23dda5b1445743da411542540d57934",
      "blob_sha": "0ee4a83b72d0264171e3ceab4a203afc3423ca7a",
      "revision": "0.1",
      "approval_status": "TEST SPECIFICATION",
      "lifecycle_status": "31 PHASE-A TESTS",
      "retrieved_at_utc": "UNKNOWN / NOT EXPOSED",
      "verification_status": "VERIFIED"
    }
  }
```

### PR #162 state, lines 18-26
```json
{
    "state": "OPEN",
    "draft": true,
    "merged": false,
    "head_sha": "226357ec3cd4a53c260a920fdece92f929943a63",
    "pr_base_sha": "ef9ae7f8a6e13702394ac4b6df86fe68ac70457d",
    "live_base_sha": "aa98dde2e23dda5b1445743da411542540d57934",
    "base_mismatch": true
  }
```
