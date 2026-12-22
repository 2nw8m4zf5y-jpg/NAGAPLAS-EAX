# PRR Decision Log

**Registry:** NAGAPLAS-NCVES-PRR-MASTER-001  
**Revision:** 0.1.0  
**Policy:** Append-only. Corrections are new linked entries; prior entries are never rewritten.

## native:sha256:2e51f9e055894e00cf1aef4b148fea591e3aca36f6f427246e383820f4c55a44 — Research-layer separation

- **Status:** PROPOSED / ENGINEERING IMPLEMENTATION CANDIDATE
- **Authority:** Owner mandate supplied 2026-12-22; no normative NCGS or frozen-register change is authorized.
- **Decision:** PRR stores hypotheses, experiments, duplicate dispositions, evidence provenance and research decisions. NCVES remains the normative verification system; UITS remains the identity authority; Auditor remains independent.
- **Rationale:** Prevents research confidence or experiment counts from changing normative NCVES status.
- **Rejected alternatives:** Move normative statuses into PRR; create a second standalone ID allocator; infer independent acceptance from Engineering tests.
- **Open conditions:** UITS namespace/authority registration for PRR is proposed only and requires a separately approved UITS registry update before persistent production registration or production allocation.

## native:sha256:5d46110c3412c6b8aa5a567243f49bad1109347da8120f23c4108f3c11c247e0 — Identity strategy

- **Status:** PROPOSED / FAIL-CLOSED
- **Decision:** Use UITS `native_identity_ref()` as the deterministic identity primitive. Proposed namespace `ncves-research-record` and authority `AUTH-NCVES-EAX-RESEARCH` are not yet registered or approved in UITS.
- **Constraint:** PRR records may carry deterministic UITS-native references with `PENDING_UITS_NAMESPACE_APPROVAL`; no TEST or PROD allocator is enabled by PRR, and no new parallel ID sequence is created.
- **Reason:** The current UITS namespace catalogue is `PROPOSED_NOT_APPROVED`; descriptive patterns cannot be used for registration, and production allocation remains disabled.

## native:sha256:3eeece2bfa4f958c74686420dbd03e8611a627a8b763e55673676a306b4ded98 — Duplicate detection boundary

- **Status:** PROPOSED
- **Decision:** Exact canonical fingerprints are authoritative for exact duplicate detection. Mechanism/result fingerprints detect deterministic structural duplicates. Token overlap only raises `NEEDS_REVIEW`; it never proves semantic equivalence.
- **Constraint:** No experiment may run automatically for a duplicate or unresolved candidate. A justified retest requires new evidence and changed conditions or a documented new falsification target.

## native:sha256:a6f970c8116e0d0de230369ea5c4481f906e3b9dd01f209b5643e41a9282c9e3 — Campaign accounting

- **Status:** PROPOSED
- **Decision:** 1000 is a maximum research target, not a required count or completion criterion. Record only unique, falsifiable, source-grounded hypotheses. Report the actual count and stop when further candidates would be artificial.
- **Constraint:** Hypothesis count, experiment count, supported hypotheses, independent verdicts and owner acceptance remain separate measures.
