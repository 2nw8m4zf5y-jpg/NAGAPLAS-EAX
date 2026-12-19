# GigaChat immutable-source and contract-gate regression trigger

Classification: NON-NORMATIVE BRIDGE ENGINEERING EVIDENCE

- Issue: #175
- Issue updated: 2026-12-19T05:28:37Z
- Parent HEAD: `808e3886cd4486e08091e034f0bebfae8cd80ab7`
- Same-repository source pin: use exact workflow `GITHUB_SHA`, verified as a commit object; never fetch the moving branch.
- Regression coverage: same-repo exact SHA, malformed/missing SHA rejection, external-repo ref fetch.
- Contract report gate: explicit empty severity sections ("Найдено не было" / "Не выявлено" / "No findings") are valid; nonempty sections still require unique Finding IDs and exact citations.
- Earlier source pin mismatch report: NOT ACCEPTED.
- Earlier quality-gate rejection: retained as failed evidence; no audit verdict accepted.
- NCVES runtime: unchanged.

This commit triggers the next bounded read-only GigaChat audit attempt after bridge regressions are corrected.
