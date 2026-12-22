"""NCVES UITS: qualified identity, schema/semantic validation, SQLite and read-only pilot."""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from jsonschema import Draft202012Validator, FormatChecker, SchemaError

SCHEMA_PATH = Path(__file__).resolve().parent / "schemas" / "core.schema.json"
COLLECTION_FILES = {
    "authorities": ("source_authority_registry.json", "authorities"),
    "namespaces": ("namespace_catalogue.json", "namespaces"),
    "snapshots": ("source_snapshot_registry.json", "snapshots"),
    "native_identities": ("native_identity_registry.json", "records"),
    "uits_identities": ("uits_identity_registry.json", "records"),
    "mappings": ("identity_mapping_registry.json", "records"),
    "relationships": ("relationship_registry.json", "records"),
    "revision_bindings": ("revision_binding_registry.json", "records"),
}


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def native_identity_key(record: dict[str, str]) -> dict[str, str]:
    keys = ("source_authority_id", "repository", "namespace_id", "object_type", "scope", "native_id")
    result = {key: record[key] for key in keys}
    if any(not isinstance(value, str) or not value.strip() for value in result.values()):
        raise ValueError("all qualified native identity fields must be non-empty strings")
    return result


def native_identity_ref(record: dict[str, str]) -> str:
    return "native:sha256:" + sha256(canonical_bytes(native_identity_key(record)))


def _schema() -> dict[str, Any]:
    with SCHEMA_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def validate_schema_meta() -> list[str]:
    try:
        Draft202012Validator.check_schema(_schema())
    except SchemaError as exc:
        return [f"SCHEMA_META_INVALID:{exc.message}"]
    return []


def load_registry_directory(root: str | Path) -> dict[str, Any]:
    base = Path(root).resolve()
    records: dict[str, Any] = {}
    for collection, (filename, key) in COLLECTION_FILES.items():
        path = (base / filename).resolve()
        if path.parent != base:
            raise ValueError(f"registry path escapes input root: {filename}")
        with path.open("r", encoding="utf-8") as handle:
            records[collection] = json.load(handle)[key]
    events: list[dict[str, Any]] = []
    event_path = (base / "event_log.jsonl").resolve()
    if event_path.parent != base:
        raise ValueError("event log path escapes input root")
    with event_path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if line.strip():
                item = json.loads(line)
                if not isinstance(item, dict):
                    raise ValueError(f"event_log.jsonl:{line_no}: event must be an object")
                events.append(item)
    return {
        "schema_version": "0.1.0",
        "registry_id": "NAGAPLAS-NCVES-CORE-REGISTRY-001",
        "revision": "0.1.0",
        "status": "READ_ONLY_INPUT",
        "records": {**records, "events": events},
    }


def _binding_matches(binding: dict[str, Any], snapshots: list[dict[str, Any]]) -> bool:
    for snapshot in snapshots:
        if (binding.get("repository"), binding.get("ref"), binding.get("commit_sha")) != (
            snapshot.get("repository"), snapshot.get("ref"), snapshot.get("commit_sha")
        ):
            continue
        if any((o.get("path"), o.get("blob_sha")) == (binding.get("path"), binding.get("blob_sha")) for o in snapshot.get("objects", [])):
            return True
    return False


