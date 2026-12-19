# GigaChat contract-review bridge correction

Classification: NON-NORMATIVE BRIDGE ENGINEERING EVIDENCE

- Target audit issue: #175
- Prior failure: Run #50 / 50448510621, exact source SHA `8b4ab52c006ec070efc3f37c582eec25debc5931`.
- First causal failure: `.github/scripts/gigachat_issue_event_adapter.py:57` rejected `contract_review` with `NCVES fallback accepts implementation_review only`.
- Corrected commit: `fa10f73f3819474602757ff9be3eed210c9cad6c`.
- Changed files:
  - `.github/scripts/gigachat_issue_event_adapter.py`
  - `.github/scripts/test_gigachat_issue_event_adapter.py`
- Correction: rely on `requested_mode()`'s existing two-value allowlist and retain all owner/branch/explicit-file-list guards.
- Regression tests: accept owner-authored `contract_review`; reject unsupported mode.
- Runtime NCVES tests: NOT RUN by this bridge correction.
- GigaChat semantic verdict: PENDING.

This is a minimal, isolated bridge correction. It does not change NCVES runtime code, canonical contracts, frozen registers, or protected branches.
