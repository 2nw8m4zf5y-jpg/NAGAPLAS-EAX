# NCGS Human Review Attestation Signature Profile — Candidate

Status: EAX research proposal only; NOT NORMATIVE and NOT OWNER-APPROVED.

## Scope

This profile defines a deterministic candidate encoding for the Ed25519 signature envelope already present in the source `human-review-attestation.schema.json`. It is limited to human-review attestations. It does not implement or approve the signature semantics for owner approval decisions or delegation records.

## Canonical signed bytes

1. Require `signature.algorithm = "Ed25519"`.
2. Require `signature.key_id` to identify exactly one active key in the pinned trusted reviewer registry.
3. Create a semantic copy of the complete attestation object.
4. Remove only `signature.value`; retain `signature.algorithm` and `signature.key_id`.
5. Serialize the remaining object using RFC 8785 JCS.
6. Prefix the bytes with the exact UTF-8 domain separator:

```text
NCGS/HUMAN-REVIEW-ATTESTATION/v1\n
```

Ed25519 signs the concatenation of the domain separator and JCS bytes. The domain separator prevents cross-protocol replay; key ID and algorithm remain inside the signed object.

## Candidate key registry

The candidate registry binds reviewer ID, authenticated identity reference, allowed scopes, key IDs, algorithm, raw 32-byte public key, validity interval and revocation flag. A registry snapshot is hashed as SHA-256(RFC8785(JCS(registry))). The expected digest must come from an independent trust anchor; a digest supplied by the same untrusted caller is not an authenticated trust root.

The verifier checks exact registry pin, unique reviewer/key IDs, identity and key-ID binding, exact scope, reviewer/key validity intervals, revocation, reviewer/artifact-author separation, canonical base64 and Ed25519 key/signature lengths, and cryptographic verification using Node.js built-in `node:crypto`.

## Explicit non-claims

- No real NCGS trusted-key registry exists in the Documents PR tree.
- The origin/custody of the expected registry digest is not implemented.
- No key enrollment, owner authorization, rotation, revocation event, archival key history, or hardware custody service is implemented.
- This candidate profile does not define or verify signatures on `approval-decision` or `delegation-record` artifacts.
- No review-record lifecycle schema or event-store persistence is supplied by this profile.
- Passing synthetic fixtures is not production authorization or NCGS acceptance.

## Source relationship

The source human-review-attestation schema requires an Ed25519 signature envelope but does not define the canonical signed bytes or trusted-key registry format. This profile is a proposal to close that implementation ambiguity without changing the canonical Documents source or schema.
