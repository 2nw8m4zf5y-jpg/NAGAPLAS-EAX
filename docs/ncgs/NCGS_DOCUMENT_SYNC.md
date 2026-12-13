# NCGS Document Synchronization Register

Normative repository: 2nw8m4zf5y-jpg/Documents
Source path: contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Current proposed revision: 0.3.1
Predecessor revision: 0.3.0
Predecessor blob SHA: f57473e73ec14195c8fb7b674033590f75fcf404
Documents branch: contracts/120-functions-and-ai-copilot-20261213
Documents commit: aa230554a5ca307fe2f27337c8ec973f37d53bbc
Documents PR: #4, DRAFT / OPEN / UNMERGED
Documents/main: 58b4bc2b2f5ee63867f4d8f878b17379c7d3b102 (unchanged)

## Exact read-back

| File | Read-back blob SHA | Sync |
|---|---|---|
| contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md | 3d11af10bd26cc26ca5cd3a1fe55aee54f1a9c7c | VERIFIED |
| contracts/NCGS/schemas/contract-transition-event.schema.json | e512cb71acb13de45d93275512c12441358e8c4d | VERIFIED |
| contracts/NCGS/tests/test_ncgs_schemas.py | b589e8473ec5f8ab8d36e18f4ff1934b7d3920c8 | VERIFIED |
| contracts/NCGS/README.md | 197abe1f893a1a65b25ecb913d48233af8563f16 | VERIFIED |
| contracts/README.md | 4127d59bf4a839b277975730caba9e3d5f7a903c | VERIFIED |

## Exact CI

- PR workflow run 49139424769: SUCCESS; job 151160635817; 12 tests in 0.213 seconds; exact head aa230554a5ca307fe2f27337c8ec973f37d53bbc.
- Push workflow run 49139419114: SUCCESS; job 151160620308; 12 tests in 0.157 seconds; same exact head.
- Both logs expose a combined GitHub Actions stream; stdout/stderr are not separately surfaced by the connector.

## Change synchronization

| Change ID | Documents patch | Exact read-back | CI | Sync state |
|---|---|---|---|---|
| NCGS-CHG-001 | Rev0.3.1 immutable status/hash correction | VERIFIED | PASS | SYNC_VERIFIED — PR branch only |
| NCGS-CHG-002 | Full transition tuple matrix in schema and tests | VERIFIED | PASS | SYNC_VERIFIED — PR branch only |
| NCGS-CHG-003 | INITIALIZE and TRANSITION_REJECTED semantics | VERIFIED | PASS | SYNC_VERIFIED — PR branch only |
| NCGS-CHG-004 | AC-018/AC-022 bootstrap path | NOT APPLIED | NOT EXECUTED | NOT READY |
| NCGS-CHG-005 | Nested schema strictness policy | NOT APPLIED | NOT EXECUTED | NOT READY |

EAX source snapshots are evidence copies, not alternative normative documents. The Documents source file remains authoritative. SYNC_VERIFIED here means exact content and CI match between EAX research and the Documents PR branch. It does not mean PR merge, owner approval, NCGS approval or activation.
