# NCVES Rev0.3.3 — AC-001 Independent Oracle Review Packet PART-008

Classification: NON-NORMATIVE AUDITOR NAVIGATION EXCERPT
Case: NCVES-RM-AC-001
Requirement: NCGS-AC-001
Oracle: NCVES-ORACLE-AC-001-REF-001
Status: IMPLEMENTED / CI PASS / INDEPENDENT REVIEW PENDING
Normative acceptance: NOT ISSUED

## Pinned source identity
- Repository: 2nw8m4zf5y-jpg/Documents
- Path: contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md
- Commit: ecbdbd8784aa63882b3ae900c39596fce8a330b3
- Blob: 2eab2b84e087d60aba96e736aa000d7ae119d95d
- EAX snapshot: ncves/roadmap-rev03/sources/SRC-NCGS-REV0.3.2.md

## Canonical source excerpts
0001 | SOURCE_IDENTITY | NCGS Rev0.3.2; exact commit and blob pinned above.
0002 | SOURCE_LOCATOR | §8.1, canonical line 266.
0003 | CANONICAL_SOURCE | Each contract MUST have exactly one current lifecycle state:
0004 | SOURCE_LOCATOR | §11.2, canonical lines 383-386.
0005 | CANONICAL_SOURCE | The repository MUST maintain a contract index with, at minimum:
0006 | CANONICAL_SOURCE | - contract ID and title;
0007 | CANONICAL_SOURCE | - subject family and refinement level;
0008 | CANONICAL_SOURCE | - current revision and lifecycle state;
0009 | CANONICAL_SOURCE | - owner and approver;
0010 | CANONICAL_SOURCE | - canonical repository/path and exact revision identity;
0011 | SOURCE_LOCATOR | Acceptance criteria, canonical lines 588-589.
0012 | CANONICAL_SOURCE | NCGS-AC-001 | Every contract has a unique stable ID and revision | Contract index/schema validation | NOT EXECUTED |
0013 | CANONICAL_SOURCE | NCGS-AC-002 | Every contract has one current lifecycle state and separate execution/evidence states | Metadata validation | NOT EXECUTED |

## SUT implementation excerpt
0014 | SUT_IMPLEMENTATION | def validate_contract_index(records: Iterable[Mapping[str, Any]]) -> list[str]:
0015 | SUT_IMPLEMENTATION |     records = [dict(x) for x in records]
0016 | SUT_IMPLEMENTATION |     seen_pairs: set[tuple[str, str]] = set()
0017 | SUT_IMPLEMENTATION |     current_by_contract: dict[str, int] = defaultdict(int)
0018 | SUT_IMPLEMENTATION |     errors: list[str] = []
0019 | SUT_IMPLEMENTATION |     for record in records:
0020 | SUT_IMPLEMENTATION |         cid, revision = record.get("contract_id"), record.get("revision")
0021 | SUT_IMPLEMENTATION |         if not cid or not revision:
0022 | SUT_IMPLEMENTATION |             errors.append("CONTRACT_ID_OR_REVISION_MISSING")
0023 | SUT_IMPLEMENTATION |             continue
0024 | SUT_IMPLEMENTATION |         pair = (str(cid), str(revision))
0025 | SUT_IMPLEMENTATION |         if pair in seen_pairs:
0026 | SUT_IMPLEMENTATION |             errors.append(f"DUPLICATE_CONTRACT_REVISION:{cid}:{revision}")
0027 | SUT_IMPLEMENTATION |         seen_pairs.add(pair)
0028 | SUT_IMPLEMENTATION |         if record.get("is_current_revision") is True:
0029 | SUT_IMPLEMENTATION |             current_by_contract[str(cid)] += 1
0030 | SUT_IMPLEMENTATION |     for cid, count in current_by_contract.items():
0031 | SUT_IMPLEMENTATION |         if count > 1:
0032 | SUT_IMPLEMENTATION |             errors.append(f"MULTIPLE_CURRENT_REVISIONS:{cid}")
0033 | SUT_IMPLEMENTATION |     return sorted(set(errors))
0034 | SOURCE_LOCATOR | SUT path ncves/engine/ncgs_conformance.py, lines 764-784, blob d07988811cca001bc61f251182799fc8aa2649d2.

## Original regression method excerpt
0035 | ORIGINAL_REGRESSION_TEST | def test_contract_index_rejects_duplicate_revision_and_multiple_current(self):
0036 | ORIGINAL_REGRESSION_TEST |     records = [
0037 | ORIGINAL_REGRESSION_TEST |         {"contract_id": "C-1", "revision": "1.0", "is_current_revision": True},
0038 | ORIGINAL_REGRESSION_TEST |         {"contract_id": "C-1", "revision": "1.0", "is_current_revision": True},
0039 | ORIGINAL_REGRESSION_TEST |         {"contract_id": "C-1", "revision": "2.0", "is_current_revision": True},
0040 | ORIGINAL_REGRESSION_TEST |     ]
0041 | ORIGINAL_REGRESSION_TEST |     errors = validate_contract_index(records)
0042 | ORIGINAL_REGRESSION_TEST |     self.assertIn("DUPLICATE_CONTRACT_REVISION:C-1:1.0", errors)
0043 | ORIGINAL_REGRESSION_TEST |     self.assertIn("MULTIPLE_CURRENT_REVISIONS:C-1", errors)
0044 | SOURCE_LOCATOR | Test path ncves/tests/test_ncgs_conformance.py, lines 539-547, blob 1798299cc6697c5efce551d377874da09cd32540.

## Review targets
- New oracle module: ncves/independent_oracles/ac001_contract_index.py
- Differential tests: ncves/tests/test_ac001_independent_oracle.py
- Oracle registry: ncves/roadmap-rev03/NCVES_REV03_INDEPENDENT_ORACLE_REGISTRY_v0.1.json

## Mandatory independent questions
1. Is the new oracle algorithmically independent from the SUT, or does it merely restate the same implementation?
2. Do the six differential tests cover the important edge cases without importing production code into the oracle?
3. Does the oracle reproduce the exact registered AC-001 vector and the SUT output?
4. Is MULTIPLE_CURRENT_REVISIONS semantically supported by NCGS-AC-001, or is it an additional derived invariant?
5. Does §8.1's "exactly one current lifecycle state" support a one-current-revision rule, or are those distinct dimensions?
6. Should the multiple-current-revision assertion be mapped to NCGS-AC-002 or held INSUFFICIENT pending owner clarification?
7. Distinguish computational agreement from source-semantic acceptance and formal NCVES case acceptance.

No normative, owner or PHASE/GATE acceptance is pre-authorized by this packet.
