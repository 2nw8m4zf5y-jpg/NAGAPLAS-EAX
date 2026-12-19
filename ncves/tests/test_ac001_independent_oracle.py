"""Differential tests for the independent NCGS-AC-001 reference oracle."""
from itertools import permutations
import unittest

from ncves.engine.ncgs_conformance import validate_contract_index
from ncves.independent_oracles.ac001_contract_index import (
    independent_contract_index_errors,
)


class AC001IndependentOracleTests(unittest.TestCase):
    @staticmethod
    def registered_case_records():
        # Exact vector from NCGSTraceabilityAndIdentityTests:
        # test_contract_index_rejects_duplicate_revision_and_multiple_current.
        return [
            {"contract_id": "C-1", "revision": "1.0", "is_current_revision": True},
            {"contract_id": "C-1", "revision": "1.0", "is_current_revision": True},
            {"contract_id": "C-1", "revision": "2.0", "is_current_revision": True},
        ]

    def assert_sut_matches_oracle(self, records):
        expected = independent_contract_index_errors(records)
        actual = validate_contract_index(records)
        self.assertEqual(expected, actual)
        return expected

    def test_registered_ac001_vector_matches_independent_oracle(self):
        expected = self.assert_sut_matches_oracle(self.registered_case_records())
        self.assertEqual(
            [
                "DUPLICATE_CONTRACT_REVISION:C-1:1.0",
                "MULTIPLE_CURRENT_REVISIONS:C-1",
            ],
            expected,
        )

    def test_duplicate_identity_is_rejected_even_when_not_current(self):
        records = [
            {"contract_id": "C-1", "revision": "1.0", "is_current_revision": False},
            {"contract_id": "C-1", "revision": "1.0", "is_current_revision": False},
        ]
        self.assertEqual(
            ["DUPLICATE_CONTRACT_REVISION:C-1:1.0"],
            self.assert_sut_matches_oracle(records),
        )

    def test_distinct_current_revisions_are_rejected(self):
        records = [
            {"contract_id": "C-1", "revision": "1.0", "is_current_revision": True},
            {"contract_id": "C-1", "revision": "2.0", "is_current_revision": True},
        ]
        self.assertEqual(
            ["MULTIPLE_CURRENT_REVISIONS:C-1"],
            self.assert_sut_matches_oracle(records),
        )

    def test_truthy_string_is_not_a_boolean_current_flag(self):
        records = [
            {"contract_id": "C-1", "revision": "1.0", "is_current_revision": "true"},
            {"contract_id": "C-1", "revision": "2.0", "is_current_revision": "true"},
        ]
        self.assertEqual([], self.assert_sut_matches_oracle(records))

    def test_missing_identity_fails_closed(self):
        records = [
            {"contract_id": None, "revision": "1.0", "is_current_revision": False},
            {"contract_id": "C-1", "revision": "", "is_current_revision": False},
        ]
        self.assertEqual(
            ["CONTRACT_ID_OR_REVISION_MISSING"],
            self.assert_sut_matches_oracle(records),
        )

    def test_registered_vector_is_permutation_invariant(self):
        records = self.registered_case_records()
        expected = independent_contract_index_errors(records)
        for candidate in permutations(records):
            self.assertEqual(expected, independent_contract_index_errors(candidate))
            self.assertEqual(expected, validate_contract_index(candidate))


if __name__ == "__main__":
    unittest.main()