def validate_bundle(bundle: dict[str, Any]) -> list[str]:
    errors = validate_schema_meta()
    if errors:
        return errors
    schema = _schema()
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = [f"SCHEMA:{'/'.join(map(str, e.absolute_path))}:{e.message}" for e in validator.iter_errors(bundle)]
    if errors:
        return sorted(errors)
    r = bundle["records"]
    def unique(collection: str, field: str, code: str) -> dict[str, dict[str, Any]]:
        items = r[collection]
        index = {x[field]: x for x in items}
        if len(index) != len(items): errors.append(code)
        return index
    authorities = unique("authorities", "authority_id", "DUPLICATE_AUTHORITY_ID")
    namespaces = unique("namespaces", "namespace_id", "DUPLICATE_NAMESPACE_ID")
    snapshots = unique("snapshots", "snapshot_key", "DUPLICATE_SNAPSHOT_KEY")
    native = unique("native_identities", "native_identity_ref", "DUPLICATE_NATIVE_IDENTITY_REF")
    uits = unique("uits_identities", "uits_id", "DUPLICATE_UITS_ID")
    unique("mappings", "mapping_id", "DUPLICATE_MAPPING_ID")
    unique("relationships", "relationship_id", "DUPLICATE_RELATIONSHIP_ID")
    binding_ids = unique("revision_bindings", "binding_id", "DUPLICATE_REVISION_BINDING_ID")

    qualified: set[tuple[str, ...]] = set()
    for item in r["native_identities"]:
        authority, namespace = authorities.get(item["source_authority_id"]), namespaces.get(item["namespace_id"])
        if authority is None: errors.append(f"DANGLING_AUTHORITY:{item['native_identity_ref']}")
        elif authority["repository"] and authority["repository"] != item["repository"]:
            errors.append(f"AUTHORITY_REPOSITORY_MISMATCH:{item['native_identity_ref']}")
        if namespace is None: errors.append(f"DANGLING_NAMESPACE:{item['native_identity_ref']}")
        elif namespace["object_type"] != item["object_type"]:
            errors.append(f"NAMESPACE_OBJECT_TYPE_MISMATCH:{item['native_identity_ref']}")
        if item["native_identity_ref"] != native_identity_ref(item):
            errors.append(f"NATIVE_IDENTITY_DIGEST_MISMATCH:{item['native_identity_ref']}")
        key = tuple(native_identity_key(item).values())
        if key in qualified: errors.append(f"DUPLICATE_QUALIFIED_NATIVE_IDENTITY:{item['native_identity_ref']}")
        qualified.add(key)
        if not _binding_matches(item["source_binding"], r["snapshots"]):
            errors.append(f"SOURCE_BINDING_NOT_IN_SNAPSHOT:{item['native_identity_ref']}")

    for item in r["mappings"]:
        if item["native_identity_ref"] not in native: errors.append(f"MAPPING_DANGLING_NATIVE:{item['mapping_id']}")
        candidate = item["candidate_uits_identity"]
        if candidate is not None and candidate not in uits: errors.append(f"MAPPING_DANGLING_UITS:{item['mapping_id']}")
        if any(not _binding_matches(b, r["snapshots"]) for b in item["source_bindings"]):
            errors.append(f"MAPPING_UNBOUND_SOURCE:{item['mapping_id']}")
        if item["mapping_status"] == "VERIFIED_MATCH" and (candidate is None or not item["review"].get("independent_review_ref")):
            errors.append(f"VERIFIED_MATCH_WITHOUT_INDEPENDENT_REVIEW:{item['mapping_id']}")
        if item["mapping_status"] != "VERIFIED_MATCH" and item["review"].get("auto_promoted") is True:
            errors.append(f"FORBIDDEN_AUTO_PROMOTION:{item['mapping_id']}")

    known_refs = set(native) | {"uits:" + key for key in uits}
    for item in r["relationships"]:
        if item["source_ref"] not in known_refs: errors.append(f"RELATIONSHIP_DANGLING_SOURCE:{item['relationship_id']}")
        if item["target_ref"] not in known_refs: errors.append(f"RELATIONSHIP_DANGLING_TARGET:{item['relationship_id']}")
        if not _binding_matches(item["source_binding"], r["snapshots"]):
            errors.append(f"RELATIONSHIP_UNBOUND_SOURCE:{item['relationship_id']}")
    for item in r["revision_bindings"]:
        if item["identity_ref"] not in known_refs: errors.append(f"REVISION_BINDING_DANGLING_IDENTITY:{item['binding_id']}")
        if item["supersedes_binding_id"] and item["supersedes_binding_id"] not in binding_ids:
            errors.append(f"REVISION_BINDING_DANGLING_PREDECESSOR:{item['binding_id']}")
        if not _binding_matches(item["source_binding"], r["snapshots"]):
            errors.append(f"REVISION_BINDING_UNBOUND_SOURCE:{item['binding_id']}")

    previous = None
    event_ids: set[str] = set()
    for sequence, event in enumerate(r["events"], 1):
        if event["sequence"] != sequence: errors.append(f"EVENT_SEQUENCE_GAP:{event['event_id']}")
        if event["event_id"] in event_ids: errors.append(f"DUPLICATE_EVENT_ID:{event['event_id']}")
        event_ids.add(event["event_id"])
        if event["previous_event_hash"] != previous: errors.append(f"EVENT_CHAIN_PREDECESSOR_MISMATCH:{event['event_id']}")
        body = {k: v for k, v in event.items() if k != "event_hash"}
        if event["event_hash"] != sha256(canonical_bytes(body)): errors.append(f"EVENT_HASH_MISMATCH:{event['event_id']}")
        previous = event["event_hash"]
    return sorted(set(errors))


