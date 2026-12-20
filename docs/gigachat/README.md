# NAGAPLAS EAX GigaChat service

## Purpose

This repository is the control plane for GigaChat engineering reviews. Create an Issue here and put the standalone command `/gigachat analyze` in its body or a new comment.

The runner supports:
- `implementation_review`: read-only review of the selected NAGAPLAS source branch.
- `contract_review`: review of a normative or candidate contract without requiring implementation code.
- `independent_audit`: structured, read-only analytical audit of an exact source commit, including requirement traceability, implementation, tests/oracles, evidence provenance, counterexamples and a bounded verdict. This mode requires an explicit file list and rejects incomplete report structure.

## Repository separation

- Issues, Actions workflows, reports and orchestration live in `2nw8m4zf5y-jpg/NAGAPLAS-EAX`.
- Product implementation remains in `2nw8m4zf5y-jpg/Bimob`.
- Set `SOURCE_REPOSITORY: 2nw8m4zf5y-jpg/Bimob` for implementation review.
- Set `SOURCE_REPOSITORY: 2nw8m4zf5y-jpg/NAGAPLAS-EAX` for documents stored in EAX.
- `SOURCE_REPOSITORY` must identify a public GitHub repository accessible to the hosted runner. Private-source authentication is not configured in this migration.

## One-time owner setup

The secret is not transferable through repository commits:

1. Open the NAGAPLAS-EAX repository on GitHub.
2. Open Settings → Secrets and variables → Actions.
3. Add a repository secret named exactly `GIGACHAT_AUTH_KEY`.
4. Paste the existing GigaChat Authorization Key value from the owner's secure source. Do not put it in Issues, files, commits or chat logs.

The workflow uses the repository-scoped `GITHUB_TOKEN) only for EAX Issues. It does not need write access to Bimob.

## Independent audit mode

Use this mode when GigaChat is assigned the independent analytical review role for a bounded NAGAPLAS work package. Create an Issue in this repository with:

```text
GIGACHAT_MODE: independent_audit

SOURCE_REPOSITORY: 2nw8m4zf5y-jpg/NAGAPLAS-EAX

branch: engineering/BRANCH_TO_AUDIT

## Files to analyze
- path/to/authoritative/requirement.md
- path/to/implementation/source.py
- path/to/relevant/tests.py
- .github/workflows/relevant-workflow.yml
```

Then add this command as a separate line in the Issue body, outside the code fence:

/gigachat analyze

Replace the branch and file paths with the exact target scope. The command must remain a standalone line outside code fences and HTML comments. The runner fetches the branch once, records its exact commit SHA, transmits only listed eligible files, applies secret scanning and token limits, and posts the structured audit report with the exact source SHA, transmitted-file manifest, selected GigaChat model ID, GitHub Actions run ID/URL, and SHA-256 digests of the exact assembled prompt and generated response. These digests bind the report to the recorded request/response bytes but are not cryptographic signatures or proof of independent custody. A report that lacks any required section or exactly one allowed primary verdict is rejected and retained as a diagnostic artifact.

### Independence and authority boundary

GigaChat is an independent **analytical reviewer**, not an independent legal entity, GitHub user, organization team, cryptographic signer, key custodian, or merge approver. The GigaChat API Authorization Key is only an API credential and must never be treated as an evidence-signing key. The mode is read-only: it cannot edit the source repository, create commits, approve or merge PRs, or grant owner acceptance. Its verdict is a second-opinion audit result and must be reconciled with the separate NAGAPLAS Independent Auditor and owner-controlled acceptance process.

A GigaChat report does **not** satisfy GitHub Code Owner Review or a required human review. GitHub CODEOWNERS must name a real GitHub user with repository write permission; a language model or API provider is not a valid code owner. Do not invent a GigaChat GitHub login or add a placeholder owner.

## Issue format: ADR-006

Create an Issue with the following fields and file list. Put `/gigachat analyze` on its own standalone line outside any code fence:

GIGACHAT_MODE: contract_review

SOURCE_REPOSITORY: 2nw8m4zf5y-jpg/NAGAPLAS-EAX

branch: data/adr006-source

## Файлы для анализа
- docs/gigachat/adr006/source/PART-001.md
- docs/gigachat/adr006/source/PART-002.md
- docs/gigachat/adr006/source/PART-003.md
- docs/gigachat/adr006/source/PART-004.md

/gigachat analyze

The command must be a standalone line outside Markdown code fences and HTML comments. Only the repository owner can trigger execution.

## Evidence and limits

- The runner reports the exact source repository, branch and commit SHA.
- It fetches only explicitly requested files when a file list is supplied.
- It applies context limits, secret scanning and token-count checks before generation.
- Contract mode validates citation ranges and checks the explicit R-xx register in PART-001.
- Passing the technical gate is not proof that the engineering conclusions are correct. Independent review remains required.
- The runner does not edit product files, create commits, open PRs, merge or authorize Implementation Gate.

## OAuth smoke check

Run the manually dispatched workflow `GigaChat OAuth smoke check` to validate the EAX repository secret and model catalog without consuming generation tokens.
