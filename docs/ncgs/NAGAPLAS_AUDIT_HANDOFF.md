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

| NCGS-E-034 | F-010 / T-036..T-050 | Relation-edge candidate schema and graph oracle | EAX head ff3445eda8f47fcf6180abca3ae9c3b8b99b8313; push run 49171734825/job 151263880276; PR run 49171742621/job 151263903260 | SUCCESS / SUCCESS; push 256 tests in 0.190s; PR 264 tests in 0.164s | All 15 relation-oracle tests passed in both, including 1,200-node chain. Push checked out exact head ff3445eda8f47fcf6180abca3ae9c3b8b99b8313. PR checked out merge 310eb6561de401fa98cbeff10f3e00778c73c344, parents 1301c95df04aa909749b06ac770e5e203fe66951 + ff3445eda8f47fcf6180abca3ae9c3b8b99b8313. PR event payload base was 5a913d3b42721c7be047d9f1177a9f023a0c4c2c, different from actual merge parent; base advanced during queued execution is plausible but not proven. PR merge tree adds eight existing GigaChat test methods vs branch head. |

| NCGS-E-035 | EAX-CI-F-002 | PR event-base vs actual merge-parent provenance observation | PR run 49171742621 job 151263903260; checkout SHA 310eb6561de401fa98cbeff10f3e00778c73c344; merge parents 1301c95df04aa909749b06ac770e5e203fe66951 + ff3445eda8f47fcf6180abca3ae9c3b8b99b8313; event PR_BASE_SHA 5a913d3b42721c7be047d9f1177a9f023a0c4c2c | OBSERVED DIFFERENCE | PR merge commit's first parent is 1301c95 (also observed main head), while event payload base SHA is 5a913d. The workflow currently prints event base under an ambiguous PR_BASE_SHA label and does not print merge parents. Corrective workflow now prints CHECKED_OUT_PARENTS and renames the payload field PR_EVENT_BASE_SHA. The timing/cause of base movement is not claimed. |

| NCGS-E-036 | EAX-CI-F-002 / EAX-CI-T-002 | First attempt to expose PR merge parents in workflow logs | EAX commit ad1890b7c08ae2753cc8d3356eabec538ea2bba3; push run 49171999865/job 151264711241; PR run 49172004520/job 151264726405 | SUCCESS / SUCCESS; push 256 tests in 0.223s; PR 264 tests in 0.163s | Both source identity steps emitted CHECKED_OUT_SHA and PR_EVENT_BASE_SHA, but checkout fetch-depth=1 meant CHECKED_OUT_PARENTS only contained the current SHA. Parent provenance not yet verified. Correction sets fetch-depth=2. |

| NCGS-E-037 | EAX-CI-F-002 / EAX-CI-T-002 | Direct-parent source identity logging verified | EAX head d10f6c503fb86af73df92e63bbc2f71bb361aa60; push run 49172189230/job 151265324171; PR run 49172194243/job 151265340156; PR merge commit d1202e464ee5c831b92e6d5d04ccda781019c49b | SUCCESS / SUCCESS; push 256 tests in 0.201s; PR 266 tests in 0.129s | Push checkout SHA d10f6c... with direct parent ad1890...; PR checkout SHA d1202e... with parents 46ffe107036aee3b8078387722dc10f7a75d6b98 + d10f6c... . Git Data API confirms exact PR merge parents. PR_EVENT_BASE_SHA remains 5a913d... (event snapshot) and is correctly distinguished from actual first parent. All 15 relation tests passed in both. |

| NCGS-E-038 | F-011 / F-014 / T-051..T-073 | First approval-binding candidate test execution | EAX commit 74694caa2cee7ac17affb02b39296caf1cd3c957; push run 49172895336/job 151267589693; PR run 49172903005/job 151267614265 | FAILED / FAILED; push 276 tests, 2 errors; PR 286 tests, same 2 errors | FileNotFoundError: tests assumed `docs/ncgs/source/revisions/Rev0.3.2-candidate-02/schemas`, which is not present. Source manifest declares baseline schema under `docs/ncgs/source/schemas` and event schema under `docs/ncgs/candidate/contract-transition-event.schema.json`. Paths corrected; no test removed. |

| NCGS-E-039 | F-011 / F-014 / T-051..T-073 | Approval-binding candidate initial successful CI after source-path correction | EAX head 59a458eeffe9f3be4c5bc563ae743effb4fa798a; push run 49173257519/job 151268760280; PR run 49173262953/job 151268778758 | SUCCESS / SUCCESS; push 278 tests in 0.266s; PR 288 tests in 0.280s | All 22 approval-binding test methods present in that commit passed in both. Source paths now match Rev0.3.2 source manifest. One planned T-069 transition_head regression method was absent from that commit; it has since been added as a separate test source update and remains pending execution. |