def validate_schema_package(root: str | Path) -> list[str]:
    """Meta-validate every schema embedded in the Documents registry schema bundle."""
    path = Path(root).resolve() / "registry_schemas.json"
    if not path.is_file():
        return ["SCHEMA_PACKAGE_MISSING:registry_schemas.json"]
    try:
        package = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"SCHEMA_PACKAGE_INVALID_JSON:{type(exc).__name__}:{exc}"]
    if not isinstance(package, dict) or package.get("schema_version") != "0.1.0" or package.get("draft") != "2020-12" or not isinstance(package.get("schemas"), dict):
        return ["SCHEMA_PACKAGE_INVALID_SHAPE"]
    errors: list[str] = []
    ids: set[str] = set()
    for name, schema in sorted(package["schemas"].items()):
        if not isinstance(schema, dict):
            errors.append(f"SCHEMA_PACKAGE_ENTRY_NOT_OBJECT:{name}")
            continue
        try:
            Draft202012Validator.check_schema(schema)
        except SchemaError as exc:
            errors.append(f"SCHEMA_PACKAGE_META_INVALID:{name}:{exc.message}")
            continue
        schema_id = schema.get("$id")
        if not isinstance(schema_id, str) or not schema_id:
            errors.append(f"SCHEMA_PACKAGE_ID_MISSING:{name}")
        elif schema_id in ids:
            errors.append(f"SCHEMA_PACKAGE_DUPLICATE_ID:{schema_id}")
        else:
            ids.add(schema_id)
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            errors.append(f"SCHEMA_PACKAGE_DRAFT_MISMATCH:{name}")
    return sorted(set(errors))


def validate_registry_package(root: str | Path) -> list[str]:
    """Reconcile the package manifest, INDEX, Git blob SHA index and actual bytes."""
    base = Path(root).resolve()
    errors: list[str] = []
    try:
        manifest = json.loads((base / "registry_manifest.json").read_text(encoding="utf-8"))
        index = json.loads((base / "INDEX.json").read_text(encoding="utf-8"))
        sha_index = json.loads((base / "GIT_BLOB_SHA_INDEX.json").read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"PACKAGE_CONTROL_FILE_INVALID:{type(exc).__name__}:{exc}"]
    if manifest.get("artifact_id") != "NAGAPLAS-NCVES-CORE-REGISTRY-001" or manifest.get("revision") != "0.1.0":
        errors.append("PACKAGE_MANIFEST_ID_OR_REVISION_MISMATCH")
    if manifest.get("production_allocation_enabled") is not False:
        errors.append("PRODUCTION_ALLOCATION_MUST_REMAIN_DISABLED")
    if manifest.get("source_writeback_enabled") is not False or manifest.get("runtime_consumption_enabled") is not False:
        errors.append("SOURCE_WRITEBACK_OR_RUNTIME_MUST_REMAIN_DISABLED")
    if manifest.get("read_only_pilot_enabled") is not True:
        errors.append("READ_ONLY_PILOT_NOT_AUTHORIZED_IN_MANIFEST")
    actual = {p.name for p in base.iterdir() if p.is_file()}
    index_paths = [Path(item["path"]).name for item in index.get("files", [])]
    if len(index_paths) != len(set(index_paths)):
        errors.append("INDEX_DUPLICATE_PATH")
    if set(index_paths) != actual - {"INDEX.json"}:
        errors.append("INDEX_MEMBERSHIP_MISMATCH")
    sha_paths = [Path(path).name for path in sha_index.get("files", {})]
    if len(sha_paths) != len(set(sha_paths)):
        errors.append("SHA_INDEX_DUPLICATE_PATH")
    if set(sha_paths) != actual - {"GIT_BLOB_SHA_INDEX.json"}:
        errors.append("SHA_INDEX_MEMBERSHIP_MISMATCH")
    for path, expected in sha_index.get("files", {}).items():
        name = Path(path).name
        file_path = base / name
        if not file_path.is_file():
            errors.append(f"SHA_INDEX_FILE_MISSING:{name}")
            continue
        data = file_path.read_bytes()
        actual_blob = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\\0" + data).hexdigest()
        if actual_blob != expected:
            errors.append(f"GIT_BLOB_SHA_MISMATCH:{name}:{expected}:{actual_blob}")
    return sorted(set(errors))


