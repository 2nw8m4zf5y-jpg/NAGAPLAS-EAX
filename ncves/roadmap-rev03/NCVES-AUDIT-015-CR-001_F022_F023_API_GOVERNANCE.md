# NCVES-AUDIT-015-CR-001 — F-022 verifier API trust and F-023 repository governance

- Change Request ID: NCVES-AUDIT-015-CR-001
- Classification: NON-NORMATIVE ENGINEERING CHANGE CONTROL
- Status: F-022 IMPLEMENTED / INDEPENDENT RETEST PENDING; F-023 BLOCKED_OWNER_AUTHORIZATION
- Audit source: `NCVES-AUDIT-015`, Documents blob `d2a6bbaa3fee15c124fb12582146166aa714cbfd`
- Audit publication commit: `1e6980cc721314ce0185c006fb775b51cd2df634`
- Incoming Engineer report: `NCVES-REPORT-020`, Documents blob `024f5835ac7bee00486144a07a265af65afebdf5`
- Implementation repository: `2nw8m4zf5y-jpg/NAGAPLAS-EAX`
- Baseline: `4f19d38c5f21b62d67671b56cb6738ed760452e5`
- Branch: `engineering/ncves-audit015-f022-f023-level4-20261220`
- PR #210 remains OPEN / DRAFT / NOT MERGED.
- Frozen register: `NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json`, blob `d741c5604ab8c32c03fa821eda8a22b6624bafe9`, unchanged.
- Prior findings register: v0.2 blob `490c474a6f01ea902ee2ace4b572d064364e75e7`; successor: v0.3.

## 1. Change-control rationale

NCVES-AUDIT-015 identified F-022 after the previous frozen audit and separately observed F-023 in GitHub repository metadata. This CR preserves the Auditor finding text and evidence as immutable history. It does not modify the Auditor report, prior Engineer report, frozen Master Test Register, historical fixtures, or historical evidence.

## 2. F-022 — Level-2 acceptance API trust bypass

**Root cause:** the public `verify()` API previously accepted caller-provided `expected_host_context` and defaulted to `ACCEPTANCE`. A report's own execution context could therefore be supplied back as the expected context by a direct library caller.

**Implemented correction:**
- Removed caller-supplied expected host context from the public `verify()` signature.
- Changed the public API default to `NON_ACCEPTANCE`; successful offline replay is explicitly `NON_ACCEPTANCE`, never Level-2 `PASS`.
- Acceptance mode internally requests a short-lived GitHub Actions OIDC JWT using the runner-provided request capability.
- Verifies JWT RS256 signature against GitHub's published JWKS using OpenSSL; checks issuer, exact audience, token time bounds, unique key ID and token ID.
- Binds OIDC claims to the fixed repository ID, repository name, exact workflow path/ref, source SHA, run ID, attempt and event, then cross-checks the live runner environment.
- Validates all six report host-context fields against the proof-derived capability.
- Reacquires a fresh OIDC capability at the end of replay and rejects any change in repository/ref/SHA/run/attempt/workflow identity.
- Does not expose a caller-supplied context or capability parameter through `verify()`.

**Adversarial coverage:** F022-T01 through F022-T20, plus valid-signature negative tests for wrong audience, issuer, expiry, tampered signature, repository and workflow identity. Per-test evidence is written individually by `run_f022_adversarial_tests.py`. Test-only RSA material is generated ephemerally and is never represented as a production signing key or trust root.

**External dependency:** GitHub Actions job must grant `id-token: write`; the workflow change is scoped to the NCVES preflight job. A real exact-SHA workflow run must prove that GitHub issues the token and the verifier accepts the matching execution. Unit tests using a test key are not production host attestation.

## 3. F-023 — repository governance gap

**Observed:** NCVES-AUDIT-015 reports `main protected=false`, an empty repository-rulesets list and an unsigned audited commit. The branch-protection detail endpoint returned HTTP 403 to the connected integration.

**Engineering disposition:** no repository settings, rulesets, branch protection, secrets, permissions, ownership or signing keys were changed. The owner-facing proposal is a separate non-operative document. F-023 remains `BLOCKED_OWNER_AUTHORIZATION` until the owner authorizes configuration and effective GitHub settings are read back through an authorized administrative view.

The proposal addresses PR-only changes, review policy, trusted required checks, force-push/deletion controls, bypass policy, optional signed commits, emergency recovery and periodic verification. It explicitly notes that the current NCVES workflow is push/dispatch triggered and that a PR-required check needs a PR-triggered workflow before it can be safely required.

## 4. Preservation and non-claims

- Master Test Register v0.3.2 remains byte-for-byte unchanged.
- All 250 case IDs and fixture bytes remain unchanged.
- Execution classes remain 85 `SUT_EXECUTED`, 17 `CONTROL_OBSERVED`, 148 `SOURCE_CAPTURE_ONLY`.
- No execution class is promoted.
- No Independent Auditor verdict, semantic acceptance, locator verdict or Owner acceptance is created by Engineering.
- No production OIDC key, Auditor key, trust root or separate evidence registry is provisioned by this CR.
- F-023 is not fixed by a proposal document.
- PR #210 and PR #209 are not merged; `main` is not modified.

## 5. Verification and closure

F-022 remains OPEN / IMPLEMENTED until exact-SHA workflow, individual evidence, artifact download/hash and independent Auditor retest are complete. F-023 remains BLOCKED_OWNER_AUTHORIZATION until owner-approved server-side configuration is effective and independently read back. This CR is non-normative engineering change control, not an amendment to an accepted contract and not program acceptance.
