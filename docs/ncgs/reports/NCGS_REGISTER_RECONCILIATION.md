# NCGS Audit Register Reconciliation

Date: 2026-12-14
Status: CORRECTED / READ-BACK VERIFIED

## 1. Test ID gaps

Current Master Test Register contains IDs 001–080, 092–106 and 127–267. Gaps 081–091 and 107–126 remain unexplained.

Historical comparison:
- e32928e7124d407271c53be97a5a7e6c2c313a76: contiguous 001–080.
- 49e2b2df25da97514e880cde0824997c9458cdac: first gap appears; register delta adds T-092 only.
- 08ee40cc12e8eb64de1e7af4c814e339c3bb6b23: 092–106 present with first gap.
- 351b65676d360899ce35f766c178e15aa5c996b8: second gap appears; register delta adds T-127..T-135.

No source inspected establishes that either range is reserved, retired, superseded or moved. No test definitions are reconstructed. Status remains UNKNOWN / OPEN. Master Test Register remains DRAFT / NOT FROZEN.

## 2. Duplicate synchronization defect

Commit 5d7655c8fc48ff247b28f2031afd4796703e27c3 contained:
- duplicate rows T-241..T-260;
- repeated HRA-016 and source-provenance sections in Master Research and Handoff;
- duplicate HRA-016 and EAX-SRC-001 entries in Findings Register;
- exact duplicate CHG-032 and CHG-033 rows;
- exact duplicate E-070 and E-071 rows;
- two different E-068 rows: an initial pending registration and a later successful CI record.

Correction:
- current MTR retains one row per test ID;
- duplicate research/findings/handoff sections removed;
- exact duplicate ledger/evidence rows removed;
- initial pending E-068 record renamed E-068-INITIAL;
- final successful evidence retains NCGS-E-068;
- all original states remain available in Git history, and the failed E-067 run remains preserved.

This is an auditor synchronization defect, not an NCGS product defect. No test outcome or underlying artifact was deleted.

## 3. Verification requirement

Read back the corrected files from the branch and verify:
- unique test IDs in MTR;
- one canonical row per CHG/E evidence ID;
- one HRA-016 and one source-provenance section in Master Research, Findings and Handoff;
- no accidental changes to normative Documents source.

No Documents source or protected branch was modified.


## 4. Read-back verification

Corrective commit 037fae2b8150013213b195bbe0aa613c343b9c30 was read back from the research branch. The current Master Test Register contains 236 rows and 236 unique IDs. Duplicate T-241..T-260 rows are absent. Change Ledger and Evidence Register contain no exact duplicate rows; Master Research, Findings and Handoff each contain one HRA-016 and one source-provenance section. E-068-INITIAL and final E-068 have unique IDs. The pre-correction commit remains in Git history. Unexplained ID gaps 081–091 and 107–126 remain open.

## 2026-12-14 — HRA-025 register reconciliation

- MTR added T-312..T-319 with explicit PASS semantics; T-320..T-328 are specified but NOT EXECUTED/BLOCKED.
- New official findings F-026..F-034 and changes CHG-048..CHG-055 each have evidence references E-106..E-114.
- Cross-section tests T-317/T-318 are separated from the prior T-304..T-309 set; T-319 isolates conditional guard evaluation.
- The historical T-ID gaps 081–091 and 107–126 remain UNKNOWN / OPEN; no definitions were reconstructed.
- Read-back and uniqueness verification must be rerun after this synchronization commit. MTR remains DRAFT / NOT FROZEN.


## 2026-12-14 — evidence identifier correction and post-sync uniqueness check

A duplicate identifier was found in the Evidence Register: two distinct HRA-021 CI run groups used NCGS-E-084. The earlier group (push run 49266957256) retains E-084; the second group (push run 49267518250, PR run 49267530324, GigaChat validate run 49267530113) is now NCGS-E-115. This is an identifier-only correction; both underlying CI evidence groups remain intact.

Post-correction read-back:
- Master Test Register: 297 table rows, 297 unique NCGS-T IDs.
- Evidence Register: 110 table rows, 110 unique NCGS-E IDs after E-084/E-115 correction.
- Findings Register: 21 finding headings, 21 unique NCGS-F IDs.
- Change Ledger: 42 top-level table rows, 42 unique NCGS-CHG IDs. Repeated CHG subheadings are lifecycle/verification events under one change, not duplicate table-row IDs.
- New HRA-025 IDs T-312..T-328, E-106..E-114, F-026..F-034 and CHG-048..CHG-056 are unique.
- Historical T-ID gaps 081–091 and 107–126 remain UNKNOWN / OPEN; no reconstruction performed.

## 2026-12-14 — final post-memo register reconciliation

The HRA-025 Documents sidecar is persisted and read back (Documents commit 1e97bdd17fc838277fa1d0786ca3ef7811460de3; memo blob 3b2095e7801859534e553dcbdb446cad3f62194b). Documents push and PR validation each passed 13 tests.

Final identifier checks after adding E-116 and CHG-057:
- Master Test Register: 297 rows / 297 unique NCGS-T IDs.
- Evidence Register: 111 rows / 111 unique NCGS-E IDs. The second distinct HRA-021 CI run was reissued from duplicate E-084 to E-115; E-116 records the Documents memo.
- Findings Register: 21 headings / 21 unique NCGS-F IDs.
- Change Ledger: 42 top-level table rows / 42 unique NCGS-CHG IDs. New CHG-048..CHG-057 are unique section IDs; repeated legacy CHG subheadings are lifecycle/verification events under one change ID.
- New HRA-025 IDs T-312..T-328, E-106..E-116, F-026..F-034 and CHG-048..CHG-057 are unique.
- Historical T-ID gaps 081–091 and 107–126 remain UNKNOWN / OPEN.

Documents Rev0.3.2 and Rev0.2.0 source blobs were read back unchanged. Documents PR #4 remains OPEN / DRAFT / UNMERGED. No NCGS AC closed; MTR remains DRAFT / NOT FROZEN.
