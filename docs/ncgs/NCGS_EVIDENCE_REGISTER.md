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


| NCGS-E-012 | Rev0.3.2 exact source snapshot | EAX `docs/ncgs/source/revisions/Rev0.3.2/` contract, tests, workflow, README and manifest | Documents PR branch commit d4dbb3c34d12bbf28941425eca99df43a149a954; source blob ada08305479286482475d92a43a09bcbe681f9d6; manifest blob d09b80a90e0b773c8ecdb4cd4e7077593e723233 | SNAPSHOT / VERIFIED by Git blob read-back | Research snapshot only; not a second normative source |
| NCGS-E-013 | Test-oracle correction history | Documents runs 49146477316 / 49146540009 and 49146574171 / 49146570532 | Failed commits 719a6550d8a0f031f57b5f49b880bd6013336255 and e3c33702b868f7f2ac50dc4ed57782c31fe27a65; corrected commit 280678dae60aeba7684085cf670f31bc1872e5c6 | FAILED attempts preserved; corrected runs SUCCESS | Initial uniqueness parser counted prose AC references; corrected parser scopes to criterion table rows |
| NCGS-E-014 | F-006/F-008/F-009; T-016..T-018 | Documents PR run 49146757782 and push run 49146752118 | Exact Documents commit d4dbb3c34d12bbf28941425eca99df43a149a954; job IDs 151184126292 / 151184106997 | SUCCESS; 13 tests in 0.141s; exit success | Python 3.12.16; jsonschema 4.23.0 with format extras; combined Actions log; stdout/stderr not separately surfaced |
| NCGS-E-015 | F-007/F-010/F-011; T-019..T-021 | EAX holistic schema counterexample and structural tests | EAX PR run 49147071528 / push run 49147066357; exact EAX commit 6fc2ce86ec824e8b725ae0d28fa912870644a1af; job 151185147604 | SUCCESS; 232 tests in 0.092s; 5 new holistic tests PASS as characterization checks | 11 nested unknown-property counterexamples accepted; relation schema missing fields; approval schema absent |
| NCGS-E-016 | F-012; T-022 | Live Documents recursive tree and exact path reads | Documents branch head d4dbb3c34d12bbf28941425eca99df43a149a954; source blob ada083… | OBSERVED / VERIFIED ABSENCE | Metadata sidecar and events directory absent from PR tree; no approval/activation inferred |


| NCGS-E-017 | Final EAX exact-head CI | EAX NCGS audit PR run 49147475652 and push run 49147469416; repository validation PR run 49147475661 | EAX exact commit 51db275af297016bebd7f703bc10abd51fcdb3ed; jobs 151186405208 / 151186385262 / 151186405352 | SUCCESS; 232 tests in 0.127s; validate job SUCCESS; analyze SKIPPED | No external GigaChat review; workflow Analyze was skipped by policy |


| NCGS-E-018 | Final exact EAX research head | NCGS audit PR run 49147575638 and push run 49147571554; repository validation PR run 49147575630 | EAX exact commit 27e315f9d7e945ecc07f0e3bc3f40450be1a557b; jobs 151186727148 / 151186714490 / 151186727005 | SUCCESS; 232 tests in 0.159s PR and 0.129s push; validate job SUCCESS; analyze SKIPPED | No GigaChat review; workflow Analyze skipped by policy |


| NCGS-E-019 | Current mandate transcript fidelity correction | EAX Conversation Archive stream conv-20261213-sec001-docs-6c8f2a91 | Archive commit e3c33e0692bc8c6ba220e56ef374823d3e7487af; original seq41 blob 5ddb4c357d9d6a2e7e26f7f35fca6101c3468964; corrected body blob 203d7889d20867b97e162aadd23c0728eba4fe85; correction manifest blob 7927c243b6c0f113fdcba3d31c6ec5e3997b2c87; correction assistant record blob ac88f4c459a37494a061544cbde9d5461e521bb9 | ARCHIVED / VERIFIED by exact read-back; original preserved | Initial serialization added literal backslashes before Markdown backticks; correction artifact is authoritative for exact user-message body; earlier seq13/14 gap remains UNKNOWN |


