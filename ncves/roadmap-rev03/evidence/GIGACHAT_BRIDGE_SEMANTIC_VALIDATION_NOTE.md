# GigaChat semantic bridge regression hardening

The semantic-case bridge now:
- normalizes localized fixed labels (Статус/Цитата) to the exact validator schema without changing values;
- rejects ambiguous "attributes or sub-obligations" classifications when a single atom is marked SUPPORTED;
- enforces issue-scoped insufficient verdicts when applicability is explicitly unresolved;
- requires a decisive atomization classification in the model prompt.

The exact bridge regression suite is executed by the NCVES GigaChat fallback workflow. This note does not claim an independent NCVES case verdict.
