# NCGS Rev0.3.2 — AC-018 Sequence Research Analysis v0.1

**Classification:** DERIVED RESEARCH / NON-NORMATIVE / NOT APPROVED  
**Research Mode:** ODR-NCVES-004 limited pilot  
**Decision dependency:** ODR-NCVES-002 (Option C)  
**Source repository:** `2nw8m4zf5y-jpg/Documents`  
**Exact source commit:** `ecbdbd8784aa63882b3ae900c39596fce8a330b3`  
**Exact source path:** `contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md`  
**Exact source blob:** `2eab2b84e087d60aba96e736aa000d7ae119d95d`  
**Source document size observed:** 76,460 characters; 1,068 lines  
**Research artifact root:** `NAGAPLAS-EAX/ncves/research-mode/ncgs-rev0.3.2/`

## 1. Executive finding

**AC-018 ordinary sequencing is NOT UNAMBIGUOUSLY ESTABLISHED by Rev0.3.2.** A plausible post-approval/pre-activation manifest sequence can be inferred from §§24.3 and 24.6, but §19's conformance rule and the narrowly scoped §24.10 exception create an unresolved question about whether AC-018 must pass before owner approval for revisions after Rev0.2.0.

ODR-NCVES-002 therefore remains **BLOCKED PENDING CONTROLLED NCGS AMENDMENT OR EXPLICIT SOURCE-GROUNDED OWNER INTERPRETATION**. This research does not close the gate.

## 2. Exact source clauses

### 2.1 §19, lines 582–604 — conformance criteria

- NCGS may be considered conformant only when all mandatory criteria have evidence.
- NCGS-AC-001 through AC-015 are listed as NOT EXECUTED.
- The section says NCGS MUST remain PROPOSED until owner approval.
- It does not expressly define whether AC-018 is a precondition to the APPROVED transition or only to ACTIVE.

### 2.2 §24.3, lines 690–719 — lifecycle transitions

- IN_REVIEW → APPROVED guard: authorized owner decision, zero open BLOCKING conflicts, required reviews complete, exact spec_hash match, AI attestation where applicable.
- APPROVED → ACTIVE guard: valid baseline manifest, zero BLOCKING conflicts, hard prerequisites ACTIVE or covered by approved bootstrap.
- The transition table does not explicitly state whether every AC criterion must pass before the APPROVED transition.
- It does make a valid baseline manifest mandatory for activation.

### 2.3 §24.6, lines 752–758 — manifest contents and determinism

A baseline manifest records:
- registry snapshot;
- every registered contract ID, revision and lifecycle state;
- active normative set;
- unresolved conflicts;
- dependency graph status;
- spec_hash and meta_hash values;
- event-chain heads.

It MUST distinguish ACTIVE from PROPOSED, IN_REVIEW, APPROVED-but-not-ACTIVE, DEPRECATED, SUPERSEDED and WITHDRAWN. This explicitly permits the manifest to represent an approved contract that is not yet active. Deterministic sorting and JCS hashing are also prescribed.

### 2.4 §24.9, lines 780–794 — AC-018

NCGS-AC-018 requires a deterministic baseline manifest generated and validated for the initial approved contract set. Its initial status is NOT EXECUTED. The clause does not itself specify the point in the lifecycle at which the manifest must be generated.

### 2.5 §24.10, lines 796–804 — one-time Rev0.2.0 exception

- The exception is explicitly limited to initial ratification of NCGS Rev0.2.0.
- It permits owner approval only after AC-001…017 and AC-019…022 have independently recorded PASS evidence.
- AC-018 is then completed within 24 hours after approval and is mandatory for APPROVED → ACTIVE.
- Its manifest explicitly includes the exact Rev0.2.0 spec_hash, approval record and APPROVED event.
- The clause expressly says the exception is not reusable for later NCGS revisions.

This is strong evidence that the author intended a post-approval/pre-activation sequence for Rev0.2.0 only. It does not authorize applying that sequence to Rev0.3.2.

### 2.6 §24.11, lines 806–810 — adoption order

The adoption list includes metadata sidecars, deterministic index generation, tests, graph validation, revocation, delegation, AI attestation, two pilot contracts, baseline manifest generation and CI integration. It does not define the AC-018/owner-approval order for Rev0.3.2 or later.

### 2.7 §27, lines 1005–1017 — external lifecycle records

The document points to:
- metadata: `contracts/NCGS/NAGAPLAS-CGF-001.meta.json`;
- events: `contracts/NCGS/events/`.

