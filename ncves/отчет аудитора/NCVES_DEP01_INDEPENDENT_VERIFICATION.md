# DEP-01 Independent Verification

Audited SUT SHA: 5ba6648a430c9b7909d5b8752aacbb352e1af378

Fixture blob: 9651d35b16be3f4846bb59cba72bdf9e73ad2279

Owner Decision Record 003 blob: 73a920f2729572bf9a59a829b7b83ae72703a522

The synthetic fixture preserves two original directed edges A→B and B→A, both CONSTRAINS / HARD_PREREQUISITE / strict=true. An independent pairwise mutual-reachability oracle, not the SUT SCC implementation, derives SCC={A,B}; expected disposition BLOCKED.

Fixture identity and edge metadata are verified. Current SUT execution at 5ba6648a430c9b7909d5b8752aacbb352e1af378 is NOT EXECUTED. Independent SUT-vs-oracle comparison is NOT VERIFIED. This remains a synthetic negative control, not a production dependency assertion.
