# GigaChat citation gate packet-local numbering correction

- Issue: #175
- Issue updated: 2026-12-19T05:41:04Z
- Parent HEAD: `19ea309f7eae497b87ae3a7cb3f386fc6076163d`
- The previous citation gate used raw physical line count; this was incompatible with packet-local four-digit line identifiers and broke 7 existing regression tests.
- The corrected gate now compares citation ranges against packet-local numbered lines and checks whether citations to a PART file with `| SOURCE n |` markers reach at least one substantive source excerpt.
- Malformed `PART-####` tokens remain rejected.
- This is a bridge validation correction only; no NCVES runtime or canonical NCGS changes.
