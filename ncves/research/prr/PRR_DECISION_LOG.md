# PRR Decision Log

**Registry:** NAGAPLAS-NCVES-PRR-MASTER-001  
**Revision:** 0.1.0  
**Policy:** Append-only. Corrections are new linked entries; prior entries are never rewritten.

## PRR-DEC-0001 — Research-layer separation

- **Status:** PROPOSED / ENGINEERING IMPLEMENTATION CANDIDATE
- **Authority:** Owner mandate supplied 2026-12-22; no normative NCGS or frozen-register change is authorized.
- **Decision:** PRR stores hypotheses, experiments, duplicate dispositions, evidence provenance and research decisions. NCVES remains the normative verification system; UITS remains the identity authority; Auditor remains independent.
- **Rationale:** Prevents research confidence or experiment counts from changing normative NCVES status.
- **Rejected alternatives:** Move normative statuses into PRR; create a second standalone ID allocator; infer independent acceptance from Engineering tests.
- **Open conditions:** UITS namespace/authority registration for PRR is proposed only and requires a separately approved UITS registry update before persistent production registration or production allocation.

## PRR-DEC-0002 — Identity strategy

- **Status:** PROPOSED / FAIL-CLOSED
- **Decision:** Use UITS `native_identity_ref()` as the deterministic identity primitive. Proposed namespace `ncves-research-record` and authority `AUTH-NCVES-EAX-RESEARCH` are not yet registered or approved in UITS.
- **Constraint:** PRR records may carry deterministic UITS-native references with `PENDING_UITS_NAMESPACE_APPROVAL`; no TEST or PROD allocator is enabled by PRR, and no new parallel ID sequence is created.
- **Reason:** The current UITS namespace catalogue is `PROPOSED_NOT_APPROVED`; descriptive patterns cannot be used for registration, and production allocation remains disabled.

## PRR-DEC-0003 — Duplicate detection boundary

- **Status:** PROPOSED
- **Decision:** Exact canonical fingerprints are authoritative for exact duplicate detection. Mechanism/result fingerprints detect deterministic structural duplicates. Token overlap only raises `NEEDS_REVIEW`; it never proves semantic equivalence.
- **Constraint:** No experiment may run automatically for a duplicate or unresolved candidate. A justified retest requires new evidence and changed conditions or a documented new falsification target.

## PRR-DEC-0004 — Campaign accounting

- **Status:** PROPOSED
- **Decision:** 1000 is a maximum research target, not a required count or completion criterion. Record only unique, falsifiable, source-grounded hypotheses. Report the actual count and stop when further candidates would be artificial.
- **Constraint:** Hypothesis count, experiment count, supported hypotheses, independent verdicts and owner acceptance remain separate measures.
