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
EAX snapshot: ncves/roadmap-rev03/sources/SRC-NCVES-REV03-REV0.3.3.md
The EAX snapshot is bound to the same canonical source blob SHA.

## 2. Exact canonical context — local source line numbers

The following line numbers are canonical source line numbers and are repeated as local packet labels for audit citations.

### PART-002.md:0010-0018 — NCGS §0.1 and §0.2 context

0010 | ### 0.1 Purpose of this document
0011 |
0012 | NCGS establishes the governance system for all NAGAPLAS contracts. It defines how contracts are identified, classified, authored, sourced, related, reviewed, approved, changed, verified, superseded and archived.
0013 |
0014 | NCGS governs the **contract system**, not the detailed behavior of every product feature. It must not duplicate or silently replace the requirements of product, architecture, subsystem, function, geometry, interface, data, security or verification contracts.
0015 |
0016 | ### 0.2 Governing rule
0017 |
0018 | Every normative NAGAPLAS requirement MUST have:

Note: canonical source line 18 begins the general requirement rule. Its list continues beyond this packet excerpt; do not infer missing list members.

### PART-002.md:0030-0038 — NCGS §2 normative-language convention

0030 | ## 2. Normative language
0031 |
0032 | The terms **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **MAY** and **OPTIONAL** are to be interpreted as requirement-strength keywords.
0033 |
0034 | - MUST / MUST NOT: mandatory for conformance.
0035 | - SHOULD / SHOULD NOT: expected default; deviation requires a recorded rationale and impact assessment.
0036 | - MAY / OPTIONAL: permitted choice, not a requirement.
0037 |
0038 | A contract MUST identify whether a statement is normative, informative, an assumption, a hypothesis, an example or an unresolved issue. Informative text MUST NOT silently become a normative requirement.

## 3. Source candidate and proposed atomization

Source candidate ID: NCGS-OBL-0002
Source ID: SRC-NCGS-REV0.3.2
Source locator: §0.1, canonical source line 18
Exact source sentence pair (PART-002.md:0014-0014):

“NCGS governs the **contract system**, not the detailed behavior of every product feature. It must not duplicate or silently replace the requirements of product, architecture, subsystem, function, geometry, interface, data, security or verification contracts.”

The engineering atomization records candidate disposition COMPOUND_REQUIREMENT_SPLIT and proposes:

### NCGS-REQ-0005 — PART-002.md:0046-0058

Exact source excerpt:
“NCGS governs the contract system, not the detailed behavior of every product feature.”

- normative_strength: UNSPECIFIED
- normative_subject: UNSPECIFIED_IN_SOURCE
- actor: UNSPECIFIED_IN_SOURCE
- action: NCGS governs the contract system, not the detailed behavior of every product feature.
- object_scope: Bounded by NCGS §0.1 and the exact source excerpt; no broader scope inferred.
- conditions: none recorded
- exceptions: none recorded
- applicability: UNRESOLVED_FROM_ISOLATED_CANDIDATE; inspect attached exact context and full source clause.
- phase_candidate: PH-01
- gate_candidate: ROADMAP-GATE-02
- component mapping: ROADMAP_LOCAL / NCVES-ROADMAP-TRACEABILITY / ROADMAP_LOCAL_MAPPING_NOT_MANDATE_SELECTION
- status: ENGINEERING_ATOMIZED_PENDING_INDEPENDENT_AUDIT

### NCGS-REQ-0006 — PART-002.md:0060-0072

Exact source excerpt:
“It must not duplicate or silently replace the requirements of product, architecture, subsystem, function, geometry, interface, data, security or verification contracts.”

- normative_strength: UNSPECIFIED
- normative_subject: “It”
- actor: UNSPECIFIED_IN_SOURCE
- action: duplicate or silently replace the listed contract requirements.
- object_scope: Bounded by NCGS §0.1 and exact source excerpt; no broader scope inferred.
- conditions: none recorded
- exceptions: none recorded
- applicability: UNRESOLVED_FROM_ISOLATED_CANDIDATE; inspect attached exact context and full source clause.
- phase_candidate: PH-01
- gate_candidate: ROADMAP-GATE-02
- component mapping: ROADMAP_LOCAL / NCVES-ROADMAP-TRACEABILITY / ROADMAP_LOCAL_MAPPING_NOT_MANDATE_SELECTION
- status: ENGINEERING_ATOMIZED_PENDING_INDEPENDENT_AUDIT

## 4. Explicit review questions

1. Does §0.1 support the exact two source excerpts without omission, duplication or added meaning?
2. Are the two sentences independently expressible obligations/constraints, making a two-atom engineering decomposition defensible, even though the source does not command “split into two atoms”?
3. Is the antecedent of “It” sufficiently clear from the immediate context (“NCGS governs ...”) or is it ambiguous?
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
- GigaChat is requested as an external read-only reviewer; its output remains subject to source-level engineering verification and is not owner acceptance.