def validate_registry_directory(root: str | Path) -> tuple[dict[str, Any], list[str]]:
    bundle = load_registry_directory(root)
    errors = validate_registry_package(root) + validate_schema_package(root) + validate_bundle(bundle)
    return bundle, sorted(set(errors))


def _tree_sha256(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        if path.is_symlink(): raise ValueError(f"symlink in input: {path}")
        digest.update(path.relative_to(root).as_posix().encode("utf-8") + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


def run_read_only_pilot(input_dir: str | Path, output_file: str | Path) -> dict[str, Any]:
    source, output = Path(input_dir).resolve(), Path(output_file).resolve()
    if not source.is_dir(): raise FileNotFoundError(source)
    if output == source or source in output.parents:
        raise ValueError("pilot output must be outside source registry")
    before = _tree_sha256(source)
    bundle, errors = validate_registry_directory(source)
    counts = {key: len(value) for key, value in bundle["records"].items()}
    after = _tree_sha256(source)
    report = {
        "report_id": "NCVES-UITS-READONLY-PILOT-001",
        "status": "PASS" if not errors and before == after else "FAIL_CLOSED",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "input_tree_sha256_before": before, "input_tree_sha256_after": after,
        "input_unchanged": before == after, "record_counts": counts,
        "production_id_allocation": "DISABLED", "source_writeback": "PROHIBITED",
        "database_mutation": "NOT_PERFORMED", "mapping_decisions": "NOT_PERFORMED",
        "validation_errors": errors if before == after else errors + ["READ_ONLY_INPUT_CHANGED_DURING_PILOT"],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return report


class AllocationDisabled(RuntimeError):
    pass


class UITSStore:
    """SQLite persistence; immutable records and hash-chained append-only events."""
    def __init__(self, path: str | Path, *, owner_approval_verifier: Callable[[str], bool] | None = None):
        self.path, self.owner_approval_verifier = str(path), owner_approval_verifier
        if self.path != ":memory:": Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA busy_timeout=10000")
        if self.path != ":memory:":
            self.db.execute("PRAGMA journal_mode=WAL")
            self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS sequences(namespace TEXT PRIMARY KEY,next_value INTEGER NOT NULL CHECK(next_value>0));
        CREATE TABLE IF NOT EXISTS native_identities(native_ref TEXT PRIMARY KEY,key_sha256 TEXT UNIQUE NOT NULL,key_json TEXT NOT NULL,binding_json TEXT NOT NULL);
        CREATE TRIGGER IF NOT EXISTS native_immutable_u BEFORE UPDATE ON native_identities BEGIN SELECT RAISE(ABORT,'immutable native identity'); END;
        CREATE TRIGGER IF NOT EXISTS native_immutable_d BEFORE DELETE ON native_identities BEGIN SELECT RAISE(ABORT,'immutable native identity'); END;
        CREATE TABLE IF NOT EXISTS uits_identities(uits_id TEXT PRIMARY KEY,namespace TEXT NOT NULL,key_sha256 TEXT UNIQUE NOT NULL,created_at TEXT NOT NULL,status TEXT NOT NULL,allocation_mode TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS mappings(mapping_id TEXT PRIMARY KEY,native_ref TEXT NOT NULL REFERENCES native_identities(native_ref),uits_id TEXT REFERENCES uits_identities(uits_id),record_json TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS relationships(relationship_id TEXT PRIMARY KEY,source_ref TEXT NOT NULL,target_ref TEXT NOT NULL,record_json TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS revision_bindings(binding_id TEXT PRIMARY KEY,identity_ref TEXT NOT NULL,record_json TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS events(sequence INTEGER PRIMARY KEY AUTOINCREMENT,event_id TEXT UNIQUE NOT NULL,event_hash TEXT UNIQUE NOT NULL,event_json TEXT NOT NULL);
        CREATE TRIGGER IF NOT EXISTS events_immutable_u BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'append-only event log'); END;
        CREATE TRIGGER IF NOT EXISTS events_immutable_d BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'append-only event log'); END;
        CREATE TRIGGER IF NOT EXISTS identities_immutable_u BEFORE UPDATE ON uits_identities BEGIN SELECT RAISE(ABORT,'immutable UITS identity'); END;
        CREATE TRIGGER IF NOT EXISTS identities_immutable_d BEFORE DELETE ON uits_identities BEGIN SELECT RAISE(ABORT,'immutable UITS identity'); END;
        CREATE TRIGGER IF NOT EXISTS mappings_immutable_u BEFORE UPDATE ON mappings BEGIN SELECT RAISE(ABORT,'append-only mapping'); END;
        CREATE TRIGGER IF NOT EXISTS mappings_immutable_d BEFORE DELETE ON mappings BEGIN SELECT RAISE(ABORT,'append-only mapping'); END;
        CREATE TRIGGER IF NOT EXISTS rels_immutable_u BEFORE UPDATE ON relationships BEGIN SELECT RAISE(ABORT,'append-only relationship'); END;
        CREATE TRIGGER IF NOT EXISTS rels_immutable_d BEFORE DELETE ON relationships BEGIN SELECT RAISE(ABORT,'append-only relationship'); END;
        CREATE TRIGGER IF NOT EXISTS bindings_immutable_u BEFORE UPDATE ON revision_bindings BEGIN SELECT RAISE(ABORT,'append-only revision binding'); END;
        CREATE TRIGGER IF NOT EXISTS bindings_immutable_d BEFORE DELETE ON revision_bindings BEGIN SELECT RAISE(ABORT,'append-only revision binding'); END;
        """)
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 1): raise RuntimeError(f"unsupported UITS DB schema version {version}")
        self.db.execute("PRAGMA user_version=1")

    def close(self): self.db.close()

    def __enter__(self): return self

    def __exit__(self, *_): self.close()

    def register_native(self, record: dict[str, Any]) -> str:
        key = native_identity_key(record)
        ref = native_identity_ref(record)
        binding = record["source_binding"]
        required = {"repository","ref","commit_sha","path","blob_sha"}
        if set(binding) != required: raise ValueError("invalid source binding fields")
        key_json, binding_json = canonical_bytes(key).decode(), canonical_bytes(binding).decode()
        self.db.execute("INSERT OR IGNORE INTO native_identities VALUES(?,?,?,?)",(ref,sha256(canonical_bytes(key)),key_json,binding_json))
        row = self.db.execute("SELECT key_json,binding_json FROM native_identities WHERE native_ref=?",(ref,)).fetchone()
        if row["key_json"] != key_json or row["binding_json"] != binding_json:
            raise ValueError("identity key collision or source revision changed; append a revision binding")
        return ref

    def append_event(self, event_type: str, target_ref: str, after_state: dict[str, Any], reason: str,
                     actor: str="ncves-uits", actor_role: str="SYSTEM") -> dict[str, Any]:
        row = self.db.execute("SELECT sequence,event_hash FROM events ORDER BY sequence DESC LIMIT 1").fetchone()
        sequence = int(row["sequence"])+1 if row else 1
        previous = row["event_hash"] if row else None
        body = {"event_id":f"UITS-EVT-{sequence:08d}","sequence":sequence,"event_type":event_type,
                "target_ref":target_ref,"actor":actor,"actor_role":actor_role,
                "timestamp":datetime.now(timezone.utc).isoformat(),"previous_event_hash":previous,
                "after_state":after_state,"reason":reason}
        event = {**body,"event_hash":sha256(canonical_bytes(body))}
        self.db.execute("INSERT INTO events(event_id,event_hash,event_json) VALUES(?,?,?)",
                        (event["event_id"],event["event_hash"],canonical_bytes(event).decode()))
        return event

    def allocate(self, record: dict[str, Any], *, namespace: str="TEST", enabled: bool=False,
                 production_enabled: bool=False, owner_approval_ref: str|None=None) -> str:
        namespace = namespace.upper()
        if not re.fullmatch(r"[A-Z][A-Z0-9-]{0,15}",namespace): raise ValueError("invalid namespace")
        if not enabled: raise AllocationDisabled("allocator disabled by default")
        key = native_identity_key(record)
        ref = native_identity_ref(record)
        if self.db.execute("SELECT 1 FROM native_identities WHERE native_ref=?",(ref,)).fetchone() is None:
            raise ValueError("register native identity before allocating UITS identity")
        mode = "TEST"
        if namespace == "PROD":
            if not production_enabled or not owner_approval_ref or self.owner_approval_verifier is None:
                raise AllocationDisabled("production allocation requires trusted owner-decision verifier")
            if self.owner_approval_verifier(owner_approval_ref) is not True:
                raise AllocationDisabled("owner approval verification failed")
            mode = "PRODUCTION"
        elif production_enabled:
            raise ValueError("production gate only applies to PROD namespace")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            existing = self.db.execute("SELECT uits_id FROM uits_identities WHERE key_sha256=?",(sha256(canonical_bytes(key)),)).fetchone()
            if existing:
                self.db.execute("COMMIT"); return existing["uits_id"]
            seq = self.db.execute("SELECT next_value FROM sequences WHERE namespace=?",(namespace,)).fetchone()
            n = int(seq["next_value"]) if seq else 1
            uits_id = f"UITS-{namespace}-{n:08d}"
            self.db.execute("INSERT INTO sequences VALUES(?,?) ON CONFLICT(namespace) DO UPDATE SET next_value=excluded.next_value",(namespace,n+1))
            self.db.execute("INSERT INTO uits_identities VALUES(?,?,?,?,?,?)",(uits_id,namespace,sha256(canonical_bytes(key)),datetime.now(timezone.utc).isoformat(),"ACTIVE",mode))
            self.append_event("UITS_IDENTITY_ALLOCATED","uits:"+uits_id,{"uits_id":uits_id,"identity_key_sha256":sha256(canonical_bytes(key))},"atomic qualified identity allocation")
            self.db.execute("COMMIT")
            return uits_id
        except Exception:
            self.db.execute("ROLLBACK"); raise

    def append_mapping(self, record: dict[str, Any]) -> None:
        if self.db.execute("SELECT 1 FROM native_identities WHERE native_ref=?",(record["native_identity_ref"],)).fetchone() is None:
            raise ValueError("mapping native identity missing")
        target=record["candidate_uits_identity"]
        if target is not None and self.db.execute("SELECT 1 FROM uits_identities WHERE uits_id=?",(target,)).fetchone() is None:
            raise ValueError("mapping UITS identity missing")
        self.db.execute("INSERT INTO mappings VALUES(?,?,?,?)",(record["mapping_id"],record["native_identity_ref"],target,canonical_bytes(record).decode()))

    def append_relationship(self, record: dict[str, Any]) -> None:
        known = {row[0] for row in self.db.execute("SELECT native_ref FROM native_identities")}
        known.update("uits:" + row[0] for row in self.db.execute("SELECT uits_id FROM uits_identities"))
        if record["source_ref"] not in known or record["target_ref"] not in known:
            raise ValueError("relationship endpoint is not registered")
        self.db.execute("INSERT INTO relationships VALUES(?,?,?,?)",(record["relationship_id"],record["source_ref"],record["target_ref"],canonical_bytes(record).decode()))

    def append_revision_binding(self, record: dict[str, Any]) -> None:
        known = {row[0] for row in self.db.execute("SELECT native_ref FROM native_identities")}
        known.update("uits:" + row[0] for row in self.db.execute("SELECT uits_id FROM uits_identities"))
        if record["identity_ref"] not in known:
            raise ValueError("revision binding identity is not registered")
        self.db.execute("INSERT INTO revision_bindings VALUES(?,?,?)",(record["binding_id"],record["identity_ref"],canonical_bytes(record).decode()))

    def verify_events(self) -> list[str]:
        errors=[]; previous=None
        for seq,row in enumerate(self.db.execute("SELECT * FROM events ORDER BY sequence"),1):
            event=json.loads(row["event_json"])
            if event["sequence"]!=seq: errors.append("EVENT_SEQUENCE_GAP:"+event["event_id"])
            if event["previous_event_hash"]!=previous: errors.append("EVENT_PREDECESSOR_MISMATCH:"+event["event_id"])
            body={k:v for k,v in event.items() if k!="event_hash"}
            if sha256(canonical_bytes(body))!=event["event_hash"]: errors.append("EVENT_HASH_MISMATCH:"+event["event_id"])
            previous=event["event_hash"]
        return errors

    def counts(self) -> dict[str,int]:
        return {name:int(self.db.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]) for name in
                ("native_identities","uits_identities","mappings","relationships","revision_bindings","events")}
