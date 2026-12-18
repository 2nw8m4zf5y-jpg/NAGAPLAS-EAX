# NCVES Rev0.3 preflight CI correction note

The first automated preflight run executed all 250 source/fixture-specification checks successfully (250 passed, 0 failed, 0 skipped) but the overall workflow failed because the report upload path did not match the runner output directory.

The runner now writes both generated JSON files under ncves/roadmap-rev03/generated-preflight/, and the workflow uploads that exact path. The earlier failed run is retained as historical evidence; it is not rewritten or deleted.

The corrected workflow must be observed at a new exact head SHA before the report/artifact stage can be marked verified.