| NCGS-E-040 | F-011 / F-014 / T-051..T-073 | Approval decision/event/bootstrap binding candidate exact-head CI | EAX head 2390537f8efd556a067781d4f98206b7b9b138ef; push run 49173447680/job 151269374369; PR run 49173454756/job 151269397877; merge commit 3a297c49981067cbbfde748222dba4380dcb7ede | SUCCESS / SUCCESS; push 279 tests in 0.401s; PR 289 tests in 0.273s | All 23 approval-binding test methods passed in both. Push checked out exact head 2390537... with parent 59a458.... PR checked out merge 3a297c... with parents 46ffe107036aee3b8078387722dc10f7a75d6b98 + 2390537...; Git Data API confirms. PR_EVENT_BASE_SHA 5a913d... is a separate event snapshot. This verifies candidate tests, not cryptographic signature, authority registry or append-only storage. |

| NCGS-E-041 | F-012 / T-074..T-080 | Complete Documents tree inventory and non-schema JSON content inspection | Documents branch `contracts/120-functions-and-ai-copilot-20261213`; commit `3250d017b83ae67d3f2e97bdfa0fb4641f070054`; tree `356d7835cbc0df355b7704f298cb66ee988f12b3`; inventory file blob `c7c3c1fd97ac10307c9db137dc9e1794c80d8f39` | TREE COMPLETE / NOT TRUNCATED; 35 paths | Zero .meta.json files; zero lifecycle event record/catalogue paths; one transition-event schema; seven NCGS schemas; zero generated baseline manifest instances; zero pilot validation artifacts; two non-schema JSON files inspected and neither contains event_id/event_hash/owner_decision_ref/meta_hash. This establishes an adoption gap, not a normative contradiction. |

| NCGS-E-042 | F-012 / T-077 | Initial adoption-inventory test failure and classifier correction | EAX head 8e0527f1f5389f6b12c84aa298b0c13bc090070b; push run 49173995255/job 151271138425; PR run 49174002827/job 151271162357 | FAILED / FAILED; push 286 tests, one failure; PR 296 tests, same failure | Pilot path classifier used substring `"pilot"` and falsely classified `AI-COPILOT-CPP20` as a pilot artifact. Inventory data is correct; classifier corrected to token-boundary matching. No test removed. |

| NCGS-E-043 | F-012 / T-074..T-080 | Complete Documents adoption inventory classifier exact-head CI | EAX head f03419e69a4a258ede9b59d451382da63663a5a7; push run 49174217607/job 151271852891; PR run 49174221974/job 151271866715 | SUCCESS / SUCCESS; push 286 tests in 0.278s; PR 296 tests in 0.195s | All seven inventory tests passed. Push checkout f03419...; PR merge checkout e9ed995c2a2d3eef43d2f15c6525f7cf66d20ffb has parents 46ffe... + f03419..., confirmed by Git Data API. Token-boundary classifier correctly distinguishes AI-COPILOT-CPP20 from pilot artifact paths. |

| NCGS-E-045 | F-005/F-007 / T-090 | Initial candidate parity assertion failure | EAX head e32928e7124d407271c53be97a5a7e6c2c313a76; push run 49174978614/job 151274275187; PR run 49174984206/job 151274292380 | FAILED / FAILED; push 297 tests, one failure; PR 307 tests, same failure | Source AI provenance definitions differ beyond additionalProperties: contract-record omits minLength:1 on provider, model_version, call_id and tool_name; evidence-bundle requires minLength:1 and closes nested objects. Test expectation corrected to characterize source drift; candidate schemas now harmonize those four constraints. |

| NCGS-E-046 | F-005/F-007 / T-081..T-092 | Nested schema extension policy candidates exact-head CI | EAX head c368056bd4211dea5d75c6dcf3c903f6ff17269e; push run 49175280110/job 151275240510; PR run 49175284981/job 151275255631 | SUCCESS / SUCCESS; push 298 tests in 0.491s; PR 308 tests in 0.434s | All 12 schema-policy tests passed in both. Push checked out exact head c368056...; PR merge checkout ab4a9a... with parents 46ffe... + c368056..., Git Data API confirmed. Candidate policies reject unknown direct fields; namespaced policy accepts x-* extensions. Candidate AI provenance shapes now harmonized. |

