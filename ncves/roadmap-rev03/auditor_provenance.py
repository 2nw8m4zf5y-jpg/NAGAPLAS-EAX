"""Cryptographically verify append-only NCVES Auditor lifecycle events."""
from __future__ import annotations
import base64, hashlib, json, os, re, subprocess, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

SCHEMA_REVISION = "NCVES-AUDITOR-EVENT-0.1"
TRUST_ROOT_SCHEMA_REVISION = "NCVES-AUDITOR-TRUST-ROOT-0.2"
AUDITOR_STAGES = ("AUTHORED", "EXECUTED", "VERIFIED", "VERDICT_ISSUED", "INDEPENDENTLY_ACCEPTED")
ALL_STAGES = AUDITOR_STAGES + ("OWNER_ACCEPTED",)
GENESIS_HASH = "0" * 64
COUNTER_KEYS = ("independent_oracle_authored_count", "independent_oracle_executed_count",
                "independent_oracle_verified_count", "independent_verdicts_issued_count",
                "independently_accepted_count")
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
SCHEMA_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{1,127}$")
MANIFEST_REVISION = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
EVIDENCE_LOCATOR = re.compile(r"^artifacts/[0-9a-f]{64}$")
RFC3339_DATETIME = re.compile(r"^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}(?:\\.\\d+)?(?:Z|[+-]\\d{2}:\\d{2})$")
MAX_SAFE_INTEGER = 9007199254740991
KEY_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{2,127}$")
PRINCIPAL_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{1,127}$")
EXPECTED_ORACLE_AUTHOR = "Independent Auditor for independent verification; Engineering Assistant is specification author only."

class TrustValidationError(ValueError):
    pass

def canonical_json_bytes(value: Any) -> bytes:
    """Canonical JSON for an ASCII-only schema containing no floats."""
    def check(item):
        if item is None or type(item) in (bool, int): return
        if isinstance(item, str):
            if not item.isascii(): raise TrustValidationError("non-ASCII strings are prohibited in signed envelopes")
            return
        if isinstance(item, list):
            for child in item: check(child)
            return
        if isinstance(item, dict):
            for key, child in item.items():
                if not isinstance(key, str) or not key.isascii(): raise TrustValidationError("object keys must be ASCII")
                check(child)
            return
        raise TrustValidationError("unsupported canonical JSON value type")
    check(value)
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")

def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def _time(value, label):
    if not isinstance(value, str) or not value: raise TrustValidationError(f"{label}: timestamp missing")
    if not RFC3339_DATETIME.fullmatch(value): raise TrustValidationError(f"{label}: timestamp is not RFC3339 date-time")
    try: result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc: raise TrustValidationError(f"{label}: malformed timestamp") from exc
    if result.tzinfo is None or result.utcoffset() is None: raise TrustValidationError(f"{label}: timezone required")
    return result.astimezone(timezone.utc)