It states that missing, invalid, stale or unverifiable records prohibit treating NCGS as APPROVED or ACTIVE.

## 3. Why the order remains ambiguous

Two readings remain possible:

**Reading A — AC-018 before approval.** §19 says NCGS is conformant only when all mandatory criteria have evidence. If conformance is required before owner approval, AC-018 must pass first. However, the manifest is a snapshot of registry states and event-chain heads, and a later approval event changes those inputs. Rev0.3.2 does not explain whether the pre-approval manifest remains valid after that change.

**Reading B — approval before AC-018, activation after AC-018.** §24.3's explicit APPROVED transition guard does not list AC-018; §24.6 explicitly represents APPROVED-but-not-ACTIVE; and §24.3 requires the manifest only for APPROVED → ACTIVE. This supports a post-approval/pre-activation manifest. But §24.10 grants that exact sequence as a one-time exception only for Rev0.2.0 and says it is not reusable.

Neither reading can be elevated to a normative rule by an engineering agent. The gap is a real sequencing ambiguity, not permission to silently extend §24.10.

## 4. Recommended controlled resolution

Prepare a controlled amendment that replaces the one-time-only sequencing language with an explicit general bootstrap protocol for future revisions, without silently reusing the Rev0.2.0 exception.

Recommended sequence for owner review:

1. Complete the applicable pre-approval criteria, independent reviews, metadata, graph and evidence requirements; preserve any criteria not yet met as explicit blockers.
2. The authorized owner approves the exact revision and spec_hash under the ordinary §24.3 transition, while the revision remains non-ACTIVE.
3. Generate the baseline manifest from the post-approval registry/event snapshot. Include the exact NCGS revision and its APPROVED event; classify it as APPROVED-but-not-ACTIVE; include only independently verified ACTIVE contracts in active_normative_set.
4. Validate deterministic serialization, JCS digests, registry snapshot digest, graph state, conflicts, contract revisions, metadata hashes and event-chain heads. AC-018 PASS is bound to this exact manifest and snapshot.
5. If validation fails, NCGS remains APPROVED but NOT ACTIVE. Preserve the failed attempt and correct the underlying evidence; do not activate by timeout or silence.
6. Only after AC-018 PASS and all APPROVED → ACTIVE guards pass may a separate activation event be appended.
7. Preserve the pre-activation manifest as the evidence used for activation. Generate a new post-activation baseline snapshot for subsequent consumers; do not retroactively rewrite the activation manifest.

This protocol must be expressed as a formal amendment, including manifest freshness semantics, the relationship between AC-018 and conformance, and whether approval is permitted while AC-018 is pending. Until approved, this is only a proposal.

## 5. Pinned source-tree inventory result

The exact Documents source commit contains 11 tree entries total:
- 5 Markdown contract files under `contracts/canonical/`;
- 3 prompt files under `Prompts/`;
- 3 directory entries.

The pinned tree does **not** contain:
- `schemas/contract-record.schema.json`;
- `contracts/NCGS/NAGAPLAS-CGF-001.meta.json`;
- any `contracts/NCGS/events/` records;
- a generated contract registry/index;
- a baseline manifest;
- an evidence bundle demonstrating AC-018 PASS.

The source file's §27 metadata/event paths also differ from the actual source file location `contracts/canonical/`. This is a path/inventory gap requiring controlled reconciliation; do not guess a replacement location.

This finding is limited to the exact pinned Documents commit. It does not claim that no such artifacts exist in every other branch, repository, or external system.

## 6. Status and non-claims

- AC-018 source interpretation: **AMBIGUOUS / CONTROLLED AMENDMENT REQUIRED**.
- ODR-NCVES-002: **DECIDED OPTION C / GATE REMAINS BLOCKED**.
- AC-018 execution: **NOT EXECUTED**.
- AC-001…022 execution: **NOT EXECUTED in this research**.
- NCGS lifecycle: **UNKNOWN / NOT VERIFIED**.
- NCGS APPROVED/ACTIVE: **NOT ESTABLISHED**.
- Normative Mode: **OFF**.
- No NCGS source text was changed.
- No contract was approved or activated.
- No independent audit was performed.

## 7. Reproducibility

All clause references above are line numbers in the exact pinned source blob. Re-run the source-tree inventory against the exact commit before relying on any path-absence statement. A future source revision requires a new analysis and new source pin; it must not overwrite this record.
