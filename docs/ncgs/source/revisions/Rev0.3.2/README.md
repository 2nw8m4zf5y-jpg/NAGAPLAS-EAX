# NAGAPLAS Contract Governance Standard (NCGS)

**Contract ID:** NAGAPLAS-CGF-001  
**Current proposed revision:** 0.3.2  
**Status:** PROPOSED / NOT OWNER-APPROVED

## Main contract
- `NCGS_Contract_Governance_Standard_Rev0.3.md`: retains the initial observed contract tree and adds immutable lifecycle identity, complete transition-event semantics and external approval-record controls.
- `NCGS_Contract_Governance_Standard_Rev0.2.md`: preserved prior proposal; contains the Rev0.2 amendments and governance schemas.
- `NCGS_Contract_Governance_Standard_Rev0.1.md`: preserved initial proposal.

## Package contents
- `templates/`: reusable contract authoring templates Rev0.1 and Rev0.2.
- `schemas/`: seven Draft 2020-12 schemas for metadata, transition events, evidence bundles, human review, delegation, revocation and baseline manifests.
- `tests/`: schema and contract-structure validation tests.

## Important boundaries
- The §26 tree is an observed inventory snapshot, not the canonical generated registry.
- Metadata sidecars, lifecycle event records, deterministic registry generation, typed graph validation and baseline-manifest generation remain incomplete.
- The NCGS proposal does not retroactively approve existing contracts or authorize implementation.
- English is the sole normative language; translations are informative only.
