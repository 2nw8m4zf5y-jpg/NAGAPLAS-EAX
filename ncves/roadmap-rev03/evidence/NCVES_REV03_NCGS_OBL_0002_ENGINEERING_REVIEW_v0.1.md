# NCGS-OBL-0002 — engineering source review v0.1

**Classification:** ENGINEERING ASSESSMENT / NON-NORMATIVE / NOT OWNER ACCEPTANCE / NOT INDEPENDENT AUDITOR VERDICT  
**Case:** NCVES-RM-NCGS-OBL-0002  
**Source candidate:** NCGS-OBL-0002  
**Atoms:** NCGS-REQ-0005, NCGS-REQ-0006

## 1. Exact provenance

Canonical repository: `2nw8m4zf5y-jpg/Documents`  
Canonical path: `contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`  
Canonical revision: `0.3.2`  
Canonical commit: `ecbdbd8784aa63882b3ae900c39596fce8a330b3`  
Canonical blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`

EAX atomization file: `ncves/roadmap-rev03/NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION.json`  
Reviewed blob: `102764477766662cbe225ba687754716d2af9c8d`

## 2. Source facts

- NCGS §0.1, line 16: NCGS establishes the governance system for all NAGAPLAS contracts.
- NCGS §0.1, line 18: “NCGS governs the contract system, not the detailed behavior of every product feature. It must not duplicate or silently replace ...”
- NCGS §2, line 69: uppercase MUST/MUST NOT and other listed terms are requirement-strength keywords.
- NCGS §2, line 71: MUST / MUST NOT are mandatory for conformance.
- NCGS §2, line 75: a contract MUST identify whether a statement is normative, informative, an assumption, a hypothesis, an example or an unresolved issue.

The source line 18 contains two sentences separated by a period. The first is a declarative statement about NCGS's governance scope. The second uses lowercase “must not”.

## 3. Engineering findings

### ER-01 — Normative strength is underspecified

The source defines uppercase **MUST** and **MUST NOT** as requirement-strength keywords but does not state whether lowercase “must not” is equivalent or non-normative. No case-sensitivity rule is supplied. Therefore it is not proven contradictory, but its normative force is not fully established.

**Assessment:** UNDERSPECIFIED.

### ER-02 — Candidate-level normative strength overstates the compound source

The candidate record sets `original_normative_strength=MUST NOT`, while the two atoms each use `normative_strength=UNSPECIFIED`. The first sentence has no modal keyword; the second has lowercase “must not”. The candidate-level MUST NOT label is not directly supported as a uniform strength for the full compound line.

**Assessment:** METADATA INCONSISTENCY / OWNER CLARIFICATION REQUIRED. Do not silently rewrite the canonical source.

### ER-03 — Grammatical subject is recoverable

“It” immediately follows “NCGS governs ...” in the same source line. Its grammatical antecedent is NCGS. The atom's `normative_subject="It"` can be normalized to `NCGS` without changing the source. No accountable human role is named; preserving `actor=UNSPECIFIED_IN_SOURCE` is reasonable if actor means responsible role rather than grammatical subject.

**Assessment:** SUBJECT RESOLVABLE; HUMAN/ROLE ACTOR UNSPECIFIED.

### ER-04 — Two-atom decomposition is defensible as engineering segmentation

The two sentences express different propositions: governance scope and a prohibition against duplication/replacement. Representing them as separate derived atoms is defensible. The source does not itself mandate atomization, so this is a method choice, not a source requirement.

**Assessment:** DEFENSIBLE ENGINEERING DECOMPOSITION; NOT A NORMATIVE ATOMIZATION MANDATE.

### ER-05 — Roadmap identifiers are engineering metadata

The candidate explicitly records `ROADMAP_LOCAL_MAPPING_NOT_MANDATE_SELECTION`. PH-01, ROADMAP-GATE-02 and ROADMAP_LOCAL are not shown as canonical NCGS mandates.

**Assessment:** NON-NORMATIVE MAPPING METADATA.

## 4. Case disposition

**Engineering assessment: INSUFFICIENT / NOT ACCEPTED.**

The exact source wording is captured, and the two-sentence split is defensible. However, the normative force of lowercase “must not” is not defined by the supplied convention, and the candidate-level `MUST NOT` label is not justified as a uniform strength for the full source line. The source does not support the additional GigaChat findings that the pronoun is ambiguous or that the two-sentence split is inherently invalid.

This is not an independent auditor verdict and does not count toward the 250 independent case verdicts. It does not authorize changing canonical NCGS or the frozen register. An owner decision or an approved canonical clarification is required before normative classification is closed.

## 5. GigaChat output review

- Issue #176 / Run #68: report generated but internally contradictory about CONTRADICTED versus UNDERSPECIFIED normative strength.
- Issue #177 / Run #78: repeated unsupported pronoun, atomization and mapping findings; no resolution of normative strength.
- Issue #178 / Run #79: reported a candidate metadata issue but contradicted itself by marking that finding UNSUPPORTED in the evidence addendum; incorrectly described the source as one sentence with semicolon-separated parts; did not resolve the lowercase/uppercase question.
- Bridge regression tests: 284/284 passed on Run #79. This validates bridge tests only, not the semantic report.

All GigaChat reports remain GENERATED / NOT ACCEPTED. No report is entered as a case verdict.
