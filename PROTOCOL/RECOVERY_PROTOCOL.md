# EAX Recovery Protocol

Status: IMPLEMENTATION PROPOSAL / NOT OWNER-APPROVED
Baseline: NAGAPLAS-EAX-MC-001 v1.1.0-DRAFT, §§6 and 16

## Purpose

Recover the exchange state from an explicit verified repository commit and its manifest. A checkpoint is a recovery pointer; it does not replace the append-only journal.

## Checkpoint construction

1. Commit C contains the baseline documents, metadata, registries, schemas, protocol/validator sources, and `GOVERNANCE/MANIFEST.json`.
2. The manifest records a SHA-256 digest for every file in the protected baseline paths. The manifest does not hash itself.
3. After the configured CI checks have succeeded on exact commit C, a separate single-parent commit D adds an immutable checkpoint record. The first record may use `GOVERNANCE/CHECKPOINT.json`; later generations use `GOVERNANCE/CHECKPOINTS/<C>.json`.
4. Each checkpoint records the exact `verified_commit_sha=C`, canonical manifest path, manifest SHA-256, and CI run reference whose head SHA must equal C.
5. Each checkpoint commit must be the immediate single-parent successor of its own C. Do not use `HEAD~1`. New generations are appended; previous checkpoint records are not overwritten.

## Recovery procedure

`python ORCHESTRATOR/recovery.py .`

The recovery validator:

- requires a clean working tree and a readable checkpoint;
- verifies that C is an ancestor of current HEAD;
- verifies the manifest bytes and every listed baseline file at C;
- checks manifest completeness for the protected repository paths;
- selects the newest valid immutable checkpoint generation and verifies that it was added once in a separate commit whose sole parent is C and was not later edited;
- permits only append-only additions under `EXCHANGE/` and `REGISTRIES/` after C;
- rejects modification/deletion of baseline files and unrelated post-checkpoint changes;
- runs the current repository validator against all current documents and registries;
- deterministically replays ISSUE/Handoff state;
- returns `BLOCKED` with discrepancies if any prerequisite or validation is uncertain;
- may return `BASELINE_CANDIDATE` only when explicitly invoked with `--allow-baseline-candidate`: the current complete manifest and repository validate, but a separate checkpoint commit has not yet been added. This is a pre-checkpoint CI state, not recovered state.

## Trust boundaries

- A CI run ID, URL, conclusion, and head SHA in the checkpoint are structurally checked. This script does not authenticate the GitHub API response or the person who wrote the checkpoint.
- Git history alone is not an external immutable anchor. Branch protection, signed tags, signed attestations, or an external journal are separate controls and are not verified here.
- The recovery command is read-only. It returns discrepancies; it does not append them to the EAX journal or repair source documents.
- A missing checkpoint is `BLOCKED`, not an invitation to guess the latest good commit. A baseline candidate can be reported only with the explicit flag and only after full current-manifest validation.
- Recovery code/tests do not mean this repository already has an initialized production checkpoint. The first real checkpoint must be created only after its baseline commit has passed the required CI checks.

## Finite recovery test coverage

The recovery tests create a temporary Git repository and verify:
- valid checkpoint recovery with post-checkpoint ISSUE event additions;
- deterministic state replay after recovery;
- corrupted post-checkpoint metadata blocks recovery;
- rewriting a verified baseline file blocks recovery;
- manifest changes after checkpoint block recovery;
- missing checkpoint blocks recovery.

All rules in this document remain implementation proposals pending owner review.
