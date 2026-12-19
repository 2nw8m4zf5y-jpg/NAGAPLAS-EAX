# NCVES Level 4 — Auditor trust-root and lifecycle provisioning

Status: **IMPLEMENTATION CANDIDATE / PRODUCTION TRUST NOT PROVISIONED**

## What the code implements

- Ed25519 verification of signed event envelopes using OpenSSL's Ed25519 verifier.
- An externally pinned trust-root digest, explicit key IDs/principal IDs/roles, validity intervals, revocation timestamps and per-case authorization.
- Exact binding to source commit SHA, adapter-manifest revision/blob SHA and frozen-register blob SHA.
- Evidence artifact read-back and SHA-256 verification.
- Per-case append-only event sequencing and previous-event hash validation.
- Rejection of duplicate IDs, replay, sequence gaps, forks, truncated chains, cross-case substitution, stale bindings, invalid signatures and unsupported algorithms.
- Distinct Auditor lifecycle stages: AUTHORED → EXECUTED → VERIFIED → VERDICT_ISSUED → INDEPENDENTLY_ACCEPTED.
- OWNER_ACCEPTED is a separate event requiring an OWNER-trusted key. It is not counted as an Auditor lifecycle stage.
- If trust material or the separate registry is absent, every lifecycle counter remains zero.

## Protected runtime inputs

The verifier reads only these environment inputs:

- `NCVES_AUDITOR_TRUST_ROOT_JSON`: trust-root manifest containing public keys only.
- `NCVES_AUDITOR_TRUST_ROOT_SHA256`: canonical SHA-256 digest pinned independently of the Engineering source tree.
- `NCVES_AUDITOR_EVIDENCE_REGISTRY_PATH`: path to a separate Auditor evidence-registry checkout, outside the Engineering checkout.

The trust-root manifest includes `registry_heads`, a per-case final event hash. The verifier compares each observed chain head with this externally pinned checkpoint, so deleting the tail or entire chain is rejected. Every registry append requires a new trust-root revision and an independently re-pinned digest (or an equivalent separately trusted monotonic checkpoint). The accepted revision list must be monotonic and cannot include a future revision.

The private signing key must remain under the Auditor's control. It must never be placed in NAGAPLAS-EAX, the Engineering workflow, or the GitHub Actions environment.

## Required owner provisioning before production acceptance

1. Establish a distinct Auditor principal or independently controlled signing-key custodian. GigaChat is an analytical oracle, not that principal and not a signing authority.
2. Establish a separate evidence-registry repository. Auditor: write; Engineering: read-only. Protect the registry branch against force-push and deletion; preserve commit ancestry and independent access logs.
3. Provision the Auditor public key in the protected trust-root environment and pin its canonical digest outside the Engineering source tree. Provision key validity, case scope, rotation and revocation policy.
4. Make the registry available to the verifier at `NCVES_AUDITOR_EVIDENCE_REGISTRY_PATH`, outside the Engineering checkout. The registry must contain `events.json` and content-addressed `artifacts/<sha256>` files.
5. Independently verify the registry ACL, branch protection, ancestry and actual key custody. The verifier can validate signatures and file content; it cannot prove GitHub ACL settings from repository contents alone.

## Verification boundary

The deterministic test key used by unit tests proves the software's cryptographic and lifecycle behavior only. It does **not** prove production Auditor identity, private-key custody, protected environment configuration, repository ACL isolation, WORM storage, or owner acceptance.

Until all owner-provisioning checks are independently verified, production status remains **BLOCKED / FAIL-CLOSED**, and counters remain zero. A GigaChat report may challenge the implementation, but it does not become an authenticated Auditor event unless separately signed by a provisioned Auditor key.
