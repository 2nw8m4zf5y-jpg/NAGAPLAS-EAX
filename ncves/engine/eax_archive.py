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
            expected_path=(f"conversation-archive/messages/{binding.get('conversation_id')}/"
                           f"{binding.get('sequence',0):012d}-{binding.get('record_id')}.json")
            if binding.get("path")!=expected_path:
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
            schema=json.loads(schema_file["content_bytes"].decode("utf-8"))
            Draft202012Validator.check_schema(schema)
            validator=Draft202012Validator(schema,format_checker=FormatChecker())
            record_json=json.loads(record["content_bytes"].decode("utf-8"))
            if list(validator.iter_errors(record_json)):
                return {"status":"NOT_VERIFIED","reason":"EAX_RECORD_SCHEMA_INVALID"}
            expected={"record_id":"record_id","conversation_id":"conversation_id","sequence":"sequence",
                      "previous_record_id":"previous_record_id","previous_record_blob_sha":"previous_record_blob_sha"}
            if any(record_json.get(field)!=binding.get(key) for key,field in expected.items()):
                return {"status":"NOT_VERIFIED","reason":"EAX_RECORD_CHAIN_FIELDS_MISMATCH"}
            sequence=binding["sequence"]
            previous_id=binding["previous_record_id"]
            previous_blob=binding["previous_record_blob_sha"]
            if sequence==1:
                if previous_id is not None or previous_blob is not None:
                    return {"status":"NOT_VERIFIED","reason":"EAX_FIRST_RECORD_HAS_PREDECESSOR"}
            else:
                if not previous_id or not previous_blob:
                    return {"status":"NOT_VERIFIED","reason":"EAX_PREDECESSOR_BINDING_MISSING"}
                previous_path=(f"conversation-archive/messages/{binding['conversation_id']}/"
                               f"{sequence-1:012d}-{previous_id}.json")
                previous=self.source.read_source(previous_path,head_sha)
                if previous["blob_sha"]!=previous_blob:
                    return {"status":"NOT_VERIFIED","reason":"EAX_PREDECESSOR_BLOB_MISMATCH"}
                previous_json=json.loads(previous["content_bytes"].decode("utf-8"))
                if list(validator.iter_errors(previous_json)):
                    return {"status":"NOT_VERIFIED","reason":"EAX_PREDECESSOR_SCHEMA_INVALID"}
                if (previous_json.get("record_id")!=previous_id or previous_json.get("sequence")!=sequence-1
                    or previous_json.get("conversation_id")!=binding["conversation_id"]):
                    return {"status":"NOT_VERIFIED","reason":"EAX_PREDECESSOR_CHAIN_FIELDS_MISMATCH"}
            return {"status":"VERIFIED","reason":"EAX_RECORD_SCHEMA_AND_PREDECESSOR_READ_BACK_VERIFIED",
                    "head_sha":head_sha,"record_blob_sha":record["blob_sha"],
                    "schema_blob_sha":schema_file["blob_sha"],"record_id":record_json["record_id"],
                    "previous_record_blob_sha":previous_blob}
        except Exception as exc:
            return {"status":"NOT_VERIFIED","reason":f"EAX_ARCHIVE_LOOKUP_FAILED:{type(exc).__name__}"}
