# Proposed UITS Namespace and Source Authority for PRR

**Status:** PROPOSAL ONLY / NOT REGISTERED / NOT APPROVED  
**Purpose:** Provide a UITS-compatible identity contract for non-normative PRR records without changing the current UITS source snapshot.

## 1. Proposed source authority

| Field | Proposed value |
|---|---|
| `authority_id` | `AUTH-NCVES-EAX-RESEARCH` |
| `repository` | `2nw8m4zf5y-jpg/NAGAPLAS-EAX` |
| `role` | Non-normative NCVES research records and experiment provenance |
| `write_policy` | Feature branch only; PRR registry paths only; no normative register, NCGS or main writes |

This authority is not present in the pinned `source_authority_registry.json`. Its addition requires a controlled, owner-approved UITS registry revision.

## 2. Proposed namespace entry

| Field | Proposed value |
|---|---|
| `namespace_id` | `ncves-research-record` |
| `object_type` | `NCVES_RESEARCH_RECORD` |
| `native_id_pattern` | `^PRR-REC-[0-9a-f]{64}$` |
| `authority` | `NCVES Probability Research Registry v0.1.0` |
| `authority_class` | `ENGINEERING_CANDIDATE` |

The pattern is an executable regular expression and is intended for `re.fullmatch`, consistent with the current UITS validator.

## 3. Typed identity scopes

The UITS qualified identity key includes `scope`. PRR uses one object type and differentiates record kinds through scope:

- `PRR@0.1.0/REGISTRY`
- `PRR@0.1.0/METHOD`
- `PRR@0.1.0/BLOCKER`
- `PRR@0.1.0/DECISION`
- `PRR@0.1.0/HYPOTHESIS`
- `PRR@0.1.0/EXPERIMENT`
- `PRR@0.1.0/EVIDENCE`

The native ID is `PRR-REC-` plus SHA-256 over canonical `{record_kind, natural_key}`. UITS `native_identity_ref()` then derives the qualified reference from the full UITS key. The same namespace/object type pair is used for every PRR record, satisfying the current namespace validator's object-type equality rule.

## 4. Required activation sequence

1. Owner reviews and approves the proposed authority and namespace.
2. Update the canonical UITS authority and namespace registries in a separate controlled revision.
3. Supply the executable native-ID regex and pin exact source snapshot commit/blob bindings.
4. Run full Draft 2020-12 and semantic validation on the updated UITS bundle.
5. Independently audit the namespace, authority and source-binding proposal.
6. Only after those gates pass may PRR call `UITSStore.register_native()` for persistent PRR records.

No UITS registry file is changed by this PRR proposal. Until approval, all PRR references remain `PENDING_UITS_NAMESPACE_APPROVAL`; TEST/PROD allocation and registration remain disabled.
