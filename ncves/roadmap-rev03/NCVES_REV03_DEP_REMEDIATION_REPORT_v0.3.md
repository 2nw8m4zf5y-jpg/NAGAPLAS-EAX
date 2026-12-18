# NCVES Rev0.3.3 — DEP-02 / DEP-03 Engineering Remediation Report v0.3

Mission: NCVES-REV033-POST-AUDIT-REMEDIATION-001
Classification: NON-NORMATIVE ENGINEERING REMEDIATION RECORD
Status: IMPLEMENTED / CI-VERIFIED ON EXACT IMPLEMENTATION SHA / INDEPENDENT AUDITOR VERIFICATION PENDING
Supersedes: v0.2 as the current engineering snapshot; v0.2 remains immutable historical evidence.

## 1. Exact implementation and CI identity

- Repository: 2nw8m4zf5y-jpg/NAGAPLAS-EAX
- Branch: `research/ncves-roadmap-rev02-20261217`
- Exact implementation SHA tested: `1efd9b2f16b018897499b025e88eceeeb4c83be0`
- Current PR #163 head at this handoff baseline: `22377294938a37b314f151674843d20e4c0c72b4`
- PR #163: OPEN / DRAFT / NOT MERGED
- CI workflow: NCVES Rev0.3 Automated Source Preflight
- CI run #66 / ID `50256663272`: SUCCESS
- Job: Structural, identity and regression preflight; job ID `155004828287`
- Artifact ID: `17207674085`
- Artifact ZIP SHA-256: `263e328c6354c5df020e88603373ada0a5d0978da19673c4ebb7acd06ad388d3`
- Artifact size: 1,177,122 bytes

CI #66 observed:
- Regression tests: 57/57 PASS.
- NCVES registry integration: 80/80 PASS.
- Frozen-register structural/source-identity preflight: 250/250 PASS.
- Source-grounded SUT observations: 250/250 EXECUTED_PENDING_INDEPENDENT_ORACLE.
- Functional PASS: 0.
- Functional FAIL: 0.
- Independent verification: 0/250.

## 2. AUD-DEP-01 — edge-level metadata completeness

The dependency edge validator now requires every edge to carry:
- stable edge ID and source/target node IDs;
- relation type, dependency class and boolean strictness;
- owner, version, rationale, source locator and exit condition;
- test ID and exact decision-record reference/blob SHA;
- separate source and target revision bindings.

It rejects malformed/non-object edges, absent or invalid fields, unregistered relation types/classes, invalid strictness types, duplicate IDs, unknown endpoints, mismatched endpoint source revisions, wrong test identity, wrong owner identity, wrong decision reference/blob and malformed Git blob identities.

The regression suite exercises field omission and invalid-value mutations. DEP-02 and DEP-03 fixtures remain synthetic and bound to the exact owner decision record.

## 3. AUD-DEP-02 — DEP-03 source-edge provenance

Each provenance record binds:
- original directed source and target;
- original relation type, dependency class and strictness;
- mapped relation semantics and executable edge ID;
- exact owner decision ID and decision-record blob SHA.

The validator checks both original directions, exact record shape, uniqueness, edge mapping, direction, relation/class/strictness consistency and owner-decision binding.

Fourteen deliberate corruption variants are rejected, including missing, duplicate, reversed or extra directions; wrong relation/class/strictness; unknown or swapped edge mapping; and incorrect decision identity/blob.

## 4. AUD-DEP-03 — DEP-02 staged execution

The staged sequence is `A0 -> B -> A1`. The implementation performs temporary-file writes, read-back and SHA-256 checks at each stage. B must consume the exact persisted A0 output; A1 must consume the exact persisted B output and reconcile against the original A0 source identity. Canonical NCGS mutation is rejected.

All 19 registered scenarios are evaluated against their expected safe-state decisions:
- 1 valid complete sequence -> PASS;
- 6 missing-prerequisite/evidence scenarios -> BLOCKED;
- 12 tampering, ordering, digest or canonical-source mutation scenarios -> FAIL.

The BLOCKED and FAIL values above are expected outputs of negative test scenarios, not failed CI jobs. The test asserts each actual decision equals the expected decision. CI #66 regression suite passed.

## 5. Separate artifact integrity recheck

The Run #66 artifact was downloaded and recalculated in the current Engineering session:
- ZIP digest matched GitHub's declared SHA-256.
- 250/250 evidence files were present and their raw SHA-256 values matched the functional execution report.
- 250/250 concrete fixture files were present and their test IDs matched the report.
- 250/250 evidence-to-fixture file hashes matched.
- 250/250 fixture payload canonical SHA-256 values matched fixture metadata.
- 250/250 evidence source revisions matched fixture source revisions.
- Missing members and mismatches: 0.
- All 250 evidence records retain `oracle_result = null`.

This is Engineering-side artifact integrity verification only. It does not establish semantic correctness, functional acceptance, an independent oracle result or an Auditor verdict.

## 6. Preserved authority boundaries

- DEP-02 and DEP-03 decisions apply only to synthetic NCVES fixtures.
- Canonical NCGS Rev0.3.2 is unchanged.
- Frozen Master Test Register Rev0.3.2 remains unchanged.
- General Phase B remains CLOSED.
- Normative Mode remains OFF.
- No production dependency is asserted.
- PR #163 remains OPEN / DRAFT / NOT MERGED.
- No independent Auditor closure, Phase/Gate PASS, owner acceptance or NCVES completion is claimed.

## 7. Required independent verification

The Independent Auditor must inspect the exact implementation SHA, retrieve and independently evaluate the evidence, reproduce the edge metadata and provenance checks, independently challenge all 19 staged scenarios, and verify that the source pins and authority boundaries are correct. Engineering's CI and artifact integrity results are not independent semantic acceptance.

