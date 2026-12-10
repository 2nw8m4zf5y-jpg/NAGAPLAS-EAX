"""Checkpoint-anchored, fail-closed recovery for the EAX Git journal."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any

from protocol_validation import derive_exchange_state
from validate_eax import validate_repository

SHA_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
MANIFEST_PATH = "GOVERNANCE/MANIFEST.json"
LEGACY_CHECKPOINT_PATH = "GOVERNANCE/CHECKPOINT.json"
CHECKPOINTS_PREFIX = "GOVERNANCE/CHECKPOINTS/"
CHECKPOINT_SCHEMA_VERSION = "1.0.0"
TRUSTED_BOOTSTRAP_CHECKPOINT = (
    "GOVERNANCE/CHECKPOINTS/32137a597c8297b6ac66553ae0f797ade7c2236d.json"
)


def _git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode:
        message = result.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(f"git {' '.join(args)} failed: {message}")
    return result.stdout


def _blocked(*discrepancies: str) -> dict[str, Any]:
    return {"status": "BLOCKED", "discrepancies": list(discrepancies)}


def _verify_candidate(root: Path, head: str, checkpoint_path: str) -> dict[str, Any]:
    try:
        checkpoint_bytes = _git(root, "show", f"HEAD:{checkpoint_path}")
        checkpoint = json.loads(checkpoint_bytes)
    except (ValueError, UnicodeError, json.JSONDecodeError) as exc:
        return _blocked(f"checkpoint {checkpoint_path} is unavailable or corrupt: {exc}")
    if not isinstance(checkpoint, dict):
        return _blocked(f"checkpoint {checkpoint_path} root must be an object")
    if checkpoint.get("schema_version") != CHECKPOINT_SCHEMA_VERSION:
        return _blocked(
            f"{checkpoint_path}: checkpoint schema_version is missing or unsupported"
        )

    verified_commit = checkpoint.get("verified_commit_sha")
    manifest_sha256 = checkpoint.get("manifest_sha256")
    if not isinstance(verified_commit, str) or not SHA_RE.fullmatch(verified_commit):
        return _blocked(f"{checkpoint_path}: verified_commit_sha is missing or malformed")
    if not isinstance(manifest_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", manifest_sha256):
        return _blocked(f"{checkpoint_path}: manifest_sha256 is missing or malformed")
    if checkpoint.get("manifest_path") != MANIFEST_PATH:
        return _blocked(f"{checkpoint_path}: manifest_path must identify the canonical manifest")
    verification = checkpoint.get("verification")
    if (
        not isinstance(verification, dict)
        or verification.get("conclusion") != "SUCCESS"
        or verification.get("head_sha") != verified_commit
        or not isinstance(verification.get("workflow_run_id"), (str, int))
        or not str(verification.get("workflow_run_id")).strip()
        or not isinstance(verification.get("workflow_url"), str)
        or not verification.get("workflow_url").startswith("https://")
    ):
        return _blocked(f"{checkpoint_path}: successful CI record must bind to verified_commit_sha")

    try:
        _git(root, "merge-base", "--is-ancestor", verified_commit, head)
        manifest_bytes = _git(root, "show", f"{verified_commit}:{MANIFEST_PATH}")
    except ValueError as exc:
        return _blocked(f"{checkpoint_path}: verified commit or manifest unavailable: {exc}")
    actual_manifest_hash = hashlib.sha256(manifest_bytes).hexdigest()
    if actual_manifest_hash != manifest_sha256:
        return _blocked(f"{checkpoint_path}: manifest SHA-256 does not match checkpoint")

    try:
        manifest = json.loads(manifest_bytes)
    except (UnicodeError, json.JSONDecodeError) as exc:
        return _blocked(f"{checkpoint_path}: manifest JSON is corrupt: {exc}")
    if not isinstance(manifest, dict) or manifest.get("schema_version") != "1.0.0":
        return _blocked(f"{checkpoint_path}: manifest schema/version is invalid")
    entries = manifest.get("files")
    if not isinstance(entries, list) or not entries:
        return _blocked(f"{checkpoint_path}: manifest must contain a non-empty files list")

    seen: set[str] = set()
    for entry in entries:
        if not isinstance(entry, dict):
            return _blocked(f"{checkpoint_path}: manifest contains a non-object file entry")
        path = entry.get("path")
        digest = entry.get("sha256")
        if (
            not isinstance(path, str)
            or path.startswith("/")
            or ".." in Path(path).parts
            or path in seen
            or not isinstance(digest, str)
            or not re.fullmatch(r"[0-9a-f]{64}", digest)
        ):
            return _blocked(f"{checkpoint_path}: invalid or duplicate manifest entry: {entry!r}")
        seen.add(path)
        try:
            baseline_bytes = _git(root, "show", f"{verified_commit}:{path}")
        except ValueError:
            return _blocked(f"{checkpoint_path}: baseline file missing at verified commit: {path}")
        if hashlib.sha256(baseline_bytes).hexdigest() != digest:
            return _blocked(f"{checkpoint_path}: baseline hash mismatch: {path}")

    try:
        baseline_paths = _git(root, "ls-tree", "-r", "--name-only", verified_commit).decode().splitlines()
    except ValueError as exc:
        return _blocked(f"{checkpoint_path}: cannot enumerate verified baseline tree: {exc}")
    protected_roots = (
        "CORE/", "SCHEMAS/", "PROTOCOL/", "ORCHESTRATOR/", "REGISTRIES/",
        "EXCHANGE/", "GOVERNANCE/", "TESTS/", ".github/workflows/",
    )
    required_manifest_paths = {
        path for path in baseline_paths
        if (path.startswith(protected_roots) or path == "requirements-ci.txt")
        and path != MANIFEST_PATH
    }
    missing_manifest_paths = sorted(required_manifest_paths - seen)
    if missing_manifest_paths:
        return _blocked(
            f"{checkpoint_path}: manifest omits baseline files: "
            + ", ".join(missing_manifest_paths)
        )

    try:
        checkpoint_commits = _git(
            root, "log", "--diff-filter=A", "--format=%H",
            f"{verified_commit}..HEAD", "--", checkpoint_path
        ).decode().splitlines()
    except ValueError as exc:
        return _blocked(f"{checkpoint_path}: cannot locate checkpoint commit: {exc}")
    if len(checkpoint_commits) != 1:
        return _blocked(f"{checkpoint_path}: checkpoint must be introduced exactly once after C")
    checkpoint_commit = checkpoint_commits[0]
    try:
        parents = _git(root, "rev-list", "--parents", "-n", "1", checkpoint_commit).decode().split()[1:]
        later_edits = _git(
            root, "log", "--format=%H", f"{checkpoint_commit}..HEAD", "--", checkpoint_path
        ).decode().splitlines()
    except ValueError as exc:
        return _blocked(f"{checkpoint_path}: cannot inspect checkpoint commit history: {exc}")
    if parents != [verified_commit]:
        return _blocked(f"{checkpoint_path}: checkpoint commit must be the immediate single-parent successor of C")
    if later_edits:
        return _blocked(f"{checkpoint_path}: immutable checkpoint record was edited later")

    try:
        diff_fields = _git(root, "diff", "--name-status", "-z", verified_commit, head).decode().split("\0")
    except ValueError as exc:
        return _blocked(f"{checkpoint_path}: cannot inspect post-checkpoint changes: {exc}")
    changes: list[tuple[str, str]] = []
    i = 0
    while i < len(diff_fields) and diff_fields[i]:
        status = diff_fields[i]
        i += 1
        if status.startswith(("R", "C")):
            if i + 1 >= len(diff_fields):
                return _blocked(f"{checkpoint_path}: malformed Git rename/copy diff record")
            old_path, new_path = diff_fields[i], diff_fields[i + 1]
            i += 2
            changes.extend([(status, old_path), (status, new_path)])
        else:
            if i >= len(diff_fields):
                return _blocked(f"{checkpoint_path}: malformed Git diff record")
            changes.append((status, diff_fields[i]))
            i += 1

    discrepancies = []
    for status, path in changes:
        if path == checkpoint_path and status == "A":
            continue
        if status == "A" and (path.startswith("EXCHANGE/") or path.startswith("REGISTRIES/")):
            continue
        discrepancies.append(f"post-checkpoint change is not append-only/allowed: {status} {path}")
    if discrepancies:
        return _blocked(*(f"{checkpoint_path}: {item}" for item in discrepancies))

    validation_errors = validate_repository(root)
    if validation_errors:
        return _blocked(*(f"{checkpoint_path}: post-checkpoint validation: {item}" for item in validation_errors))
    try:
        state = derive_exchange_state(root)
    except ValueError as exc:
        return _blocked(f"{checkpoint_path}: state replay failed: {exc}")

    return {
        "status": "RECOVERED",
        "head_commit_sha": head,
        "verified_commit_sha": verified_commit,
        "manifest_sha256": actual_manifest_hash,
        "checkpoint_path": checkpoint_path,
        "checkpoint_commit_sha": checkpoint_commit,
        "post_checkpoint_additions": sorted(
            path for status, path in changes
            if status == "A" and (path.startswith("EXCHANGE/") or path.startswith("REGISTRIES/"))
        ),
        "derived_state": state,
        "discrepancies": [],
        "trust_limit": "Git-history pointer only; the GitHub CI record, external signature/attestation, and branch-protection state are not authenticated here.",
    }


def recover_exchange(root: Path) -> dict[str, Any]:
    """Recover only from an existing, valid checkpoint chain; never infer a new baseline."""
    root = root.resolve()
    try:
        head = _git(root, "rev-parse", "HEAD").decode().strip()
        status = _git(root, "status", "--porcelain", "--untracked-files=all").decode()
        tracked_paths = _git(root, "ls-tree", "-r", "--name-only", head).decode().splitlines()
    except ValueError as exc:
        return _blocked(f"Git repository state unavailable: {exc}")

    dirty_entries = [
        line for line in status.splitlines()
        if not (
            line.startswith("?? ")
            and ("__pycache__/" in line or line.endswith(".pyc"))
        )
    ]
    if dirty_entries:
        return _blocked(
            "working tree is not clean; uncommitted or untracked content cannot be recovered: "
            + "; ".join(dirty_entries)
        )

    checkpoint_paths = [
        path for path in tracked_paths
        if path == LEGACY_CHECKPOINT_PATH
        or (path.startswith(CHECKPOINTS_PREFIX) and path.endswith(".json"))
    ]
    if not checkpoint_paths:
        return _blocked(
            "no checkpoint record exists; recovery cannot establish or guess a baseline"
        )

    untrusted_generations = [
        path for path in checkpoint_paths
        if path.startswith(CHECKPOINTS_PREFIX) and path != TRUSTED_BOOTSTRAP_CHECKPOINT
    ]
    if untrusted_generations:
        return _blocked(
            "baseline rollover is blocked: checkpoint generation is not covered by the "
            "pinned bootstrap trust anchor; an external owner-authorization verifier is required"
        )

    candidates: list[tuple[int, str]] = []
    for path in checkpoint_paths:
        try:
            timestamp = int(_git(root, "log", "-1", "--format=%ct", "--", path).decode().strip())
        except (ValueError, TypeError):
            timestamp = 0
        candidates.append((timestamp, path))
    candidates.sort(reverse=True)

    discrepancies: list[str] = []
    for _, path in candidates:
        result = _verify_candidate(root, head, path)
        if result.get("status") == "RECOVERED":
            return result
        discrepancies.extend(result.get("discrepancies", []))
    return _blocked(*discrepancies)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository_root", nargs="?", default=".", type=Path)
    args = parser.parse_args()
    result = recover_exchange(args.repository_root)
    print(json.dumps(result, indent=2, sort_keys=True))
    raise SystemExit(0 if result["status"] == "RECOVERED" else 1)
