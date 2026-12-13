# NCGS Requirements Register — Audit Tranche 1

This register maps source requirements relevant to the current finite audit tranche. It does not create new normative requirements.

| Source ID / clause | Requirement summary | Source status | Audit status | Evidence / finding |
|---|---|---|---|---|
| Rev0.2 §24.3 | Lifecycle changes follow the explicit transition table; failed transitions do not mutate current state | Normative text in proposal | Transition matrix tested locally; schema gap verified | F-002, F-003; NCGS-E-002..005 |
| Rev0.2 §24.4 | Normative Markdown is immutable with respect to mutable lifecycle/approval state; spec_hash stable across lifecycle transitions | Normative text in proposal | Contradicted by Rev0.3 header and §27 | F-001 |
| Rev0.2 §24.5 | Evidence bundles bind to exact contract revision/spec_hash; revocation preserves history | Normative text in proposal | NOT EXECUTED in this tranche | Future tranche |
| Rev0.2 §24.6 | Baseline manifest deterministic and distinguishes lifecycle states | Normative text in proposal | AC/bootstrap path ambiguous; no generator found | F-004 |
| Rev0.2 §24.8 | AI-authored artifacts require valid provenance and human attestation before approval | Normative text in proposal | Guard negative test on candidate oracle PASS; cryptographic attestation not verified | F-002 boundary |
| NCGS-AC-016 | Lifecycle transitions checked against transition table and append-only event chain | NOT EXECUTED in source | Partial local transition semantics only; chain hashing NOT EXECUTED | T-001..T-012; F-002/F-003 |
| NCGS-AC-017 | spec_hash, meta_hash and event hashes deterministic across environments | NOT EXECUTED in source | NOT EXECUTED | T-013/T-014 |
| NCGS-AC-018 | Deterministic baseline manifest generated and validated for initial approved contract set | NOT EXECUTED in source | NOT EXECUTED; one-time exception scoped to Rev0.2.0 | F-004 |
| NCGS-AC-019 | Revoked evidence no longer satisfies current requirements; historical records intact | NOT EXECUTED in source | NOT EXECUTED | Future tranche |
| NCGS-AC-020 | Delegations scope/time checked, cryptographically verified and revocable | NOT EXECUTED in source | NOT EXECUTED | Future tranche |
| NCGS-AC-021 | AI artifacts require valid provenance and exact human review attestation before approval | NOT EXECUTED in source | Partial candidate guard only; signature verification NOT EXECUTED | Future tranche |
| NCGS-AC-022 | Two representative pilot contracts pass metadata, graph, lifecycle, evidence and baseline validation | NOT EXECUTED in source | Pre-approval baseline semantics UNDERSPECIFIED | F-004 |
