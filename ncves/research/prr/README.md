# NCVES Probability Research Registry (PRR)

PRR is a non-normative research layer for NCVES. It records falsifiable hypotheses, experiments, duplicate dispositions, evidence provenance and decisions while leaving normative authority with NCVES and identity authority with UITS.

## Status

- Research-only implementation candidate.
- UITS-derived identity references are generated with the existing UITS primitive.
- The PRR namespace and source authority are proposed but not registered; identity records remain `PENDING_UITS_NAMESPACE_APPROVAL`.
- No production ID allocation, source write-back, NCVES status mutation, independent audit or owner acceptance is enabled.
- Initial campaign counts are zero. No 1000-hypothesis campaign is claimed.

## Commands

```sh
python -m pip install -r ncves/requirements-dev.txt
PYTHONPATH=. python -m ncves.research.prr.cli validate ncves/research/prr
PYTHONPATH=. python -m unittest discover -s ncves/research/prr/tests -p "test_*.py" -v
```

## Duplicate policy

Exact canonical fingerprints are deterministic. Mechanism/result fingerprints detect structural repeats. Token similarity only raises `NEEDS_REVIEW`; it is not semantic proof. Re-tests require new evidence and changed conditions. No duplicate is automatically executed.

## Registry files

- `PRR_MASTER_REGISTRY.json`
- `PRR_SCHEMA.json`
- `PRR_METHOD_CATALOG.json`
- `PRR_RESEARCH_STATE.json`
- `PRR_DUPLICATE_INDEX.json`
- `PRR_EVIDENCE_LEDGER.json`
- `PRR_EXPERIMENT_REGISTER.json`
- `PRR_DECISION_LOG.md`
- `PRR_ARCHITECTURE_CONTRACT.md`
- `PRR_VALIDATION_REPORT.md`
