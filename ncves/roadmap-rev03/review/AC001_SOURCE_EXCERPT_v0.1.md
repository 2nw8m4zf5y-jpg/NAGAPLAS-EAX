# Exact NCGS source excerpt for AC-001 review
Source: 2nw8m4zf5y-jpg/Documents / contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md
Commit: ecbdbd8784aa63882b3ae900c39596fce8a330b3
Blob: 2eab2b84e087d60aba96e736aa000d7ae119d95d

- §8.1, canonical line 266:
  "Each contract MUST have exactly one current lifecycle state:"
- §11.2, canonical lines 383-386:
  "The repository MUST maintain a contract index with, at minimum:"
  "- contract ID and title;"
  "- subject family and refinement level;"
  "- current revision and lifecycle state;"
  "- owner and approver;"
- Acceptance criteria, canonical lines 588-589:
  "NCGS-AC-001 | Every contract has a unique stable ID and revision | Contract index/schema validation | NOT EXECUTED |"
  "NCGS-AC-002 | Every contract has one current lifecycle state and separate execution/evidence states | Metadata validation | NOT EXECUTED |"

The source says exactly one current lifecycle state. It lists a current revision field. It does not explicitly say exactly one current revision. AC-001 and AC-002 are separate acceptance criteria.
