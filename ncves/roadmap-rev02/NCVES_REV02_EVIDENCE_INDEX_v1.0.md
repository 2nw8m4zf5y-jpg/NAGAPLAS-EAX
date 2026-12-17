# NCVES Rev0.2 Independent Audit — Evidence Index v1.0

**Mission:** NCVES-ROADMAP-INDEPENDENT-AUDIT-001  
**Evidence classification:** OBSERVED / VERIFIED / REPORTED / UNKNOWN as stated per item  
**All Git blob SHAs are exact retrieved values.**

| ID | Repository / path | Ref / commit | Blob SHA | What it supports |
|---|---|---|---|---|
| E-01 | Documents / дорожные карты контрактов/NCVES_Contract_Roadmap_Rev0.2.md | branch roadmaps/contract-roadmaps-bootstrap-20261217; commit e016c4923b16b19e846d21858c8e5036fd332ffd | a79866f5957abde0403c0044ffb5f7b8233fb0f2 | Exact roadmap target and 20-area matrix. |
| E-02 | Documents PR #8 | live PR metadata; base main / ecbdbd8784aa63882b3ae900c39596fce8a330b3; head e016c4923b16b19e846d21858c8e5036fd332ffd | N/A | OPEN / DRAFT / NOT MERGED; folder not canonical on main. |
| E-03 | NAGAPLAS-EAX PR #163 | base research/ncves-bootstrap / aa98dde2e23dda5b1445743da411542540d57934; head research/ncves-roadmap-rev02-20261217 | N/A | OPEN / DRAFT / NOT MERGED; authorized audit branch. |
| E-04 | Documents / contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md | commit ecbdbd8784aa63882b3ae900c39596fce8a330b3 | 2eab2b84e087d60aba96e736aa000d7ae119d95d | Exact 1,068-line NCGS source and clauses §§19, 24.3, 24.6, 24.9–24.11, 27. |
| E-05 | EAX / ncves/roadmap-rev02/NCVES_MASTER_AUDIT_TEST_REGISTER_v0.2.json | PR #163 head before audit additions | 126f535c879f5fc35f98adf71b0184091ace4436 | 246 unique tests; stale register ID/baseline; 148 unresolved component IDs; 236 generic source_revision values; all NOT EXECUTED. |
| E-06 | EAX / ncves/roadmap-rev02/NCVES_NCGS_CLAUSE_TRACEABILITY_v0.1.json | PR #163 source package | 2015f550dda244f2ede5b57f9fcfe4abf3e475ad | 138 line candidates; 117 coverage targets; draft, not independently reviewed; all candidates NOT EXECUTED. |
| E-07 | EAX / ncves/roadmap-rev02/NCVES_PHASE_GATE_ACCEPTANCE_SPEC_v0.2.md | PR #163 source package | 9c203d4d1f5612e6d57e73712152ca579c88affd | Fourteen phase contracts, twelve Gate contracts, universal fail-closed closure invariant. |
| E-08 | EAX / ncves/roadmap-rev02/NCVES_REV02_AUTHORING_VALIDATION_v0.3.json | PR #163 source package | a4866aa31873ba4fd7c1f30a148dc5f6fb171566 | Earlier snapshot SHA and stale ODR assertions; structural/read-back only, not independent audit. |
| E-09 | EAX / ncves/roadmap-rev02/NCVES_OWNER_DECISIONS_2026-12-17_v0.1.md | PR #163 source package | 42ef98df0eb228afe94e894b15cede3f156f41af | Original ODR-001…005 positions. |
| E-10 | EAX / ncves/roadmap-rev02/NCVES_OWNER_DECISION_REGISTER_v0.3.md | research/ncves-roadmap-rev02-20261217 | 6b845391b3d0732965ce1de2c5d063d5b6f049b1 | Current recorded decision-state presentation. |
| E-11 | EAX / ncves/roadmap-rev02/NCVES_RESEARCH_MODE_AUTHORIZATION_v0.1.md | research/ncves-roadmap-rev02-20261217 | 166f07aa0a08a20f57b0b228a28e9fc4d272baff | Owner-authorized limited NCGS Rev0.3.2 pilot, exact scope and expiry. |
| E-12 | EAX / ncves/research-mode/ncgs-rev0.3.2/NCGS_REV0.3.2_AC018_SEQUENCE_ANALYSIS_v0.1.md | PR #163 source package | 235e1f2ef7895d36b1d51cd28c50cd1cfd8557b7 | Prior AC-018 analysis; independently challenged in this audit. |
| E-13 | EAX / ncves/research-mode/ncgs-rev0.3.2/NCGS_REV0.3.2_AC018_CONTROLLED_AMENDMENT_PROPOSAL_v0.1.md | PR #163 source package | 5545bd4a8f601fe4c9af44744572007ebe45e97e | Proposed non-normative amendment; not applied or approved. |
| E-14 | EAX / ncves/research-mode/ncgs-rev0.3.2/NCGS_REV0.3.2_AC018_SEQUENCE_TEST_SPEC_v0.1.json | PR #163 source package | 5a9e50eb899d9209c974d0011b82cc6dc351fd1b | Ten AC-018 sequence test specifications, all NOT EXECUTED. |
| E-15 | EAX / ncves/research-mode/ncgs-rev0.3.2/NCGS_REV0.3.2_SOURCE_BASELINE_AUDIT_v0.1.json | PR #163 source package | f19ce3671546cfb6b6442ffbd784187d2d4e3a01 | Pinned tree inventory; absence claims limited to the exact tree. |
| E-16 | EAX / ncves/roadmap-rev02/NCVES_REV02_INDEPENDENT_AUDITOR_HANDOFF_v0.4.md | PR #163 source package | 5d586c77b4af1b8c7750fadb0d1920e6862199bd | Prior handoff; audit had not been executed. |
| E-17 | EAX / ncves/roadmap-rev02/NCVES_COMPONENT_SPECIFICATION_v0.1.md | PR #163 source package | 99aa198016a5b9e53201b83ac76ce323bcd73fed | Twenty v1.0 components and v2.2 counterparts; active mapping status stale. |
| E-18 | EAX / ncves/roadmap-rev02/NCVES_MANDATE_NAMESPACE_RECONCILIATION_v0.1.md | PR #163 source package | f8b45d7c6cdcfb5de3893e9f60e90ce16bdee805 | Component/Gate namespace comparisons and collisions. |
| E-19 | EAX conversation archive / conversation-archive/messages/conv-20261216-engineer-activate-8c31d7f2/ | branch conversation-archive/bootstrap; head c4c502db8f6ba15c75e43be0b9eae592c5b299ca | Individual record blobs in archive tree | Recovered sequence 41–58; sequences 45–58 predecessor links verified; historical records 42 and 44 lack previous_record_blob_sha. |
| E-20 | EAX / ncves/roadmap-rev02/NCVES_REV02_INDEPENDENT_AUDIT_MASTER_TEST_REGISTER_v1.0.json | audit branch | frozen spec blob 27bde69749a49c3cc3ebd7fef2b3ea0422db5f53; results blob 426c3d206b48a04b2182add5d0afa8b5060bde62 | 63 frozen audit-specific static-review tests; 31 PASS, 30 PARTIALLY VERIFIED, 2 FAIL. |
| E-21 | EAX / ncves/отчет аудитора/NCVES_RM_AUDIT_001_Independent_Audit_Report_v1.0.md | research/ncves-bootstrap | dbd076dd15215aa0b0efd5c434ae1be32c0c7970 | Historical Rev0.1 audit report; context only, not current Rev0.2 evidence. |

## Evidence limitations

- GitHub connector retrieval timestamps are not exposed; no exact per-file retrieval time is claimed.
- Source-tree absence means absent from the exact pinned tree only, not every branch, repository or external system.
- PR state is a point-in-time observation.
- No NCGS AC conformance execution, AC-018 manifest validation or NCVES runtime test is claimed.
- The audit's own raw current-turn user/assistant archive pair was not appended; archival status for this turn is BLOCKED.
