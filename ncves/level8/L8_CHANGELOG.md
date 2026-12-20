# NCVES Level 8 Changelog

Append-only. Never rewrite a historical entry; corrections are new linked entries.

## 2026-12-20 — L8-CHANGE-001 — Initial foundation baseline

- Mission: NCVES-L8-AUTONOMOUS-CONTRACT-RESEARCH-001.
- Baseline source: 2nw8m4zf5y-jpg/NAGAPLAS-EAX, branch engineering/ncves-audit015-f022-f023-level4-20261220, exact SHA `8b9fcc966409a896888649954861f8577fd90204`.
- Added initial Level 8 persistent records under `ncves/level8/`.
- Reconciled the seven-stage completion plan against the latest exact-SHA preflight, current Auditor/Engineer reports, existing NCVES architecture and live source.
- Level 1 and Level 2 have exact-SHA engineering CI evidence; Level 3 is partial due one failed case; Level 4 has 0/250 independent verdicts and 0/17 locator verdicts; Levels 5–7 are not complete.
- Identified existing registry, graph, lifecycle, conformance and evidence components for reuse.
- Generic ingestion, research orchestration, parallel workers, work-package engine, automatic invalidation and capacity benchmarking are missing.
- Preserved the no-real-contract-selection boundary; use synthetic fixtures until explicit owner selection.
- No application source code, frozen register, canonical contract, main branch, ruleset, secrets, production credentials or trust settings were modified.
- Publication commit and exact read-back receipt are recorded in a subsequent append-only publication receipt.

## 2026-12-20 — L8-CHANGE-002 — Upstream baseline and 85/84 reconciliation

- Merged current Level-4 candidate source SHA e3bcb669516a0c0baffee960bd1f73497ffce58f into the Level 8 feature branch.
- Reconciled the earlier Run #322 failure against commits c17e173, e1da5f5 and e3bcb669.
- Run #325 passed Levels 1, 2 and 3 at 250/250 on exact SHA e3bcb669; source pins 72/72.
- Preserved that Auditor trust remains BLOCKED_NO_VERIFIABLE_TRUST_ROOT and independent semantic verdicts remain 0/250.
- Mapped 84 general SUT cases and the separately tracked NCVES-RM-DEP-01 case.
- Confirmed all 85 SUT rows in frozen register v0.3.2 have independent_oracle_required=true; DEP-01 is not excluded from independent review.
- Preserved the historical target 84 and 85 register flags; final acceptance denominator requires owner clarification.

## 2026-12-20 — L8-CHANGE-003 — Security threat model

- Completed L8-WP-003 with an 18-threat model, 20-control matrix and 22 required security tests.
- Explicitly separated Owner authority, untrusted source, parser sandbox, LLM/research, coordinator, evidence and Independent Auditor trust zones.
- Marked parser isolation, resource ceilings, fencing-token runtime, production Auditor trust and external monotonic storage as not implemented or externally blocked.
- No production security certification or approval is claimed.

## 2026-12-20 — L8-CHANGE-004 — Architecture and data-contract design

- Published the Level 8 architecture, data-contract, API, event, failure/recovery, compatibility, migration and capacity benchmark specifications.
- Published operational runbook, Independent Auditor handoff and Owner acceptance specifications.
- Kept existing NCVES registry schema v0.1.0 unchanged; Level 8 uses additive sidecar records.
- Phase 5 remains IN_PROGRESS pending versioned JSON schemas, schema validation and architecture regression review.
- No Level 8 runtime service or parser is claimed implemented by these documents.


## 2026-12-20 | L8-CHANGE-005 | Schema and validation foundation

- Added 12 versioned JSON Schema Draft 2020-12 contracts and a schema registry.
- Added deterministic schema, canonical-registry cross-reference, relation-aware cycle, worker-fencing and RFC 8785 event-hash validation.
- Added a synthetic cross-reference bundle and 21 Level 8 schema/authority-boundary tests.
- Added a dedicated GitHub Actions workflow that runs the Level 8 tests and the complete `ncves/tests` suite.
- First CI run detected a compound-requirement schema defect; it was corrected by requiring `child_requirement_ids` when `atomicity_status=COMPOUND`.
- Corrected CI run #4 passed: 21/21 Level 8 tests and 110/110 complete NCVES engine tests.
- This is schema/validator completion only, not operational Level 8 completion.
