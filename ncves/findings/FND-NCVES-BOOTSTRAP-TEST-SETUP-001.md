# FND-NCVES-BOOTSTRAP-TEST-SETUP-001

**Status:** CORRECTED / RETESTED  
**Severity:** LOW  
**Origin:** ENGINEERING  
**Auditor state:** NOT_REVIEWED  
**Owner decision:** NONE  
**Scope:** NCVES Phase A test harness only

## Finding

A new synthetic-fixture boundary test was initially placed in FindingLifecycleGuardTests while reading self.registry, a fixture attribute initialized only by RegistryVerificationTests.setUp.

## Provenance and reproduction

- Introduced by commit: 367b5b4cd3fefd43dfe374b00629fd4cb2093ef3
- Failing CI run: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49823079317
- Observed failure: AttributeError because FindingLifecycleGuardTests had no registry attribute.
- Test method: test_fixture_contains_only_synthetic_sources
- Expected: the test independently loads the synthetic registry fixture and checks every source record's synthetic status/provenance.
- Actual: the test accessed a fixture attribute not initialized by its test class.

## Correction

The test now loads the fixture directly through load_json(FIXTURE) and no longer relies on another test class's setup.

- Correction commit: fd4f30057a707bc31ed16b038e8279b1ba8562e0
- Corrected test file blob: 521c7abc7c8b84bd55285652192a3d998e90fc1a
- Retest: https://github.com/2nw8m4zf5y-jpg/NAGAPLAS-EAX/actions/runs/49823189684
- Retest result: 28 tests executed, 28 passed, zero skipped; synthetic registry validation passed.

## Evidence interpretation

The failure and correction are preserved in GitHub Actions logs and exact commit history. The retest establishes only that the configured suite passed on the recorded source SHA. It is not an independent audit and does not establish full NCVES correctness.

## Disposition

- Engineering correction: COMPLETED
- Regression retest: PASS
- Independent audit: NOT EXECUTED
- Owner decision: NOT REQUIRED FOR THIS TEST-HARNESS CORRECTION

