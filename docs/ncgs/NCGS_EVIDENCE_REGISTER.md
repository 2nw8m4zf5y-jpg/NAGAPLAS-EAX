# NCGS Evidence Register

| Evidence ID | Finding / tests | Artifact | Source identity | Result | Limits |
|---|---|---|---|---|---|
| NCGS-E-001 | F-001 | NCGS Rev0.3.0 immutable source snapshot | Documents commit 49b827ce6efa25bffeba2b066623ebee7079376d; blob f57473e73ec14195c8fb7b674033590f75fcf404 | VERIFIED source text | No normative patch applied yet |
| NCGS-E-002 | F-002, T-001/T-002 | Source transition schema | blob 7c27e786d3094bb8f4a69471e55990bc30102734 | VERIFIED false acceptance of DRAFT/approve/ACTIVE | JSON Schema only; no runtime product validation |
| NCGS-E-003 | F-002/F-003 | Candidate transition schema | blob e512cb71acb13de45d93275512c12441358e8c4d | Candidate meta-schema valid; rejects invalid pair | PROPOSED, not normative |
| NCGS-E-004 | T-001..T-012 | Independent lifecycle oracle | blob 1ab332110de2d97fcdbf7d37ec4ed1b17ec75894 | 15 test methods PASS in local exact-content run | Not CI; environment Python 3.13.5 / jsonschema 4.26.0 |
| NCGS-E-005 | T-001..T-012 | Test suite | blob d17028f1bf40140a82883442d542717b0de24ce9 | Exact-content local execution PASS | Not CI; stderr contains non-fatal host warmup traceback |
| NCGS-E-006 | Baseline coverage | Documents CI run 49124758209 | Documents PR head 49b827ce6efa25bffeba2b066623ebee7079376d | SUCCESS; 8 tests PASS | Does not execute AC-001..022 or full semantic validators |
| NCGS-E-007 | F-004 | Rev0.3.0 AC/bootstrap text | Documents source blob f57473e73ec14195c8fb7b674033590f75fcf404, §§19,24.10,26.7,27 | UNDERSPECIFIED | Owner policy may be required |


| NCGS-E-008 | F-001..F-003, T-001..T-005 | Documents PR CI run 49139424769 | Documents commit aa230554a5ca307fe2f27337c8ec973f37d53bbc | SUCCESS; 12 tests in 0.213s | Schema and contract structure only; not full AC-016 |
| NCGS-E-009 | F-001..F-003, T-001..T-005 | Documents push CI run 49139419114 | Same exact Documents commit | SUCCESS; 12 tests in 0.157s | Same limits as E-008 |
| NCGS-E-010 | F-001..F-003 | Read-back of existing NCGS source and schema in Documents PR branch | Contract blob 3d11af10bd26cc26ca5cd3a1fe55aee54f1a9c7c; schema blob e512cb71acb13de45d93275512c12441358e8c4d; test blob b589e8473ec5f8ab8d36e18f4ff1934b7d3920c8 | SYNC_VERIFIED | Documents PR #4 remains Draft/Open/Unmerged; main unchanged |


| NCGS-E-011 | Zero-loss continuity | EAX conversation archive records 37 and 38 | Archive branch commit 5cebf37214f0a064829be3b0723c735173413ce3; user blob fa8aca6766f9a8717614df359d4a2c61aafa529f; assistant blob b25effa376d0471cf38820a91bb8aa4caa9c6c18 | ARCHIVED / VERIFIED; sequence/predecessor chain read back | Historical gap at sequences 13/14 remains UNKNOWN and was not reconstructed |
