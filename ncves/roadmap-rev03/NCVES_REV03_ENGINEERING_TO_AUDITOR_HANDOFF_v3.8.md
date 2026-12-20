# NAGAPLAS REV0.3 ENGINEERING → INDEPENDENT AUDITOR HANDOFF v3.8

**Created UTC:** 2026-12-20T12:32:18.403Z  
**Status:** LIVE GOVERNANCE AND TRUST RECHECK COMPLETE · ARTIFACT ZIP DIGEST REVERIFIED · F-023 BLOCKED BY SETTINGS-WRITE CAPABILITY · PRODUCTION TRUST NOT PROVISIONED · LEVEL 4 BLOCKED  
**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Supersedes as the current handoff snapshot:** v3.7. Prior handoffs remain immutable.

## 1. Exact source and PR identities

- Repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Feature branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`
- Implementation candidate tested by full preflight: `98ef09772b41932e51d980dcfd33e14f6e32df13`.
- PR #214 was OPEN / DRAFT / NOT MERGED at this snapshot.
- PR head before this handoff publication: `45799259516cefd4dfe67b360b3c0e46bb61dd62`.
- PR base: `engineering/ncves-audit015-f022-f023-level4-20261220` at `7c1ddf3eceb2375d8b1e3a5e5d7eb06810ebf143`.
- Default branch is `main`; live main head observed: `65627f204275f984e2b133f7a7e912062b7a4a4c`.
- No main or protected branch was modified.

The PR-head SHA, implementation-candidate SHA, and PR merge-commit SHA are distinct identities and must not be conflated.

## 2. Latest CI verification

### Full preflight — Run #342

- Workflow: NCVES Rev0.3 Automated Source Preflight.
- Run ID `50605483746`; job `156149730254`; attempt 1.
- Exact source SHA: `98ef09772b41932e51d980dcfd33e14f6e32df13`.
- Conclusion: SUCCESS.
- Python regression: 261/261.
- Registry integration: 89/89.
- Strict preflight: 250/250.
- Level-2 replay: 250/250.
- Level-3 boundary: 250/250.
- F-022 adversarial API: 31/31.
- Manifest v2.75 source pins: 78/78 (25 implementation, 17 regression, 36 execution configuration).

### PR validation — Run #53

- Workflow: NCVES Required PR Validation.
- Run ID `50624067944`; job `156207966249`; attempt 1.
- PR #214 head SHA: `45799259516cefd4dfe67b360b3c0e46bb61dd62`.
- PR merge revision checked by the workflow: `0517a2ae7dba0d2d5268a2c68078fb0de7cabea6`.
- Conclusion: SUCCESS.
- Python regression: 261/261; registry integration: 89/89.
- Exact check context observed: `NCVES required PR validation`.
- Check source observed: GitHub Actions, integration ID `15368`.
- This run validates the PR merge ref, not a direct checkout of the PR head and not the effective ruleset on `main`. PR #214 targets an engineering base branch, not `main`.

## 3. Artifact provenance and integrity recheck

Artifact #17356923756 was retrieved again from Run #342.

- Artifact name: `ncves-rev03-preflight-98ef09772b41932e51d980dcfd33e14f6e32df13`.
- Run ID: `50605483746`.
- Repository ID: `1490981369`.
- Source branch: `engineering/ncves-l4-dep01-oracle-fail-closed-20261220`.
- Source SHA in GitHub artifact metadata: `98ef09772b41932e51d980dcfd33e14f6e32df13`.
- ZIP byte size: `1,868,884`.
- ZIP entry count: `829`.
- GitHub artifact digest: `sha256:93670baeb4762ffbad611b0dee63a1ea2b478f09d10996b0f2f95058120d6bbf`.
- SHA-256 recomputed from the newly downloaded ZIP bytes: `93670baeb4762ffbad611b0dee63a1ea2b478f09d10996b0f2f95058120d6bbf`.
- Result: downloaded ZIP digest equals GitHub artifact metadata digest.
- Expiration shown by GitHub metadata: `2027-01-19T09:06:48Z`.

The artifact digest and its source/run binding are VERIFIED for this exact artifact. The Level-2/Level-3 reports inside the ZIP record 250/250 case-evidence hashes and 250/250 fixture hashes as verified by Run #342. This turn independently recomputed the outer ZIP digest; it did not independently recompute every inner case/fixture digest. The GitHub Actions artifact is not an independently controlled WORM evidence registry and remains subject to its stated expiry.

## 4. F-023 live Governance read-back

Live repository ruleset #30025420, `NAGAPLAS-MAIN-GOVERNANCE`, was read again.

**Currently active:**
- Enforcement: ACTIVE.
- Targets: `~DEFAULT_BRANCH` and `refs/heads/main`.
- One approving PR review required.
- Stale approvals dismissed on new pushes.
- Review threads must be resolved.
- Branch deletion blocked.
- Non-fast-forward updates blocked.
- Bypass actors: none; current-user bypass: never.

**Still not configured:**
- Required status checks: none.
- `require_code_owner_review=false`.
- `require_last_push_approval=false`.

**Newly verified information:**
- The exact successful PR check context is `NCVES required PR validation`.
- Its GitHub Actions source integration ID is `15368`.
- The workflow is `.github/workflows/ncves-required-pr-validation.yml`, job name `NCVES required PR validation`.
- Neither root `CODEOWNERS` nor `.github/CODEOWNERS` exists on the inspected feature branch.
- No separate Auditor GitHub account/team was identified in the available repository context. A meaningful Code Owner mapping must not be guessed.

**Mutation limitation:**
- The connected GitHub toolset exposes ruleset read-back but no ruleset create/update action.
- The classic branch-protection detail endpoint returns HTTP 403 `Resource not accessible by integration`.
- Repository metadata reports the linked user's repository permission as admin, but that does not create an unavailable mutation operation in this connected toolset.
- No ruleset, branch-protection, repository permission, or secret setting was changed.

The exact required-check candidate is the observed context `NCVES required PR validation` from GitHub Actions integration `15368`, with strict required checks enabled. This is a proposal for the authorized ruleset update, not an applied setting. Do not claim that Run #53 proves the ruleset blocks a merge: it ran against PR #214's engineering base, not protected `main`.

F-023 remains PARTIAL / BLOCKED pending an authorized ruleset mutation path, a real Auditor Code Owner identity/team, and effective-settings read-back plus permitted negative tests.

## 5. Production Auditor Trust Root and external Evidence Registry

The existing provisioning specification is `NCVES_REV03_LEVEL4_AUDITOR_TRUST_PROVISIONING_v0.1.md`, status IMPLEMENTATION CANDIDATE / PRODUCTION TRUST NOT PROVISIONED.

The implementation expects these protected runtime inputs:
- `NCVES_AUDITOR_TRUST_ROOT_JSON` — public-key-only trust-root manifest.
- `NCVES_AUDITOR_TRUST_ROOT_SHA256` — canonical trust-root digest pinned independently of the Engineering source tree.
- `NCVES_AUDITOR_EVIDENCE_REGISTRY_PATH` — separate existing Auditor evidence-registry directory outside the Engineering checkout.

The verifier rejects an absent trust root, absent pinned digest, missing registry path, a registry inside the Engineering checkout, missing `events.json`, missing content-addressed artifacts, malformed chains, and invalid signatures. The Auditor's private signing key must remain under Auditor control and must never be placed in NAGAPLAS-EAX or the Engineering workflow.

**Live provisioning findings:**
- The current `.github/workflows/ncves-rev03-preflight.yml` contains no references to the three production trust environment variables.
- The current Run #342 Level-3 report records `BLOCKED_NO_VERIFIABLE_TRUST_ROOT`; Auditor lifecycle counters and independent verdicts remain zero.
- The connected GitHub account currently lists four repositories: `Bimob`, `ChatGPT-Collaboration-Archive`, `NAGAPLAS-EAX`, and `Documents`. No dedicated Auditor evidence-registry repository is present in that accessible list.
- No independent Auditor production principal, signing-key custodian, private-key custody service, externally pinned production trust-root digest, or separately controlled monotonic registry head was provisioned or verified in this turn.
- The existing GitHub Actions artifact is not a substitute for the external registry.

**No production key was generated, no secret was requested or stored, no repository was repurposed as an Auditor registry, and no production environment was modified.** These actions require a separately controlled Auditor identity and custody boundary. Engineering cannot create those by writing files into its own repository.

Production trust status remains **BLOCKED / FAIL-CLOSED / NOT PROVISIONED**.

## 6. Evidence status and limits

| Claim | Status | Basis / limit |
|---|---|---|
| Run #342 source and artifact binding | VERIFIED | GitHub artifact metadata binds Run #342 to exact source SHA `98ef097...` |
| Run #342 ZIP integrity | VERIFIED | Downloaded bytes rehashed; digest matches GitHub metadata |
| Run #53 PR validation | VERIFIED | Successful workflow/job on PR merge revision `0517a2...`; 261/261 and 89/89 |
| Exact required-check name and source integration | VERIFIED | Check-run metadata: `NCVES required PR validation`, GitHub Actions app ID 15368 |
| Effective F-023 ruleset read-back | VERIFIED | Ruleset #30025420 read; required checks, Code Owner review and last-push approval remain absent |
| Branch-protection detail endpoint | BLOCKED | HTTP 403 from connected integration |
| Ruleset mutation | BLOCKED | No ruleset write action exposed in this session |
| Production Auditor trust root | NOT PROVISIONED | Required production identity, public root and external digest absent |
| External Auditor evidence registry | NOT PROVISIONED | No separately controlled registry repository/custody boundary identified |
| Inner artifact case/fixture digest recomputation in this turn | NOT EXECUTED | Only the outer ZIP digest was independently recomputed in this turn |
| Independent Auditor execution | NOT EXECUTED | Engineering does not impersonate Auditor |
| Independent semantic case verdicts | 0/250 | No Auditor-owned verdicts |
| Locator semantic support | 0/17 | No Auditor-owned semantic support |
| Owner acceptance | NOT GRANTED | Owner-only decision |

## 7. Exact blockers and required next operations

1. **F-023 ruleset write:** use an authorized GitHub administrative session or expose a supported ruleset mutation action. Apply the observed status-check context and integration ID, enable Code Owner review and last-push approval, then read back the effective ruleset. Do not change `main` through a source commit.
2. **Code Owner identity:** establish the actual independent Auditor GitHub account/team and its review permissions. Only then add a verified `CODEOWNERS` mapping and enable Code Owner review.
3. **Auditor trust root:** the separate Auditor authority must create and custody its own Ed25519 private key; publish only the public-key trust-root manifest; pin its canonical digest outside Engineering-controlled storage; define validity, case scope, rotation and revocation.
4. **External Evidence Registry:** provision a dedicated repository or storage service controlled by the Auditor, with Engineering read-only access, append-only event history, content-addressed artifacts, protected ancestry, independent access logs and a rollback-resistant checkpoint. Verify ACLs and custody independently.
5. **Runtime integration:** configure the Auditor-controlled trust-root values and an external registry checkout/path in the actual authorized Auditor verification runtime. Do not inject a test key or use Engineering-owned secrets as a substitute.
6. **Independent verification:** have the separate read-only Auditor retrieve the exact candidate, reconstruct and challenge evidence, independently verify all 250 cases and 17 locator claims, re-fetch artifact #17356923756, and issue Auditor-owned verdicts.

## 8. A–Z traceability and exclusions

The work exercised or reviewed canonical items U05, U08, U09, S01–S03, S10, V07–V10, W09, W10, Y08 and Y10. No A–Z item state transition is claimed: the current work does not satisfy the full item-level acceptance criteria. The operational A–Z ledger remains 306 reconciled items: DONE=24, IMPLEMENTED_NOT_VERIFIED=2, BLOCKED=3, NOT_STARTED=277, NOT_APPLICABLE=0.

- Level 4 remains BLOCKED / NOT COMPLETE.
- Independent Auditor remains READ-ONLY and has not executed this audit.
- Do not merge PR #214 or Documents PR #12.
- Do not modify `main`, change secrets, release or deploy.
- Levels 5–8 remain deferred.
- Engineering self-review and CI success are not independent acceptance.

**Final status: F-023 PARTIAL / PRODUCTION TRUST NOT PROVISIONED / LEVEL 4 BLOCKED.**
