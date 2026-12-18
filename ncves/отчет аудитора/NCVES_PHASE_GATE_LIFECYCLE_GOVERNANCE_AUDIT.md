# Phase / Gate / Lifecycle / Governance Audit

Phase/Gate tests are synthetic policy-engine observations, not proof of actual NCGS acceptance. The phase_gate helper checks evidence bytes and actor labels but does not authenticate owner/auditor identities. Core ncgs_conformance exposes external authority, signature, human-identity and owner-authority verifier callbacks and fails closed when required verifiers are absent. Do not treat phase_gate output alone as authenticated approval.

Finding lifecycle uses append-only JSONL and hash/read-back checks in a synthetic harness; no production event stream or actual finding closure is established. Eight finding source excerpts are exact; FINDING-009/010 have successor source restoration/additive bindings. Mapping of 10 lifecycle tests to 8 correction-register findings remains NOT ESTABLISHED.

ODR003: DEP-01 mapping accepted; ADV-01 CR accepted for successor preparation; AC-018 interpretation accepted; AC-022 two pilots selected. These decisions do not create external lifecycle metadata, signed delegation, approval, activation or independent test verdicts. General Phase B remains CLOSED except the exact non-normative pilot scope. Normative Mode remains OFF.
