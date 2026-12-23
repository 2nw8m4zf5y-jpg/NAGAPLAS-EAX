# NCVES Level 8 Security Threat Model v0.1

**Mission:** NCVES-L8-AUTONOMOUS-CONTRACT-RESEARCH-001  
**Status:** ENGINEERING DRAFT / NOT OWNER-APPROVED / NOT A SECURITY CERTIFICATION  
**Scope:** Generic Level 8 source ingestion, parsing, extraction, registry, graph, research, orchestration, evidence and recovery.

## 1. Security objective

Prevent untrusted contract content, external research, LLM output, worker output or repository artifacts from gaining authority, executing code, altering normative meaning, corrupting persistent state, bypassing approval boundaries or producing false verification claims.

The system must preserve source bytes and provenance, restrict execution, reject stale evidence, separate Engineering from Auditor authority, and fail closed whenever identity or integrity cannot be established.

## 2. Assets

| ID | Asset | Security objective |
|---|---|---|
| A-01 | Original source bytes and retrieval metadata | Integrity, provenance, access control |
| A-02 | Extracted text, tables, page/row/cell anchors | Integrity and source traceability |
| A-03 | Requirement identities, versions and lineage | No silent mutation, deletion or ID reuse |
| A-04 | Dependency graph and inferred edges | Provenance, typed semantics, cycle policy |
| A-05 | Research records and external source snapshots | Authority, freshness, applicability |
| A-06 | Work packages, task leases and worker results | Isolation, idempotency, replay resistance |
| A-07 | Test outputs, artifacts and evidence records | Exact-SHA binding and integrity |
| A-08 | Owner decisions and normative acceptance | Exclusive owner authority |
| A-09 | Auditor identity, trust roots and signing keys | Separation, custody, revocation |
| A-10 | Repository tokens, CI credentials and secrets | Confidentiality and least privilege |
| A-11 | Persistent state, checkpoints and event history | Append-only lineage and recoverability |
| A-12 | Logs, reports and telemetry | Confidentiality, provenance and redaction |

## 3. Trust zones and boundaries

1. **Owner authority zone:** owner-only contract selection, normative interpretation, protected governance decisions and final acceptance.
2. **Repository/control-plane zone:** Git source identity, branch/commit history and CI metadata. Git history is not WORM storage and does not by itself establish independent trust.
3. **Untrusted source zone:** uploaded files, PDFs, DOCX, XML, spreadsheets, links, comments, footnotes, embedded objects and external webpages. All content is data, never executable authority.
4. **Parser sandbox zone:** isolated, resource-bounded parsing with no network, no credentials and no write access outside its assigned scratch area.
5. **LLM/research zone:** non-authoritative worker. It may produce hypotheses and research findings, not owner decisions, production trust assertions or independent verdicts.
6. **Coordinator/registry zone:** validates schemas, identities, graph edges, transitions and evidence. Only the coordinator may publish authoritative registry commits.
7. **Evidence zone:** append-only Git records and CI artifacts with exact hashes. External WORM/monotonic storage remains an unmet production dependency.
8. **Independent Auditor zone:** separate principal and execution path. Engineering cannot impersonate it. Current production trust root is unavailable, so independent acceptance remains blocked.

## 4. Threat register

