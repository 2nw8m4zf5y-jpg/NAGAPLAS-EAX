# GigaChat immutable-source pin regression trigger

Classification: NON-NORMATIVE BRIDGE ENGINEERING EVIDENCE

- Audit issue: #175
- Issue updated: 2026-12-19T05:28:37Z
- Parent branch HEAD: `7736449f4e7b704ab39d8d46113ffb94fd4344fa`
- Source pin correction commit: `7736449f4e7b704ab39d8d46113ffb94fd4344fa`
- The runner now resolves same-repository input from the exact workflow event `GITHUB_SHA` and verifies that object with `git cat-file -e`; it no longer fetches a moving branch head for EAX source.
- Added three regression tests for exact same-repository SHA pinning, malformed/missing event SHA rejection, and external-repository ref fetching.
- Previous report mismatch: Run #53 `50448718986` had workflow head `51a0b5479c5c4e0308d1b99cdadd5f8d062cb6f4`, while the GigaChat report claimed source commit `66fecc42fb133345b839d844c8dc174f71188cb3`. That report is NOT ACCEPTED.
- Previous contract-review quality-gate failure: Run #54 `50448735117`, artifact `17294220373`; missing unique finding IDs in required severity sections. No report accepted.
- Updated Issue #175 now challenges the four prior findings against the exact source ranges and clarifies the source-candidate/test-ID distinction.
- Runtime NCVES tests: NOT RUN.
- Semantic verdict: PENDING.

This commit triggers a fresh GigaChat contract review on a single immutable source commit. It does not modify NCVES runtime code or canonical NCGS.
