# NCGS Owner Approval Decision Signature Profile — Candidate

Status: EAX research proposal only; NOT NORMATIVE and NOT OWNER-APPROVED.

## Scope

This profile is limited to the EAX candidate approval-decision.schema.json. It does not amend NCGS Rev0.3.2 and does not define signatures for human-review attestations or delegation records. The existing HRA-029 signature profile remains separately domain-separated for human-review attestations.

## Candidate signed bytes

1. Require signature.algorithm = "Ed25519".
2. Require signature.key_id to identify exactly one active key under the selected owner in the supplied trusted-owner registry snapshot.
3. Create a semantic copy of the complete approval-decision object.
4. Remove only signature.value; retain signature.algorithm and signature.key_id.
5. Serialize the remaining object using RFC 8785 JCS.
6. Prefix the bytes with the exact UTF-8 domain separator:

\`\`\`text
NCGS/OWNER-APPROVAL-DECISION/v1\\n
\`\`\`

Ed25519 signs the concatenation of the domain separator and JCS bytes. The domain separator prevents cross-protocol replay. Key ID and algorithm remain inside the signed object.

## Candidate owner-key registry

The EAX-only candidate registry binds owner ID, authenticated identity reference, authority references, allowed approval scope, requirement IDs, owner/key validity intervals, revocation state, key IDs, algorithm and raw public key. The registry snapshot is hashed as SHA-256(RFC8785(JCS(registry))). The expected digest must come from an independent Owner-controlled trust anchor; a digest supplied by the same untrusted caller is not an authenticated trust root.

The verifier checks strict JSON parsing, schema validity, registry pin, unique owner/key IDs, owner identity and authority binding, exact approval scope, owner/key validity and revocation, canonical Ed25519 signature verification, and the approval-decision exact content-addressed transition-event binding.

## Explicit non-claims

- No real trusted-owner key registry exists in the canonical Documents source tree.
- The origin/custody of the expected registry digest is not implemented.
- No Owner identity proofing, key enrollment, owner authorization policy, rotation/revocation event history, archival key history, or hardware custody service is implemented.
- The source contract does not explicitly mandate Ed25519 for owner approval decisions; this profile is a candidate security-strengthening choice.
- The verifier does not establish owner-delegation semantics or resolve authority_ref outside the pinned candidate registry.
- Human-review attestation verification remains a separate protocol and key registry.
- No approval decision, approval event, baseline manifest, lifecycle activation or Owner acceptance is created by these tests.

## Relationship to NCGS

The candidate supports the immutable external approval-decision requirement in §28.3 and the approval transition binding in §24.3. It remains research-only until the Owner approves the authority model and signature profile and the Independent Auditor verifies the implementation and evidence.