def _unique_json_object(pairs):
    """Reject duplicate JSON object keys at every nesting level."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise TrustValidationError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result

def load_trust_root(raw: str | bytes, expected_sha256: str) -> dict[str, Any]:
    if not isinstance(expected_sha256, str) or not HEX64.fullmatch(expected_sha256):
        raise TrustValidationError("externally pinned trust-root SHA-256 missing or malformed")
    try:
        root = json.loads(raw, object_pairs_hook=_unique_json_object)
    except TrustValidationError:
        raise
    except (TypeError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise TrustValidationError("trust-root JSON malformed") from exc
    if not isinstance(root, dict) or set(root) != {"schema_revision", "trust_root_id", "revision", "accepted_revisions", "registry_heads", "keys"}:
        raise TrustValidationError("trust root has missing or unexpected fields")
    if sha256_hex(canonical_json_bytes(root)) != expected_sha256:
        raise TrustValidationError("trust-root digest differs from externally pinned SHA-256")
    if root.get("schema_revision") != TRUST_ROOT_SCHEMA_REVISION or not isinstance(root.get("trust_root_id"), str) or not SCHEMA_ID.fullmatch(root["trust_root_id"]):
        raise TrustValidationError("trust-root identity/schema invalid")
    if type(root.get("revision")) is not int or root["revision"] < 1 or root["revision"] > MAX_SAFE_INTEGER:
        raise TrustValidationError("trust-root revision must be positive")
    revisions = root.get("accepted_revisions")
    if (not isinstance(revisions, list) or not revisions or any(type(x) is not int or x < 1 or x > MAX_SAFE_INTEGER for x in revisions)
            or len(set(revisions)) != len(revisions) or root["revision"] not in revisions
            or any(x > root["revision"] for x in revisions) or max(revisions) != root["revision"]):
        raise TrustValidationError("accepted_revisions must uniquely include current revision")
    if revisions != sorted(revisions):
        raise TrustValidationError("accepted_revisions must be in ascending order")
    heads = root.get("registry_heads")
    if not isinstance(heads, dict):
        raise TrustValidationError("registry_heads must be a case-to-event-hash object")
    for case_id, digest in heads.items():
        if not isinstance(case_id, str) or not KEY_ID.fullmatch(case_id) or not isinstance(digest, str) or not HEX64.fullmatch(digest):
            raise TrustValidationError("registry_heads contains a malformed case ID or event hash")
    keys = root.get("keys")
    if not isinstance(keys, list) or not keys: raise TrustValidationError("trust root has no keys")
    seen_key_ids, seen_public_keys, principal_roles = set(), set(), {}
    allowed = {"key_id", "principal_id", "role", "algorithm", "public_key_b64", "introduced_revision",
               "valid_from", "valid_until", "revoked_at", "allowed_case_ids"}
    for i, key in enumerate(keys):
        label = f"keys[{i}]"
        if not isinstance(key, dict) or set(key) != allowed: raise TrustValidationError(f"{label}: invalid fields")
        kid = key.get("key_id")
        if not isinstance(kid, str) or not KEY_ID.fullmatch(kid) or kid in seen_key_ids:
            raise TrustValidationError(f"{label}: key_id invalid/duplicate")
        seen_key_ids.add(kid)
        if key.get("algorithm") != "Ed25519" or key.get("role") not in ("INDEPENDENT_AUDITOR", "OWNER"):
            raise TrustValidationError(f"{label}: algorithm or role unsupported")
        if not isinstance(key.get("principal_id"), str) or not PRINCIPAL_ID.fullmatch(key["principal_id"]):
            raise TrustValidationError(f"{label}: principal_id is malformed or violates the canonical schema pattern")
        principal_id = key["principal_id"]
        prior_role = principal_roles.get(principal_id)
        if prior_role is not None and prior_role != key["role"]:
            raise TrustValidationError(f"{label}: principal_id cannot span trust roles")
        principal_roles[principal_id] = key["role"]
        encoded = key.get("public_key_b64")
        if not isinstance(encoded, str) or not encoded:
            raise TrustValidationError(f"{label}: public key missing")
        try: pub = base64.b64decode(encoded, validate=True)
        except (ValueError, TypeError) as exc: raise TrustValidationError(f"{label}: public key invalid base64") from exc
        if len(pub) != 32: raise TrustValidationError(f"{label}: Ed25519 public key must be 32 bytes")
        if base64.b64encode(pub).decode("ascii") != encoded:
            raise TrustValidationError(f"{label}: public key base64 is not canonical")
        if pub in seen_public_keys:
            raise TrustValidationError(f"{label}: duplicate public-key material across key IDs or roles")
        seen_public_keys.add(pub)
        introduced = key.get("introduced_revision")
        if type(introduced) is not int or introduced < 1 or introduced > root["revision"]:
            raise TrustValidationError(f"{label}: introduced_revision is invalid")
        if introduced not in revisions:
            raise TrustValidationError(f"{label}: introduced_revision is not an accepted trust-root revision")
        cases = key.get("allowed_case_ids")
        if (not isinstance(cases, list) or not cases
                or any(not isinstance(x, str) or not PRINCIPAL_ID.fullmatch(x) for x in cases)
                or len(set(cases)) != len(cases)):
            raise TrustValidationError(f"{label}: allowed_case_ids invalid or non-canonical")
        start, end = _time(key.get("valid_from"), label), _time(key.get("valid_until"), label)
        if start > end: raise TrustValidationError(f"{label}: reversed key validity interval")
        if key.get("revoked_at") is not None: _time(key["revoked_at"], label)
    return root

def _verify_ed25519(public_key_b64: str, signature_b64: str, message: bytes) -> bool:
    try:
        public_key = base64.b64decode(public_key_b64, validate=True)
        signature = base64.b64decode(signature_b64, validate=True)
    except (ValueError, TypeError): return False
    if len(public_key) != 32 or len(signature) != 64: return False
    der = bytes.fromhex("302a300506032b6570032100") + public_key
    pem = "-----BEGIN PUBLIC KEY-----\n" + base64.b64encode(der).decode("ascii") + "\n-----END PUBLIC KEY-----\n"
    try:
        with tempfile.TemporaryDirectory(prefix="ncves-ed25519-") as temp:
            root = Path(temp); pub = root/"public.pem"; msg = root/"event.bin"; sig = root/"signature.bin"
            pub.write_text(pem, encoding="ascii"); msg.write_bytes(message); sig.write_bytes(signature)
            result = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                "-rawin", "-in", str(msg), "-sigfile", str(sig)], check=False, capture_output=True, timeout=10)
            return result.returncode == 0
    except (OSError, subprocess.SubprocessError): return False

def event_hash(event: dict[str, Any]) -> str:
    return sha256_hex(canonical_json_bytes(event))

def empty_lifecycle(assigned: int, status: str, errors=None, record_count: int = 0) -> dict[str, Any]:
    return {"cases_assigned_to_auditor_oracle_authority_count": assigned,
            **{key: 0 for key in COUNTER_KEYS}, "auditor_trust_model_status": status,
            "auditor_evidence_errors": list(errors or []), "auditor_evidence_record_count": record_count,
            "owner_acceptance_count": 0}

def validate_auditor_events(tests, events, *, expected_source_commit_sha, expected_manifest_revision,
                            expected_manifest_blob_sha, expected_register_blob_sha, trust_root,
                            artifact_bytes_by_locator=None):
    assigned = {x.get("test_id") for x in tests if x.get("independent_oracle_required") is True
                and x.get("oracle_author") == EXPECTED_ORACLE_AUTHOR}
    record_count = len(events) if isinstance(events, (list, tuple, dict, str, bytes)) else 0
    if trust_root is None:
        return empty_lifecycle(len(assigned), "UNAVAILABLE_FAIL_CLOSED", ["trust root not configured"], record_count)
    if not isinstance(events, list):
        return empty_lifecycle(len(assigned), "REJECTED_FAIL_CLOSED", ["events must be an array"], record_count)
    expected_shas = (expected_source_commit_sha, expected_manifest_blob_sha, expected_register_blob_sha)
    if (any(not isinstance(value, str) or not HEX40.fullmatch(value) for value in expected_shas)
            or not isinstance(expected_manifest_revision, str) or not MANIFEST_REVISION.fullmatch(expected_manifest_revision)):
        return empty_lifecycle(len(assigned), "REJECTED_FAIL_CLOSED",
                               ["expected source/manifest/register identity malformed"], record_count)
    keys = {x["key_id"]: x for x in trust_root["keys"]}
    artifacts = artifact_bytes_by_locator or {}
    errors, by_case, seen = [], {}, set()
    required = {"schema_revision","event_id","case_id","stage","actor_principal_id","actor_role","key_id","algorithm",
        "trust_root_id","trust_root_revision","source_commit_sha","manifest_revision","manifest_blob_sha","register_blob_sha",
        "evidence_locator","evidence_sha256","sequence","previous_event_hash","timestamp","verdict","signature"}
    for i, event in enumerate(events):
        p = f"events[{i}]"
        if not isinstance(event, dict) or set(event) != required:
            errors.append(f"{p}: missing or unexpected event fields"); continue
        case = event.get("case_id")
        if not isinstance(case, str) or case not in assigned: errors.append(f"{p}: unknown/unassigned Auditor case")
        eid = event.get("event_id")
        if not isinstance(eid, str) or not SCHEMA_ID.fullmatch(eid): errors.append(f"{p}: event_id malformed")
        elif eid in seen: errors.append(f"{p}: duplicate event_id")
        else: seen.add(eid)
        if event.get("schema_revision") != SCHEMA_REVISION: errors.append(f"{p}: schema revision mismatch")
        if (event.get("trust_root_id") != trust_root["trust_root_id"] or type(event.get("trust_root_revision")) is not int
                or event.get("trust_root_revision") not in trust_root["accepted_revisions"]):
            errors.append(f"{p}: trust-root identity/revision not accepted")
        if event.get("source_commit_sha") != expected_source_commit_sha: errors.append(f"{p}: source commit mismatch")
        if event.get("manifest_revision") != expected_manifest_revision or event.get("manifest_blob_sha") != expected_manifest_blob_sha:
            errors.append(f"{p}: manifest identity mismatch")
        if event.get("register_blob_sha") != expected_register_blob_sha: errors.append(f"{p}: frozen register mismatch")
        if event.get("algorithm") != "Ed25519": errors.append(f"{p}: unsupported signature algorithm")
        if type(event.get("sequence")) is not int or event["sequence"] < 1 or event["sequence"] > len(ALL_STAGES):
            errors.append(f"{p}: sequence invalid")
        if not isinstance(event.get("previous_event_hash"), str) or not HEX64.fullmatch(event["previous_event_hash"]):
            errors.append(f"{p}: previous-event hash malformed")
        digest, locator = event.get("evidence_sha256"), event.get("evidence_locator")
        if not isinstance(digest, str) or not HEX64.fullmatch(digest): errors.append(f"{p}: evidence digest malformed")
        if not isinstance(locator, str) or not EVIDENCE_LOCATOR.fullmatch(locator):
            errors.append(f"{p}: evidence locator is malformed")
        artifact = artifacts.get(locator) if isinstance(locator, str) else None
        if not isinstance(artifact, bytes): errors.append(f"{p}: evidence artifact unavailable or not raw bytes")
        elif isinstance(digest, str) and HEX64.fullmatch(digest) and sha256_hex(artifact) != digest:
            errors.append(f"{p}: evidence artifact digest mismatch")
        try:
            timestamp = _time(event.get("timestamp"), p)
            if timestamp > datetime.now(timezone.utc) + timedelta(minutes=5):
                errors.append(f"{p}: event timestamp is more than five minutes in the future")
        except TrustValidationError as exc:
            errors.append(str(exc)); timestamp = None
        key_id = event.get("key_id"); key = keys.get(key_id) if isinstance(key_id, str) else None
        if key is None: errors.append(f"{p}: signer key not trusted")
        else:
            event_trust_revision = event.get("trust_root_revision")
            if type(event_trust_revision) is int and event_trust_revision < key["introduced_revision"]:
                errors.append(f"{p}: signing key was not introduced in this trust-root revision or earlier")
            if event.get("actor_principal_id") != key["principal_id"] or event.get("actor_role") != key["role"]:
                errors.append(f"{p}: actor identity/role does not match trusted key")
            if case not in key["allowed_case_ids"]: errors.append(f"{p}: key not authorized for case")
            if timestamp is not None:
                if timestamp < _time(key["valid_from"], p) or timestamp > _time(key["valid_until"], p):
                    errors.append(f"{p}: signing key outside validity interval")
                if key.get("revoked_at") is not None and timestamp >= _time(key["revoked_at"], p):
                    errors.append(f"{p}: signing key revoked at event time")
        stage = event.get("stage")
        if stage not in ALL_STAGES: errors.append(f"{p}: lifecycle stage unsupported")
        elif stage == "OWNER_ACCEPTED":
            if event.get("actor_role") != "OWNER": errors.append(f"{p}: owner acceptance requires owner key")
        elif event.get("actor_role") != "INDEPENDENT_AUDITOR":
            errors.append(f"{p}: Auditor stage requires Auditor key")
        verdict = event.get("verdict")
        if stage == "VERDICT_ISSUED":
            if verdict not in ("PASS","FAIL","BLOCKED"): errors.append(f"{p}: verdict value invalid")
        elif verdict is not None: errors.append(f"{p}: verdict only allowed on VERDICT_ISSUED")
        try:
            signed = canonical_json_bytes({k:v for k,v in event.items() if k != "signature"})
            verified = key is not None and _verify_ed25519(key["public_key_b64"], event.get("signature",""), signed)
        except (TrustValidationError, TypeError, ValueError): verified = False
        if not verified: errors.append(f"{p}: Ed25519 signature verification failed")
        if isinstance(case, str): by_case.setdefault(case, []).append(event)
    case_stages, heads, owner_count = {}, {}, 0
    for case, chain in by_case.items():
        prev, seq, stage_index, owner_seen, verdict, stages = GENESIS_HASH, 1, 0, False, None, []
        for i, event in enumerate(chain):
            p = f"{case} event[{i}]"
            if event.get("sequence") != seq: errors.append(f"{p}: sequence gap/replay")
            if event.get("previous_event_hash") != prev: errors.append(f"{p}: previous hash mismatch/fork")
            stage = event.get("stage")
            if stage == "OWNER_ACCEPTED":
                if owner_seen or stage_index != len(AUDITOR_STAGES) or verdict != "PASS":
                    errors.append(f"{p}: owner acceptance duplicate or before independently accepted PASS")
                owner_seen = True; owner_count += 1
            else:
                if owner_seen: errors.append(f"{p}: Auditor event follows owner acceptance")
                if stage_index >= len(AUDITOR_STAGES) or stage != AUDITOR_STAGES[stage_index]:
                    errors.append(f"{p}: invalid/non-monotonic lifecycle transition")
                else: stage_index += 1; stages.append(stage)
                if stage == "VERDICT_ISSUED": verdict = event.get("verdict")
                if stage == "INDEPENDENTLY_ACCEPTED" and verdict != "PASS":
                    errors.append(f"{p}: independent acceptance requires prior PASS")
            try: prev = event_hash(event)
            except TrustValidationError as exc: errors.append(f"{p}: event hash invalid: {exc}")
            seq += 1
        case_stages[case], heads[case] = stages, prev
    pinned_heads = trust_root["registry_heads"]
    for case, actual_head in heads.items():
        if pinned_heads.get(case) != actual_head:
            errors.append(f"case {case}: final event hash differs from externally pinned registry head (tail truncation or rollback)")
    for case in pinned_heads:
        if case not in heads:
            errors.append(f"case {case}: externally pinned registry head has no event chain (complete-chain deletion)")
    if errors: return empty_lifecycle(len(assigned), "REJECTED_FAIL_CLOSED", errors, len(events))
    counts = {key:0 for key in COUNTER_KEYS}
    mapping = dict(zip(AUDITOR_STAGES, COUNTER_KEYS))
    for stages in case_stages.values():
        for stage in stages: counts[mapping[stage]] += 1
    accepted_cases = sum("INDEPENDENTLY_ACCEPTED" in stages for stages in case_stages.values())
    status = ("VERIFIED_EXTERNAL_ATTESTATION" if assigned and accepted_cases == len(assigned)
              else "PARTIAL_EXTERNAL_ATTESTATION" if events else "CONFIGURED_NO_EVIDENCE")
    return {"cases_assigned_to_auditor_oracle_authority_count":len(assigned), **counts,
            "auditor_trust_model_status":status,"auditor_evidence_errors":[],
            "auditor_evidence_record_count":len(events),"owner_acceptance_count":owner_count,
            "case_chain_heads":heads}

def load_production_context(repo_root: Path):
    raw, pinned, registry_path = (os.environ.get("NCVES_AUDITOR_TRUST_ROOT_JSON"),
        os.environ.get("NCVES_AUDITOR_TRUST_ROOT_SHA256",""), os.environ.get("NCVES_AUDITOR_EVIDENCE_REGISTRY_PATH"))
    if not raw or not pinned: return None, [], {}, "UNAVAILABLE_FAIL_CLOSED", ["protected Auditor trust root is not provisioned"]
    try: root = load_trust_root(raw, pinned)
    except TrustValidationError as exc: return None, [], {}, "INVALID_TRUST_ROOT_FAIL_CLOSED", [str(exc)]
    if not registry_path: return root, [], {}, "REGISTRY_UNAVAILABLE_FAIL_CLOSED", ["separate Auditor registry path is not provisioned"]
    try:
        registry = Path(registry_path).resolve(strict=True); checkout = repo_root.resolve(strict=True)
        if not registry.is_dir() or registry == checkout or registry.is_relative_to(checkout):
            raise TrustValidationError("Auditor registry must be an existing directory outside Engineering checkout")
        events_file = (registry/"events.json").resolve(strict=True)
        if not events_file.is_relative_to(registry) or not events_file.is_file():
            raise TrustValidationError("registry events.json missing or outside registry")
        events = json.loads(events_file.read_text(encoding="utf-8"))
        if not isinstance(events, list): raise TrustValidationError("registry events.json must be an array")
        artifacts = {}
        if len(events) > 1500: raise TrustValidationError("Auditor registry exceeds the 1500-event bound")
        for event in events:
            if not isinstance(event, dict): raise TrustValidationError("Auditor registry contains a non-object event")
            digest, locator = event.get("evidence_sha256"), event.get("evidence_locator")
            if not isinstance(digest, str) or not HEX64.fullmatch(digest) or locator != f"artifacts/{digest}":
                raise TrustValidationError("registry evidence locator must be artifacts/<sha256>")
            path = (registry/"artifacts"/digest).resolve(strict=True)
            if not path.is_relative_to(registry) or not path.is_file(): raise TrustValidationError("evidence artifact missing/outside registry")
            artifacts[locator] = path.read_bytes()
        return root, events, artifacts, "CONFIGURED", []
    except (OSError, json.JSONDecodeError, TrustValidationError) as exc:
        return root, [], {}, "INVALID_REGISTRY_FAIL_CLOSED", [str(exc)]

def lifecycle_from_environment(tests, repo_root: Path, *, source_commit_sha, manifest_revision,
                               manifest_blob_sha, register_blob_sha):
    root, events, artifacts, status, load_errors = load_production_context(repo_root)
    if root is None:
        assigned = sum(x.get("independent_oracle_required") is True and x.get("oracle_author") == EXPECTED_ORACLE_AUTHOR for x in tests)
        return empty_lifecycle(assigned, status, load_errors)
    result = validate_auditor_events(tests, events, expected_source_commit_sha=source_commit_sha,
        expected_manifest_revision=manifest_revision, expected_manifest_blob_sha=manifest_blob_sha,
        expected_register_blob_sha=register_blob_sha, trust_root=root, artifact_bytes_by_locator=artifacts)
    if load_errors:
        result["auditor_evidence_errors"] = load_errors + result["auditor_evidence_errors"]
        result["auditor_trust_model_status"] = status
        for key in COUNTER_KEYS: result[key] = 0
        result["owner_acceptance_count"] = 0
    return result
