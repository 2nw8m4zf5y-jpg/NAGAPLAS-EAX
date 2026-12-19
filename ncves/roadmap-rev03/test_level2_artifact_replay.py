import unittest
from verify_level2_artifact_replay import compare_expected_subset

class Level2ExpectedObservationReplayTests(unittest.TestCase):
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
