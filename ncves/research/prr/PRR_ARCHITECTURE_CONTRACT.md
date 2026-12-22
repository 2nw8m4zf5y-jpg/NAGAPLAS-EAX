# PRR Architecture Contract v0.1.0

**Classification:** Non-normative engineering research infrastructure  
**Status:** Research-only implementation candidate; not activated  
**Authority:** Owner's PRR / UITS / NCVES mandate dated 2026-12-22  
**Protected sources:** NCGS Rev0.3.2 and frozen Master Test Register v0.3.2 remain unchanged.

## 1. Responsibility boundaries

| System | Sole responsibility | PRR restriction |
|---|---|---|
| NCVES | Normative requirements, frozen test register, SUT execution classes, conformance and Level status | PRR cannot mutate normative status or redefine a test |
| UITS | Stable qualified identities, namespaces, mappings, relationships and revision lineage | PRR cannot allocate IDs independently or create a parallel identity registry |
| PRR | Research hypotheses, method catalog, experiments, duplicate analysis, evidence ledger and research decisions | PRR is non-normative and cannot approve requirements or close defects |
| Oracle | Independently derived expected results | Engineering reference outputs are candidates, not independent verdicts |
| Independent Auditor | Independent execution, semantic verdicts, trust review and finding lifecycle | Engineering cannot impersonate or pre-accept the Auditor |
| Owner | Scope, owner decisions and final acceptance | No automatic acceptance or phase transition |

## 2. Identity contract

PRR calls the existing `ncves.uits.core.native_identity_ref()` function. Its primary IDs are UITS qualified native references (`native:sha256:<64 hex>`), not PRR counters or a second sequence allocator.

The proposed UITS namespace `ncves-research-record`, authority `AUTH-NCVES-EAX-RESEARCH`, and object types are **not present in the pinned UITS namespace catalogue**. They are candidate metadata only. Every PRR identity therefore carries `PENDING_UITS_NAMESPACE_APPROVAL`. PRR does not call `UITSStore.allocate()`, does not allocate PROD IDs, and does not register source identities until the owner-approved namespace and source-authority records are added to UITS through its controlled revision process.

The native identity reference is deterministic and UITS-derived; pending namespace registration is an explicit limitation, not hidden activation.

## 3. Data and evidence model

Every hypothesis links to UITS references for problem, blocker, functions, requirements, contracts, tests, evidence, experiments, auditor reports, batch, dependencies and previous attempts. Source references bind repository, ref, exact commit SHA, path and Git blob SHA. SHA-256 is stored only when computed from the exact bytes.

Every experiment binds one hypothesis, exact source commit, changed files, environment, input digest, expected result, measured result, logs, artifacts and result digest. Failed, blocked and non-reproducible experiments remain in the register.

## 4. Duplicate prevention

1. Exact canonical fingerprint: same blocker, solution family, proposed mechanism, expected observable result and falsification criteria.
2. Mechanism/result fingerprint: normalized mechanism and expected result.
3. Similarity screening: token Jaccard on normalized text, constrained to the same blocker and solution family.
4. Any similarity-only hit is `NEEDS_REVIEW`, not a semantic proof.
5. A duplicate cannot be experimented automatically. `JUSTIFIED_RETEST` requires a written justification, new evidence and changed conditions or a new falsification target.
6. Rejected/failed attempts are never deleted.

No embeddings or external semantic model are claimed by this implementation.

## 5. Evidence and decision authority

- Confidence is categorical with a rationale; no percentage probability is stored without a statistical model.
- Evidence strength, feasibility, contract compatibility, oracle independence, reproducibility, regression risk, falsifiability, provenance and independent verdict are separate fields.
- Only the Independent Auditor may issue an independent verdict. Only the Owner may accept the delivered Level-4 result.
- PRR validation can establish structural and referential integrity; it cannot establish semantic correctness or trust-root authenticity.

## 6. Scope and gates

- 1000 hypotheses is a ceiling/target, not a completion requirement.
- No hypothesis is counted until unique, falsifiable, source-grounded and registered.
- Ten batches of 100 are a planning partition only; smaller batches are permitted when evidence supports fewer unique hypotheses.
- PRR cannot reclassify the 85/17/148 frozen execution classes.
- PRR cannot change DEP-01 acceptance, auditor trust-root status, owner decisions, NCGS, Master Test Register v0.3.2, Normative Mode, General Phase B, main, or merge state.
- A green PRR workflow validates PRR code and registry integrity only. It does not close any Level-4 blocker.
