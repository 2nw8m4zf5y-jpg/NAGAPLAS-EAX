# NCVES Rev0.3 — CI Evidence Run 49
**Status:** VERIFIED CI SUCCESS / FUNCTIONAL OBSERVATIONS PENDING INDEPENDENT ORACLE  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `research/ncves-roadmap-rev02-20261217`  
**PR:** #163, OPEN / DRAFT / NOT MERGED  
**Exact tested HEAD:** `035369036f7156b391dadbfdc930832d4f31dcdf`

## Execution
- Workflow run #49: [50246632908](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/50246632908), SUCCESS.
- Regression suite: 49/49 PASS.
- Registry integration suite: 80/80 PASS.
- Frozen-register structural/source preflight: 250/250 PASS.
- Source-grounded functional observations: 250/250 EXECUTED_PENDING_INDEPENDENT_ORACLE.
- Functional PASS: 0; functional FAIL: 0; blocked: 0; independently verified: 0.
- Fixture inventory: 250 materialized, 0 missing, 82/82 frozen template references resolved, 0 invalid.
- Locator content integrity checked: 17/17; semantic support independently verified: 0/17.

## Artifact provenance
- Artifact ID: `17204441619`
- Name: `ncves-rev03-preflight-035369036f7156b391dadbfdc930832d4f31dcdf`
- Size: 1,155,404 bytes
- SHA-256: `d0a0251de474bd7601c79db90e7210a1e18233a78ee52ee1172b02db6e02fc7f`
- Downloaded artifact bytes were hashed independently and matched the GitHub artifact digest.
- Artifact contains 507 files (4,749,384 uncompressed bytes).

## DEP-02 / DEP-03 observations
- DEP-02 evidence SHA-256: `764d800015d419a185dfe3115690c2f8384bbd4eb262ac9446d5512d8498b8df`. Observed stage-expanded graph `A0 → B → A1`; strict edges A0→B and B→A1; strict SCC set empty; original conceptual directions A→B and B→A preserved as provenance.
- DEP-03 evidence SHA-256: `aa78a450f92c3defdc63b4276ace759382c8a04aa168cf8f8fe951e8443d28a3`. Observed A→B strict HARD_PREREQUISITE and B→A non-strict INFORMS / OPTIONAL_RELATIONSHIP; strict SCC set empty.
- Both observations remain `NOT_ISSUED` semantically and `PENDING_INDEPENDENT_AUDITOR`.

## Report hashes
- Preflight report: `02d60505925c174c79a5827e5ab329e8f16240cbc6ddc2c550294d7b5decddf9`
- Functional execution report: `f8176ff503cf15fe74c2a847cf356a550e2b0a60239899d9379a69e46a478d34`
- Auditor review packet: `d089a240f6fc2fb29ffa8d6794118edeb5cb8890b4943f5b1b5915054a42b5f9`
- Locator semantic review: `b192a7485744ad36dba8f887e17aaa7002888308ea303df08a2d9c90075da514`

## Failure history
Run #48 (50246478933) failed during Python test discovery due a literal escaped newline in the test module. The failure was preserved, corrected without weakening assertions, and followed by run #49. Run #48 is not overwritten or reclassified as successful.

## Limits
CI proves the configured checks on the exact tested HEAD only. It does not prove semantic correctness, independent acceptance, or production architecture. Independent Auditor must reproduce both dependency graphs from pinned source and decision evidence. Normative Mode remains OFF; general Phase B remains CLOSED.
