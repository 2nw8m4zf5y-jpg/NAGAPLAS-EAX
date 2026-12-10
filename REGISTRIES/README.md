# EAX Registries

Status: BOOTSTRAP PROPOSAL / NOT OWNER-APPROVED

Registry records are separate JSON files validated against the schemas in `SCHEMAS/`.

- `evidence/`: evidence records identified by `EV_ID`.
- `decisions/`: decision records identified by `DEC_ID`.
- `issues/`: issue records with the lifecycle states stated in the draft master contract.

File names must equal their record identifiers plus `.json`. IDs must be unique within their registry. References to exchange documents, evidence records, and superseded decisions are checked by the repository validator.

The validator checks record shape and referential integrity. It does not yet enforce actor permissions, transition authorization, decision authority, risk calculation, or independent verification. Those remain explicit unresolved items; a syntactically valid record is not an approved decision or a closed issue.
