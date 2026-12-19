# GigaChat ADV-01 strict locator review retry 006

- Issue: #186
- Mode: locator_semantic_review.
- Replaced a backtracking-prone negative-lookahead guard with explicit single-line field parsing.
- The regression test now verifies that NOT_ISSUED is accepted while ACCEPTED is rejected.
