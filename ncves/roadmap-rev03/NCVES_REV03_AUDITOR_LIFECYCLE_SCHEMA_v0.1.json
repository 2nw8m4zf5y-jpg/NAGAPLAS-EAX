{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://nagaplas.dev/ncves/auditor-lifecycle.schema.v0.1.json",
  "title": "NCVES Auditor Trust Root and Event Lifecycle",
  "oneOf": [
    {
      "$ref": "#/$defs/trustRoot"
    },
    {
      "$ref": "#/$defs/event"
    }
  ],
  "$defs": {
    "key": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "key_id",
        "principal_id",
        "role",
        "algorithm",
        "public_key_b64",
        "valid_from",
        "valid_until",
        "revoked_at",
        "allowed_case_ids"
      ],
      "properties": {
        "key_id": {
          "type": "string",
          "pattern": "^[A-Za-z0-9][A-Za-z0-9._:-]{2,127}$"
        },
        "principal_id": {
          "type": "string",
          "minLength": 1,
          "pattern": "^[A-Za-z0-9][A-Za-z0-9._:-]{1,127}$"
        },
        "role": {
          "enum": [
            "INDEPENDENT_AUDITOR",
            "OWNER"
          ]
        },
        "algorithm": {
          "const": "Ed25519"
        },
        "public_key_b64": {
          "type": "string",
          "contentEncoding": "base64"
        },
        "valid_from": {
          "type": "string",
          "format": "date-time"
        },
        "valid_until": {
          "type": "string",
          "format": "date-time"
        },
        "revoked_at": {
          "type": [
            "string",
            "null"
          ],
          "format": "date-time"
        },
        "allowed_case_ids": {
          "type": "array",
          "minItems": 1,
          "uniqueItems": true,
          "items": {
            "type": "string",
            "minLength": 1,
            "pattern": "^[A-Za-z0-9][A-Za-z0-9._:-]{1,127}$"
          }
        }
      }
    },
    "trustRoot": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "schema_revision",
        "trust_root_id",
        "revision",
        "accepted_revisions",
        "registry_heads",
        "keys"
      ],
      "properties": {
        "schema_revision": {
          "const": "NCVES-AUDITOR-TRUST-ROOT-0.1"
        },
        "trust_root_id": {
          "type": "string",
          "minLength": 1,
          "pattern": "^[A-Za-z0-9][A-Za-z0-9._:-]{1,127}$"
        },
        "revision": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9007199254740991
        },
        "accepted_revisions": {
          "type": "array",
          "minItems": 1,
          "uniqueItems": true,
          "items": {
            "type": "integer",
            "minimum": 1,
            "maximum": 9007199254740991
          }
        },
        "keys": {
          "type": "array",
          "minItems": 1,
          "items": {
            "$ref": "#/$defs/key"
          }
        },
        "registry_heads": {
          "type": "object",
          "propertyNames": {
            "pattern": "^[A-Za-z0-9][A-Za-z0-9._:-]{1,127}$"
          },
          "additionalProperties": {
            "type": "string",
            "pattern": "^[0-9a-f]{64}$"
          }
        }
      }
    },
    "event": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "schema_revision",
        "event_id",
        "case_id",
        "stage",
        "actor_principal_id",
        "actor_role",
        "key_id",
        "algorithm",
        "trust_root_id",
        "trust_root_revision",
        "source_commit_sha",
        "manifest_revision",
        "manifest_blob_sha",
        "register_blob_sha",
        "evidence_locator",
        "evidence_sha256",
        "sequence",
        "previous_event_hash",
        "timestamp",
        "verdict",
        "signature"
      ],
      "properties": {
        "schema_revision": {
          "const": "NCVES-AUDITOR-EVENT-0.1"
        },
        "event_id": {
          "type": "string",
          "minLength": 1,
          "maxLength": 128,
          "pattern": "^[A-Za-z0-9][A-Za-z0-9._:-]{1,127}$"
        },
        "case_id": {
          "type": "string",
          "minLength": 1,
          "pattern": "^[A-Za-z0-9][A-Za-z0-9._:-]{1,127}$"
        },
        "stage": {
          "enum": [
            "AUTHORED",
            "EXECUTED",
            "VERIFIED",
            "VERDICT_ISSUED",
            "INDEPENDENTLY_ACCEPTED",
            "OWNER_ACCEPTED"
          ]
        },
        "actor_principal_id": {
          "type": "string",
          "minLength": 1,
          "pattern": "^[A-Za-z0-9][A-Za-z0-9._:-]{1,127}$"
        },
        "actor_role": {
          "enum": [
            "INDEPENDENT_AUDITOR",
            "OWNER"
          ]
        },
        "key_id": {
          "type": "string",
          "pattern": "^[A-Za-z0-9][A-Za-z0-9._:-]{2,127}$"
        },
        "algorithm": {
          "const": "Ed25519"
        },
        "trust_root_id": {
          "type": "string",
          "minLength": 1
        },
        "trust_root_revision": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9007199254740991
        },
        "source_commit_sha": {
          "type": "string",
          "pattern": "^[0-9a-f]{40}$"
        },
        "manifest_revision": {
          "type": "string",
          "minLength": 1,
          "pattern": "^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$"
        },
        "manifest_blob_sha": {
          "type": "string",
          "pattern": "^[0-9a-f]{40}$"
        },
        "register_blob_sha": {
          "type": "string",
          "pattern": "^[0-9a-f]{40}$"
        },
        "evidence_locator": {
          "type": "string",
          "pattern": "^artifacts/[0-9a-f]{64}$"
        },
        "evidence_sha256": {
          "type": "string",
          "pattern": "^[0-9a-f]{64}$"
        },
        "sequence": {
          "type": "integer",
          "minimum": 1,
          "maximum": 6
        },
        "previous_event_hash": {
          "type": "string",
          "pattern": "^[0-9a-f]{64}$"
        },
        "timestamp": {
          "type": "string",
          "format": "date-time"
        },
        "verdict": {
          "type": [
            "string",
            "null"
          ],
          "enum": [
            "PASS",
            "FAIL",
            "BLOCKED",
            null
          ]
        },
        "signature": {
          "type": "string",
          "contentEncoding": "base64"
        }
      }
    }
  }
}
