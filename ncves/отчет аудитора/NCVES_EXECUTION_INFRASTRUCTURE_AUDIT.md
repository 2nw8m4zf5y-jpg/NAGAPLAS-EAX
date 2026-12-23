# NCVES Execution Infrastructure Audit

Verified: 250 unique frozen IDs; 250 manifest adapter bindings; four adapter callables; 44/44 source pins match actual Git blobs; 44/44 pins match workflow path filters. Historical #67 artifact has 250 evidence records and 250 fixtures; evidence, raw fixture, payload and source revision hashes match with zero mismatches.

Not verified: no NCVES workflow run for current HEAD 5ba6648a430c9b7909d5b8752aacbb352e1af378; no current-SHA functional execution; no independent oracle bindings/verdicts.

Classification defect: manifest v1.6 declares 250 SUT_EXECUTED, 0 CONTROL_OBSERVED, 0 SOURCE_CAPTURE_ONLY. Actual adapter operations support 85 SUT_EXECUTED, 17 CONTROL_OBSERVED, 148 SOURCE_CAPTURE_ONLY.

Manifest defect: source_pin_policy is a numeric-key object mapping character positions to individual characters, not a valid documented policy type. Current runner does not consume this field; explicit manifest schema/type validation is required.
