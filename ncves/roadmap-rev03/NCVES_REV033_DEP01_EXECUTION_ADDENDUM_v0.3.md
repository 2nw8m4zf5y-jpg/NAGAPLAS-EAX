# NCVES Rev0.3 — DEP-01 Execution Addendum v0.3

**Mission:** NCVES-L4-SUPREME-REMEDIATION-002  
**Finding:** AUD-022-F-001  
**Tested source SHA:** `fb3a558af03ed4d80b0bc3c6aad95df48b82ea10`  
**Manifest:** v2.77, blob `62051d335bedc0269bc328a73fe54548b0ce8b5e`  
**CI:** Run #351 / `50731086392`, SUCCESS  
**Artifact:** #17408311743, SHA-256 `3de26b558c7f66c4ff408cd9f2aeeddd5cb703fd88e378e2b0dc1609f714a838`

## 1. Root cause

The previous DEP-01 adapter populated `observation.original_edges` by copying `raw_edges` from the same frozen test fixture. It also populated `observed_edge_ids` from those fixture records and derived `original_edges_preserved` by comparing fixture-derived values. This was a fixture echo, not an observation of records returned or persisted by the production SUT.

## 2. Inspected production data flow

1. `ncves/roadmap-rev03/adapters/dep01.py` reads the frozen fixture payload and creates normalized graph-edge inputs.
2. The adapter invokes the production dependency-graph implementation in `ncves/engine/dependency_graph.py`.
3. The inspected production API returns strongly connected components and cyclic-edge projections/IDs.
4. The inspected API does not return the complete original dependency-edge records with all metadata, nor did the inspected path expose a persisted record from which those original records could be read.
5. The adapter now records the actual SUT graph projections and sets `original_edge_preservation_status = NOT_VERIFIED`. It no longer publishes fixture copies as observed original records.

**Unknown:** whether a separate product persistence/API path outside the inspected production path can expose complete original edge records. No such capability is assumed or invented.

## 3. Corrected verification boundary

The independent engineering reference oracle uses pairwise reachability rather than importing the production Tarjan SCC implementation. It verifies the graph result and cyclic-edge IDs against the pinned synthetic fixture and checks the owner-decision content. It rejects fabricated original-edge observation fields.

The frozen fixture remains unchanged. Its expected-observation object still contains original edge records and an expected preservation flag. The functional runner and Level-2 replay exclude only these three unobservable fixture fields from SUT-output comparison:

- `original_edges`
- `observed_edge_ids`
- `original_edges_preserved`

Both runners require the SUT to report `original_edge_preservation_status = NOT_VERIFIED`. This is a scope limitation, not satisfaction of the original-record preservation requirement.

## 4. Adversarial regression coverage

The regression suite covers:
- reversed source/target direction;
- relation-type mutation;
- dependency-class mutation;
- strict-prerequisite mutation;
- edge-ID substitution;
- unknown edge insertion;
- duplicate edge insertion;
- missing input edge;
- missing cyclic-edge output;
- cyclic-edge ID substitution;
- fabricated original-edge observation claims;
- correct SCC with original-record provenance still unverified;
- metadata PASS not overriding invalid graph semantics;
- malformed graph fail-closed behavior;
- owner-decision blob mismatch;
- fixture authority not self-authenticating.

## 5. Exact evidence

- Run #351: 263/263 Python regression, 89/89 registry integration, 31/31 F-022 adversarial API.
- Structural preflight: 250/250.
- Level-2 replay: 250/250.
- Level-3 boundary: 250/250.
- Source pins: 82/82.
- Case-evidence hashes: 250/250.
- Fixture hashes: 250/250.
- F-022 evidence hashes: 31/31.
- Artifact SHA-256: `3de26b558c7f66c4ff408cd9f2aeeddd5cb703fd88e378e2b0dc1609f714a838`, independently recomputed from downloaded bytes.

DEP-01 evidence path: `generated-preflight/functional-evidence/ncves-4afdae106277457abaa5fb2218146433/NCVES-RM-DEP-01.json`  
DEP-01 evidence SHA-256: `9fe44cb0bfd11aa8f83d71ebe68358666270d383b4e8e57b96a58f135bae0ead`  
Fixture SHA-256: `d60a9c9e241b3140a7d5f6ead247d1cba0d096e861b136e7bf025eb76b1c3128`  
Fixture payload SHA-256: `472119ee4aa9fd6f70cda25689ee4d9f0fab97027a4ca13d479b2b6cb289524f`

## 6. Final engineering classification

- Graph result: **PASS**.
- Original-edge record preservation: **NOT VERIFIED**.
- Engineering reference oracle decision: **BLOCKED**.
- Owner authority authenticated by external trust source: **NO**.
- Independent Auditor verdict: **NOT EXECUTED**.
- Owner acceptance: **NOT GRANTED**.

AUD-022-F-001 remains open for independent Auditor retest and for product-level original-record observability evidence.
