# Semantic-case-review mode retry 004

Issue: #179
Mode: semantic_case_review
Case: NCVES-RM-NCGS-OBL-0002
Packet: ncves/roadmap-rev03/sources/PART-004.md
Previous run #95 / 50453023222 passed bridge regression tests but GigaChat cited derived atom lines 0008-0009 as if they were canonical source evidence, omitted source coverage, and returned SUPPORTED despite UNDERSPECIFIED normative strength.
The packet now marks canonical source excerpts with CANONICAL_SOURCE. The quality gate rejects derived-text citations and rejects a SUPPORTED verdict when the source has lowercase “must not” plus uppercase MUST NOT definitions but no explicit case-equivalence rule.
This retry is the final bounded attempt for this case in the current workflow. It does not modify NCVES runtime or canonical NCGS.