| NCGS-E-020 | Final post-archive handoff CI | EAX NCGS audit PR run 49148111319 and push run 49148103891; repository validation PR run 49148111317 | EAX exact push commit 62a01477c0800c3ef67ad40cd50d1d44780a6203; jobs 151188450698 / 151188427162 / 151188450926 | SUCCESS; 232 tests in 0.141s push; PR job SUCCESS; validate SUCCESS; analyze SKIPPED | Confirms latest EAX handoff/evidence records and NCGS test suite; PR audit run on same SHA passed |


| NCGS-E-021 | §27 revision identity heading correction | Documents push CI run 49148371499 | Exact Documents commit 3250d017b83ae67d3f2e97bdfa0fb4641f070054; source blob 2eab2b84e087d60aba96e736aa000d7ae119d95d; test blob 3dd3941637a438c673be787050634e6823e8b638; job 151189274316 | SUCCESS; 13 tests in 0.224s | PR run 49148376907 was IN_PROGRESS at evidence capture; push success does not replace PR result |
| NCGS-E-022 | AC-018/AC-022 conditional bootstrap model | EAX test `test_f013_bootstrap_cycle_under_final_baseline_interpretation` | EAX source/test commit 3846e10d19a38baa92825c5bfd7b2dd041df00c6 | CI PENDING at evidence capture | Model only establishes deadlock under interpretation I-1; provisional-baseline interpretation remains UNDERSPECIFIED |


| NCGS-E-023 | Corrected Rev0.3.2 §27 identity | Documents PR run 49148376907 | Exact Documents commit 3250d017b83ae67d3f2e97bdfa0fb4641f070054; job 151189290485 | SUCCESS; 13 tests in 0.082s | Confirms heading/table identity assertion on PR head |
| NCGS-E-024 | HRA-002 holistic EAX regression | EAX NCGS audit PR run 49148684104 and push run 49148678009; repository validation PR run 49148684038 | Exact EAX commit b86b13bc4cb68df9db9247b09ce1fd02b410960b; jobs 151190280606 / 151190261523 / 151190279941 | SUCCESS; 234 tests in 0.182s PR and 0.121s push; validate SUCCESS; analyze SKIPPED | Includes F-013 conditional bootstrap model, Rev0.3.2 section identity and all prior holistic/lifecycle tests |


| NCGS-E-025 | Final holistic audit report archive record | EAX Conversation Archive stream conv-20261213-sec001-docs-6c8f2a91 | Archive commit 2157088105473b9108789c6a966fa393d2d87560; assistant record blob f1e489430a8917b4d656cd8be219a4ac8b6af96b; sequence 44 | ARCHIVED / VERIFIED by exact read-back | Follows corrected user-message body artifact and sequence 43 correction note |


| NCGS-E-026 | Final HRA-002 report and corrected transcript chain | EAX Conversation Archive stream conv-20261213-sec001-docs-6c8f2a91 | Archive commit e3a12ab848e55b490cfb6728d6ca889532be2a3e; assistant seq45 blob 9f23287b47db3dce5d786beab55da7d17d376334 | ARCHIVED / VERIFIED by exact read-back | Final report includes current Documents/EAX heads, CI evidence and F-013 bootstrap finding; corrected user transcript artifact remains linked by seq43 |


| NCGS-E-027 | Final exact EAX head after transcript archive update | EAX NCGS audit PR run 49149126035 and push run 49149121375; repository validation PR run 49149126065 | Exact EAX commit 09813b5d219000068cb30b7e437551072cbf3008; jobs 151191691675 / 151191676290 / 151191691826 | SUCCESS; 234 tests in 0.120s PR and 0.150s push; validate SUCCESS; analyze SKIPPED | Subsequent commit changes only handoff/evidence records |