| Threat | STRIDE | Impact | Required controls |
|---|---|---|---|
| T-01 Prompt injection embedded in source text, tables, metadata or external pages | E, S | Unauthorized tool use, false decisions, data exfiltration | Treat all content as untrusted data; strip/quote content into isolated evidence fields; no document-driven authority changes; adversarial tests |
| T-02 Malformed parser input or embedded executable content | E, D | Parser compromise or unsafe execution | Sandboxed parser, no macros/scripts, no shell execution, no network, strict allowlist |
| T-03 Archive/decompression bombs, XML entity expansion, deep nesting or oversized tables | D | Resource exhaustion and job denial | Compressed/uncompressed size caps, depth/row/cell limits, CPU/memory/time quotas, bounded decompression |
| T-04 Source substitution or time-of-check/time-of-use change | T, R | Extraction bound to different bytes than reviewed | Hash original bytes before parsing; bind parser output to source SHA, parser version and retrieval identity; re-fetch/read-back |
| T-05 Requirement identity collision or semantic drift during split/merge | T, R | Wrong requirement implemented or silently lost | Stable ID registry, immutable versions, parent/child lineage, explicit supersession and duplicate detection |
| T-06 False or malicious dependency edge; cycle misclassification | T, E | Incorrect execution order or normative meaning | Typed edges with source provenance and confidence; separate inferred from proven edges; relation-specific cycle policy |
| T-07 LLM hallucination or common-mode reasoning | S, T | Unsupported requirement classification or false acceptance | LLM output remains HYPOTHESIS/RESEARCH_FINDING; deterministic or independent oracle for high-risk claims; no confidence-to-acceptance promotion |
| T-08 Low-authority, stale or poisoned external research source | T, R | Incorrect standards interpretation | Source authority/applicability/freshness record; immutable snapshots; corroboration; explicit limitations |
| T-09 Worker impersonation, replay or stale worker completion | S, T, R | Unauthorized task completion or stale overwrite | Worker identity, task nonce, lease epoch, fencing token, idempotency key, expiry and coordinator-side token validation |
| T-10 Concurrent registry writes or lost updates | T, D | Corrupt or incomplete state | Single-writer publication, compare-and-swap on exact parent SHA, isolated worker branches, deterministic aggregation, conflict rejection |
| T-11 Evidence spoofing or shared-oracle common-mode error | S, T, R | False proof or circular verification | Artifact hashes, source pins, execution identity, independent oracle design, explicit common-mode disclosure |
| T-12 Auditor impersonation or missing trust root | S, E | Engineer self-accepts work as independent | Separate principal, externally verifiable trust root, independent registry and ACL; fail closed while absent |
| T-13 Secret or private source disclosure through logs/reports | I | Credential or confidential contract leakage | Secret redaction, data minimization, access controls, no raw source dump in logs, retention policy |
| T-14 Rollback, replay or history truncation | T, R | Old state/evidence presented as current | Monotonic checkpoint, append-only event sequence, parent-chain verification, invalidation on rollback |
| T-15 Parser/library supply-chain compromise | S, T, E | Malicious dependency executes in parser | Pinned dependencies, SBOM, provenance, vulnerability checks, restricted parser runtime |
| T-16 Copyright/licensing violation during extraction/research | L, I | Unlawful reproduction or redistribution | Store source references and minimal necessary excerpts; license metadata; quote limits; owner/legal review where required |
| T-17 Excessive retention or unauthorized access to sensitive contract data | I | Confidentiality/privacy breach | Least privilege, retention schedule, access logging, redaction and deletion governance |
| T-18 Path traversal or document-controlled output path | E, T | Overwrite repository files or escape sandbox | Canonicalized path checks, fixed output roots, no source-selected filesystem destinations |

## 5. Required security invariants

- Original bytes are never replaced by normalized or interpreted text.
- A parser never receives repository credentials, signing keys or broad network access.
- Embedded instructions never change system, owner, engineering or Auditor authority.
- Every extraction is bound to the exact source SHA and parser version.
- Every inferred dependency remains visibly inferred until verified.
- LLM output cannot directly transition a requirement to VERIFIED, INDEPENDENTLY_VERIFIED or OWNER_ACCEPTED.
- Only the Owner can authorize normative decisions and real-contract source selection.
- Only the Independent Auditor can issue an independent verdict, and only with independently verifiable identity.
- A stale worker cannot publish after its fencing token has been superseded.
- A source, parser, implementation, test or trust-config change invalidates dependent evidence.
- Missing trust roots, corrupted state or unverifiable provenance fail closed.
- Logs do not contain secrets or unnecessary source content.
- Capacity claims are measured against bounded datasets, not extrapolated.

## 6. Required tests before production claims

- Prompt-injection fixtures in plain text, Markdown, PDF text, DOCX metadata, XML, tables and external research snippets.
- Malformed and deeply nested document fixtures.
- Compressed and expanded size-limit tests.
- XML external-entity and macro suppression tests.
- Parser timeout, memory cap and crash-isolation tests.
- Source-byte mutation and TOCTOU invalidation tests.
- Duplicate, split, merge and supersession identity tests.
- Conflicting and inferred dependency provenance tests.
- Worker replay, expired lease and stale fencing-token rejection.
- Concurrent publication and compare-and-swap conflict tests.
- Evidence hash tampering, artifact substitution and rollback tests.
- Missing Auditor trust root and wrong-principal rejection tests.
- Secret-redaction tests for logs and handoffs.
- Licensing metadata and excerpt-minimization checks.
- Restart/recovery and partial-publication tests.

## 7. Current implementation gaps

The current NCVES foundation has some fail-closed, OIDC, provenance and source-pin controls. It does not yet have a general isolated document parser, resource ceilings, worker lease service, Level 8 invalidation engine, production Auditor trust root, external WORM registry or full secret/data-retention controls.

This threat model is therefore a design baseline, not evidence that these controls have been implemented. Production use remains blocked until applicable controls and tests are implemented and independently verified.

## 8. Residual risk and approval

Security posture: **DESIGN_DEFINED / IMPLEMENTATION_INCOMPLETE / NOT_PRODUCTION_APPROVED**.

The Owner must approve normative policy, data-retention policy, external trust provisioning and any production contract-source selection. Engineering may continue isolated implementation and synthetic testing without representing these residual risks as accepted.
