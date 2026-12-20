# Active manifest v2.60 identity and relevant source pins

Source path: `ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json`
Git blob SHA: `8e798b364a73f4b3e63b369c82e9a2fd046ab731`
Source commit: `1c50ee41a019aeff3e2c5edbde2b141312a22bcc`

The JSON below is an exact selected-field extraction from the source file. It is not a replacement for the full manifest.

```json
{
  "manifest_id": "NCVES-REV03-EXECUTION-ADAPTER-MANIFEST-064",
  "revision": "2.60",
  "predecessor": {
    "path": "ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.59.json",
    "blob_sha": "a67bad8be3024474973f7145714db01c4891f56b",
    "revision": "2.59"
  },
  "revision_reason": "F-022 redirect-origin adversarial expansion: add T26–T31 for HTTP downgrade, non-default port, userinfo, malformed port, explicit default-port acceptance and hostname-suffix confusion; preserve dynamic manifest identity binding.",
  "execution_class_counts": {
    "SUT_EXECUTED": 85,
    "CONTROL_OBSERVED": 17,
    "SOURCE_CAPTURE_ONLY": 148
  },
  "source_pin_policy": "Every implementation source, regression test, fixture materializer, runtime owner-decision input, source crosswalk, atomization artifact, workflow and dependency file must be pinned by exact Git blob SHA and included in workflow path filters. Unpinned execution inputs are rejected. Source pins establish identity only, not semantic correctness or independent oracle validity. Successor manifests must pin the exact Python runner, regression test module and active workflow blob; regression tests assert the workflow blob pin equals the actual Git blob identity. The Level-2 artifact replay verifier is separately implemented from functional_runner.py and independently rechecks every case's expected-observation subset, class, fixture/evidence hashes and report totals; it cannot issue semantic or independent acceptance. Level-4 Auditor lifecycle verifier, JSON schema, provisioning contract and regression tests are pinned. The positive unit-test path uses deterministic test-only Ed25519 keys; production verification requires NCVES_AUDITOR_TRUST_ROOT_JSON, independently pinned NCVES_AUDITOR_TRUST_ROOT_SHA256 and an external NCVES_AUDITOR_EVIDENCE_REGISTRY_PATH outside the Engineering checkout. Trust-root schema v0.2 requires canonical Ed25519 public-key encoding, unique raw public-key material across retained key-history records, and explicit key introduction revisions. The Level-2 ACCEPTANCE API must not accept caller-supplied host context: it acquires a short-lived GitHub Actions OIDC JWT internally, verifies RS256 against GitHub JWKS, pins issuer/audience/repository ID/workflow identity and cross-checks the live runner environment. OIDC request and JWKS origins are pinned to GitHub Actions service hosts; redirects to other hosts are rejected. It reacquires identity after replay to reject context changes. NON_ACCEPTANCE is the public API default and cannot emit Level-2 PASS. F-022 adversarial cases persist per-test evidence; test-only signing keys are never production trust. OIDC bearer Authorization must never be forwarded to a redirect target outside the exact pinned HTTPS origin; reject an untrusted target inside the redirect handler before a follow-up request is created. F-022 evidence generation must load the active manifest from the workflow-supplied path and bind its path, ID, revision, Git blob SHA and SHA-256 into every per-test record and the summary; a hardcoded revision is prohibited. F-022 evidence generation must load the active manifest from the workflow-supplied path and bind its path, ID, revision, Git blob SHA and SHA-256 into every per-test record and the summary; a hardcoded revision is prohibited.",
  "implementation_source_pins": {
    "ncves/roadmap-rev03/functional_runner.py": "83502e2d3fbfd08d4ef5e1a391e799bf6a719a8f",
    "ncves/roadmap-rev03/github_oidc_context.py": "fbc7353419c149ccdec53b06807800977caa9a32"
  },
  "regression_test_source_pins": {
    "ncves/roadmap-rev03/test_functional_runner.py": "8fab5fe3c70f439d05a9f4c785a347ef7a7ec290",
    "ncves/roadmap-rev03/test_level2_api_trust.py": "c4b83a0de3abf8ea8ad8e8f27fe6251b3d74e804",
    "ncves/roadmap-rev03/run_f022_adversarial_tests.py": "5ff8541c7aa8714e675ca46ea53040bd1e962508"
  },
  "execution_configuration_source_pins": {
    ".github/workflows/ncves-rev03-preflight.yml": "047a1092f50fb9057aae8982c5cb5c1a4676af91",
    ".github/workflows/ncves-required-pr-validation.yml": "a8a8628fc7c018a84af4359303c11d3ae8842f4c"
  }
}
```
