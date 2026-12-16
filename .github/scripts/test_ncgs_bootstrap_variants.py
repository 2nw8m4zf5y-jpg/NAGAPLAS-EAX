import unittest
from ncgs_bootstrap_model import Policy, reachable, policy_options

class BootstrapVariantTests(unittest.TestCase):
    def test_option_a_does_not_authorize_rev032_exception(self):
        self.assertIsNone(reachable(policy_options()["A"])[0])
    def test_option_b_alone_does_not_resolve_final_manifest_cycle(self):
        self.assertIsNone(reachable(policy_options()["B"])[0])
    def test_option_c_alone_does_not_resolve_exception_scope(self):
        self.assertIsNone(reachable(policy_options()["C"])[0])
    def test_combined_b_and_c_does_not_reuse_rev020_exception_for_rev032(self):
        self.assertIsNone(reachable(policy_options()["B+C"])[0])

    def test_one_time_exception_is_available_only_for_exact_rev020(self):
        policy=Policy("0.2.0","0.2.0",True,"provisional")
        self.assertEqual(reachable(policy)[0],(
            "generate_candidate","validate_two_pilots","owner_approve_exact_revision",
            "generate_final_manifest","activate"))
    def test_activation_is_never_reachable_without_owner_approval_and_final_manifest(self):
        for p in policy_options().values():
            trace,_=reachable(p)
            if trace is not None:
                self.assertLess(trace.index("owner_approve_exact_revision"),trace.index("activate"))
                self.assertLess(trace.index("generate_final_manifest"),trace.index("activate"))
    def test_candidate_precedes_distinct_final_manifest_on_rev020_exception_path(self):
        trace,_=reachable(Policy("0.2.0","0.2.0",True,"provisional"))
        self.assertLess(trace.index("generate_candidate"),trace.index("generate_final_manifest"))
    def test_later_revision_cannot_inherit_one_time_exception(self):
        p=Policy("0.3.3","0.3.2",True,"provisional")
        self.assertIsNone(reachable(p)[0])

if __name__=="__main__":
    unittest.main(verbosity=2)
