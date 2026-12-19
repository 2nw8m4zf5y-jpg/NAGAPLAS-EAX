# NCGS-OBL-0003 — source-only semantic review packet

0001 | PACKET_ID=NCVES-REV03-NCGS-OBL-0003-SEMANTIC-REVIEW
0002 | CASE_ID=NCVES-RM-NCGS-OBL-0003
0003 | SOURCE_CANDIDATE_ID=NCGS-OBL-0003
0004 | SOURCE_REPOSITORY=2nw8m4zf5y-jpg/Documents
0005 | CANONICAL_SOURCE_PATH=contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md
0006 | CANONICAL_SOURCE_REVISION=0.3.2
0007 | CANONICAL_SOURCE_COMMIT=ecbdbd8784aa63882b3ae900c39596fce8a330b3; CANONICAL_SOURCE_BLOB=2eab2b84e087d60aba96e736aa000d7ae119d95d
0008 | SOURCE_LOCATOR=§0.2 Governing rule, canonical line 22; source candidate exact line: Every normative NAGAPLAS requirement MUST have:

0009 | CANONICAL_SOURCE | Canonical NCGS line 22: Every normative NAGAPLAS requirement MUST have:
0010 | CANONICAL_SOURCE | Canonical NCGS line 23: 1. one stable requirement identifier;
0011 | CANONICAL_SOURCE | Canonical NCGS line 24: 2. one authoritative source or an explicitly recorded owner decision;
0012 | CANONICAL_SOURCE | Canonical NCGS line 25: 3. a defined scope and applicability;
0013 | CANONICAL_SOURCE | Canonical NCGS line 26: 4. an identified owning contract;
0014 | CANONICAL_SOURCE | Canonical NCGS line 27: 5. traceability to dependent requirements and, where verifiable, tests or other evidence;
0015 | CANONICAL_SOURCE | Canonical NCGS line 28: 6. a known lifecycle and approval state.
0016 | CANONICAL_SOURCE | Canonical NCGS line 30: A requirement without sufficient source, scope or acceptance meaning MUST be marked `UNDERSPECIFIED`, `UNKNOWN` or `CONFLICTED`. It MUST NOT be completed by guesswork.
0017 | CANONICAL_SOURCE | Canonical NCGS line 34: A contract is split when doing so creates a meaningful ownership, interface, lifecycle, risk, verification or change boundary.

0018 | DERIVED_ATOMIZATION | ATOMIZATION_FILE=ncves/roadmap-rev03/NCVES_REV03_NCGS_REQUIREMENT_ATOMIZATION.json; ATOMIZATION_BLOB=102764477766662cbe225ba687754716d2af9c8d
0019 | DERIVED_ATOMIZATION | source_candidate_id=NCGS-OBL-0003
0020 | DERIVED_ATOMIZATION | original_normative_strength=MUST
0021 | DERIVED_ATOMIZATION | candidate_disposition=ATOMIC_REQUIREMENT
0022 | DERIVED_ATOMIZATION | disposition_rationale=One provisional obligation retained; independent reviewer must challenge atomicity and context. Enumerated list/table members are retained as exact context items and must be assessed as separate requirements or values during independent review.
0023 | DERIVED_ATOMIZATION | atom_id=NCGS-REQ-0007
0024 | DERIVED_ATOMIZATION | exact_source_excerpt=Every normative NAGAPLAS requirement MUST have:
0025 | DERIVED_ATOMIZATION | normative_strength=MUST; normative_subject=Every normative NAGAPLAS requirement; actor=UNSPECIFIED_IN_SOURCE; action=have:
0026 | DERIVED_ATOMIZATION | object_scope=Bounded by NCGS §0.2 and the exact source excerpt; no broader scope inferred.
0027 | DERIVED_ATOMIZATION | conditions=[]; exceptions=[]; applicability=UNRESOLVED_FROM_ISOLATED_CANDIDATE; status=ENGINEERING_ATOMIZED_PENDING_INDEPENDENT_AUDIT
0028 | DERIVED_ATOMIZATION | enumerated_items:
0029 | DERIVED_ATOMIZATION | 1. one stable requirement identifier;
0030 | DERIVED_ATOMIZATION | 2. one authoritative source or an explicitly recorded owner decision;
0031 | DERIVED_ATOMIZATION | 3. a defined scope and applicability;
0032 | DERIVED_ATOMIZATION | 4. an identified owning contract;
0033 | DERIVED_ATOMIZATION | 5. traceability to dependent requirements and, where verifiable, tests or other evidence;
0034 | DERIVED_ATOMIZATION | 6. a known lifecycle and approval state.
0035 | DERIVED_ATOMIZATION | phase_candidate=PH-01; gate_candidate=ROADMAP-GATE-02; mapping=ROADMAP_LOCAL / NCVES-ROADMAP-TRACEABILITY; mapping status=ROADMAP_LOCAL_MAPPING_NOT_MANDATE_SELECTION
0036 | DERIVED_ATOMIZATION | atom_review_questions: Is the normative actor explicit in the complete clause? Does the full clause add conditions, exceptions or scope limits? Is this one independently testable obligation, or should it be split/merged? Does the source define applicability beyond the NCGS contract-system default?

0037 | REVIEW_SCOPE | Review exactly one atom NCGS-REQ-0007 and its six enumerated context items. Do not review NCGS-OBL-0001, NCGS-OBL-0002 or any other case.
0038 | REVIEW_SCOPE | Assess whether the atomization has preserved the full normative obligation, whether the six enumerated items are separate sub-obligations or attributes, and whether the parent atom can be independently tested without them.
0039 | REVIEW_SCOPE | Distinguish canonical source statements from derived atomization metadata and roadmap mapping. Do not treat metadata as canonical requirements.
0040 | REVIEW_SCOPE | If the parent atom is incomplete or its atomicity cannot be resolved from the source/context, use INSUFFICIENT rather than guessing.
