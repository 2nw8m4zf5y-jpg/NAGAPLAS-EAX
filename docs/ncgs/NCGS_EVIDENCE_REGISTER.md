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
