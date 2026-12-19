# NCVES Rev0.3.3 — NCGS source-candidate audit packet PART-002

Classification: READ-ONLY SOURCE-CONTEXT PACKET / DERIVED ENGINEERING MATERIAL / NOT NORMATIVE
Case: NCVES-RM-NCGS-OBL-0002
Source candidate: NCGS-OBL-0002
Proposed atoms: NCGS-REQ-0005, NCGS-REQ-0006

## 1. Exact source identity

Canonical repository: 2nw8m4zf5y-jpg/Documents
Canonical path: contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md
Canonical revision: 0.3.2
Canonical commit: ecbdbd8784aa63882b3ae900c39596fce8a330b3
Canonical Git blob SHA: 2eab2b84e087d60aba96e736aa000d7ae119d95d
EAX snapshot path: ncves/roadmap-rev03/sources/SRC-NCVES-REV03-REV0.3.3.md
The snapshot is bound to the same canonical source blob SHA.

## 2. Canonical source excerpts

The numbers in the left column below are **local PART-002 packet line numbers**. Canonical NCGS line numbers are stated separately.

### PART-002.md:0010-0017 — NCGS §0.1 / §0.2 context

0010 | Canonical NCGS source line 18:
0011 | NCGS governs the **contract system**, not the detailed behavior of every product feature. It must not duplicate or silently replace the requirements of product, architecture, subsystem, function, geometry, interface, data, security or verification contracts.
0012 |
0013 | Canonical NCGS source line 22 (start of §0.2 governing rule):
0014 | Every normative NAGAPLAS requirement MUST have:
0015 | 1. one stable requirement identifier;
0016 | 2. one authoritative source or an explicitly recorded owner decision;
0017 | 3. a defined scope and applicability;

The §0.2 list continues after this excerpt. Do not infer omitted members.

### PART-002.md:0020-0028 — NCGS §2 normative-language convention

0020 | Canonical NCGS source line 69:
0021 | The terms **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **MAY** and **OPTIONAL** are to be interpreted as requirement-strength keywords.
0022 | Canonical NCGS source line 71:
0023 | - MUST / MUST NOT: mandatory for conformance.
0024 | - SHOULD / SHOULD NOT: expected default; deviation requires a recorded rationale and impact assessment.
0025 | - MAY / OPTIONAL: permitted choice, not a requirement.
0026 | Canonical NCGS source line 75:
0027 | A contract MUST identify whether a statement is normative, informative, an assumption, a hypothesis, an example or an unresolved issue. Informative text MUST NOT silently become a normative requirement.
0028 |

## 3. Source candidate and proposed atoms

Source candidate ID: NCGS-OBL-0002
Source ID: SRC-NCGS-REV0.3.2
Canonical source locator: §0.1, NCGS line 18
Test/evidence ID: NCVES-RM-NCGS-OBL-0002

### NCGS-REQ-0005 — PART-002.md:0032-0043

0032 | Exact source excerpt (from canonical line 18):
0033 | NCGS governs the **contract system**, not the detailed behavior of every product feature.
0034 | normative_strength: UNSPECIFIED
0035 | normative_subject: UNSPECIFIED_IN_SOURCE
0036 | actor: UNSPECIFIED_IN_SOURCE
0037 | action: NCGS governs the contract system, not the detailed behavior of every product feature.
0038 | object_scope: Bounded by NCGS §0.1 and the exact source excerpt; no broader scope inferred.
0039 | conditions: none recorded
0040 | exceptions: none recorded
0041 | applicability: UNRESOLVED_FROM_ISOLATED_CANDIDATE; inspect attached exact context and full source clause.
0042 | phase_candidate: PH-01; gate_candidate: ROADMAP-GATE-02
0043 | component mapping: ROADMAP_LOCAL / NCVES-ROADMAP-TRACEABILITY / ROADMAP_LOCAL_MAPPING_NOT_MANDATE_SELECTION

### NCGS-REQ-0006 — PART-002.md:0046-0058

0046 | Exact source excerpt (from canonical line 18):
0047 | It must not duplicate or silently replace the requirements of product, architecture, subsystem, function, geometry, interface, data, security or verification contracts.
0048 | normative_strength: UNSPECIFIED
0049 | normative_subject: “It”
0050 | actor: UNSPECIFIED_IN_SOURCE
0051 | action: duplicate or silently replace the listed contract requirements.
0052 | object_scope: Bounded by NCGS §0.1 and the exact source excerpt; no broader scope inferred.
0053 | conditions: none recorded
0054 | exceptions: none recorded
0055 | applicability: UNRESOLVED_FROM_ISOLATED_CANDIDATE; inspect attached exact context and full source clause.
0056 | phase_candidate: PH-01; gate_candidate: ROADMAP-GATE-02
0057 | component mapping: ROADMAP_LOCAL / NCVES-ROADMAP-TRACEABILITY / ROADMAP_LOCAL_MAPPING_NOT_MANDATE_SELECTION
0058 | status: ENGINEERING_ATOMIZED_PENDING_INDEPENDENT_AUDIT

## 4. Explicit review questions

1. Does §0.1 support the exact two source excerpts without omission, duplication or added meaning?
2. Are the two sentences independently expressible obligations/constraints, making a two-atom engineering decomposition defensible, even though the source does not command “split into two atoms”?
3. Is the antecedent of “It” sufficiently clear from the immediate context “NCGS governs ...”, or is it ambiguous?
4. Does the source itself identify an actor? If not, is recording `UNSPECIFIED_IN_SOURCE` faithful rather than a defect?
5. Does NCGS §2 unambiguously make lowercase “must not” mandatory, or is normative strength UNDERSPECIFIED because the defined keyword is uppercase “MUST NOT”? Do not silently normalize case.
6. Does §0.1 define a governance boundary for NCGS, or does it create product-feature requirements? Keep the scope distinction explicit.
7. Are PH-01, ROADMAP-GATE-02 and ROADMAP_LOCAL mandated by the canonical source, or are they engineering mapping metadata only?
8. State strongest counterarguments and any exact missing source context.

## 5. Provenance and limitations

- Canonical source blob: 2eab2b84e087d60aba96e736aa000d7ae119d95d.
- Source candidate and atomization are derived engineering material, not canonical NCGS amendments.
- The candidate ID is not a contract ID; the NCVES test ID is not a contract ID.
- No implementation or runtime test is part of this case.
- No owner approval, normative activation or phase/gate acceptance is implied.
- GigaChat is requested as an external read-only reviewer; its output remains subject to source-level verification and is not owner acceptance.
