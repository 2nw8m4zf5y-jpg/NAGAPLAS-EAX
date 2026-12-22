# RFC 8785 reference fixtures

This directory preserves six official reference input/output pairs from
[cyberphone/json-canonicalization](https://github.com/cyberphone/json-canonicalization)
at commit `32a48195b9b20fe67b1795e39e4509f14d860b45`.

The exact upstream input/output paths and Git blob identities are recorded per
case in `official_corpus_v1.json`. The upstream fixture data is licensed under
Apache-2.0; the corresponding license text is included as `LICENSE`.

The 100-million-number upstream release corpus is not downloaded or claimed as
executed. CI instead runs all 24 finite RFC 8785 Appendix B vectors, rejects
the Appendix B NaN/Infinity values, and compares 1,024 deterministic finite
IEEE-754 samples against the ECMAScript `JSON.stringify` number serializer.
