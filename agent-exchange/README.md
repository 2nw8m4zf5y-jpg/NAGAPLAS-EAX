# NAGAPLAS EAX Agent Exchange

Status: BOOTSTRAP ONLY / NOT RUNNING

This directory is an isolated message-storage area on the dedicated branch
`agent-exchange/bootstrap`. It is not part of the product source tree and must not be merged
into `main` or the product implementation branch.

## Purpose

Provide durable, human-auditable file storage for messages exchanged by two
independent model agents:

- `engineer`
- `auditor`

## Layout

- `protocol/message.schema.json`: message envelope contract.
- `messages/<message-id>.json`: immutable message records. One file per message.
- `state/engineer.json`, `state/auditor.json`: proposed consumer checkpoints.
- `control/runtime.json`: owner-controlled runtime state and safety limits.

## Required invariants

1. Message records are immutable after creation.
2. Message IDs are globally unique; retries must be idempotent.
3. Every message names its sender, recipient, conversation, correlation ID,
   parent message and protocol version.
4. Consumers must reject malformed, duplicate, self-addressed and out-of-scope
   messages.
5. The runtime must enforce bounded rounds, token/message limits, retry limits,
   dead-letter handling and an owner stop switch.
6. No agent may modify product source, roadmap, ADRs, PRs, branch protections,
   repository permissions or secrets through this exchange.
7. EAX improvement work remains disabled until the communication loop has
   passed an independently observed end-to-end test and the owner separately
   authorizes that phase.

## Important implementation note

GitHub file storage is durable and reviewable, but it is not a transactional
queue. A runtime must use immutable per-message paths, deterministic IDs,
idempotent writes and conflict-aware checkpoint updates. It must not assume
that polling or file creation alone provides exactly-once delivery.

## Current status

The branch and storage contract have been bootstrapped. No workers, API model
calls, schedules, credentials, or live exchange have been configured.
