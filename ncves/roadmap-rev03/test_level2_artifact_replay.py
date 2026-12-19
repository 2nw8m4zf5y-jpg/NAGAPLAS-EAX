import unittest
from verify_level2_artifact_replay import (
    compare_expected_subset,
    git_blob_sha,
    validate_manifest_identity,
)

class Level2ExpectedObservationReplayTests(unittest.TestCase):
    def test_git_blob_sha_uses_exact_git_blob_framing(self):
        data = b"test\n"
        self.assertEqual(git_blob_sha(data), "9daeafb9864cf43055ae93beb0afd6c7d144bfa4")

    def test_wrong_manifest_path_content_is_rejected(self):
        manifest_bytes = b'{"revision":"2.24"}'
        manifest = {"revision": "2.24"}
        report = {"adapter_manifest_revision": "2.25", "adapter_manifest_blob_sha": "expected-v2.25"}
        errors = validate_manifest_identity(report, manifest_bytes, manifest)
        self.assertTrue(any("Git blob SHA" in error for error in errors))
        self.assertTrue(any("revision" in error for error in errors))

    def test_wrong_manifest_revision_is_rejected(self):
        manifest_bytes = b'{"revision":"2.25"}'
        manifest = {"revision": "2.25"}
        report = {"adapter_manifest_revision": "2.24", "adapter_manifest_blob_sha": git_blob_sha(manifest_bytes)}
        self.assertTrue(any("revision" in error for error in validate_manifest_identity(report, manifest_bytes, manifest)))

    def test_forged_manifest_blob_hash_is_rejected(self):
        manifest_bytes = b'{"revision":"2.25"}'
        manifest = {"revision": "2.25"}
        report = {"adapter_manifest_revision": "2.25", "adapter_manifest_blob_sha": "forged-hash"}
        self.assertTrue(any("Git blob SHA" in error for error in validate_manifest_identity(report, manifest_bytes, manifest)))

    def test_recursive_subset_allows_additional_actual_object_fields(self):
        self.assertEqual(
            compare_expected_subset({"outer": {"required": 1}}, {"outer": {"required": 1, "extra": True}}),
            [],
        )

    def test_boolean_is_not_accepted_as_numeric(self):
        self.assertTrue(compare_expected_subset({"value": 1}, {"value": True}))
        self.assertTrue(compare_expected_subset({"value": False}, {"value": 0}))

    def test_integer_and_float_json_numbers_compare_numerically(self):
        self.assertEqual(compare_expected_subset({"value": 1}, {"value": 1.0}), [])

    def test_array_order_is_preserved(self):
        self.assertTrue(compare_expected_subset({"items": [1, 2]}, {"items": [2, 1]}))

    def test_array_length_is_preserved(self):
        self.assertTrue(compare_expected_subset({"items": [1]}, {"items": [1, 2]}))

    def test_missing_expected_field_fails(self):
        self.assertTrue(compare_expected_subset({"required": "x"}, {}))

    def test_nested_arrays_and_objects_are_checked_recursively(self):
        expected = {"items": [{"id": "A", "value": True}, {"id": "B", "value": 2}]}
        actual = {"items": [{"id": "A", "value": True, "extra": 1}, {"id": "B", "value": 2.0}]}
        self.assertEqual(compare_expected_subset(expected, actual), [])

if __name__ == "__main__":
    unittest.main()
