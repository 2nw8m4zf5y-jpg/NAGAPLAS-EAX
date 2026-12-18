# NCVES Rev0.3 automated preflight

Classification: non-normative engineering verification infrastructure.
Frozen input: NCVES_REV03_MASTER_TEST_REGISTER.json, revision 0.3.1, blob 92368014d371a1a1ac90daca9be4af2d2c8762c6.

This harness provides 250 reproducible CI cases. It verifies exact Git blob identities for pinned source snapshots; each test's repository/path/commit/blob binding; oracle-source consistency; evidence hash coverage; required test, observation and independence metadata; unique test IDs and fixture references; unchanged frozen execution states; NCGS obligation line locators; and all 17 adversarial source locators.

Five registered source pins are snapshotted. A sixth locator-only supplement pins the Rev0.2 audit report referenced by 17 adversarial source_locator entries. It does not alter frozen test source_bindings.

## Critical boundary

The 250 CI cases are source/fixture-specification preflight checks, not execution of the 250 semantic acceptance procedures. They do not prove roadmap or NCGS correctness. Fixture references remain specifications; no synthetic valid/invalid/boundary inputs are invented.

The CI run emits:
- NCVES_REV03_AUTOMATED_PREFLIGHT_REPORT.json
- NCVES_REV03_AUDITOR_REVIEW_PACKET_v0.1.json

Navigation excerpts are aids only. The Independent Auditor must independently retrieve pinned sources, reproduce observations, challenge each oracle and record a separate disposition.

Expected honest status after a successful run:
- automated preflight: 250/250 PASS;
- functional acceptance procedures: 0/250 executed;
- independent Auditor dispositions: pending;
- fixture payloads: not materialized;
- AC-018: BLOCKED;
- Normative Mode: OFF.

The frozen master register is not edited. Definition changes require its approved Change Request process and a new revision.


## Observation-only execution stage

The functional runner now supports a strictly separate SUT-observation stage. A registered adapter may execute a materialized fixture and persist its raw observation even when the Independent Auditor oracle is not yet registered. Such a record is EXECUTED_PENDING_INDEPENDENT_ORACLE; it is not PASS, FAIL, independently verified, or accepted. The DEP-01 adapter is the first bounded use of this mode. The remaining cases stay BLOCKED until their own source-grounded fixtures and SUT adapters exist. The Auditor retains sole authority for the independent oracle verdict.


## Registry integration test coverage

The Rev03 workflow also installs the pinned dependencies from `ncves/requirements-dev.txt` and runs `ncves/tests/test_registry.py`. Its path filters include engine code, registry tests and the pinned dependency file so that changes to cycle detection or registry validation trigger this integration suite. CI #25 verified 31/31 registry tests in addition to the 28 runner regressions and 250 structural preflight cases.
