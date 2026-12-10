# EAX Registries

Status: BOOTSTRAP PROPOSAL / NOT OWNER-APPROVED

Registry records are separate JSON files validated against schemas in SCHEMAS/.

- evidence/: evidence records identified by EV_ID.
- decisions/: decision records identified by DEC_ID.
- issues/: immutable ISSUE opening records. The initial status is OPEN; later state changes are not written back to the record. They are append-only paired events in EXCHANGE/ISSUES/.

Current ISSUE state is derived by replaying its immutable transition events. The validator rejects unknown edges, non-contiguous sequences, unresolved links, and closure without a preceding reverification event. The transition graph and event payload minimums are implementation proposals, not owner-approved authority rules.

Handoff events are paired records in EXCHANGE/HANDOFFS/. A handoff is CREATED and may receive one ACCEPTED or REJECTED resolution. The validator checks the claimed role fields and the linked issue/documents/evidence, but does not authenticate an actor, authorize a role, or prove independence. A marker is rendered only after the source document hash is fixed.
