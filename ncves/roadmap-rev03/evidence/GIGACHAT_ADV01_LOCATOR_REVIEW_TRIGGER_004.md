# GigaChat ADV-01 strict locator review retry 004

- Issue: #186
- Mode: locator_semantic_review.
- Previous report hit the output-token limit before completing all required verdict fields.
- Prompt now limits the report to 1,200 words, with one short source-coverage line per file.
- The strict gate still requires all seven explicit verdict fields and bounded citations.
