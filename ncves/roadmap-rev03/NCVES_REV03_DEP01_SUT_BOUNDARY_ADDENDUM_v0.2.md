# DEP-01 SUT Boundary Addendum v0.2

**Mission:** NCVES-L4-AUDIT017-FULL-REMEDIATION-001  
**Candidate SHA:** `51ed50d841963978d61bc2e90d7b9e4673b4b9fc`  
**Manifest:** v2.94, blob `12d22d1599db6cccc9e421af8283077e46089e43`

## Scope contract

DEP-01 manifest binding requires `execution_class=SUT_EXECUTED` and `execution_scope=GRAPH_PROJECTION_ONLY`. The first records that production graph functions are invoked; the second limits what that invocation proves. A note cannot substitute for the binding field. Legacy v2.89 and earlier manifests are historical-only for current execution and acceptance.

## Data provenance

- SUT: SCC, cycle-presence and cyclic-edge-ID projections.
- Adapter: metadata assessment over fixture-derived normalized records.
- Engineering reference oracle: independent pairwise-reachability calculation and policy result.
- SUT case decision: absent/null.
- Oracle result: graph PASS, overall BLOCKED.
- Full original-edge preservation: NOT_VERIFIED.
- Owner authority: not externally authenticated.

## New real SUT-boundary regression coverage

1. Dropped input edge changes the production projection; the engineering oracle rejects it.
2. Reversed edge direction changes the production projection; the engineering oracle rejects it.
3. Duplicate edge identity is not silently normalized; the engineering oracle rejects it.
4. 120 seeded directed graphs compare production Tarjan SCC/cyclic-edge output with a pairwise-reachability reference algorithm that does not import production SCC code.

All four test methods passed in Preflight Run #411's 280-test Python regression suite. These tests prove graph projection behavior for the tested inputs, not persistence or complete original-edge record preservation.

## Final evidence

- Run #411: SUCCESS; 280/280 Python, 89/89 registry, 31/31 F-022, 250/250 preflight, 250/250 Level-2, 250/250 Level-3.
- Required PR Validation #94: SUCCESS.
- Artifact #17416910051, 829 entries, SHA-256 `623d2e41d920ba4298c84b3f6397d74a4755319e42137f9a837097fcad6fc75a`.
- Evidence hashes 250/250; fixture hashes 250/250; source pins 82/82.
- Independent semantic acceptance remains 0/250; Owner acceptance is not granted.

**Disposition:** Engineering boundary tests PASS. Full original-edge preservation remains NOT_VERIFIED. AUD-022-F-001 remains OPEN pending independent Auditor review and either actual production/persistence evidence or an Owner-authorized normative change.
