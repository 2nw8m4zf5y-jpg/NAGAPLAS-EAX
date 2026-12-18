# PH-00 Frozen Case and Acceptance Specification Excerpts v0.1

**NON-NORMATIVE NAVIGATION AID / READ-ONLY.** All source excerpts are verbatim; source paths, blob SHAs and line ranges are authoritative.

## Frozen case record
Source: `ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json`; blob `d741c5604ab8c32c03fa821eda8a22b6624bafe9`; lines 104-175.

```json
{
      "test_id": "NCVES-RM-PHASE-00",
      "requirement_id": "ROADMAP-PHASE-ACCEPTANCE",
      "component_id": "NCVES-019@mandate-v1.0",
      "phase_id": "PH-00",
      "gate_id": "ROADMAP-GATE-01",
      "source_revision": "SRC-NCVES-REV03@ce7a1bc96f96a364f51e7656f49a04db9e8757ff#26466bc925c9cf2a4781671024bd00344413a4fe",
      "preconditions": [
        "PH-00 exact source baseline current",
        "All strict predecessor phases PASS or typed authorized exception recorded"
      ],
      "fixture": "fixtures/phases/PH-00/{entry,valid-output,missing-output,missing-test,stale-source}.json",
      "procedure": [
        "Check phase-specific scope: recover and pin all sources and current refs",
        "Verify phase outputs and linked artifacts from the roadmap",
        "Execute the phase's mandatory mapped tests",
        "Attempt closure with a mandatory test NOT EXECUTED and require BLOCKED"
      ],
      "expected_output": "PH-00 cannot close unless its specific outputs and all mandatory tests pass.",
      "pass_oracle": "Independent review confirms phase-specific output, exact source mapping, completed tests and read-back.",
      "fail_oracle": "Phase closes with missing output/test, stale source, inconsistent mapping or false PASS.",
      "blocked_condition": "Any mandatory test NOT EXECUTED, source/permission unavailable, owner decision missing or independent review absent.",
      "evidence_path": "evidence/PH-00/",
      "independent_oracle_required": true,
      "execution_status": "NOT EXECUTED",
      "mapping_status": "PROPOSED / ROADMAP-LOCAL",
      "component_namespace": "MANDATE_VERSIONED",
      "component_mapping_status": "HISTORICAL_OR_PROPOSED_REFERENCE_ONLY",
      "component_mapping_rationale": "Preserved version-qualified mandate reference from the historical register; not an active or blanket component selection under ODR-NCVES-001.",
      "source_bindings": [
        {
          "source_id": "SRC-NCVES-REV03",
          "repository": "2nw8m4zf5y-jpg/Documents",
          "path": "дорожные карты контрактов/NCVES_Contract_Roadmap_Rev0.3.md",
          "revision": "0.3",
          "commit_sha": "ce7a1bc96f96a364f51e7656f49a04db9e8757ff",
          "blob_sha": "26466bc925c9cf2a4781671024bd00344413a4fe"
        }
      ],
      "observation_method": "Inspect exact Rev0.3 roadmap section and linked source artifacts; execute declared fixture/procedure where an implementation exists; retain raw observations and artifact identities.",
      "oracle_author": "Independent Auditor for independent verification; Engineering Assistant is specification author only.",
      "oracle_source": [
        {
          "source_id": "SRC-NCVES-REV03",
          "commit_sha": "ce7a1bc96f96a364f51e7656f49a04db9e8757ff",
          "blob_sha": "26466bc925c9cf2a4781671024bd00344413a4fe",
          "path": "дорожные карты контрактов/NCVES_Contract_Roadmap_Rev0.3.md"
        }
      ],
      "assumptions": [
        "All source bindings resolve to the listed immutable commits and blobs.",
        "No owner decision or normative status is inferred from repository presence, PR state or CI."
      ],
      "independence_boundary": "Independent Auditor must retrieve the pinned source and reproduce the oracle; a second run of the same Engineering-authored interpretation, parser or fixture generator is not independent.",
      "common_mode_dependencies": [
        "GitHub source retrieval",
        "Source parser/line locator",
        "Engineering-authored test interpretation",
        "Fixture generation where applicable"
      ],
      "evidence_identity": {
        "evidence_path": "evidence/PH-00/",
        "required_source_blob_shas": [
          "26466bc925c9cf2a4781671024bd00344413a4fe"
        ],
        "artifact_hash_required": true,
        "read_back_required": true
      },
      "test_specification_status": "TEST SPECIFICATION COMPLETE",
      "result_status": "NOT OBSERVED",
      "independent_verification_status": "NOT VERIFIED",
      "classification": "MANDATORY"
    }
```

## PH-00 specification
Source: `ncves/roadmap-rev03/sources/SRC-NCVES-PHASE-GATE-SPEC-v0.2.md`; blob `9c203d4d1f5612e6d57e73712152ca579c88affd`; lines 9-25.

```text
### PH-00 — Source recovery and authorization
- **Purpose:** Recover exact source identities, EAX continuity, live refs and bounded authority.
- **Required activities:** Retrieve all nine required documents; verify commit/blob; inspect PR #8/#162/#163; compare branch heads; inspect lifecycle records; record missing items as UNKNOWN.
- **Entry/prerequisites:** exact source baseline current; strict predecessor phases PASS or authorized typed non-strict/staged dependency decision; authority and required owner decisions recorded.
- **Inputs and outputs:** Inputs: all mandatory sources, PR metadata, EAX archive. Outputs: source baseline, evidence intake, recovery log, drift report.
- **Dependencies:** explicit typed edges only; inferred dependencies remain provisional and cannot become strict without authority.
- **Responsible role:** Engineering Assistant executes within scope; owner decides reserved matters; Independent Auditor performs separate review.
- **Independent review:** required for authority, high-risk semantics, oracle independence, lifecycle/evidence and exit.
- **Mandatory test:** `NCVES-RM-PHASE-00`
- **Mapped Gate:** Gate 1
- **PASS criteria:** PASS only if every required source is verified or explicitly blocked with impact; no substituted source; no approval inferred. All phase-specific outputs and tests are read back and hash-bound.
- **FAIL criteria:** a required assertion fails, source/target hash mismatch occurs, false PASS is produced, unauthorized mutation occurs or output contradicts the source.
- **BLOCKED criteria:** any mandatory test NOT EXECUTED; source/permission unavailable; owner decision missing; source drift unreviewed; evidence stale; independent review missing.
- **Recovery:** preserve failing output and raw logs; classify cause; correct only within authorization; rerun affected test closure and regression tests; append new evidence without rewriting old records.
- **Exit conditions:** all mandatory tests EXECUTED and PASS; no unresolved blocking/high finding; independent review complete; exact output hashes and read-back verified.
- **Owner decision:** Only decisions listed in the owner decision register; no implied approval.
```
