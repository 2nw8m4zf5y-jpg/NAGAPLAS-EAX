# NAGAPLAS EAX Conversation Archive

Status: BOOTSTRAP / TOOL-DRIVEN APPEND ONLY

This branch stores visible conversation messages separately from the Engineer <-> Auditor message-exchange runtime under `agent-exchange/`. It does not activate that runtime.

## Scope
- `nagaplas-engineering-assistant` writes as actor `engineer`.
- `nagaplas-independent-auditor` writes as actor `auditor`.
- Visible user messages are attributed to actor `owner` and role `user`.
- Each plugin archives the visible user message and its own visible final assistant response. It never writes as the other plugin.

Only visible conversation content is eligible. Never archive hidden chain-of-thought, system/developer instructions, private platform metadata, credentials, access tokens, passwords, or secret values. Replace any visible credential value with `[REDACTED_SECRET]` and record the redaction category.

## Storage
- Schema: `protocol/conversation-record.schema.json`
- Records: `messages/<conversation_id>/<sequence>-<record_id>.json`
- Branch: `conversation-archive/bootstrap`

Each message is one immutable JSON file. Use GitHub create-file semantics; never update or delete an existing record. After writing, fetch the exact file and verify its complete content. A successful API response without read-back is REPORTED, not VERIFIED.

## Sequence and linkage
The plugin assigns an opaque `conversation_id` on first capture and reuses it within the current chat when the identifier remains available in conversation context. This is plugin-assigned, not a ChatGPT platform conversation ID.

Each turn has a `turn_id`; user and assistant messages are separate records. Sequence numbers increase by one across all records in a conversation. Each record links to the immediately preceding record using `previous_record_id` and the GitHub blob SHA returned by read-back. If the preceding record cannot be resolved, do not fabricate the link: stop and report BLOCKED.

On an ID/path collision, fetch the existing file. Treat it as an idempotent retry only when the complete canonical content matches; otherwise stop without overwriting. GitHub file storage is not a transactional queue. Concurrent writers, API failures, rate limits, missing connector access, and context loss can interrupt capture.

## Required per-turn procedure
1. Confirm the GitHub connector exposes read and create-file actions for this repository.
2. Resolve or create the plugin-assigned conversation ID.
3. Read the prior record and blob SHA; determine the next sequence.
4. Create an immutable user-message record.
5. Draft the visible assistant response.
6. Create an immutable assistant-message record containing the exact visible response.
7. Read both records back and verify complete contents and linkage.
8. Only then return the archived response. If any step fails, do not claim success; report which records were persisted and which were not.

If a response cannot be archived before it is sent, report that limitation honestly. Do not claim capture of messages the plugin never received or a tool call the host did not execute.

## Boundaries
- No background worker, platform-wide message hook, scheduler, or webhook is provided.
- This archive does not enable the separate agent-exchange runtime.
- No product repository writes, PR changes, merges, releases, or settings changes are authorized.
- Neither plugin may edit or delete the other plugin's records.
- This is best-effort, tool-driven archival, not a zero-loss guarantee.
