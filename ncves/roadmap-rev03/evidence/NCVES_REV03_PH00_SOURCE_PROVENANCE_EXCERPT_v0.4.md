# PH-00 Source Provenance Excerpts v0.4

**NON-NORMATIVE / PH-00 ONLY / READ-ONLY.** Source paths, blob SHAs and original line ranges are authoritative.

## Recovery snapshot
Source: `ncves/roadmap-rev03/sources/NCVES_RM_PHASE00_SOURCE_RECOVERY_SNAPSHOT_v0.1.json`; blob `2d62690f9e06d86066db275ee783c681de45a3d2`.

### Captured target identity, original lines 8-12
```json
{
    "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
    "branch": "engineering/ncves-supreme-remediation-20261218",
    "head_sha": "3b3e1dfefcf33fdedab112fb096e92da4f048650"
  }
```

### Governing PH-00 specification identity, original lines 13-20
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

### Source baseline identity, original lines 21-27
```json
{
    "repository": "2nw8m4zf5y-jpg/NAGAPLAS-EAX",
    "path": "ncves/roadmap-rev02/NCVES_RM_SOURCE_BASELINE_v0.3.json",
    "observed_commit_sha": "3b3e1dfefcf33fdedab112fb096e92da4f048650",
    "blob_sha": "d6afa98f967a3fe2fa60ba14df8ce8f62b092217",
    "captured_at_utc": "2026-12-17T08:30:09.250Z"
  }
```

### Source-set reconciliation, original lines 239-245
```json
{
    "spec_required_document_count": 9,
    "baseline_source_record_count": 10,
    "verified_baseline_source_records": 10,
    "status": "UNDERSPECIFIED",
    "blocker": "The PH-00 specification says nine required documents, while the pinned Rev02 source baseline contains ten source_records. No authoritative exclusion/inclusion rule was found; do not silently choose nine."
  }
```

### Drift findings, original lines 246-267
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

### Source-record status summary
The exact source-record array occupies original lines 28-141. This summary preserves identity, path and status fields; it does not replace the source records.

| Source ID | Path | Retrieval | Approval | Activation |
|---|---|---|---|---|
| undefined | contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md | VERIFIED | UNKNOWN | UNKNOWN |
| undefined | Prompts/002_NCVES.md | VERIFIED | UNKNOWN | UNKNOWN |
| undefined | ncves/NCVES_Architecture_Mandate_v2.2.md | VERIFIED | UNKNOWN | UNKNOWN |
| undefined | дорожные карты контрактов/NCVES_Contract_Roadmap_Rev0.1.md | VERIFIED_ON_OPEN_PR8_HEAD_NOT_DOCUMENTS_MAIN | UNKNOWN | UNKNOWN |
| undefined | ncves/отчет аудитора/NCVES_RM_AUDIT_001_Independent_Audit_Report_v1.0.md | VERIFIED | UNKNOWN | UNKNOWN |
| undefined | ncves/отчет аудитора/NCVES_BOOTSTRAP_INDEPENDENT_AUDIT_REPORT_v0.1.md | VERIFIED | UNKNOWN | UNKNOWN |
| undefined | ncves/отчет аудитора/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.1.md | VERIFIED | UNKNOWN | UNKNOWN |
| undefined | ncves/отчет аудитора/NCVES_PERSISTENCE_RECOVERY_INDEPENDENT_AUDIT_v0.2.md | VERIFIED | UNKNOWN | UNKNOWN |
| undefined | ncves/architecture/NCVES_DELIVERABLE_TRACEABILITY_v0.1.md | VERIFIED | UNKNOWN | UNKNOWN |
| undefined | ncves/tests/TEST_CATALOG_v0.1.json | VERIFIED | UNKNOWN | UNKNOWN |

## Rev0.2 baseline: PR #162 state
Source: `ncves/roadmap-rev02/NCVES_RM_SOURCE_BASELINE_v0.3.json`; blob `d6afa98f967a3fe2fa60ba14df8ce8f62b092217`; original lines 18-26.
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

The full per-record baseline object is omitted from this bounded excerpt. Do not infer omitted fields; mark them UNKNOWN if they affect the verdict.
