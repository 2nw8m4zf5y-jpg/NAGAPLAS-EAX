# Exact test excerpt from ncves/tests/test_ac001_independent_oracle.py (original lines 1-58).
from itertools import permutations
import unittest
from ncves.engine.ncgs_conformance import validate_contract_index
from ncves.independent_oracles.ac001_contract_index import (
    independent_contract_index_errors,
)

class AC001IndependentOracleTests(unittest.TestCase):
    @staticmethod
    def registered_case_records():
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
        self.assertEqual([
            "DUPLICATE_CONTRACT_REVISION:C-1:1.0",
            "MULTIPLE_CURRENT_REVISIONS:C-1",
        ], expected)

    def test_duplicate_identity_is_rejected_even_when_not_current(self):
        records = [
            {"contract_id": "C-1", "revision": "1.0", "is_current_revision": False},
            {"contract_id": "C-1", "revision": "1.0", "is_current_revision": False},
        ]
        self.assertEqual(["DUPLICATE_CONTRACT_REVISION:C-1:1.0"],
                         self.assert_sut_matches_oracle(records))

    def test_distinct_current_revisions_are_rejected(self):
        records = [
            {"contract_id": "C-1", "revision": "1.0", "is_current_revision": True},
            {"contract_id": "C-1", "revision": "2.0", "is_current_revision": True},
        ]
        self.assertEqual(["MULTIPLE_CURRENT_REVISIONS:C-1"],
                         self.assert_sut_matches_oracle(records))
