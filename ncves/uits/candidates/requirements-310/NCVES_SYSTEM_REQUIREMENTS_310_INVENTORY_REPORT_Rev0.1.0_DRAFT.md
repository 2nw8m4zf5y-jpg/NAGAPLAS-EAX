# NCVES System Requirements Source Inventory — 310 Records

**Artifact:** NCVES-SYS-310-SOURCE-INVENTORY-001  
**Revision:** 0.1.0  
**Status:** ENGINEERING INVENTORY / DRAFT / NOT AUDITED

## 1. Executive result

The 310 source items have been located. They are **310 requirement records in one CSV register**, not 310 separate files.

The authoritative source snapshot used for this inventory is:
- Repository: `2nw8m4zf5y-jpg/NCVES`
- Branch: `engineering/ncves-audit031-remediation-20261225-v2`
- Commit: `85883a9d79e9cb0f62354aae2eba9a64f1d6ddcb`
- Register: `specifications/requirements/NCVES_SYSTEM_REQUIREMENTS_REGISTER_Rev0.1.0_DRAFT.csv`
- Register Git blob: `48ba9c818ce27ba001fef303e790782f726b39fe`

The register contains exactly 310 unique, consecutive native IDs: `NCVES-SYS-001` through `NCVES-SYS-310`. No duplicate IDs or gaps were found.

## 2. Contract revision reconciliation

Every exact requirement declaration in the 310-row register was compared with three contract revisions:

| Contract revision | Unique requirement IDs | Exact declaration matches | Delta |
|---|---:|---:|---:|
| Rev0.1.0 | 245 | 245 | Initial set |
| Rev0.2.0 | 286 | 286 | +41 |
| Rev0.3.0 | 310 | 310 | +24 |

Therefore, the 65 requirements absent from Rev0.1.0 are not missing from the later contract history:
- `NCVES-SYS-246–286`: 41 additions in Rev0.2.0.
- `NCVES-SYS-287–310`: 24 additions in Rev0.3.0.

All 310 declarations match Rev0.3.0 exactly. The comparison is declaration-level, not a semantic acceptance review.

## 3. Source artifacts inspected

| Artifact | Git blob SHA | Records/coverage |
|---|---|---:|
| System requirements register | `48ba9c818ce27ba001fef303e790782f726b39fe` | 310 rows |
| Rev0.3.0 traceability companion | `05ba18d3297d5ca7704c451868cb8a361de22b81` | 310 rows |
| Requirement origin/completion worksheet | `f65bf6a862276eeeee594095f145db82c3320009` | 310 rows |
| Contract Rev0.1.0 | `120407d9cd749348f0de242bd045beba831f4d7b` | 245 requirements |
| Contract Rev0.2.0 | `8ad3d83dea15ead366177ce516c861ca3ce90764` | 286 requirements |
| Contract Rev0.3.0 | `e6a0bf2f11ac32467db93595202566b9e96cc575` | 310 requirements |

The three CSV companions have identical 310-ID populations: no missing or extra IDs between register, traceability matrix and origin worksheet.

## 4. Provenance and authority findings

All 310 source-register rows currently state:
- Requirement status: `PROPOSED`.
- Authority status: `DRAFT_INPUT_ONLY`.
- Owner approval: `NOT_RECORDED`.
- Attribute assessment: `INCOMPLETE_DRAFT`.
- Traceability mapping: `PROPOSED_CANDIDATE`.

The origin worksheet marks all 310 as:
- Origin class: `UNASSESSED`.
- Origin source reference: `NOT_RECORDED`.
- Origin evidence: `NOT_ESTABLISHED`.
- Stakeholder link: `CANDIDATE_ONLY_NOT_ACCEPTED`.
- Accountable owner: `PENDING_OWNER_ASSIGNMENT`.
- Atomicity: `PENDING_DECOMPOSITION`.
- Overall assessment: `INCOMPLETE_DRAFT`.

This means the declarations and their revision lineage are found and counted, but their underlying source/stakeholder provenance and requirement-quality assessment are not complete. A populated row is not an accepted requirement.

## 5. UITS coverage

The existing UITS structural candidate catalogue is pinned to Contract Rev0.1.0:
- Catalogue blob: `5bca4de0ea3a7427edf13636f37b3d1fa114a3d8`.
- Total structural elements: 656.
- Requirement mappings: 245, covering SYS-001–SYS-245.
- SYS-246–SYS-310: no corresponding contract-element/UITS candidate mapping in that catalogue.

The 245 existing mappings remain `CANDIDATE_MAPPING_NOT_REVIEWED`. The additional 65 are marked `NOT_ALLOCATED_BASELINE_REVIEW_REQUIRED` in the inventory.

No new production IDs were allocated. No source contract was modified. No draft Rev0.3.0 requirement was promoted into the approved Rev0.1.0 baseline.

## 6. Naming and revision-control defect

The register filename says `Rev0.1.0_DRAFT`, but every one of its 310 rows declares `contract_revision=0.3.0`. The Rev0.3.0 contract itself explicitly says:
- DRAFT / ENGINEERING SUCCESSOR PROPOSED;
- independent review required;
- owner approval required;
- normative effect proposed only.

This is a source-control/naming inconsistency that must be corrected through a new versioned artifact or manifest. The historical source file must not be renamed or overwritten.

## 7. Requirement distribution by contract section

