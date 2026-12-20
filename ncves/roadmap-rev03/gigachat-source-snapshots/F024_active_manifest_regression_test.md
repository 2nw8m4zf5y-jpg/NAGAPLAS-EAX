# Exact source snapshot

Original source: `ncves/roadmap-rev03/test_functional_runner.py`
Original Git blob SHA: `8fab5fe3c70f439d05a9f4c785a347ef7a7ec290`
Original source line range: 182-242
Source commit: `1c50ee41a019aeff3e2c5edbde2b141312a22bcc`

The numbered lines below preserve original source line numbers. The snapshot is a review transport artifact; cite both the original source path/line range and this snapshot's local line range. No runtime source was changed.

```text
0182 |  def test_all_60_manifest_source_pins_are_covered_by_workflow_path_filters(self):
0183 |   root=Path(__file__).resolve().parents[2]
0184 |   manifest=json.loads((Path(__file__).resolve().parent/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json").read_text(encoding="utf-8"))
0185 |   workflow_path=root/".github/workflows/ncves-rev03-preflight.yml"
0186 |   workflow=workflow_path.read_text(encoding="utf-8")
0187 |   lines=workflow.splitlines()
0188 |   start=next(i for i,line in enumerate(lines) if line=="    paths:")+1
0189 |   patterns=[]
0190 |   for line in lines[start:]:
0191 |    if not line.startswith("      - "): break
0192 |    patterns.append(line[8:].strip().strip(chr(34)).strip(chr(39)))
0193 |   pinned=[]
0194 |   for group in ("implementation_source_pins","regression_test_source_pins","execution_configuration_source_pins"): pinned.extend(manifest[group].keys())
0195 |   self.assertEqual(len(pinned),71)
0196 |   self.assertEqual(manifest["execution_configuration_source_pins"][".github/workflows/ncves-rev03-preflight.yml"],runner.git_blob_sha(workflow_path.read_bytes()))
0197 |   self.assertIn("runs-on: ubuntu-latest",workflow)
0198 |   self.assertIn("Validate NCVES Python syntax",workflow)
0199 |   self.assertIn("ncves-rev03-preflight-${{ github.ref }}-${{ github.sha }}",workflow)
0200 |   uncovered=sorted(path for path in pinned if not any(fnmatch.fnmatchcase(path,pattern) for pattern in patterns))
0201 |   self.assertEqual(uncovered,[])
0202 |   self.assertIn("ncves/roadmap-rev03/fixture_authority.py",patterns)
0203 |   self.assertIn("ncves/roadmap-rev03/test_fixture_authority.py",patterns)
0204 |   self.assertIn("ncves/roadmap-rev03/auditor_provenance.py",patterns)
0205 |   self.assertIn("ncves/roadmap-rev03/test_auditor_provenance.py",patterns)
0206 |   self.assertIn("ncves/roadmap-rev03/NCVES_REV03_AUDITOR_LIFECYCLE_SCHEMA_v0.1.json",patterns)
0207 |   self.assertIn("ncves/roadmap-rev03/NCVES_REV03_AUDITOR_LIFECYCLE_SCHEMA_v0.2.json",patterns)
0208 |   self.assertIn("ncves/roadmap-rev03/NCVES_REV03_LEVEL4_AUDITOR_TRUST_PROVISIONING_v0.1.md",patterns)
0209 |   self.assertIn("ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json",patterns)
0210 |   self.assertIn("--adapter-manifest ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json",workflow)
0211 |   self.assertEqual(workflow.count("--manifest ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json"),4)
0212 |   self.assertIn("run_f022_adversarial_tests.py --manifest ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json",workflow)
0213 | 
0214 |  def test_f022_evidence_runner_loads_revision_and_blob_sha_from_active_manifest(self):
0215 |   import run_f022_adversarial_tests as f022_runner
0216 |   manifest_path=Path(__file__).resolve().parent/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json"
0217 |   manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
0218 |   revision,manifest_id,blob_sha,sha256,relative_path=f022_runner.load_manifest_identity(manifest_path)
0219 |   self.assertEqual(revision,manifest["revision"])
0220 |   self.assertEqual(manifest_id,manifest["manifest_id"])
0221 |   self.assertEqual(blob_sha,runner.git_blob_sha(manifest_path.read_bytes()))
0222 |   self.assertEqual(sha256,__import__("hashlib").sha256(manifest_path.read_bytes()).hexdigest())
0223 |   self.assertEqual(relative_path,"ncves/roadmap-rev03/NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json")
0224 |   self.assertFalse(hasattr(f022_runner,"MANIFEST_REVISION"))
0225 |   with tempfile.TemporaryDirectory() as directory:
0226 |    outside=Path(directory)/"manifest.json"
0227 |    outside.write_text(json.dumps({"revision":"2.58","manifest_id":"NCVES-REV03-EXECUTION-ADAPTER-MANIFEST-062"}),encoding="utf-8")
0228 |    with self.assertRaises(ValueError): f022_runner.load_manifest_identity(outside)
0229 | 
0230 |  def test_required_pr_validation_workflow_is_pinned_and_read_only(self):
0231 |   root=Path(__file__).resolve().parents[2]
0232 |   manifest=json.loads((Path(__file__).resolve().parent/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.60.json").read_text(encoding="utf-8"))
0233 |   path=".github/workflows/ncves-required-pr-validation.yml"
0234 |   workflow_path=root/path
0235 |   workflow=workflow_path.read_text(encoding="utf-8")
0236 |   self.assertEqual(manifest["execution_configuration_source_pins"][path],runner.git_blob_sha(workflow_path.read_bytes()))
0237 |   self.assertIn("pull_request:",workflow)
0238 |   self.assertIn("- main",workflow)
0239 |   self.assertIn("NCVES required PR validation",workflow)
0240 |   self.assertIn("contents: read",workflow)
0241 |   self.assertNotIn("id-token: write",workflow)
0242 |   self.assertIn("Execute NCVES regression suite",workflow)
```
