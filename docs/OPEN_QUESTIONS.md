# EAX Open Questions

Status: OPEN. This file records unresolved choices and does not resolve them.

1. Agent separation: will Engineer and Auditor use distinct GitHub Apps, accounts, tokens, or repositories?
2. LLM invocation: is there a real event-driven API/integration for either agent, with verified authentication, permissions, retries, idempotency, rate limits, and cost?
3. Derived Task State: GitHub Actions only, or an external store?
4. Owner decisions: which decisions use PR reviews versus Issues/Labels or signed records?
5. Risk policy: exact product path/dependency classification and source of owner, policy, and engineer risk inputs?
6. Document roots: which document types may omit parent references, and how are root records authorized?
7. Evidence storage: which artifacts belong in EAX versus the product repository or external immutable storage?
8. Audit independence: what independence is actually achievable with the connected identities and tools?
9. Branch protection: required rules, checks, reviews, bypass policy, and whether current tooling can configure and verify them?
10. Checkpoint anchoring: are protected tags, attestations, or an external retained head hash required for the pilot?

Affected capabilities remain NOT_VERIFIED or BLOCKED until evidence or an owner decision resolves them. These questions do not block the read-only bootstrap validator.
