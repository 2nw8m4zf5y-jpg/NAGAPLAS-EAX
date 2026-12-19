# GigaChat ADV-01 strict locator review retry 009

- Issue: #186
- Mode: locator_semantic_review.
- Added one-shot GigaChat report repair for missing citations/verdict fields.
- Strict output gate now validates the exact BLOCKED reason, CR_ACCEPTED / SUCCESSOR_CANDIDATE_NOT_APPROVED scope, and NOT_ISSUED formal acceptance.
- Added regression tests for repair prompt and mandatory fields.
