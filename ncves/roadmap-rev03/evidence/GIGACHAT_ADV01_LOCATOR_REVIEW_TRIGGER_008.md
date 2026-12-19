# GigaChat ADV-01 strict locator review retry 008

- Issue: #186
- Mode: locator_semantic_review.
- Previous response contained the verdict fields but omitted exact path citations and mixed enum values with parenthetical explanations.
- Prompt now requires exact path:line-line citations, single-token enum fields, PASS_WITH_LIMITATIONS for synthetic-only source-diff tests, and a clear distinction between locator verdict and formal NCVES acceptance.
