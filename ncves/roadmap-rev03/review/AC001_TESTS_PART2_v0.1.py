# Exact test excerpt from ncves/tests/test_ac001_independent_oracle.py (original lines 59-84).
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
        self.assertEqual(["CONTRACT_ID_OR_REVISION_MISSING"],
                         self.assert_sut_matches_oracle(records))

    def test_registered_vector_is_permutation_invariant(self):
        records = self.registered_case_records()
        expected = independent_contract_index_errors(records)
        for candidate in permutations(records):
            self.assertEqual(expected, independent_contract_index_errors(candidate))
            self.assertEqual(expected, validate_contract_index(candidate))
