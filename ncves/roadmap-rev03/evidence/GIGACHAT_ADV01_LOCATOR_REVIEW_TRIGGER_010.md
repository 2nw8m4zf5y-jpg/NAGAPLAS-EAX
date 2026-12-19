# GigaChat ADV-01 strict locator review retry 010

- Issue: #186
- Mode: locator_semantic_review.
- Previous attempt reached the GigaChat API but ended with a network/TLS timeout.
- The strict gate, one-shot repair path and 330+ bridge regression checks are in place.
- Retry with the same bounded evidence and exact case scope; do not broaden.
