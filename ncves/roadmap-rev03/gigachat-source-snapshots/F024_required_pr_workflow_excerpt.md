# Exact bounded source packet

Original source: `.github/workflows/ncves-required-pr-validation.yml`
Original Git blob SHA: `a8a8628fc7c018a84af4359303c11d3ae8842f4c`
Original source commit: `2be636b87f8a2c37831b79cf49a2c0683376971f`
Original source ranges: 1-45

Original source line numbers are preserved below. 

```text
--- ORIGINAL SOURCE LINES 1-45 ---
0001 | name: NCVES Required PR Validation
0002 | 
0003 | on:
0004 |   pull_request:
0005 |     branches:
0006 |       - main
0007 |       - engineering/ncves-audit014-f019-level4-20261220
0008 |     types:
0009 |       - opened
0010 |       - synchronize
0011 |       - reopened
0012 |       - ready_for_review
0013 | 
0014 | permissions:
0015 |   contents: read
0016 | 
0017 | concurrency:
0018 |   group: ncves-required-pr-validation-${{ github.event.pull_request.number }}-${{ github.sha }}
0019 |   cancel-in-progress: false
0020 | 
0021 | jobs:
0022 |   validate:
0023 |     name: NCVES required PR validation
0024 |     runs-on: ubuntu-latest
0025 |     timeout-minutes: 15
0026 |     permissions:
0027 |       contents: read
0028 |     steps:
0029 |       - name: Checkout PR merge revision
0030 |         uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803
0031 |         with:
0032 |           persist-credentials: false
0033 |           fetch-depth: 0
0034 |       - name: Set up Python 3.14
0035 |         uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1
0036 |         with:
0037 |           python-version: "3.14"
0038 |       - name: Install NCVES registry validation dependencies
0039 |         run: python -m pip install -r ncves/requirements-dev.txt
0040 |       - name: Validate NCVES Python syntax
0041 |         run: python -m compileall -q -x 'review/' ncves/roadmap-rev03 ncves/engine
0042 |       - name: Execute NCVES regression suite
0043 |         run: python -m unittest discover -s ncves/roadmap-rev03 -p "test_*.py" -v
0044 |       - name: Execute NCVES registry integration suite
0045 |         run: PYTHONPATH=. python -m unittest discover -s ncves/tests -p "test_*.py" -v
```