| NCGS-E-048 | F-014 / T-093..T-106 | Owner-decision candidate schemas and lifecycle transition oracle | EAX candidate files `owner-decision.schema.json`, `rejection-decision.schema.json`, `contract-transition-event-owner-decision-candidate.schema.json`, `ncgs_owner_decision_oracle.py`, `test_ncgs_rejection_binding.py` | CI PENDING | Candidate binds REJECT/REOPEN/WITHDRAW/REINSTATE decisions to exact contract/revision/spec_hash, event ref and raw-byte digest. HUMAN event actor must match decision maker; AI/AUTOMATION may persist separately authenticated decision. No cryptographic or authority registry verification claimed. |

| NCGS-E-049 | F-014 / T-093..T-106 | Owner-decision provenance candidate exact-head CI | EAX head fe8be2d629bbe3fd6d112ddfb18db179dd5e5a8e; push run 49176267898/job 151278397373; PR run 49176273031/job 151278412879 | SUCCESS / SUCCESS; push 312 tests in 0.519s; PR 322 tests in 0.394s | All 14 owner-decision tests passed in both. Push checked out exact head fe8be2... with parent 49e2b2...; PR merge checkout ac6f7cd... with parents 46ffe... + fe8be2..., Git Data API confirmed. Candidate covers reject, reopen_for_revision, withdraw and reinstate; all seven withdraw source states tested. |

| NCGS-E-051 | F-015 / T-107..T-125 | Graph-governance lifecycle impact oracle candidate | EAX paths `.github/scripts/ncgs_graph_governance_oracle.py`, `.github/scripts/test_ncgs_graph_governance_oracle.py`, `docs/ncgs/reports/NCGS_HRA_009_GRAPH_GOVERNANCE_ORACLE.md` | CI PENDING | Candidate adds supersession cycles, configured reciprocity, hard-prerequisite readiness/bootstrap and lifecycle impact conflicts. No persistence or owner policy inferred. |

## HRA-009 exact-head CI result

On EAX head `f7f45bacafd7fbe7733afa06343fb7c938eceea2`:
- Push run `49177256815`, job `151281525860`: SUCCESS; 332 tests in 0.726s.
- PR run `49177263838`, job `151281549326`: SUCCESS; 342 tests in 0.889s.
- All 20 graph-governance tests passed in both.
- Push checked out exact head f7f45....
- PR merge checkout `df1d352f9e621ee8d19e920c4f262943bae1c057`, parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + `f7f45bacafd7fbe7733afa06343fb7c938eceea2`; Git Data API confirms.
- Reciprocity matrix, non-hard dependency resolution, migration compatibility proof, append-only conflict persistence and requirement-risk projection remain open.

## HRA-010 — Integrate F-010 relation fields with F-007 schema policy

The original relation completeness candidate was open and carried older AI provenance constraints. Two integrated full contract-record candidates now combine F-010 required source/target requirement IDs and exit_condition with F-007 strict closure or namespaced extensions. Both harmonize AI provenance minimum lengths. dependency_type remains optional pending owner interpretation of §24.2. Nine integration tests added; CI pending. No Documents source changed.

## HRA-009 corrected-fixture CI verification

On EAX head `08ee40cc12e8eb64de1e7af4c814e339c3bb6b23`:
- Push run `49177495876`, job `151282293072`: SUCCESS; 332 tests in 0.568s.
- PR run `49177499960`, job `151282306410`: SUCCESS; 342 tests in 0.890s.
- All 20 graph-governance tests passed after correcting source/target requirement endpoints in supersession fixtures.
- PR merge checkout `cdd1097eae92d7d7da32150e0a07f90dcdba766c`, parents 46ffe... + 08ee40..., Git Data API confirms.

## HRA-010 exact-head CI result

On EAX head `351b65676d360899ce35f766c178e15aa5c996b8`:
- Push run `49177737891`, job `151283061167`: SUCCESS; 341 tests in 0.640s.
- PR run `49177743557`, job `151283078163`: SUCCESS; 351 tests in 0.405s.
- All nine integrated relation-policy tests and 15 existing relation-oracle tests passed in both.
- PR merge checkout `24b13dd32b7570a5173d8cd07d7048f23ccc1781`, parents 46ffe... + 351b656..., Git Data API confirms.
- dependency_type remains optional pending owner policy.

## HRA-011 — Event-chain hashing and RFC 8785

Current lifecycle oracle checks transition semantics but not event_hash computation or previous_event_hash chain integrity. Candidate raw-byte verifier uses RFC 8785 JCS, omits only event_hash, retains previous_event_hash, rejects duplicate keys/non-finite/invalid Unicode, and validates sequence/genesis/linkage/identity. Python rfc8785 0.1.4 is cross-checked against a separate Node 22 ECMAScript reference. 25 tests added; CI pending.

AC-016 remains NOT EXECUTED until append-only persistence and full authorization integration. AC-017 remains NOT EXECUTED until cross-platform vector evidence exists.

