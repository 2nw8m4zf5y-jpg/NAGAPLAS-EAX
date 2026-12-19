# GigaChat bridge citation-regression correction 002

Classification: ENGINEERING TOOLING FIX / NOT AN NCVES RUNTIME CHANGE

## Observed failure

Fallback Run #75 / 50450693503, exact SHA 8e3cc484b7778c3c2fbbd12655af72de0dd439ce, failed 2 of 283 bridge tests.

The local-line manifest correction was right, but the new early integrity scan rejected malformed legacy citations before the existing append-only Finding Evidence Addendum logic could reconcile them. Two established tests require a valid addendum to supersede an invalid original locator for the same finding:
- test_bad_inline_range_is_superseded_only_by_valid_matching_finding_addendum
- test_finding_evidence_addendum_repairs_missing_and_reversed_citations

## Correction

At commit 15d18c22417fa8fcda6a7cc8509a25f251b8e3ef:
- `contract_citation_integrity_issues` gained `validate_bounds`;
- the early integrated scan validates malformed PART tokens and file identity, but defers range bounds to the existing addendum-aware validator;
- standalone integrity tests retain full local-line-manifest bounds validation;
- a regression test explicitly covers the early scan's deferred-bound behavior.

Read-back verified:
- runner blob: `f0f37bf9ee085d2586d945fdaeb1c53abd051509`
- test blob: `bac43c46665444abe8f8a085df2681503dc5aa90`

## Verification

- Static source/read-back: VERIFIED.
- Regression tests on commit 15d18c2: NOT YET EXECUTED.
- NCVES runtime: unchanged.
- GigaChat semantic verdict for NCGS-OBL-0002: NOT ACCEPTED / corrective review pending.
