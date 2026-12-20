# NCVES Level 8 Capacity Benchmark Specification v0.1

**Status:** SPECIFIED / NOT EXECUTED.

## Dataset sizes

Benchmark independently at 120, 500, 1,000 and 5,000 synthetic requirements. Larger sizes are exploratory only after measured capacity supports them. These values are validation targets, not claims about existing contract sizes.

## Required dataset properties

Each golden dataset has known source documents, expected requirement IDs, atomicity decisions, exact locators, typed dependencies, contradiction cases, research source metadata, lifecycle transitions and expected evidence invalidations. Include tables, appendices, footnotes, cross-references, malformed documents and unprocessed visual content.

## Metrics

- raw-byte ingestion throughput;
- text/structure extraction completeness;
- requirement identification precision and recall;
- classification accuracy;
- duplicate and unclassified rates;
- exact source-location coverage;
- dependency precision and recall;
- contradiction precision/recall;
- work queue throughput and latency;
- p50/p95/p99 processing latency;
- CPU, memory, storage and network use;
- retry/failure/dead-letter rates;
- restart recovery time;
- stale-evidence detection rate;
- idempotency and concurrency conflict rates.

## Benchmark controls

Thresholds are registered before running a benchmark. Dataset seed, expected output digest, parser/model/tool versions, environment, commit SHA and resource ceilings are recorded. No threshold may be relaxed after observing results without a versioned rationale and review.

## Acceptance

No 100% semantic completeness claim from parsing alone. Any unsupported diagram, footnote, embedded object or extraction warning remains visible. Report measured limits and failure envelopes, not extrapolated capacity.
