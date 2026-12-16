# NCVES Bootstrap Remediation — Architecture Review v0.1

**Scope:** NCVES Bootstrap Phase A only  
**Source mandate:** NCVES Architecture Mandate v2.2  
**Review baseline:** audit target `620fad5c7006509e83d0be55a7770f472ffacd9`  
**Review rule:** implementation, verification, independent audit and owner acceptance remain separate.

## 1. Architecture disposition matrix

| Capability | Mandate / gate | Current disposition | Evidence boundary and remaining work |
|---|---|---|---|
| Durable event store | §12, Gate 9 | REQUIRED BEFORE GATE 9 / NOT IMPLEMENTED | Registry history is file data, not a durable append-only event service. A storage authority and write path must be approved and implemented. |
| Atomic persistence | §12, Gate 9 | REQUIRED BEFORE GATE 9 / NOT IMPLEMENTED | Git commit/ref updates can provide atomic branch-head movement, but NCVES has no event append service using compare-and-swap and read-back. |
| Concurrent updates | §12, §15 | REQUIRED BEFORE GATE 9 / NOT IMPLEMENTED | No runtime append conflict detection, expected-head lease, idempotency key or bounded retry protocol is implemented. |
| Crash recovery | §12, §15, Gate 9 | REQUIRED BEFORE GATE 9 / NOT IMPLEMENTED | No NCVES recovery scanner or durable transaction journal exists. |
| Partial-write recovery | §12, §15, Gate 9 | REQUIRED BEFORE GATE 9 / NOT IMPLEMENTED | No persistent idempotency/reconciliation mechanism exists for a crash between object creation and branch-ref advancement. |
| Generic read-only source adapter | NCVES-003, Phase A boundary | REQUIRED BEFORE PHASE B / IMPLEMENTED_NOT_VERIFIED | `GitHubReadOnlySourceAdapter` requires an exact 40-character commit SHA, validates the requested path and returns exact bytes plus Git blob SHA. Cross-repository authorization and large-file fallback remain unverified. |
| Evidence freshness recomputation | §7, §15, Gate 9 | REQUIRED BEFORE PHASE B / IMPLEMENTED_NOT_VERIFIED | Freshness is recomputed from source revision/blob bindings. `apply_evidence_freshness` returns a new in-memory registry; durable persistence of invalidation is not implemented. |
| Evidence provenance | §7, §12, §16 | REQUIRED NOW / VERIFIED for GitHub Actions artifact path | Registry source/commit bindings, authenticated run identity and actual archive-byte verification are exercised live. Run #86's resolver selected completed run #85 on the same workflow/branch and verified its artifact digest and source SHA. Broader cross-repository authorization and non-GitHub source provenance are outside this live test. |
| Formal / semantic verification | §11 | DEFERRED / HUMAN_REVIEWED | Cycle justification now has structured rationale, scope, consequence and current evidence references. Semantic sufficiency is not machine-claimed; it requires human review. No AI confidence is treated as proof. |
| Cross-source verification | Layer 8, NCVES-014 | OUT OF CURRENT SCOPE | Mandate §10 keeps Layer 8 dormant until the owner selects scope. No individual contract was selected or analyzed. |
| EAX continuity integration | NCVES-018, §22, Gate 9 | REQUIRED BEFORE GATE 9 / IMPLEMENTED_NOT_VERIFIED | Read-only adapter validates EAX record/schema blob SHAs, record ID, conversation ID, sequence and predecessor chain. It does not write to the EAX archive or copy raw transcript content into NCVES. |

## 2. Security and authority boundary

- GitHub Actions token permissions remain read-only: `contents: read` and job-scoped `actions: read`.
- The token is exposed only to the registry-validation step as `github.token`; no repository write permission is granted to the workflow.
- OWNER identity is checked against the GitHub repository owner ID.
- ENGINEERING identity is checked against an authenticated GitHub push workflow run.
- VERIFICATION is checked against a completed successful NCVES workflow run and exact run metadata.
- AUDITOR remains fail-closed because no independently controlled, owner-approved auditor identity mapping is configured. A role label cannot bypass this block.
- Authority evidence must bind the run head SHA; duplicate use of the same workflow run/attempt is rejected within the registry history.
- No pull_request_target, write token, ruleset change, branch-protection change, merge, release or production enforcement is introduced.

## 3. Cycle justification boundary

The prior minimum-string-length test is removed. A cycle requiring justification now needs:
1. rationale;
2. bounded scope;
3. consequence;
4. at least one resolvable current evidence reference.

These are machine-checkable structural conditions only. They do not prove that the rationale is logically sufficient. Semantic acceptance remains HUMAN-REVIEWED and must not be reported VERIFIED by the validator.

## 4. Gate consequences

The current remediation can be submitted for independent re-audit of the code-level findings after exact-SHA CI completes. It cannot be described as full Bootstrap acceptance while the durable event store, atomic persistence, concurrency, crash recovery and partial-write recovery remain unimplemented. Gate 9 and the downstream self-conformance / delivery readiness gates therefore remain open.

## 5. Explicit exclusions

- No individual NAGAPLAS contract was selected, enumerated or substantively analyzed.
- Documents/contracts/canonical/, ADR-006, NCGS, main, Independent Auditor plugin and repository security settings were not modified.
- EAX raw transcript records remain in their dedicated archive branch and schema.
