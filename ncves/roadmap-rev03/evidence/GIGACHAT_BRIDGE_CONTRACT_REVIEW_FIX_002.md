# GigaChat contract-review generalization correction 002

Classification: NON-NORMATIVE BRIDGE ENGINEERING EVIDENCE

- Target audit issue: #175
- Previous run: #51 / 50448603838, exact SHA `fa10f73f3819474602757ff9be3eed210c9cad6c`.
- First causal failure: `contract_build_clause_register()` treated the ADR-006-specific R-07..R-29 register as mandatory for every `PART-001.md` contract packet.
- Corrected commit: `51a0b5479c5c4e0308d1b99cdadd5f8d062cb6f4`.
- Changed files:
  - `.github/scripts/gigachat_issue_runner.py`
  - `.github/scripts/test_gigachat_issue_runner.py`
- Correction: return no derived clause register when PART-001 has no explicit source register; preserve strict completeness/uniqueness checks when that register heading exists.
- Regression: non-ADR PART-001 packet without R-07..R-29 remains valid; existing ADR-006 register tests remain unchanged.
- NCVES runtime: unchanged.
- GigaChat semantic verdict: PENDING.

This change generalizes contract_review without weakening the explicit R-07..R-29 validation for packets that actually declare that register.
