# Bootstrap Scope and Authority Boundary

Status: IMPLEMENTATION BOOTSTRAP
Contract: NAGAPLAS-EAX-MC-001 v1.1.0-DRAFT
Owner approval of contract: NOT GRANTED
Product implementation authorization: NOT GRANTED

## Authorized scope

This branch, implementation/bootstrap, is authorized for the initial EAX repository bootstrap only:
- establish minimum repository rules and role boundaries;
- define a first machine-readable document metadata schema derived from the draft contract;
- implement a read-only validator for document/metadata pairs, SHA-256 integrity, identifiers, and declared links;
- add bounded GitHub Actions validation for pull requests and pushes;
- record unresolved design and capability questions without silently deciding them.

## Explicit exclusions

This work does not approve or amend the draft master contract, open a NAGAPLAS product Implementation Gate, modify the product repository or roadmap, claim independent auditor identity or LLM-session attribution, claim automatic agent invocation, configure branch protection/secrets/permissions, merge this branch, or mark EAX accepted.

## Interpretation

Where the draft leaves a normative choice unresolved, this bootstrap records the uncertainty and uses least-authority technical behavior. The schema and validator are implementation proposals, not approved normative requirements.

## Verification boundary

GitHub repository read/write access and a successful README write are verified. This does not yet prove Actions execution, agent handoff, identity separation, or end-to-end recovery.
