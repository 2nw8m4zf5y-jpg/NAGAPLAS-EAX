# NCVES

**NAGAPLAS Unified Contract Verification & Engineering System**

- **Status:** Research bootstrap / not approved
- **System root:** `NAGAPLAS-EAX/ncves/`
- **Canonical contract root:** `Documents/contracts/canonical/`
- **Current mandate:** [NCVES v2.2 Architecture Mandate](NCVES_Architecture_Mandate_v2.2.md)

## Purpose

This directory is the dedicated home for the NCVES system architecture,
schemas, registries, verification engine, test fixtures, evidence
references, audit interfaces, and implementation documentation.

## Bootstrap boundary

The first phase builds and verifies NCVES itself. No individual
contract is selected or substantively analyzed during bootstrap.

The owner will select the contract scope only after reviewing and
accepting the NCVES bootstrap package.

## Governance

This is a research workspace. Nothing here is an approved normative
contract or production enforcement policy unless the owner explicitly
approves it. Work is performed on isolated research branches and
presented through Draft Pull Requests. Do not write directly to
`main`, modify canonical contract sources, or activate enforcement
without separate authorization.

## Initial contents

- `README.md` — system entry point and bootstrap boundary.
- `NCVES_Architecture_Mandate_v2.2.md` — integrated engineering,
  verification, audit, security, evidence, and acceptance mandate.

Additional directories and artifacts must be created only as the
architecture and implementation require them. Do not create empty
placeholders merely to imply completion.
