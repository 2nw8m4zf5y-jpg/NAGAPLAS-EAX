# HRA-033 — Canonical NCGS source authority and external lifecycle record gap

Date: 2026-12-16
Mission: NAGAPLAS-NCGS-AUDIT-001
Classification: ENGINEERING SOURCE DISCREPANCY / NO AUDITOR FINDING ID ASSIGNED
Status: SOURCE TEXT IDENTITY VERIFIED / LIFECYCLE AND APPROVAL AUTHORITY BLOCKED / NOT VERIFIED

## 1. Canonical source identity

Owner-designated canonical source:
- Repository: `2nw8m4zf5y-jpg/Documents`
- Branch: `main`
- Commit: `32c829fca9c33a6fcc44867ee819f3586f3a6679`
- Tree: `d216ef507f4fba5a0262f82dac01a659ad8d3b93`
- Path: `contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`
- Blob: `2eab2b84e087d60aba96e736aa000d7ae119d95d`

The EAX Rev0.3.2 candidate-02 source snapshot has the same exact Markdown blob. The new `source-manifest.json` under `docs/ncgs/source/revisions/Rev0.3.2-canonical-main/` pins the actual Documents-main path and commit. The previous root EAX `source-manifest.json` is a historical Rev0.3.0 snapshot and remains unchanged.

## 2. External lifecycle records required by the source are absent

The canonical Markdown:
- §0 states current lifecycle and approval state must come from validated metadata and append-only lifecycle events, and approval/activation MUST NOT be inferred if records are absent or unverifiable.
- §27 declares metadata at `contracts/NCGS/NAGAPLAS-CGF-001.meta.json` and lifecycle events at `contracts/NCGS/events/`.
- §27 explicitly prohibits treating NCGS as APPROVED or ACTIVE if those records are missing, invalid, stale or unverifiable.

The complete Documents main tree contains seven entries: the `contracts/canonical/` directory and five contract Markdown files. It contains no `contracts/NCGS/` directory, no metadata sidecar, no lifecycle event record/catalogue and no NCGS schema package.

The unmerged Documents PR #4 branch at `6400f3a699eaf22bbdda492a0d254a5d7a7cc3de` contains 224 entries, seven NCGS schema files and a candidate transition-event schema, but no metadata sidecar or lifecycle event records. PR #4 remains OPEN / DRAFT / UNMERGED. Its NCGS README describes Rev0.3.2 as PROPOSED / NOT OWNER-APPROVED; that branch is not the canonical Documents-main baseline.

## 3. Schema source discrepancy

The EAX root source manifest pins an older Rev0.3.0 transition-event schema blob `7c27e786d3094bb8f4a69471e55990bc30102734`. The Rev0.3.2 candidate snapshot uses transition-event schema blob `e512cb71acb13de45d93275512c12441358e8c4d`, available in the non-merged PR #4 branch/EAX candidate area. Neither schema is present in Documents main. They MUST NOT be treated as a verified current canonical schema.

HRA-032 / T-325 used `actor_id` and `actor_type` fields from the candidate schema as an exploratory input. Their semantics and mapping to request initiator, action performer, event creator, record author, persistence writer or signer remain unresolved. T-325 remains PARTIAL and non-normative.

## 4. Engineering consequence

Source text identity is VERIFIED. Lifecycle/approval authority is BLOCKED / NOT VERIFIED. Under §0 and §27, NCGS MUST NOT be treated as APPROVED or ACTIVE until the required metadata and event records are available and validated. This is not a new auditor Finding ID and does not close or alter any existing finding.

No metadata sidecar, lifecycle event, owner approval record, source schema or normative contract change has been created. No Documents file or branch was modified.

## 5. Owner decision required

Confirm the authoritative location/revision for:
1. `NAGAPLAS-CGF-001.meta.json`;
2. the append-only `contracts/NCGS/events/` chain;
3. the current normative schema package for Rev0.3.2;
4. the exact owner approval/activation record, if one exists.

If those records do not exist, provide explicit authorization and source-location decisions before any engineering assistant creates or migrates them. Until then, do not infer approval, activation, implementation authorization or current event actor semantics.