- 2. System principles and design constraints: 18 (NCVES-SYS-001–NCVES-SYS-018)
- 3.1 Roles: 7 (NCVES-SYS-019–NCVES-SYS-025)
- 4. Research subject and session model: 9 (NCVES-SYS-026–NCVES-SYS-034)
- 5. Source management, acquisition, and fidelity: 14 (NCVES-SYS-035–NCVES-SYS-048)
- 6.1 Required conceptual entities: 8 (NCVES-SYS-049–NCVES-SYS-056)
- 6.2 Itemization completeness: 6 (NCVES-SYS-057–NCVES-SYS-062)
- 7.1 ID principles: 9 (NCVES-SYS-063–NCVES-SYS-071)
- 8. Research lifecycle and work planning: 10 (NCVES-SYS-072–NCVES-SYS-081)
- 9.1 Required statuses: 9 (NCVES-SYS-082–NCVES-SYS-090)
- 9.2 Progress and dashboard: 7 (NCVES-SYS-091–NCVES-SYS-097)
- 10.1 Method selection: 5 (NCVES-SYS-098–NCVES-SYS-102)
- 10.2 AI-generated analysis: 11 (NCVES-SYS-103–NCVES-SYS-113)
- 10.3 Adversarial reasoning: 6 (NCVES-SYS-114–NCVES-SYS-119)
- 11.1 Evaluation model: 13 (NCVES-SYS-120–NCVES-SYS-132)
- 11.2 Verification versus validation: 4 (NCVES-SYS-133–NCVES-SYS-136)
- 12.1 Evidence record: 11 (NCVES-SYS-137–NCVES-SYS-147)
- 13.1 Risk management: 5 (NCVES-SYS-148–NCVES-SYS-152)
- 13.2 Security: 10 (NCVES-SYS-153–NCVES-SYS-162)
- 13.3 Privacy, confidentiality, and intellectual property: 9 (NCVES-SYS-163–NCVES-SYS-171)
- 14.1 Logical architecture: 9 (NCVES-SYS-172–NCVES-SYS-180)
- 14.2 Extension system: 7 (NCVES-SYS-181–NCVES-SYS-187)
- 15. Reliability, performance, accessibility, and operations: 12 (NCVES-SYS-188–NCVES-SYS-199)
- 16.1 Verification strategy: 11 (NCVES-SYS-200–NCVES-SYS-210)
- 17. Change, configuration, and release governance: 10 (NCVES-SYS-211–NCVES-SYS-220)
- 18. Reporting and deliverables: 6 (NCVES-SYS-221–NCVES-SYS-226)
- 21. Defect, incident, and corrective-action lifecycle: 7 (NCVES-SYS-227–NCVES-SYS-233)
- 22. Legacy migration and historical preservation: 6 (NCVES-SYS-234–NCVES-SYS-239)
- 23. Technology selection and implementation policy: 6 (NCVES-SYS-240–NCVES-SYS-245)
- 27.3 Capability decomposition and requirement disposition: 5 (NCVES-SYS-246–NCVES-SYS-250)
- 28. Function contract and registry lifecycle: 6 (NCVES-SYS-251–NCVES-SYS-256)
- 29. Runtime dispatch and invocation control: 9 (NCVES-SYS-257–NCVES-SYS-265)
- 30. Function verification, Oracle coverage and acceptance: 5 (NCVES-SYS-266–NCVES-SYS-270)
- 31. Work-package activation and scheduling: 5 (NCVES-SYS-271–NCVES-SYS-275)
- 32. Persistence, recovery and change impact: 4 (NCVES-SYS-276–NCVES-SYS-279)
- 33. Continuous operations and service reliability: 6 (NCVES-SYS-280–NCVES-SYS-285)
- 34. Protected workstream non-interference: 1 (NCVES-SYS-286–NCVES-SYS-286)
- 35. Requirements engineering, stakeholder validation, and architecture control: 4 (NCVES-SYS-287–NCVES-SYS-290)
- 36. Interface, supply-chain, and build assurance: 5 (NCVES-SYS-291–NCVES-SYS-295)
- 37. Data governance and connector containment: 3 (NCVES-SYS-296–NCVES-SYS-298)
- 38. AI and research-evaluation integrity: 5 (NCVES-SYS-299–NCVES-SYS-303)
- 39. Safety, risk, and operational resilience: 5 (NCVES-SYS-304–NCVES-SYS-308)
- 40. Human factors and legal applicability: 2 (NCVES-SYS-309–NCVES-SYS-310)

## 8. Current decision and next gates

**Verdict: VERIFIED SOURCE DISCOVERY; INSUFFICIENT EVIDENCE FOR BASELINE PROMOTION.**

The 310-row source population and exact contract declaration matches are verified. The 310 requirements are not all approved or source-origin validated.

The owner approval previously recorded in this workstream applies to Contract Rev0.1.0. It must not be silently reinterpreted as approval of successor Rev0.3.0. Before expanding the UITS candidate identity set from 245 to 310, the project must:
1. Complete independent review of Rev0.3.0 and its 65 additions.
2. Resolve the filename/revision mismatch and confirm the exact baseline source.
3. Complete origin, stakeholder, owner, atomicity, acceptance-criterion and verification assessments.
4. Obtain owner approval against the exact Rev0.3.0 blob SHA if Rev0.3.0 is to replace Rev0.1.0.
5. Then append new UITS candidate mappings without renumbering existing IDs.

No production allocation, registry activation, source write-back or merge is authorized by this inventory.

## 9. Machine-readable deliverables

- `NCVES_SYSTEM_REQUIREMENTS_310_SOURCE_INVENTORY_Rev0.1.0_DRAFT.csv`: all 310 source records with revision crosswalk, traceability, origin assessment, current UITS mapping and exact provenance.
- `NCVES_SYSTEM_REQUIREMENTS_310_SOURCE_MANIFEST_Rev0.1.0_DRAFT.json`: source pins, counts, checks and section distribution.
