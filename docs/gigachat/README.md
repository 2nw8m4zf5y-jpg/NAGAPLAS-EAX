# NAGAPLAS EAX GigaChat service

## Purpose

This repository is the control plane for GigaChat engineering reviews. Create an Issue here and put the standalone command `/gigachat analyze` in its body or a new comment.

The runner supports:
- `implementation_review`: read-only review of the selected NAGAPLAS source branch.
- `contract_review`: review of a normative or candidate contract without requiring implementation code.

## Repository separation

- Issues, Actions workflows, reports and orchestration live in `2nw8m4zf5y-jpg/NAGAPLAS-EAX`.
- Product implementation remains in `2nw8m4zf5y-jpg/Bimob`.
- Set `SOURCE_REPOSITORY: 2nw8m4zf5y-jpg/Bimob` for implementation review.
- Set `SOURCE_REPOSITORY: 2nw8m4zf5y-jpg/NAGAPLAS-EAX` for documents stored in EAX.
- For the EAX repository itself, the runner uses the authenticated `origin` checkout and can read this private repository. A different source repository must be public; cross-repository private-source authentication is not configured.

## One-time owner setup

The secret is not transferable through repository commits:

1. Open the NAGAPLAS-EAX repository on GitHub.
2. Open Settings → Secrets and variables → Actions.
3. Add a repository secret named exactly `GIGACHAT_AUTH_KEY`.
4. Paste the existing GigaChat Authorization Key value from the owner's secure source. Do not put it in Issues, files, commits or chat logs.

The workflow uses the repository-scoped `GITHUB_TOKEN) only for EAX Issues. It does not need write access to Bimob.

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


## NCVES runner recovery

The NCVES remediation branch includes an owner-triggered fallback workflow for the case where the default issue workflow fails before allocating a runner (for example, a completed job with `runner_id=0` and no steps). An owner-authored commit containing `[GIGACHAT-AUDIT #<issue-number>]` runs the same read-only GigaChat issue runner on `ubuntu-24.04`.

Before invoking GigaChat, the fallback fetches the real GitHub issue and validates the repository owner, issue author, open state, standalone `/gigachat analyze` command, exact source repository, exact branch, analysis mode, and explicit file list. It does not synthesize audit content or modify source files. The fallback is available only on the NCVES remediation branch until separately accepted into a default-branch workflow.

This fallback performs read-only source analysis; it does not execute NCVES tests. The NCVES preflight workflow remains the separate test-execution gate. Neither a queued run nor a runner-allocation failure is an audit result.


### Preflight runner-pool experiment record

A one-time attempt moved the NCVES preflight from `ubuntu-latest` to `ubuntu-24.04`. The resulting job also failed before its first step with `runner_id=0`, no runner name, no steps, and no logs. The NCVES preflight workflow has therefore been restored to its original byte-identical definition so the v2.1 manifest's exact workflow source pin remains valid. The GigaChat fallback remains on `ubuntu-24.04`; its execution is still unverified because the same runner-allocation failure persists.
