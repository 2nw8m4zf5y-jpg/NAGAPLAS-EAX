# ADR-006 Stage 3 — Secondary-certificate verifier adversarial tests

**Date:** 2026-12-14  
**Status:** EXACT-HEAD CI-VERIFIED / RESEARCH EVIDENCE ONLY  
**Candidate:** Rev 2.8 (non-approved)  
**PR:** #118, Draft, stacked on the ADR-006 candidate branch  
**Code/test commit:** `6ad50a393119f62ddbbe6d1158da34e8ca10aa85`  
**Workflow run:** `49249087772`  
**Validate:** SUCCESS; Python syntax validation SUCCESS; 362 tests in 117.598 seconds; terminal result OK  
**Analyze:** SKIPPED by pull_request event policy

## 1. Purpose

This evidence slice hardens the independent verifier for the already implemented sequential secondary lexicographic certificate bundle. It adds adversarial regression tests only; the solver and verifier implementation are unchanged.

## 2. Added adversarial methods

| Test method | Adversarial condition | Required result |
|---|---|---|
| `test_secondary_equality_prefix_tampering_is_rejected` | Alter the certified global total-trim equality-prefix value | Independent verifier rejects |
| `test_secondary_later_station_stage_tampering_is_rejected` | Alter a later stable-ID station-stage objective value | Independent verifier rejects |
| `test_secondary_station_stage_omission_is_rejected` | Remove a required station-coordinate stage | Independent verifier rejects |
| `test_secondary_certificate_budget_exhaustion_fails_closed` | Exhaust aggregate exact certificate-search budget | `NOT CERTIFIED`; no partial primary or secondary certificate bundle |

The inspected exact-head CI log contains all four methods with terminal `ok`.

## 3. Exact CI evidence

- Exact PR head: `6ad50a393119f62ddbbe6d1158da34e8ca10aa85`.
- Workflow run: [49249087772](https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49249087772).
- Validate job completed SUCCESS.
- Python syntax compilation completed SUCCESS.
- Complete regression suite: 362 tests in 117.598 seconds, terminal `OK`.
- All seven existing completion-ledger integrity tests passed in the same log.
- Analyze job was SKIPPED; this run is not an independent GigaChat or Independent Auditor review.

## 4. Scope and proof boundary

These tests establish observed verifier rejection and fail-closed behavior for the named tampering and resource-exhaustion cases. They do not independently prove the complete secondary-optimization theorem, do not implement branch-and-bound, and do not establish production conformance.

The certificate path remains limited to the declared scalar-station/perpendicular-cut research subdomain. General-oblique coupled EPC, R-10 cutoff generation, R-27 physical ownership policy, production geometry, Native/Kotlin parity, target ABI conformance, Independent Auditor acceptance and owner acceptance remain open.

**Disposition:** the four adversarial cases are CI-VERIFIED on the exact commit above. EPC-026 safe branch-and-bound and EPC-027 complete search-tree certification remain NOT IMPLEMENTED. Stage 3 and ADR-006 remain OPEN. Implementation Gate remains NOT AUTHORIZED.
