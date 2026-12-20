# Exact bounded source packet

Original source: `ncves/roadmap-rev03/run_f022_adversarial_tests.py`
Original Git blob SHA: `5ff8541c7aa8714e675ca46ea53040bd1e962508`
Original source commit: `2be636b87f8a2c37831b79cf49a2c0683376971f`
Original source ranges: 60-160

Original source line numbers are preserved below. 

```text
--- ORIGINAL SOURCE LINES 60-160 ---
0060 | def git_blob_sha(data: bytes) -> str:
0061 |     return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
0062 | 
0063 | 
0064 | def canonical_bytes(value) -> bytes:
0065 |     return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
0066 | 
0067 | 
0068 | def load_manifest_identity(path: Path) -> tuple[str, str, str, str, str]:
0069 |     resolved = path.resolve()
0070 |     root = ROOT.resolve()
0071 |     if not resolved.is_file() or not resolved.is_relative_to(root):
0072 |         raise ValueError("F-022 evidence manifest must be an existing file inside the NCVES roadmap directory")
0073 |     data = resolved.read_bytes()
0074 |     manifest = json.loads(data)
0075 |     revision = manifest.get("revision")
0076 |     manifest_id = manifest.get("manifest_id")
0077 |     if not isinstance(revision, str) or not re.fullmatch(r"\d+\.\d+", revision):
0078 |         raise ValueError("F-022 evidence manifest revision is missing or malformed")
0079 |     if resolved.name != f"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v{revision}.json":
0080 |         raise ValueError("F-022 evidence manifest filename does not match its revision")
0081 |     if not isinstance(manifest_id, str) or not manifest_id.startswith("NCVES-REV03-EXECUTION-ADAPTER-MANIFEST-"):
0082 |         raise ValueError("F-022 evidence manifest identity is missing or malformed")
0083 |     return (
0084 |         revision,
0085 |         manifest_id,
0086 |         git_blob_sha(data),
0087 |         hashlib.sha256(data).hexdigest(),
0088 |         resolved.relative_to(REPOSITORY_ROOT).as_posix(),
0089 |     )
0090 | 
0091 | 
0092 | def main(argv: list[str] | None = None) -> int:
0093 |     parser = argparse.ArgumentParser(description="Run F-022 adversarial tests with exact manifest-bound evidence.")
0094 |     parser.add_argument("--manifest", required=True, type=Path)
0095 |     args = parser.parse_args(argv)
0096 |     manifest_path = args.manifest if args.manifest.is_absolute() else REPOSITORY_ROOT / args.manifest
0097 |     manifest_revision, manifest_id, manifest_blob_sha, manifest_sha256, manifest_relative_path = load_manifest_identity(manifest_path)
0098 |     OUTPUT.mkdir(parents=True, exist_ok=True)
0099 |     env = os.environ
0100 |     source_sha = env.get("GITHUB_SHA", "")
0101 |     repository = env.get("GITHUB_REPOSITORY", "")
0102 |     ref = env.get("GITHUB_REF", "")
0103 |     run_id = env.get("GITHUB_RUN_ID", "")
0104 |     run_attempt = env.get("GITHUB_RUN_ATTEMPT", "")
0105 |     job_id = env.get("GITHUB_JOB", "")
0106 |     test_blob = git_blob_sha(TEST_SOURCE.read_bytes())
0107 |     implementation_blob = git_blob_sha(IMPLEMENTATION_SOURCE.read_bytes())
0108 |     results = []
0109 |     failed = 0
0110 | 
0111 |     for test_id, method_name in TESTS:
0112 |         stream = io.StringIO()
0113 |         suite = unittest.TestSuite([F022ApiTrustTests(method_name)])
0114 |         result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
0115 |         outcome = "PASS" if result.wasSuccessful() else "FAIL"
0116 |         if outcome != "PASS":
0117 |             failed += 1
0118 |         raw = {
0119 |             "schema_revision": "NCVES-F022-TEST-EVIDENCE-0.1",
0120 |             "test_id": test_id,
0121 |             "execution_id": f"ncves-f022-{run_id}-{run_attempt}-{test_id.lower()}",
0122 |             "repository": repository,
0123 |             "ref": ref,
0124 |             "commit_sha": source_sha,
0125 |             "workflow_run_id": run_id,
0126 |             "run_attempt": run_attempt,
0127 |             "job_id": job_id,
0128 |             "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
0129 |             "manifest_path": manifest_relative_path,
0130 |             "manifest_id": manifest_id,
0131 |             "manifest_revision": manifest_revision,
0132 |             "manifest_blob_sha": manifest_blob_sha,
0133 |             "manifest_sha256": manifest_sha256,
0134 |             "register_blob_sha": REGISTER_BLOB_SHA,
0135 |             "register_path": "ncves/roadmap-rev03/NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json",
0136 |             "fixture_path": None,
0137 |             "fixture_sha256": None,
0138 |             "fixture_status": "NOT_APPLICABLE_NO_REGISTER_FIXTURE",
0139 |             "adapter_identity": f"F022ApiTrustTests.{method_name}",
0140 |             "execution_class": "ENGINEERING_ADVERSARIAL_API_TEST",
0141 |             "oracle_status": "NOT_AN_ORACLE",
0142 |             "verification_status": outcome,
0143 |             "test_source_git_blob_sha": test_blob,
0144 |             "implementation_source_git_blob_sha": implementation_blob,
0145 |             "test_output": stream.getvalue(),
0146 |             "failure_count": len(result.failures) + len(result.errors),
0147 |             "error_details": [item[1] for item in result.failures + result.errors],
0148 |         }
0149 |         raw["evidence_sha256"] = hashlib.sha256(canonical_bytes(raw)).hexdigest()
0150 |         destination = OUTPUT / f"{test_id}.json"
0151 |         payload = json.dumps(raw, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
0152 |         destination.write_text(payload, encoding="utf-8")
0153 |         results.append({
0154 |             "test_id": test_id,
0155 |             "verification_status": outcome,
0156 |             "evidence_path": str(destination.relative_to(REPOSITORY_ROOT)),
0157 |             "evidence_sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
0158 |         })
0159 | 
0160 |     summary = {
```
