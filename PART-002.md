# PART-002 — full-source semantic context for NCGS-OBL-0001

Classification: NON-NORMATIVE AUDIT EVIDENCE EXCERPT / EXACT CANONICAL SOURCE TEXT

Canonical source:
- Repository: `2nw8m4zf5y-jpg/Documents`
- Path: `contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`
- Revision: `0.3.2`
- Commit: `ecbdbd8784aa63882b3ae900c39596fce8a330b3`
- Git blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`
- Source length: 1068 lines

Purpose:
This supplement supplies additional exact context from the same pinned canonical document. It does not amend, normalize, or replace PART-001. Each line below preserves the canonical source line number. The excerpts are selected to resolve applicability, actor, metadata/lifecycle-record scope, and the meaning of "required external records".

## Canonical source lines 6-8

0001 | SOURCE 6 | **Document class:** Contract Governance / Meta-Contract  
0002 | SOURCE 7 | **Applies to:** All NAGAPLAS product, architecture, engineering, interface, data, security, verification, delivery and lifecycle contracts  
0003 | SOURCE 8 | **Repository location:** `contracts/NCGS/`

## Canonical source lines 10-10

0004 | SOURCE 10 | > **Normative-effect notice.** The current lifecycle and approval state of this contract MUST be determined exclusively from its validated metadata sidecar and append-only lifecycle-event records. This Markdown file MUST NOT carry a mutable current lifecycle or approval status. If the required external records are absent, invalid or unverifiable, approval and activation MUST NOT be inferred.

## Canonical source lines 16-18

0005 | SOURCE 16 | NCGS establishes the governance system for all NAGAPLAS contracts. It defines how contracts are identified, classified, authored, sourced, related, reviewed, approved, changed, verified, superseded and archived.
0006 | SOURCE 17 | 
0007 | SOURCE 18 | NCGS governs the **contract system**, not the detailed behavior of every product feature. It must not duplicate or silently replace the requirements of product, architecture, subsystem, function, geometry, interface, data, security or verification contracts.

## Canonical source lines 22-30

0008 | SOURCE 22 | Every normative NAGAPLAS requirement MUST have:
0009 | SOURCE 23 | 1. one stable requirement identifier;
0010 | SOURCE 24 | 2. one authoritative source or an explicitly recorded owner decision;
0011 | SOURCE 25 | 3. a defined scope and applicability;
0012 | SOURCE 26 | 4. an identified owning contract;
0013 | SOURCE 27 | 5. traceability to dependent requirements and, where verifiable, tests or other evidence;
0014 | SOURCE 28 | 6. a known lifecycle and approval state.
0015 | SOURCE 29 | 
0016 | SOURCE 30 | A requirement without sufficient source, scope or acceptance meaning MUST be marked `UNDERSPECIFIED`, `UNKNOWN` or `CONFLICTED`. It MUST NOT be completed by guesswork.

## Canonical source lines 181-198

0017 | SOURCE 181 | 1. **NCGS / L0:** governs contract identity, authority, lifecycle and traceability.
0018 | SOURCE 182 | 2. **Product contract / L1:** defines product outcomes, product-wide invariants and capability boundaries.
0019 | SOURCE 183 | 3. **Architecture and stage contracts / L2:** define system decomposition, architecture constraints and stage entry/exit conditions.
0020 | SOURCE 184 | 4. **Subsystem and interface contracts / L3:** define ownership, APIs, data exchange and subsystem obligations.
0021 | SOURCE 185 | 5. **Function and component contracts / L4:** define detailed behavior, inputs, outputs, state transitions and failure semantics.
0022 | SOURCE 186 | 6. **Verification contracts / L5:** define the evidence required to demonstrate conformance.
0023 | SOURCE 187 | 
0024 | SOURCE 188 | This is a relationship model, not an automatic priority ladder. Cross-cutting contracts can constrain several levels simultaneously. A child contract cannot overrule its parent merely because it is more detailed.
0025 | SOURCE 189 | 
0026 | SOURCE 190 | ### 5.3 Existing contract families
0027 | SOURCE 191 | 
0028 | SOURCE 192 | The following are known contract areas and MUST be registered with their actual revision and status:
0029 | SOURCE 193 | - `NAGAPLAS-PRODUCT-120`: F001–F120 product requirements baseline.
0030 | SOURCE 194 | - `NAGAPLAS-AI-INTEROP-001`: AI Copilot & C++20 Core Interop Protocol, source version 1.2.0 with review wrapper.
0031 | SOURCE 195 | - `NAGAPLAS-SEC-001`: Security & IP Protection / SHIELD.
0032 | SOURCE 196 | - `ADR-006`: architecture decision contract and its controlled revision history.
0033 | SOURCE 197 | 
0034 | SOURCE 198 | Their current approval state MUST be read from the live artifact and approval record. NCGS does not retroactively approve, reject, rewrite or supersede them.

## Canonical source lines 721-740

0035 | SOURCE 721 | ### 24.4 Amendment to §11: metadata and deterministic hashing
0036 | SOURCE 722 | 
0037 | SOURCE 723 | Every contract MUST have a sibling machine-readable metadata record named <CONTRACT-ID>.meta.json conforming to schemas/contract-record.schema.json. JSON is the canonical metadata format for Rev0.2; YAML is not an alternative canonical source. The contract index MUST be generated deterministically from metadata and validated transition/evidence records. Hand-maintained duplicate entries are prohibited.
0038 | SOURCE 724 | 
0039 | SOURCE 725 | The normative Markdown document and mutable governance metadata MUST have separate identities:
0040 | SOURCE 726 | - spec_hash: SHA-256 of the normative Markdown file after the canonicalization algorithm below.
0041 | SOURCE 727 | - meta_hash: SHA-256 of canonical JSON metadata after removing the meta_hash property from the hash input.
0042 | SOURCE 728 | - Git blob/commit SHA: repository identity; it MUST NOT substitute for spec_hash or meta_hash.
0043 | SOURCE 729 | 
0044 | SOURCE 730 | The normative Markdown MUST NOT contain mutable lifecycle state, approval state or generated timestamps. Those belong in metadata and append-only records. Lifecycle transitions MUST NOT alter spec_hash. A normative text or revision change creates a new controlled revision and spec_hash.
0045 | SOURCE 731 | 
0046 | SOURCE 732 | For spec_hash: require UTF-8 without BOM; reject invalid UTF-8; normalize CRLF and bare CR line endings to LF; preserve every other code point and distinction, including trailing spaces, indentation, blank lines, tabs, code fences and Unicode normalization form; encode as UTF-8 and compute SHA-256. Trimming trailing whitespace, collapsing blank lines and Unicode normalization are prohibited because they can change Markdown semantics.
0047 | SOURCE 733 | 
0048 | SOURCE 734 | For meta_hash and event hashes, use RFC 8785 JSON Canonicalization Scheme (JCS) over UTF-8 JSON. Reject duplicate keys, non-finite numbers, invalid Unicode and values not representable by JCS. For meta_hash omit only meta_hash. For event_hash omit only event_hash and retain previous_event_hash. Implementations MUST pass RFC 8785 test vectors.
0049 | SOURCE 735 | 
0050 | SOURCE 736 | Every evidence bundle binds to (contract_id, contract_revision, spec_hash, requirement_id). Evidence for another spec_hash MUST NOT satisfy the current revision unless a recorded impact assessment explicitly establishes continued applicability. Lifecycle-only metadata changes do not invalidate evidence; normative changes do.
0051 | SOURCE 737 | 
0052 | SOURCE 738 | ### 24.5 Amendment to §12: evidence bundle and revocation
0053 | SOURCE 739 | 
0054 | SOURCE 740 | Every evidence item MUST be an immutable record conforming to schemas/evidence-bundle.schema.json. It binds evidence_id, contract_id, contract_revision, spec_hash, requirement_id, evidence type, method, result, actor, creation time, source identity and at least one immutable artifact reference.

## Canonical source lines 971-1002

0055 | SOURCE 971 | ### 26.7 Registry implementation boundary
0056 | SOURCE 972 | 
0057 | SOURCE 973 | This Rev0.3.0 tree is an initial observed inventory snapshot embedded in the governance contract. It is **not** the canonical generated contract index required by Rev0.2 §24.2.
0058 | SOURCE 974 | 
0059 | SOURCE 975 | The following prerequisites remain open before the generated registry can be called operational:
0060 | SOURCE 976 | 
0061 | SOURCE 977 | 1. create and validate a metadata sidecar for each registered contract revision using `contract-record.schema.json`;
0062 | SOURCE 978 | 2. create immutable lifecycle transition events and establish trusted approval/actor records;
0063 | SOURCE 979 | 3. compute and verify `spec_hash` and `meta_hash` for every registered normative artifact;
0064 | SOURCE 980 | 4. resolve missing/ambiguous contract IDs and canonical locations;
0065 | SOURCE 981 | 5. implement deterministic registry generation from metadata and event records;
0066 | SOURCE 982 | 6. validate typed relationships, target revisions, unresolved conflicts and graph integrity;
0067 | SOURCE 983 | 7. generate and validate a baseline manifest under the deterministic rules in §24.6.
0068 | SOURCE 984 | 
0069 | SOURCE 985 | Until those prerequisites are completed, this appendix is the authoritative *observed inventory snapshot for this revision only*, while the canonical generated registry remains `NOT IMPLEMENTED / NOT VERIFIED`. Do not claim NCGS-AC-001, AC-002, AC-004, AC-005 or AC-018 has passed on the strength of this table.
0070 | SOURCE 986 | 
0071 | SOURCE 987 | ### 26.8 Required workflow for creating and registering a new contract
0072 | SOURCE 988 | 
0073 | SOURCE 989 | A new contract MUST be registered before it is treated as part of the normative contract system:
0074 | SOURCE 990 | 
0075 | SOURCE 991 | 1. **Check for an existing owner.** Search the current register and repository for an existing contract that already owns the requirement. Extend that contract unless a distinct ownership, interface, risk, lifecycle, verification or change boundary justifies a new one.
0076 | SOURCE 992 | 2. **Reserve identity.** Assign one stable Contract ID, short name, subject family and refinement level. Check for collisions. Do not infer IDs from folder names.
0077 | SOURCE 993 | 3. **Declare scope and authority.** Name the accountable owner, source artifacts, exact parent requirement IDs, out-of-scope topics and approval authority.
0078 | SOURCE 994 | 4. **Create the package.** Create `contracts/<CONTRACT-ID>/` with a normative document, README, immutable source snapshots, schemas, tests, evidence and records as applicable. Start from the current NCGS template.
0079 | SOURCE 995 | 5. **Write traceable requirements.** Give each requirement a stable ID, normative strength, source, rationale, applicability and verification/acceptance method. Keep unknowns and conflicts explicit.
0080 | SOURCE 996 | 6. **Register typed relationships.** Use the relation types in §6 and distinguish contract relations from dependency types. Identify exact target revisions and exit conditions. Do not create speculative hard prerequisites.
0081 | SOURCE 997 | 7. **Create metadata and lifecycle records.** Add a schema-valid metadata sidecar, calculate hashes under §24, and append the initial lifecycle event. Missing identity, provenance or actor data blocks registration as a conformant record.
0082 | SOURCE 998 | 8. **Validate the package.** Run schema, link, graph, provenance and document-structure checks. Preserve exact commands, exit codes, stdout, stderr and artifact identities.
0083 | SOURCE 999 | 9. **Review and submit.** Open a Draft PR with source provenance, change-impact analysis, test evidence, unresolved issues and the exact proposed revision.
0084 | SOURCE 1000 | 10. **Obtain owner decision.** Only an explicit owner approval bound to the exact revision and `spec_hash` can move a contract to APPROVED. Implementation authorization, verification, integration, delivery and owner acceptance remain separate decisions.
0085 | SOURCE 1001 | 
0086 | SOURCE 1002 | A PR, commit, generated document, green CI run or assistant statement is not approval. A new contract MUST NOT silently alter an existing contract's requirements or lifecycle state.

## Canonical source lines 1004-1017

0087 | SOURCE 1004 | ## 27. Rev0.3.2 revision identity and external lifecycle record
0088 | SOURCE 1005 | 
0089 | SOURCE 1006 | | Field | Value |
0090 | SOURCE 1007 | |---|---|
0091 | SOURCE 1008 | | Revision | 0.3.2 |
0092 | SOURCE 1009 | | Predecessor revision | 0.3.1 |
0093 | SOURCE 1010 | | Predecessor source blob | 3d11af10bd26cc26ca5cd3a1fe55aee54f1a9c7c |
0094 | SOURCE 1011 | | Current lifecycle state | NOT EMBEDDED IN THIS FILE |
0095 | SOURCE 1012 | | Current approval decision | NOT EMBEDDED IN THIS FILE |
0096 | SOURCE 1013 | | Metadata record location | contracts/NCGS/NAGAPLAS-CGF-001.meta.json |
0097 | SOURCE 1014 | | Lifecycle event location | contracts/NCGS/events/ |
0098 | SOURCE 1015 | | Lifecycle authority | Validated metadata projection plus append-only transition-event chain under §24.3 and §24.4 |
0099 | SOURCE 1016 | 
0100 | SOURCE 1017 | This section is a static pointer, not a lifecycle or approval record. The current state MUST be derived from the exact external records and MUST NOT be copied into this Markdown. If the metadata record or event chain is missing, invalid, stale or unverifiable, the contract MUST NOT be treated as APPROVED or ACTIVE. Historical approval records in prior revision sections are immutable historical snapshots and MUST NOT be edited to reflect current state.

## Canonical source lines 1032-1040

0101 | SOURCE 1032 | ### 28.2 Clarification to §24.4: immutable normative identity
0102 | SOURCE 1033 | 
0103 | SOURCE 1034 | The normative Markdown MUST NOT contain a mutable current lifecycle state, approval state, generated timestamp or current decision outcome. A static statement identifying the external metadata/event-record locations is permitted. The current lifecycle/approval state MUST exist only in the validated metadata projection and append-only decision/transition records.
0104 | SOURCE 1035 | 
0105 | SOURCE 1036 | A lifecycle-only change MUST update the external metadata/event records and MUST NOT modify the normative Markdown bytes or spec_hash. A change to normative text MUST create a new controlled revision and a new spec_hash. A stale status field MUST NOT be retained in the Markdown as a substitute for missing external records.
0106 | SOURCE 1037 | 
0107 | SOURCE 1038 | ### 28.3 Clarification to §27: approval evidence is external
0108 | SOURCE 1039 | 
0109 | SOURCE 1040 | The current approval record MUST be a separate immutable decision artifact bound to contract_id, exact revision and spec_hash. The transition event that records approval MUST reference that decision artifact. The normative Markdown MUST NOT be edited to change PENDING to APPROVED or to add a mutable current approval timestamp. The absence of a valid external approval decision means no approval is established.

## Canonical source lines 1055-1063

0110 | SOURCE 1055 | ## 29. Rev0.3.2 corrective normative amendment
0111 | SOURCE 1056 | 
0112 | SOURCE 1057 | ### 29.1 Amendment to §9: document control and mutable workflow state
0113 | SOURCE 1058 | 
0114 | SOURCE 1059 | Replace item 1 in §9, "Document control", with:
0115 | SOURCE 1060 | 
0116 | SOURCE 1061 | 1. **Document identity:** stable contract ID, title, revision, accountable owner role and canonical location. Current lifecycle state, approval decision, reviewer assignments, current review outcome and generated timestamps MUST be maintained only in validated metadata and append-only records; they MUST NOT be embedded as mutable fields in normative Markdown. Static historical dates MAY be included only when they are immutable properties of that revision and are not represented as a current generated timestamp. Each contract MUST provide a static pointer to the authoritative metadata and lifecycle-record locations.
0117 | SOURCE 1062 | 
0118 | SOURCE 1063 | This amendment reconciles §9 with §24.4 and §28.2. A contract's current lifecycle or approval state MUST NOT be inferred from a status label in its normative Markdown. Missing, invalid or unverifiable external records MUST NOT be replaced by a Markdown status field. Reviewer identities, review assignments, findings and decisions belong in the applicable review/attestation records.

## Audit cautions

- The source candidate ID `NCGS-OBL-0001` and NCVES test/evidence ID `NCVES-RM-NCGS-OBL-0001` are engineering identifiers, not separate NAGAPLAS contracts.
- Do not infer the actor of the three normative-effect clauses from general owner/actor rules elsewhere unless the source binds a specific role to those actions.
- Do not treat absence of an explicit command to "atomize" as proof that a three-atom decomposition is invalid. Assess whether each atom preserves a distinct normative clause.
- The source itself distinguishes the contract system from detailed product-feature behavior and defines NCGS as the L0 contract-governance layer.
- ROADMAP_LOCAL / PH-01 / ROADMAP-GATE-02 are not shown in these canonical excerpts; check the full source text and do not treat engineering mapping metadata as a normative mandate.
