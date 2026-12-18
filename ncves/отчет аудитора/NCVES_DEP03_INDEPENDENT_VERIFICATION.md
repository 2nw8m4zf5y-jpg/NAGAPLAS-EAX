# DEP-03 Independent Verification

Audited SUT SHA: 5ba6648a430c9b7909d5b8752aacbb352e1af378

Required graph: A→B CONSTRAINS / HARD_PREREQUISITE / strict=true; B→A INFORMS / OPTIONAL_RELATIONSHIP / strict=false. Fourteen corruption variants are registered.

Static review confirms the adapter filters to strict hard-prerequisite edges before SCC evaluation and separately validates direction, relation semantics, owner-decision identity and source provenance.

Current-HEAD verdict: NOT EXECUTED / NOT VERIFIED. Historical corruption results from older revisions are not current evidence. Closure requires all 14 variants on exact 5ba6648a430c9b7909d5b8752aacbb352e1af378 with independent source/edge provenance checks.
