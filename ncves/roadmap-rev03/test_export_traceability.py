import json, unittest
from pathlib import Path
import export_traceability as exporter

class LosslessTraceabilityExportTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.root=Path(__file__).resolve().parent
  cls.register_raw=(cls.root/"NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json").read_bytes()
  cls.manifest_raw=(cls.root/"NCVES_REV03_EXECUTION_ADAPTER_MANIFEST_v2.6.json").read_bytes()
  cls.register=json.loads(cls.register_raw.decode("utf-8"))
  cls.export=exporter.build_export(cls.register_raw,cls.manifest_raw)

 def test_export_contains_250_unique_register_and_manifest_cases(self):
  self.assertEqual(len(self.export["cases"]),250)
  self.assertEqual(len({x["test_id"] for x in self.export["cases"]}),250)

 def test_every_register_field_and_nested_binding_is_preserved(self):
  original={x["test_id"]:x for x in self.register["tests"]}
  for case in self.export["cases"]: self.assertEqual(case["register_record"],original[case["test_id"]])
  self.assertEqual(self.export["summary"]["source_bindings_total"],475)
  self.assertEqual(self.export["summary"]["source_locators_present"],17)
  self.assertEqual(self.export["summary"]["register_field_union_count"],42)
  self.assertEqual(self.export["summary"]["register_field_common_count"],30)

 def test_csv_round_trip_preserves_full_objects(self):
  self.assertEqual(exporter.parse_csv_round_trip(exporter.render_csv(self.export)),self.export["cases"])

 def test_json_round_trip_preserves_full_objects(self):
  self.assertEqual(json.loads(exporter.render_json(self.export)),self.export)

 def test_wrong_register_bytes_fail_exact_blob_pin(self):
  with self.assertRaisesRegex(ValueError,"Frozen Register blob mismatch"): exporter.build_export(self.register_raw+b" ",self.manifest_raw)

 def test_wrong_manifest_bytes_fail_exact_blob_pin(self):
  with self.assertRaisesRegex(ValueError,"Adapter manifest blob mismatch"): exporter.build_export(self.register_raw,self.manifest_raw+b" ")

if __name__=="__main__": unittest.main()