| NCGS-E-028 | Final HRA-002 report sequence 46 | EAX Conversation Archive stream conv-20261213-sec001-docs-6c8f2a91 | Archive commit 92bde7c86f33c9ce5f10074a3d6a7bd609fb4b5b; assistant record blob bffdf696357bd7c8723976bb3745b19857c6205b | ARCHIVED / VERIFIED by exact read-back | Final response record follows corrected user transcript artifact and sequence 43 correction note |

| NCGS-E-029 | F-013 / T-031..T-035 | HRA-003 bootstrap variant model CI | EAX commit 9364bab11d353c45cdd9c3192c0c3ba8c7fd244a; push run 49169993981 job 151258320860; PR run 49170001674 job 151258344508 | SUCCESS / SUCCESS; push 241 tests in 0.151s; PR 242 tests in 0.133s | All seven `test_ncgs_bootstrap_variants` cases passed in both. Full-suite count differs by one; PR log contains one additional pre-existing GigaChat runner test. Discrepancy is recorded, not silently normalized. |

| NCGS-E-030 | F-013 / T-031..T-035 | Final HRA-003 exact-head CI after evidence-register update | EAX commit 523db0837d19b385b60d16e2930e69a46670e35c; push run 49170158848 job 151258835785; PR run 49170165747 job 151258857327 | SUCCESS / SUCCESS; push 241 tests in 0.173s; PR 244 tests in 0.176s | All seven F-013 bootstrap tests passed in both. Full-suite count differs by three; PR log has three additional existing GigaChat runner tests absent from push log. Root cause not established; reproducible full-suite collection remains UNVERIFIED. |

| NCGS-E-031 | EAX-CI-F-001 | Root-cause correction for HRA-003 suite-count difference | Push run 49170158848/job 151258835785 checked out head 523db0837d19b385b60d16e2930e69a46670e35c: 241 tests; PR run 49170165747/job 151258857327 checked out synthetic merge 9cb5a94d7e69f247d8079d7f03c4ea8771154a0e (parents head 523db0837d19b385b60d16e2930e69a46670e35c + base 74c0383a8c35c318cd0784334f2d9ac70e010260): 244 tests. Branch test blob f95a3d330f17c43272899e650b9fd9a8d587435b; merge/base blob e709829a6f1242e582476de3159eeb5ead4d90a3 | ROOT CAUSE VERIFIED | Exactly three existing GigaChat Runner tests exist in base/merge tree but not branch head. Different test counts are expected because CI checked different trees; not flaky discovery. Prior E-029/E-030 UNKNOWN-cause wording is superseded by this append-only correction. Workflow correction pending CI.

| NCGS-E-032 | EAX-CI-F-001 / EAX-CI-T-001 | NCGS audit workflow correction | EAX commit 1b4c4b5a658940b89a8e088a45283bd907a8efbb; push run 49170885239/job 151261169290; PR run 49170891070/job 151261188192 | SUCCESS / SUCCESS; push 241 tests in 0.132s; PR 245 tests in 0.178s | Push checkout SHA exactly 1b4c4b5a658940b89a8e088a45283bd907a8efbb. PR checked out merge SHA b9742843b01cd3e743d0905b1f8cbbae195ade92 with head 1b4c4b5a658940b89a8e088a45283bd907a8efbb and base 5a913d3b42721c7be047d9f1177a9f023a0c4c2c. Script path filters statically verified; isolated script-only event not run. |

| NCGS-E-033 | F-010 candidate schema first execution | EAX commit 4b86f26066077846246f85848604f75643b3b5c5; push run 49171429332/job 151262903535; PR run 49171435246/job 151262921497; GigaChat regression run 49171435251/job 151262921461 | FAILED: push 255 tests / 3 failures; PR 261 tests / same 3 failures; GigaChat regression 261 tests / same 3 failures | Whitespace-only values passed because minLength:1 does not trim whitespace. Exact failing probes: source_requirement_id, target_requirement_id, exit_condition. Failure preserved; candidate correction adds pattern `\\S` to all relation identity/owner/rationale/requirement/exit strings; iterative SCC traversal and 1,200-node stress test added. |
