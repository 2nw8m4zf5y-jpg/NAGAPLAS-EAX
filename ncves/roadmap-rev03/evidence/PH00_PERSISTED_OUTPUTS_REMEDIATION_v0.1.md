# PH-00 Persisted Output Evidence Remediation v0.1

**Classification:** NON-NORMATIVE ENGINEERING CHANGE RECORD / NOT TEST EXECUTION / NOT INDEPENDENTLY VERIFIED  
**Case:** CASE 001 / 250 — PH-00 / `NCVES-RM-PHASE-00`  
**Repository:** `2nw8m4zf5y-jpg/NAGAPLAS-EAX`  
**Branch:** `engineering/ncves-supreme-remediation-20261218`  
**Pre-change HEAD:** `f78f83de71239d493a2a7c2ee2802ec714853de1`

## 1. Confirmed implementation defect

Before this change, `_observe_phase00_recovery()` wrote the phase specification and four phase outputs into a `TemporaryDirectory`. It read them back and calculated SHA-256 values, but the temporary directory was deleted when the function returned. The returned observation retained hashes and structured values, not the five separately addressable output files. This did not provide durable per-output evidence paths for later independent retrieval.

The existing test asserted the expected hashes and BLOCKED closure probe, but did not assert that the phase specification and four output artifacts remained present after the adapter returned.

## 2. Bounded correction

The adapter now:
- requires the runner-provided `evidence_root` and unique `execution_id`;
- writes the pinned PH-00 specification and four phase outputs beneath `PH00/<execution-key>/` inside the runner evidence root;
- refuses to overwrite an existing execution evidence directory;
- writes through a temporary sibling file, then reads back and byte-compares each artifact;
- records each artifact's relative path, SHA-256, Git blob SHA, kind and byte count;
- verifies the phase-spec Git blob against the pinned source before persistence;
- supplies the persisted files, not a temporary directory, to `evaluate_closure()`;
- rejects unsafe or escaping evidence paths.

The PH-00 negative closure probe intentionally remains BLOCKED while the mandatory test is NOT EXECUTED and independent review is absent. This correction does not turn the phase acceptance result into PASS.

## 3. Regression coverage and provenance

The PH-00 adapter regression now requires exactly five persisted artifacts and independently recomputes both SHA-256 and Git blob SHA from the bytes read back from disk. The v2.1 execution manifest source pins are updated for the changed adapter and regression test.

Changed paths:
- `ncves/roadmap-rev03/adapters/remaining.py`
- `ncves/roadmap-rev03/test_remaining_adapters.py`
- `ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.1.json`
- `ncves/roadmap-rev03/evidence/PH00_PERSISTED_OUTPUTS_REMEDIATION_v0.1.md`

## 4. Preserved boundaries

- Frozen Master Test Register Rev0.3.2: NOT MODIFIED.
- Canonical Documents repository/contracts: NOT MODIFIED.
- PH-00 source baseline and captured source-recovery snapshot: NOT MODIFIED.
- Source-set discrepancy (9 required by specification vs 10 baseline records): remains UNDERSPECIFIED.
- NCGS lifecycle/approval/activation: remains UNKNOWN / NOT VERIFIED.
- PR #162 base drift: remains open; no retarget/rebase performed.
- CASE 002: NOT OPENED.

## 5. Verification disposition

- Implementation: IMPLEMENTED on the recorded branch commit.
- Regression tests: NOT EXECUTED; no GitHub Actions runner has yet been allocated.
- CI: NOT VERIFIED.
- GigaChat independent review: NOT EXECUTED; no independent verdict exists.
- PH-00 acceptance: OPEN / BLOCKED.
- Completed cases: 0/250.

The change is not represented as tested, independently verified, or accepted. The next verification must execute the PH-00 regression on the exact resulting commit and inspect the uploaded evidence artifacts on that same run SHA.
