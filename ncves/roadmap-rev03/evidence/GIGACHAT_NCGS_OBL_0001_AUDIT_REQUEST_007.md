# GigaChat final report gate compatibility retry

- Issue: #175
- Issue updated: 2026-12-19T05:35:32Z
- Parent HEAD: `e581376e2e86a65e9cfd8f389658aab28bd2c133`
- The previous GigaChat report explicitly used "Не обнаружено." for empty BLOCKER, MINOR and OBSERVATION sections. The quality gate previously accepted only narrower Russian/English empty markers.
- The gate now recognizes "Не обнаружено" and "Не обнаружены" while continuing to require unique IDs for nonempty severity sections.
- This is a report-format compatibility correction, not a weakening of source citation or finding validation.
- Exact source SHA pinning remains active.
- NCVES runtime and canonical NCGS remain unchanged.
