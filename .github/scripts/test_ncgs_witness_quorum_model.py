import itertools
import unittest

from ncgs_witness_quorum_model import (
    QuorumError,
    QuorumProfile,
    ReplicaEquivocation,
    ReplicaVoteLedger,
    minimum_intersection,
    minimum_safe_available_quorum,
    verify_quorum_certificate,
)


class WitnessQuorumModelTests(unittest.TestCase):
    def test_intersection_formula_matches_exhaustive_subsets_through_n7(self):
        for n in range(1, 8):
            universe = range(n)
            for q in range(1, n + 1):
                subsets = list(itertools.combinations(universe, q))
                observed = min(
                    len(set(left).intersection(right))
                    for left in subsets
                    for right in subsets
                )
                self.assertEqual(observed, minimum_intersection(n, q))

    def test_minimum_quorum_for_n4_f1_is_three(self):
        self.assertEqual(minimum_safe_available_quorum(4, 1), 3)

    def test_minimum_quorum_for_n7_f2_is_five(self):
        self.assertEqual(minimum_safe_available_quorum(7, 2), 5)

    def test_minimum_quorum_for_n8_f2_is_six(self):
        self.assertEqual(minimum_safe_available_quorum(8, 2), 6)

    def test_no_safe_available_quorum_when_n_below_3f_plus_1(self):
        self.assertIsNone(minimum_safe_available_quorum(3, 1))
        self.assertIsNone(minimum_safe_available_quorum(6, 2))

    def test_two_of_three_is_not_byzantine_safe_for_f1(self):
        profile = QuorumProfile(3, 1, 2)
        self.assertEqual(profile.intersection_lower_bound, 1)
        self.assertFalse(profile.safe_against_f_byzantine_replicas)
        self.assertTrue(profile.available_with_f_unavailable_replicas)
        self.assertFalse(profile.feasible)

    def test_three_of_four_is_safe_and_available_for_f1(self):
        profile = QuorumProfile(4, 1, 3)
        self.assertEqual(profile.intersection_lower_bound, 2)
        self.assertTrue(profile.safe_against_f_byzantine_replicas)
        self.assertTrue(profile.available_with_f_unavailable_replicas)
        self.assertTrue(profile.feasible)

    def test_two_of_three_is_valid_under_zero_byzantine_faults(self):
        profile = QuorumProfile(3, 0, 2)
        self.assertTrue(profile.feasible)

    def test_quorum_below_safe_minimum_is_rejected(self):
        profile = QuorumProfile(4, 1, 2)
        self.assertFalse(profile.feasible)

    def test_quorum_above_available_capacity_is_rejected(self):
        profile = QuorumProfile(4, 1, 4)
        self.assertFalse(profile.feasible)

    def test_minimum_quorum_profile_satisfies_both_constraints(self):
        for n in range(1, 13):
            for f in range(n):
                q = minimum_safe_available_quorum(n, f)
                if q is None:
                    self.assertLess(n, 3 * f + 1)
                else:
                    profile = QuorumProfile(n, f, q)
                    self.assertTrue(profile.safe_against_f_byzantine_replicas)
                    self.assertTrue(profile.available_with_f_unavailable_replicas)

    def test_vote_ledger_returns_same_vote_for_exact_retry(self):
        ledger = ReplicaVoteLedger("replica-a")
        first = ledger.vote("stream", 1, None, "digest-a")
        retry = ledger.vote("stream", 1, None, "digest-a")
        self.assertEqual(first, retry)

    def test_vote_ledger_rejects_equivocation_for_same_sequence(self):
        ledger = ReplicaVoteLedger("replica-a")
        ledger.vote("stream", 1, None, "digest-a")
        with self.assertRaises(ReplicaEquivocation):
            ledger.vote("stream", 1, None, "digest-b")

    def test_same_replica_can_vote_for_next_sequence(self):
        ledger = ReplicaVoteLedger("replica-a")
        first = ledger.vote("stream", 1, None, "digest-a")
        second = ledger.vote("stream", 2, "digest-a", "digest-b")
        self.assertEqual(first.sequence, 1)
        self.assertEqual(second.sequence, 2)

    def test_certificate_requires_q_distinct_replica_ids(self):
        profile = QuorumProfile(4, 1, 3)
        votes = tuple(
            ReplicaVoteLedger(f"r{i}").vote("stream", 1, None, "digest-a")
            for i in range(2)
        )
        with self.assertRaises(QuorumError):
            verify_quorum_certificate(votes, profile, "stream", 1, None, "digest-a")

    def test_duplicate_replica_ids_do_not_count_twice(self):
        profile = QuorumProfile(4, 1, 3)
        vote = ReplicaVoteLedger("r1").vote("stream", 1, None, "digest-a")
        with self.assertRaises(QuorumError):
            verify_quorum_certificate((vote, vote, vote), profile, "stream", 1, None, "digest-a")

    def test_certificate_rejects_conflicting_event_digest(self):
        profile = QuorumProfile(4, 1, 3)
        votes = tuple(
            ReplicaVoteLedger(f"r{i}").vote(
                "stream", 1, None, "digest-a" if i < 2 else "digest-b"
            )
            for i in range(3)
        )
        with self.assertRaises(QuorumError):
            verify_quorum_certificate(votes, profile, "stream", 1, None, "digest-a")

    def test_certificate_rejects_unsafe_quorum_profile(self):
        profile = QuorumProfile(3, 1, 2)
        votes = tuple(
            ReplicaVoteLedger(f"r{i}").vote("stream", 1, None, "digest-a")
            for i in range(2)
        )
        with self.assertRaises(QuorumError):
            verify_quorum_certificate(votes, profile, "stream", 1, None, "digest-a")

    def test_certificate_binds_previous_hash_and_sequence(self):
        profile = QuorumProfile(4, 1, 3)
        votes = tuple(
            ReplicaVoteLedger(f"r{i}").vote("stream", 2, "prev", "digest-a")
            for i in range(3)
        )
        self.assertTrue(
            verify_quorum_certificate(votes, profile, "stream", 2, "prev", "digest-a")
        )
        with self.assertRaises(QuorumError):
            verify_quorum_certificate(votes, profile, "stream", 2, "other", "digest-a")

    def test_quorum_parameters_reject_boolean_integer_aliases(self):
        with self.assertRaises(QuorumError):
            QuorumProfile(True, 0, 1)
        with self.assertRaises(QuorumError):
            QuorumProfile(4, True, 3)
        with self.assertRaises(QuorumError):
            QuorumProfile(4, 1, True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
