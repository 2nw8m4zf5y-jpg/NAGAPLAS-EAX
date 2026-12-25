# HRA-006 — NCGS metadata sidecar and lifecycle-event adoption inventory

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-012
Source repository: 2nw8m4zf5y-jpg/Documents
Source ref: contracts/120-functions-and-ai-copilot-20261213
Source commit: 3250d017b83ae67d3f2e97bdfa0fb4641f070054
Source tree: 356d7835cbc0df355b7704f298cb66ee988f12b3
Status: COMPLETE TREE SNAPSHOT / ADOPTION GAP VERIFIED / NOT NORMATIVE CHANGE

## 1. Inventory method

Fetched the recursive Git tree for the exact Documents source commit. GitHub reported `truncated=false`; the tree contains 35 paths (31 beneath `contracts/`). Full path inventory and content checks are preserved in `docs/ncgs/evidence/DOCUMENTS_TREE_INVENTORY_2026-12-14.json`.

Inspected the only two non-schema JSON artifacts:
- `contracts/NAGAPLAS-120-FUNCTIONS/NAGAPLAS_120_Functions_Product_Contract_Rev0.1.json` (blob `28f8312fce39f638a8ad2a3f8f655ed7f81f40ab`);
- `contracts/AI-COPILOT-CPP20/sources/AI_Copilot_CPP20_Interop_Protocol_v1.2.0.source.json` (blob `f741574358a746b576890db1592775abeaee55e1`).

Neither contains `event_id`, `event_hash`, `owner_decision_ref` or `meta_hash` fields. The NCGS test file contains event-schema fixtures and assertions, but is test code, not a persisted lifecycle event record.

## 2. Observed tree facts

| Artifact class | Observed count |
|---|---:|
| Complete tree paths | 35 |
| NCGS schema definitions | 7 |
| `.meta.json` metadata sidecars | 0 |
| Lifecycle event record/catalogue paths | 0 |
| Transition-event schema definitions | 1 |
| Generated baseline manifest instances | 0 |
| Pilot validation artifacts | 0 |

The seven schema definitions are baseline-manifest, contract-record, contract-transition-event, delegation-record, evidence-bundle, human-review-attestation and revocation-record. A schema definition is not an instance of the data it describes.

## 3. Normative mapping

- §24.3 requires an append-only sequence of immutable lifecycle transition-event records.
- §24.4 requires every contract to have a sibling `<CONTRACT-ID>.meta.json` record.
- §24.11 requires adoption through metadata sidecars, deterministic index generation, schema/hash/state-machine tests, graph validation, evidence/revocation handling, delegation verification, AI attestation validation, two pilot contracts, baseline generation and CI.
- AC-016 requires every lifecycle transition to be checked against the transition table and append-only event chain.
- AC-018 requires a deterministic baseline manifest and validator output.
- AC-022 requires at least two representative pilot contracts to pass metadata, graph, lifecycle, evidence and baseline validation.

## 4. Verdict

PROVEN FOR THIS SOURCE SNAPSHOT: the Documents branch has no metadata sidecar instances, no lifecycle event record/catalogue, no generated baseline manifest instance and no pilot validation artifact. Only schemas and test code exist for these capabilities.

CLASSIFICATION: adoption/implementation evidence gap, not an internal normative contradiction. The standard remains PROPOSED / NOT OWNER-APPROVED; the absence of implementation artifacts does not invalidate the proposal, but it means AC-016, AC-018 and AC-022 remain NOT EXECUTED and adoption gates are not satisfied.

No metadata sidecars or events were fabricated. No Documents file was modified.

## 2. First CI attempt and correction

On EAX commit `8e0527f1f5389f6b12c84aa298b0c13bc090070b`:
- Push run `49173995255`, job `151271138425`: FAILED; 286 tests, one failure.
- PR run `49174002827`, job `151271162357`: FAILED; 296 tests, same failure.
- The classifier used substring matching for `pilot`, which incorrectly matched `AI-COPILOT-CPP20`. This was a false positive in the test helper.
- Corrective change uses token-boundary matching. The captured inventory and tests remain intact; rerun pending.

## 4. Corrected classifier verification

EAX head `f03419e69a4a258ede9b59d451382da63663a5a7`:
- Push run `49174217607`, job `151271852891`: SUCCESS; 286 tests in 0.278s.
- PR run `49174221974`, job `151271866715`: SUCCESS; 296 tests in 0.195s.
- All seven adoption inventory tests passed in both. The corrected token-boundary classifier no longer treats `AI-COPILOT-CPP20` as a pilot artifact. Failed attempt E-042 remains in the evidence register.

