"""Read-only, schema-checked references into the immutable EAX conversation archive."""
from __future__ import annotations
import json
import urllib.parse
from jsonschema import Draft202012Validator, FormatChecker


class EAXArchiveAdapter:
    SCHEMA_PATH="conversation-archive/protocol/conversation-record.schema.json"

    def __init__(self,source_adapter,*,branch="conversation-archive/bootstrap"):
        self.source=source_adapter
        self.branch=branch

    def verify_binding(self,binding: dict) -> dict:
        try:
            if binding.get("repository")!=self.source.repository or binding.get("branch")!=self.branch:
                return {"status":"NOT_VERIFIED","reason":"EAX_REPOSITORY_OR_BRANCH_MISMATCH"}
            if binding.get("schema_path")!=self.SCHEMA_PATH:
                return {"status":"NOT_VERIFIED","reason":"EAX_SCHEMA_PATH_NOT_CANONICAL"}
            if not binding.get("path","").startswith("conversation-archive/messages/") or binding.get("record_id") not in binding.get("path",""):
                return {"status":"NOT_VERIFIED","reason":"EAX_RECORD_PATH_NOT_CANONICAL"}
            branch_ref=urllib.parse.quote(self.branch,safe="/")
            ref=self.source._get_json(f"/repos/{self.source.repository}/git/ref/heads/{branch_ref}")
            head_sha=ref["object"]["sha"]
            record=self.source.read_source(binding["path"],head_sha)
            if record["blob_sha"]!=binding["blob_sha"]:
                return {"status":"NOT_VERIFIED","reason":"EAX_RECORD_BLOB_MISMATCH"}
            schema_file=self.source.read_source(binding["schema_path"],head_sha)
            if schema_file["blob_sha"]!=binding["schema_blob_sha"]:
                return {"status":"NOT_VERIFIED","reason":"EAX_SCHEMA_BLOB_MISMATCH"}
            record_json=json.loads(record["content_bytes"].decode("utf-8"))
            schema=json.loads(schema_file["content_bytes"].decode("utf-8"))
            errors=list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(record_json))
            if errors:
                return {"status":"NOT_VERIFIED","reason":"EAX_RECORD_SCHEMA_INVALID"}
            expected={
                "record_id":"record_id","conversation_id":"conversation_id","sequence":"sequence",
                "previous_record_id":"previous_record_id","previous_record_blob_sha":"previous_record_blob_sha"
            }
            if any(record_json.get(field)!=binding.get(key) for key,field in expected.items()):
                return {"status":"NOT_VERIFIED","reason":"EAX_RECORD_CHAIN_FIELDS_MISMATCH"}
            return {"status":"VERIFIED","reason":"EAX_RECORD_AND_SCHEMA_READ_BACK_VERIFIED",
                    "head_sha":head_sha,"record_blob_sha":record["blob_sha"],
                    "schema_blob_sha":schema_file["blob_sha"],"record_id":record_json["record_id"]}
        except Exception as exc:
            return {"status":"NOT_VERIFIED","reason":f"EAX_ARCHIVE_LOOKUP_FAILED:{type(exc).__name__}"}
