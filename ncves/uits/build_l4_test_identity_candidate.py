"""Build a TEST-namespace UITS identity candidate for all 250 frozen NCVES Level-4 cases.

This never writes to the source register or production registry. The generated
package is a review candidate; native NCVES test IDs remain authoritative.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from .core import UITSStore, native_identity_ref, validate_bundle

REPOSITORY = "2nw8m4zf5y-jpg/NAGAPLAS-EAX"
SOURCE_REF = "engineering/ncves-audit020-adv01-owner-binding-20261222"
SOURCE_COMMIT = "258a0b8ea8c6cfb9c4f381e1fe8011033c60e011"
REGISTER_PATH = "ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
REGISTER_BLOB_SHA = "d741c5604ab8c32c03fa821eda8a22b6624bafe9"
REGISTER_SCOPE = "NCVES-LEVEL4-MASTER-TEST-REGISTER-v0.3.2"


def _git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return result.stdout.strip()


def _git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def _verified_register(root: Path) -> tuple[dict[str, Any], bytes]:
    path = root / REGISTER_PATH
    raw = path.read_bytes()
    if _git_blob_sha(raw) != REGISTER_BLOB_SHA:
        raise ValueError("working-tree register bytes do not match frozen v0.3.2 blob")
    source_blob = _git(root, "rev-parse", f"{SOURCE_COMMIT}:{REGISTER_PATH}")
    if source_blob != REGISTER_BLOB_SHA:
        raise ValueError("pinned source commit does not contain the expected frozen register blob")
    register = json.loads(raw)
    if register.get("register_id") != "NCVES_REV03_MASTER_TEST_REGISTER":
        raise ValueError("unexpected register identity")
    if register.get("revision") != "0.3.2" or register.get("freeze", {}).get("state") != "FROZEN":
        raise ValueError("the expected frozen register revision is not present")
    tests = register.get("tests")
    if not isinstance(tests, list) or len(tests) != 250:
        raise ValueError(f"expected exactly 250 frozen test records, got {len(tests) if isinstance(tests, list) else 'invalid'}")
    ids = [item.get("test_id") for item in tests if isinstance(item, dict)]
    if len(ids) != 250 or len(set(ids)) != 250 or any(not isinstance(x, str) or not x.startswith("NCVES-RM-") for x in ids):
        raise ValueError("frozen test IDs are missing, duplicated or outside the NCVES-RM namespace")
    return register, raw


def build_candidate(root: Path, output: Path) -> dict[str, Any]:
    register, register_bytes = _verified_register(root)
    tests = sorted(register["tests"], key=lambda item: item["test_id"])
    binding = {
        "repository": REPOSITORY,
        "ref": SOURCE_REF,
        "commit_sha": SOURCE_COMMIT,
        "path": REGISTER_PATH,
        "blob_sha": REGISTER_BLOB_SHA,
    }
    authority = {
        "authority_id": "AUTH-NAGAPLAS-EAX",
        "repository": REPOSITORY,
        "role": "NCVES engineering source",
        "write_policy": "UITS code proposal only",
    }
    namespace = {
        "namespace_id": "ncves-rm-test",
        "object_type": "TEST_CASE",
        "native_id_pattern": "^NCVES-RM-[A-Z0-9-]+$",
        "authority": "Frozen Master Test Register v0.3.2",
        "authority_class": "NORMATIVE_READ_ONLY",
    }
    snapshot = {
        "snapshot_key": "SNAP-NCVES-L4-250-258a0b8",
        "repository": REPOSITORY,
        "ref": SOURCE_REF,
        "commit_sha": SOURCE_COMMIT,
        "objects": [{"path": REGISTER_PATH, "blob_sha": REGISTER_BLOB_SHA}],
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ncves-uits-l4-250-") as directory:
        database = Path(directory) / "uits-test.sqlite"
        validation_context = {"authorities": [authority], "namespaces": [namespace], "snapshots": [snapshot]}
        with UITSStore(database, validation_context=validation_context) as store:
            with store.atomic_batch():
                for index, item in enumerate(tests, start=1):
                    native = {
                        "source_authority_id": authority["authority_id"],
                        "repository": REPOSITORY,
                        "namespace_id": namespace["namespace_id"],
                        "object_type": namespace["object_type"],
                        "scope": REGISTER_SCOPE,
                        "native_id": item["test_id"],
                        "source_binding": binding,
                    }
                    native_ref = store.register_native(native)
                    store.append_event(
                        "NATIVE_IDENTITY_REGISTERED",
                        "native:" + native_ref,
                        {"native_id": item["test_id"], "source_blob_sha": REGISTER_BLOB_SHA},
                        "register exact frozen native NCVES test identity",
                    )
                    uits_id = store.allocate(native, namespace="TEST", enabled=True)
                    if store.allocate(native, namespace="TEST", enabled=True) != uits_id:
                        raise AssertionError(f"non-idempotent allocation for {item['test_id']}")
                    mapping = {
                        "mapping_id": f"MAP-NCVES-L4-CASE-{index:04d}",
                        "native_identity_ref": native_ref,
                        "mapping_status": "NOT_REVIEWED",
                        "candidate_uits_identity": uits_id,
                        "source_bindings": [binding],
                        "evidence_refs": [
                            "NCVES-AUDIT-020:024780163cd66f21495c23ddca58a96624d51de3",
                            "NCVES-REPORT-023:89e3bfdef9beb19bc9af1cb3a06dfbb79188b3a9",
                            "NCVES-REPORT-023-ADDENDUM-004:d5be22ce5b99ae357538bd2b9384ffdc7cc5fea6",
                        ],
                        "common_mode_dependencies": [
                            "shared frozen-register source bytes",
                            "Engineering-authored identity candidate generator",
                            "same UITS TEST allocator implementation",
                        ],
                        "review": {
                            "schema_version": "0.1.0",
                            "status": "PENDING_INDEPENDENT_REVIEW",
                            "review_id": None,
                            "reviewer_identity": None,
                            "verdict": None,
                            "target_native_identity_ref": native_ref,
                            "target_identity_key_sha256": native_ref.split(":")[-1],
                            "target_source_binding": binding,
                            "review_source_binding": None,
                            "evidence_sha256": None,
                            "report_blob_sha": None,
                            "decision_scope": "NATIVE_IDENTITY_EQUIVALENCE",
                            "trust_binding_ref": None,
                            "auto_promoted": False,
                        },
                    }
                    store.append_mapping(mapping)
                    store.append_event(
                        "IDENTITY_MAPPING_PROPOSED",
                        "native:" + native_ref,
                        {"mapping_id": mapping["mapping_id"], "candidate_uits_identity": uits_id, "mapping_status": "NOT_REVIEWED"},
                        "append non-authoritative TEST namespace mapping candidate",
                    )
                    relationship = {
                        "relationship_id": f"REL-NCVES-L4-CASE-{index:04d}",
                        "type": "ALIASES_CANDIDATE",
                        "source_ref": native_ref,
                        "target_ref": "uits:" + uits_id,
                        "authority_class": "UITS_MAPPING_OWNED",
                        "source_binding": binding,
                        "review_status": "PENDING",
                    }
                    store.append_relationship(relationship)
                    store.append_event(
                        "RELATIONSHIP_PROPOSED",
                        "native:" + native_ref,
                        {"relationship_id": relationship["relationship_id"], "target_ref": relationship["target_ref"]},
                        "append non-authoritative identity relationship candidate",
                    )
    
            native_records = []
            for row in store.db.execute("SELECT native_ref,key_json,binding_json FROM native_identities ORDER BY key_json"):
                record = json.loads(row["key_json"])
                record["native_identity_ref"] = row["native_ref"]
                record["source_binding"] = json.loads(row["binding_json"])
                native_records.append(record)
            uits_records = [
                dict(row) for row in store.db.execute(
                    "SELECT uits_id,namespace,key_sha256 AS identity_key_sha256,created_at,status,allocation_mode "
                    "FROM uits_identities ORDER BY uits_id"
                )
            ]
            mappings = [
                json.loads(row["record_json"])
                for row in store.db.execute("SELECT record_json FROM mappings ORDER BY mapping_id")
            ]
            relationships = [
                json.loads(row["record_json"])
                for row in store.db.execute("SELECT record_json FROM relationships ORDER BY relationship_id")
            ]
            events = [
                json.loads(row["event_json"])
                for row in store.db.execute("SELECT event_json FROM events ORDER BY sequence")
            ]

    bundle = {
        "schema_version": "0.1.0",
        "registry_id": "NAGAPLAS-NCVES-CORE-REGISTRY-001",
        "revision": "0.1.0-test-candidate",
        "status": "TEST_NAMESPACE_ONLY_CANDIDATE_NOT_ACTIVE",
        "records": {
            "authorities": [authority],
            "namespaces": [namespace],
            "snapshots": [snapshot],
            "native_identities": native_records,
            "uits_identities": uits_records,
            "mappings": mappings,
            "relationships": relationships,
            "revision_bindings": [],
            "events": events,
        },
    }
    errors = validate_bundle(bundle)
    if errors:
        raise ValueError("generated UITS candidate failed schema/semantic validation: " + "; ".join(errors))
    records = bundle["records"]
    expected = {
        "native_identities": 250,
        "uits_identities": 250,
        "mappings": 250,
        "relationships": 250,
        "events": 1000,
    }
    actual = {key: len(records[key]) for key in expected}
    if actual != expected:
        raise AssertionError(f"candidate cardinality mismatch: {actual}")
    if any(item["allocation_mode"] != "TEST" or not item["uits_id"].startswith("UITS-TEST-") for item in records["uits_identities"]):
        raise AssertionError("non-TEST or production identity appeared in candidate")
    if any(item["mapping_status"] != "NOT_REVIEWED" or item["review"]["auto_promoted"] for item in mappings):
        raise AssertionError("mapping was promoted without independent review")
    if (root / REGISTER_PATH).read_bytes() != register_bytes:
        raise AssertionError("frozen register bytes changed during identity candidate generation")

    payload = (json.dumps(bundle, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    output.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    output.with_suffix(output.suffix + ".sha256").write_text(f"{digest}  {output.name}\n", encoding="utf-8")
    return {
        "status": "PASS",
        "mode": "TEST_NAMESPACE_ONLY",
        "production_allocation": "DISABLED",
        "source_writeback": "PROHIBITED",
        "runtime_activation": "NOT_AUTHORIZED",
        "frozen_register_mutated": False,
        "case_count": 250,
        "unique_native_ids": len({item["native_id"] for item in native_records}),
        "unique_uits_test_ids": len({item["uits_id"] for item in uits_records}),
        "mapping_count": len(mappings),
        "relationship_count": len(relationships),
        "event_count": len(events),
        "all_mappings_pending_independent_review": True,
        "artifact_sha256": digest,
        "output": str(output),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    summary = build_candidate(Path.cwd(), args.output)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
