# Exact bounded source packet

Original source: `.github/workflows/ncves-rev03-preflight.yml`
Original Git blob SHA: `047a1092f50fb9057aae8982c5cb5c1a4676af91`
Original source commit: `2be636b87f8a2c37831b79cf49a2c0683376971f`
Original source ranges: 143-239

Original source line numbers are preserved below. 

```text
--- ORIGINAL SOURCE LINES 143-239 ---
0143 |       - name: Checkout exact source revision
0144 |         uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803
0145 |         with:
0146 |           persist-credentials: false
0147 |           fetch-depth: 0
0148 |       - name: Set up Python 3.14
0149 |         uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1
0150 |         with:
0151 |           python-version: "3.14"
0152 |       - name: Install NCVES registry validation dependencies
0153 |         run: python -m pip install -r ncves/requirements-dev.txt
0154 |       - name: Validate NCVES Python syntax
0155 |         run: python -m compileall -q -x 'review/' ncves/roadmap-rev03 ncves/engine
0156 |       - name: Execute preflight regression tests
0157 |         run: python -m unittest discover -s ncves/roadmap-rev03 -p "test_*.py" -v
0158 |       - name: Execute NCVES registry integration tests
0159 |         run: PYTHONPATH=. python -m unittest discover -s ncves/tests -p "test_*.py" -v
0160 |       - name: Execute F-022 adversarial verifier API tests with per-test evidence
0161 |         run: python ncves/roadmap-rev03/run_f022_adversarial_tests.py --manifest ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json
0162 |       - name: Generate fail-closed functional readiness baseline before fixture materialization
0163 |         run: >-
0164 |           python ncves/roadmap-rev03/functional_runner.py
0165 |           --register ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json
0166 |           --fixture-root ncves/roadmap-rev03
0167 |           --evidence-root ncves/roadmap-rev03/generated-preflight/functional-evidence
0168 |           --output ncves/roadmap-rev03/generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.1.json
0169 |           --readiness-only
0170 |       - name: Materialize 138 source-grounded NCGS obligation fixtures
0171 |         run: python ncves/roadmap-rev03/materialize_ncgs_obligation_fixtures.py --repo-root . --fixture-root ncves/roadmap-rev03
0172 |       - name: Materialize 10 NCGS principle and 17 adversarial locator fixtures
0173 |         run: python ncves/roadmap-rev03/materialize_ncgs_review_fixtures.py --repo-root . --fixture-root ncves/roadmap-rev03
0174 |       - name: Materialize accepted DEP-02/03 owner-decision evidence fixtures
0175 |         run: python ncves/roadmap-rev03/materialize_dep_blocker_fixtures.py --repo-root . --fixture-root ncves/roadmap-rev03
0176 |       - name: Materialize 82 frozen template references as concrete source-pinned scenario bundles
0177 |         run: python ncves/roadmap-rev03/materialize_remaining_fixtures.py --repo-root . --fixture-root ncves/roadmap-rev03
0178 |       - name: Freeze canonical fixture selection and bytes before SUT execution
0179 |         run: >-
0180 |           python ncves/roadmap-rev03/fixture_authority.py
0181 |           --register ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json
0182 |           --manifest ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json
0183 |           --fixture-root ncves/roadmap-rev03
0184 |           --output ncves/roadmap-rev03/generated-preflight/NCVES_REV03_FIXTURE_AUTHORITY_MANIFEST_v0.1.json
0185 |       - name: Record available SUT observations without independent verdicts
0186 |         run: >-
0187 |           python ncves/roadmap-rev03/functional_runner.py
0188 |           --register ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json
0189 |           --fixture-root ncves/roadmap-rev03
0190 |           --evidence-root ncves/roadmap-rev03/generated-preflight/functional-evidence
0191 |           --adapter-manifest ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json
0192 |           --fixture-authority-manifest ncves/roadmap-rev03/generated-preflight/NCVES_REV03_FIXTURE_AUTHORITY_MANIFEST_v0.1.json
0193 |           --output ncves/roadmap-rev03/generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json
0194 |           --allow-partial
0195 |       - name: Assert Auditor lifecycle runtime integration and fail-closed production defaults
0196 |         run: |
0197 |           python - <<'PY'
0198 |           import json
0199 |           from pathlib import Path
0200 |           report = json.loads(Path("ncves/roadmap-rev03/generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json").read_text(encoding="utf-8"))
0201 |           lifecycle = report.get("auditor_lifecycle")
0202 |           assert isinstance(lifecycle, dict), "functional runner omitted Auditor lifecycle result"
0203 |           assert report.get("auditor_trust_model_status") == lifecycle.get("auditor_trust_model_status")
0204 |           fields = (
0205 |               "independent_oracle_authored_count",
0206 |               "independent_oracle_executed_count",
0207 |               "independent_oracle_verified_count",
0208 |               "independent_verdicts_issued_count",
0209 |               "independently_accepted_count",
0210 |               "owner_acceptance_count",
0211 |           )
0212 |           for field in fields:
0213 |               assert type(report.get(field)) is int, f"missing top-level {field}"
0214 |               assert report[field] == lifecycle[field], f"top-level {field} differs from lifecycle result"
0215 |           print(json.dumps({"auditor_trust_model_status": report["auditor_trust_model_status"], **{field: report[field] for field in fields}}, indent=2))
0216 |           PY
0217 |       - name: Execute all 250 frozen-record preflight cases
0218 |         run: python ncves/roadmap-rev03/run_preflight.py
0219 |       - name: Independently replay all 250 observations, fixtures and evidence (Level 2)
0220 |         run: >-
0221 |           python ncves/roadmap-rev03/verify_level2_artifact_replay.py
0222 |           --repo-root .
0223 |           --report ncves/roadmap-rev03/generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json
0224 |           --fixture-root ncves/roadmap-rev03
0225 |           --manifest ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json
0226 |           --register ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json
0227 |           --fixture-authority-manifest ncves/roadmap-rev03/generated-preflight/NCVES_REV03_FIXTURE_AUTHORITY_MANIFEST_v0.1.json
0228 |           --output ncves/roadmap-rev03/generated-preflight/NCVES_REV03_LEVEL2_REPLAY_REPORT_v0.1.json
0229 |       - name: Verify Level-3 fail-closed and oracle boundaries across all 250 cases
0230 |         run: >-
0231 |           python ncves/roadmap-rev03/verify_level3_oracle_boundary.py
0232 |           --repo-root .
0233 |           --report ncves/roadmap-rev03/generated-preflight/NCVES_REV03_FUNCTIONAL_EXECUTION_REPORT_v0.3.json
0234 |           --manifest ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json
0235 |           --register ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json
0236 |           --level2-report ncves/roadmap-rev03/generated-preflight/NCVES_REV03_LEVEL2_REPLAY_REPORT_v0.1.json
0237 |           --locator-crosswalk ncves/roadmap-rev03/NCVES_REV03_LOCATOR_SEMANTIC_CROSSWALK_v0.9.json
0238 |           --output ncves/roadmap-rev03/generated-preflight/NCVES_REV03_LEVEL3_ORACLE_BOUNDARY_REPORT_v0.1.json
0239 |       - name: Upload machine-readable report and Auditor review packet
```
