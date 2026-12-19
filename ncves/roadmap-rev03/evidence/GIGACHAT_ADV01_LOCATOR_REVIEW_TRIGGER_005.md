# GigaChat ADV-01 strict locator review retry 005

- Issue: #186
- Mode: locator_semantic_review.
- Corrected the output-gate acceptance regex so NOT_ISSUED is evaluated on one line and cannot consume the next line.
- Run the full bridge regression suite before another GigaChat call.
