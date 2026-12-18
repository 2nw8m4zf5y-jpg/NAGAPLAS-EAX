# NCVES Rev0.3.3 — 138 NCGS Source-Anchor Recalculation v0.1

Classification: ENGINEERING-SIDE READ-ONLY SOURCE-ANCHOR REVIEW
Status: 138/138 CANDIDATE SOURCE LINES AND 1,739/1,739 CONTEXT LINES MATCH / SEMANTIC ATOMIZATION REVIEW OPEN

## Exact source identities

- Canonical NCGS repository: 2nw8m4zf5y-jpg/Documents
- Canonical commit: ecbdbd8784aa63882b3ae900c39596fce8a330b3
- Canonical blob SHA: 2eab2b84e087d60aba96e736aa000d7ae119d95d
- EAX source snapshot blob SHA: 2eab2b84e087d60aba96e736aa000d7ae119d95d
- Atomization file: NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION.json
- Atomization blob SHA: 102764477766662cbe225ba687754716d2af9c8d

## Recalculation results

| Check | Result |
|---|---:|
| Source candidates | 138 |
| Unique source candidate IDs | 138 |
| Unique NCVES test IDs | 138 |
| Context lines compared | 1,739 |
| Exact context-line matches | 1,739/1,739 |
| Exact candidate source-line matches | 138/138 |
| Atom IDs | 283 |
| Unique atom IDs | 283 |
| Atom source pin/revision/line identity checks | 283/283 |
| Atom excerpts found in candidate context after Markdown/identifier normalization | 282/283 |
| Atom excerpts found elsewhere in pinned source but not candidate context | 1 |
| Missing source candidates/context lines | 0 |

## Semantic atomization flags

The atomization summary reports 87 compound candidates, 15 enumeration members, 7 context-only candidates and 60 ambiguous candidates.

A separate scan found:
- 103/283 atoms with normative_strength=UNSPECIFIED;
- 64/283 atoms with ambiguity_flag=true;
- one short marker atom, NCGS-REQ-0039, whose exact excerpt is only “6.” from a numbered list.

NCGS-REQ-0039 is not established as a normative obligation. It appears to be a list marker and requires Auditor disposition as a non-requirement enumeration fragment or retirement. The adjacent NCGS-REQ-0040 describes a contract-family level and has UNSPECIFIED normative strength; it also requires context-sensitive review.

These findings do not authorize rewriting canonical NCGS. Any atomization correction must be a versioned successor preserving predecessor bytes, IDs and history, and remain pending independent Auditor disposition.

## Interpretation

This review establishes exact source anchoring for all 138 candidates and their captured context ranges. It does NOT establish that all 283 extracted atoms are valid, atomic, applicable normative obligations; that every actor/action/condition/exception was correctly inferred; or that any of the 138 test cases has a functional PASS.

CI #66 remains:
- structural/source-identity preflight: 250/250 PASS;
- source-grounded SUT observations: 250/250 EXECUTED_PENDING_INDEPENDENT_ORACLE;
- functional PASS: 0;
- independent verification: 0/250.

The 138-case semantic atomization review remains OPEN / PENDING_INDEPENDENT_AUDITOR.
