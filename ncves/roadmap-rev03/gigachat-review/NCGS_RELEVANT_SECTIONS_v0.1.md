# NCGS Rev0.3.2 — GigaChat Review Excerpt (Derived, Non-Authoritative Copy)

Original source: Documents repository commit `ecbdbd8784aa63882b3ae900c39596fce8a330b3`, canonical blob `2eab2b84e087d60aba96e736aa000d7ae119d95d`. EAX source snapshot blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`. This file contains verbatim line excerpts only; it is not a new contract revision and has no independent normative authority.

The Documents tree at the cited source commit and the contract-roadmaps candidate branch was searched for NCGS metadata sidecars and lifecycle-event records; none was located. Current NCGS approval/normative state therefore remains UNKNOWN / NOT VERIFIED. Do not infer approval from the Markdown content or Git commit.

## Original source lines 1-28

0001: # NAGAPLAS Contract Governance Standard (NCGS)
0002: 
0003: **Contract ID:** NAGAPLAS-CGF-001  
0004: **Short name:** NCGS  
0005: **Revision:** 0.3.2  
0006: **Document class:** Contract Governance / Meta-Contract  
0007: **Applies to:** All NAGAPLAS product, architecture, engineering, interface, data, security, verification, delivery and lifecycle contracts  
0008: **Repository location:** `contracts/NCGS/`
0009: 
0010: > **Normative-effect notice.** The current lifecycle and approval state of this contract MUST be determined exclusively from its validated metadata sidecar and append-only lifecycle-event records. This Markdown file MUST NOT carry a mutable current lifecycle or approval status. If the required external records are absent, invalid or unverifiable, approval and activation MUST NOT be inferred.
0011: 
0012: ## 0. Document control
0013: 
0014: ### 0.1 Purpose of this document
0015: 
0016: NCGS establishes the governance system for all NAGAPLAS contracts. It defines how contracts are identified, classified, authored, sourced, related, reviewed, approved, changed, verified, superseded and archived.
0017: 
0018: NCGS governs the **contract system**, not the detailed behavior of every product feature. It must not duplicate or silently replace the requirements of product, architecture, subsystem, function, geometry, interface, data, security or verification contracts.
0019: 
0020: ### 0.2 Governing rule
0021: 
0022: Every normative NAGAPLAS requirement MUST have:
0023: 1. one stable requirement identifier;
0024: 2. one authoritative source or an explicitly recorded owner decision;
0025: 3. a defined scope and applicability;
0026: 4. an identified owning contract;
0027: 5. traceability to dependent requirements and, where verifiable, tests or other evidence;
0028: 6. a known lifecycle and approval state.

## Original source lines 200-237

0200: ## 6. Contract relationships and dependency semantics
0201: 
0202: Every inter-contract relationship MUST use one of the following typed relations:
0203: 
0204: | Relation | Meaning | Required control |
0205: |---|---|---|
0206: | `GOVERNS` | Governance standard applies to a contract | Scope and applicable clauses |
0207: | `DERIVES_FROM` | Requirement is derived from a source or parent requirement | Source ID, exact revision and rationale |
0208: | `REFINES` | Child adds detail without changing parent meaning | Parent requirement IDs and refinement proof |
0209: | `CONSTRAINS` | One contract imposes a boundary on another | Exact constrained scope and resolution rule |
0210: | `IMPLEMENTS` | Implementation artifact claims to realize a contract | Commit/build identity and traceability |
0211: | `VERIFIES` | Test or proof checks a requirement | Test ID, oracle, inputs and evidence |
0212: | `INTERFACES_WITH` | Two contracts define connected sides of an interface | Both owners, schema/version and compatibility |
0213: | `SUPERSEDES` | A new approved revision replaces an older one | Explicit replacement scope and migration |
0214: | `CONFLICTS_WITH` | Requirements cannot currently be reconciled | Conflict record and affected scope |
0215: | `INFORMS` | Non-normative source provides context | Must not be treated as authority |
0216: 
0217: The generic word `Depends On` MUST NOT be used as the sole normative relationship type. Where dependencies affect implementation order, they MUST be classified as:
0218: - `HARD_PREREQUISITE`
0219: - `API_OR_DATA_CONTRACT`
0220: - `RUNTIME_DEPENDENCY`
0221: - `INTEGRATION_DEPENDENCY`
0222: - `VERIFICATION_DEPENDENCY`
0223: - `OPTIONAL_RELATIONSHIP`
0224: 
0225: A dependency edge MUST identify source, target, type, rationale, owner, version and exit condition. Cycles MUST be detected and recorded. A cycle is not automatically a defect, but it MUST NOT be hidden by arbitrary topological sorting. The responsible owners MUST provide either a valid staged/bootstrap strategy or a justified declaration that the relation is not a strict prerequisite.
0226: 
0227: ## 7. Authority, precedence and conflict resolution
0228: 
0229: ### 7.1 Authority is scoped, not merely hierarchical
0230: 
0231: No universal document ordering can resolve every conflict. Authority MUST be evaluated by:
0232: 1. explicit owner decisions and approvals that apply to the exact subject and scope;
0233: 2. the canonical registry for stable identities and names;
0234: 3. the approved contract that owns the specific requirement;
0235: 4. approved parent contracts for requirements that the child is refining;
0236: 5. approved architecture and interface contracts for their declared boundaries;
0237: 6. roadmap artifacts for sequencing and work selection, not for silently redefining product behavior;

## Original source lines 264-300

0264: ### 8.1 Contract document states
0265: 
0266: Each contract MUST have exactly one current lifecycle state:
0267: 
0268: | State | Meaning |
0269: |---|---|
0270: | `DRAFT` | Work in progress; incomplete and not authoritative. |
0271: | `PROPOSED` | Complete enough for formal review; not approved. |
0272: | `IN_REVIEW` | Review is active; comments and findings are being resolved. |
0273: | `APPROVED` | Owner has explicitly approved this exact revision. |
0274: | `ACTIVE` | Approved revision is the current normative baseline for its scope. |
0275: | `SUPERSEDED` | Replaced by a specified later approved revision; retained for history. |
0276: | `WITHDRAWN` | Withdrawn by an authorized owner; reason and impact recorded. |
0277: | `REJECTED` | Owner rejected this proposal; retained with rationale. |
0278: 
0279: A draft or proposal MUST NOT be cited as an approved normative baseline. `APPROVED` and `ACTIVE` MUST be supported by a recorded owner decision tied to the exact revision or content hash.
0280: 
0281: ### 8.2 Separate execution and evidence states
0282: 
0283: Contract lifecycle MUST NOT be used to represent implementation progress. Track these dimensions separately:
0284: 
0285: - Implementation: `NOT_AUTHORIZED`, `NOT_STARTED`, `IN_PROGRESS`, `IMPLEMENTED`, `BLOCKED`.
0286: - Verification: `NOT_PLANNED`, `PLANNED`, `NOT_EXECUTED`, `IN_PROGRESS`, `PASS`, `FAIL`, `INCONCLUSIVE`, `NOT_APPLICABLE`.
0287: - Integration: `NOT_ASSESSED`, `NOT_INTEGRATED`, `IN_PROGRESS`, `INTEGRATED`, `BLOCKED`.
0288: - Delivery: `NOT_DELIVERED`, `DELIVERED`, `REJECTED`.
0289: - Owner acceptance: `PENDING`, `ACCEPTED`, `REJECTED`.
0290: 
0291: These states are not interchangeable. In particular:
0292: - contract approval does not authorize implementation;
0293: - implementation does not prove verification;
0294: - verification does not prove integration;
0295: - delivery does not prove acceptance;
0296: - silence does not mean approval or acceptance.
0297: 
0298: ### 8.3 Mandatory lifecycle gates
0299: 
0300: The standard lifecycle is:

## Original source lines 381-412

0381: ### 11.2 Contract index
0382: 
0383: The repository MUST maintain a contract index with, at minimum:
0384: - contract ID and title;
0385: - subject family and refinement level;
0386: - current revision and lifecycle state;
0387: - owner and approver;
0388: - canonical repository/path and exact revision identity;
0389: - parent and child contract links;
0390: - typed inter-contract relationships;
0391: - implementation authorization state;
0392: - verification, integration, delivery and acceptance states;
0393: - open conflicts, deviations and unresolved blockers.
0394: 
0395: The index is a navigation and status artifact. It MUST NOT duplicate full normative text. Where generated from metadata, its source and generation method MUST be declared.
0396: 
0397: ### 11.3 Bidirectional traceability
0398: 
0399: A parent contract MUST identify its child contracts and their coverage. Each child MUST identify the parent requirements it refines. A test MUST identify the requirement it verifies, and each verifiable requirement MUST identify its planned or executed verification method.
0400: 
0401: Unmapped requirements and orphan tests MUST be reported. A missing link MUST NOT be filled by guessing.
0402: 
0403: ## 12. Verification, evidence and independent review
0404: 
0405: ### 12.1 Evidence requirements
0406: 
0407: Evidence MUST be:
0408: - tied to exact contract revision and, where relevant, source commit/build SHA;
0409: - reproducible or independently inspectable;
0410: - retained at a stable location;
0411: - explicit about tool/version, inputs, environment and result;
0412: - distinguishable from a plan, claim, screenshot or summary.
