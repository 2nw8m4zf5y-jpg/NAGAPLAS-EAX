# GigaChat ADV-01 strict locator review retry 011

- Issue: #186
- Mode: locator_semantic_review.
- Diagnostic review of retry 010 established that GigaChat repeated the provenance/synchronization fields in two sections, omitted NCVES_CASE_ACCEPTANCE, and used non-canonical control/owner values.
- Repair prompt now requires exactly one canonical instance of each of the seven verdict fields in the LOCATOR VERDICT section.
- Earlier prose must not repeat literal provenance/synchronization field labels.
- All semantic conclusions remain subject to source citations and independent review; no NCVES acceptance is pre-granted.
