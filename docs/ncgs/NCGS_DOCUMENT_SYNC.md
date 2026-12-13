# NCGS Document Synchronization Register

Normative repository: 2nw8m4zf5y-jpg/Documents
Source path: contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Current proposed revision: 0.3.2
Predecessor revision: 0.3.1
Predecessor source blob: 3d11af10bd26cc26ca5cd3a1fe55aee54f1a9c7c
Documents branch: contracts/120-functions-and-ai-copilot-20261213
Documents commit: d4dbb3c34d12bbf28941425eca99df43a149a954
Documents PR: #4, DRAFT / OPEN / UNMERGED
Documents/main: 58b4bc2b2f5ee63867f4d8f878b17379c7d3b102 (unchanged)

## Exact read-back

| File | Read-back blob SHA | Sync |
|---|---|---|
| contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md | ada08305479286482475d92a43a09bcbe681f9d6 | VERIFIED |
| contracts/NCGS/README.md | 988e8af6038c234d2596c8108b615d747b09d7d2 | VERIFIED |
| contracts/NCGS/tests/test_ncgs_schemas.py | 84a803b8a01d55e533a81dae4b6779c02708ac90 | VERIFIED |
| .github/workflows/ncgs-contract-validation.yml | 46bec25708807fe559987f53ec519b1860c615c4 | VERIFIED |
| contracts/NCGS/schemas/baseline-manifest.schema.json | f19c3ffe5fae4bd863fd6937404e2f10a9a5d675 | VERIFIED |
| contracts/NCGS/schemas/contract-record.schema.json | f8fdae16428374bb006444b9537bc4e94320e443 | VERIFIED |
| contracts/NCGS/schemas/contract-transition-event.schema.json | e512cb71acb13de45d93275512c12441358e8c4d | VERIFIED |
| contracts/NCGS/schemas/delegation-record.schema.json | c7faa19c0cf25c47be5b292b599580c0519e8793 | VERIFIED |
| contracts/NCGS/schemas/evidence-bundle.schema.json | f80c16400481b1e2ce878da0a720cb0d506785e9 | VERIFIED |
| contracts/NCGS/schemas/human-review-attestation.schema.json | 66db236bb9e7e3e6640ebb0813d4b20d58048bac | VERIFIED |
| contracts/NCGS/schemas/revocation-record.schema.json | c84e14f12e9d9283a14d398918b5b585ab909fd5 | VERIFIED |

## Exact CI on current Documents proposal

- PR workflow run 49146757782: SUCCESS; job 151184126292; 13 tests in 0.141 seconds; exact head d4dbb3c34d12bbf28941425eca99df43a149a954.
- Push workflow run 49146752118: SUCCESS; job 151184106997; 13 tests in 0.141 seconds; same exact head.
- Python 3.12.16; jsonschema 4.23.0 with format extras.
- Combined Actions log exposes the test runner output; stdout/stderr are not separately surfaced.

## Change synchronization

| Change ID | Documents patch | Exact read-back | CI | Sync state |
|---|---|---|---|---|
| NCGS-CHG-001 | Rev0.3.1 immutable status/hash correction | VERIFIED | Prior 12/12 CI | SYNC_VERIFIED — PR branch only |
| NCGS-CHG-002 | Full transition tuple matrix | VERIFIED | Prior 12/12 CI | SYNC_VERIFIED — PR branch only |
| NCGS-CHG-003 | INITIALIZE and TRANSITION_REJECTED semantics | VERIFIED | Prior 12/12 CI | SYNC_VERIFIED — PR branch only |
| NCGS-CHG-004 | AC-018/AC-022 bootstrap path | NOT APPLIED | NOT EXECUTED | NOT READY |
| NCGS-CHG-005 | Nested schema strictness policy | NOT APPLIED | NOT EXECUTED | NOT READY |
| NCGS-CHG-006 | §9 document-control reconciliation | VERIFIED | PASS | SYNC_VERIFIED — PR branch only |
| NCGS-CHG-007 | FormatChecker and all 12 format-field tests | VERIFIED | PASS | SYNC_VERIFIED — PR branch only |
| NCGS-CHG-008 | AC-ID uniqueness table-row parser | VERIFIED | PASS | SYNC_VERIFIED — PR branch only |

EAX research snapshot: `docs/ncgs/source/revisions/Rev0.3.2/`; manifest blob d09b80a90e0b773c8ecdb4cd4e7077593e723233.

SYNC_VERIFIED means exact content and CI match between EAX research evidence and the Documents PR branch. It does not mean PR merge, owner approval, NCGS approval or activation.
