# NCVES Rev0.3 — Engineering Preliminary Locator Crosswalk

**Workpaper:** NCVES-REV03-LOCATOR-ENGINEERING-CROSSWALK-001  
**Revision:** 0.1  
**Classification:** NON-NORMATIVE / ENGINEERING PRELIMINARY / NOT AN AUDITOR VERDICT  
**Register:** Rev0.3.2, blob `d741c5604ab8c32c03fa821eda8a22b6624bafe9`  
**Locator source:** commit `8e83647e618dbdcdc81d3e50f1647b872025004a`, blob `dbd076dd15215aa0b0efd5c434ae1be32c0c7970`  
**Current roadmap candidate:** commit `ce7a1bc96f96a364f51e7656f49a04db9e8757ff`, blob `26466bc925c9cf2a4781671024bd00344413a4fe`

## Result boundaries

- Locator content integrity: **17/17 VERIFIED** by the pinned-source preflight.
- Registered scenario to source trigger: **16/17 exact matches**.
- Required correction to source missing-control: **17/17 semantic matches** after normalizing hyphens/whitespace. ADV-12 has a harmless hyphen/space variant.
- One material mismatch: **ADV-01**. The test record says *NCVES changes*; locator line 553 says *NCGS changes*. These are not interchangeable. The frozen register was not changed.
- Current Rev0.3 candidate text crosswalk: **8 preliminary SUPPORTED / 9 preliminary PARTIAL**. This is Engineering's reading of the pinned candidate text, not an independent adequacy verdict.
- Independent Auditor dispositions: **0/17**. Independent semantic support remains **0/17**.

## Locator-by-locator mapping

| Test ID | Source line | Scenario ↔ trigger | Correction ↔ missing control | Rev0.3 preliminary | Candidate references |
|---|---:|---|---|---|---|
| NCVES-RM-ADV-01 | 553 | MISMATCH | MATCH | PARTIAL | §13, lines 194, 198 |
| NCVES-RM-ADV-02 | 554 | MATCH | MATCH | SUPPORTED | §§0, 11, 12, 16, lines 38, 179, 189, 235 |
| NCVES-RM-ADV-03 | 555 | MATCH | MATCH | SUPPORTED | §§0, 11, lines 19-25, 161-181 |
| NCVES-RM-ADV-04 | 556 | MATCH | MATCH | SUPPORTED | §§5-6, 8, 19, lines 100, 103, 268, 274 |
| NCVES-RM-ADV-05 | 557 | MATCH | MATCH | PARTIAL | §5, lines 78-81 |
| NCVES-RM-ADV-06 | 558 | MATCH | MATCH | PARTIAL | §§0, 1, lines 29, 38 |
| NCVES-RM-ADV-07 | 559 | MATCH | MATCH | PARTIAL | §§8, 9, 16, lines 121, 130, 208 |
| NCVES-RM-ADV-08 | 560 | MATCH | MATCH | PARTIAL | §§8-9, 13, lines 130, 194 |
| NCVES-RM-ADV-09 | 561 | MATCH | MATCH | PARTIAL | §§0, 11-12, 16, lines 38, 179, 189, 234-235 |
| NCVES-RM-ADV-10 | 562 | MATCH | MATCH | SUPPORTED | §9, lines 139-154 |
| NCVES-RM-ADV-11 | 563 | MATCH | MATCH | PARTIAL | §9, lines 139-154 |
| NCVES-RM-ADV-12 | 564 | MATCH | MATCH | PARTIAL | §§5-6, 19, lines 268, 274 |
| NCVES-RM-ADV-13 | 565 | MATCH | MATCH | SUPPORTED | §§5, 6, 8, 19, lines 100, 198, 203, 274 |
| NCVES-RM-ADV-14 | 566 | MATCH | MATCH | SUPPORTED | §§11-13, 16, lines 179, 194, 208 |
| NCVES-RM-ADV-15 | 567 | MATCH | MATCH | SUPPORTED | §13, line 194 |
| NCVES-RM-ADV-16 | 568 | MATCH | MATCH | SUPPORTED | §§11-12, lines 25, 187, 189 |
| NCVES-RM-ADV-17 | 569 | MATCH | MATCH | PARTIAL | §§0, 1, 13, 20, lines 29, 38, 194, 306 |

## Material finding: LOCATOR-MISMATCH-ADV-01

The successor test record `NCVES-RM-ADV-01` describes a change to NCVES during NCVES research. Its locator resolves to source report §15 line 553, whose trigger is a change to NCGS during NCVES research. The locator therefore does not semantically support the registered scenario as currently worded.

This is not repaired by paraphrase. The Independent Auditor must determine whether the frozen test scenario or locator binding is defective. Any change to the frozen register requires its approved Change Request process and a successor revision. Engineering must not silently edit the frozen register or rewrite the pinned source.

## Editorial variant: LOCATOR-TEXT-VARIANT-ADV-12

The registered correction says `no-false-success`; the source says `no false-success`. After hyphen/whitespace normalization, the phrases match. This is editorial, not a substantive locator defect.

## Current candidate preliminary adequacy notes

The original Rev0.2 audit table labels 11 cases COVERED and 6 PARTIAL. Its own definition states that COVERED means a credible response is described, not that it is implemented or tested. This workpaper separately checks whether the current pinned Rev0.3 candidate text appears to address each missing control. The preliminary labels above must not be used to update Auditor-owned states or to claim implementation.

## Required independent work

1. Retrieve the exact pinned audit source and successor test register independently.
2. Resolve ADV-01 without changing the frozen register in place.
3. Independently assess each current Rev0.3 response against the original audit row's missing control.
4. Record 17 separate Auditor dispositions with exact source and evidence identities.
5. Keep all unverified cases pending; do not infer support from locator integrity or preflight PASS.

**No normative effect. No register mutation. No independent verification claim.**
