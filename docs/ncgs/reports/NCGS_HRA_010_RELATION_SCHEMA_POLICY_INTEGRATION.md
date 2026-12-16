# HRA-010 — Integration of NCGS relation-edge completeness with schema extension policies

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Finding: NCGS-F-010 / NCGS-F-007
Normative source: Documents/contracts/NCGS/NCGS_Contract_Governance_Standard_Rev0.3.md
Source commit: 3250d017b83ae67d3f2e97bdfa0fb4641f070054
Status: INTEGRATED CANDIDATE SETS / NOT NORMATIVE / OWNER POLICY OPEN

## 1. Integration issue

The original F-010 relation candidate added source_requirement_id, target_requirement_id and exit_condition but retained an open nested relation object and the older contract-record AI provenance constraints. The F-007 policy candidates close nested data objects and harmonize AI provenance fields. Using the candidates independently would leave inconsistent candidate schemas.

## 2. Integrated candidate schemas

Created:
- `contract-record-relations-strict.schema.json`: starts from the F-007 strict contract-record schema, then adds all F-010 relation completeness fields and closes the relation edge object.
- `contract-record-relations-namespaced-extensions.schema.json`: starts from the F-007 namespaced candidate, adds the F-010 fields and permits only `x-*` keys inside the optional relation `extensions` map.
- `contract-record-relations-policy-integration.json`: records source schema identities and candidate policy choices.

Both integrated schemas:
- require source_requirement_id, target_requirement_id and exit_condition;
- close unknown direct relation fields;
- preserve F-007 AI provenance minLength:1 harmonization;
- leave dependency_type optional, pending literal interpretation of §24.2 wording.

## 3. Tests

Added `.github/scripts/test_ncgs_relation_policy_integration.py` (9 methods):
- both integrated schemas pass Draft 2020-12 meta-validation;
- all three F-010 fields remain required;
- strict policy rejects unknown direct relation fields;
- namespaced policy rejects unknown direct fields, accepts x-* extensions and rejects unregistered keys;
- AI provenance minimum lengths remain harmonized;
- dependency_type remains explicitly optional in both candidates;
- both relation edge objects are closed against unknown direct fields.

## 4. Limits

This is candidate integration only. The owner must select strict vs namespaced extension policy. Whether dependency_type is mandatory on every edge remains underspecified. Reciprocity matrix and non-hard dependency resolution remain open under HRA-009. No Documents file changed.

## 5. Exact-head CI result

On EAX head `351b65676d360899ce35f766c178e15aa5c996b8`:
- Push run `49177737891`, job `151283061167`: SUCCESS; 341 tests in 0.640s.
- PR run `49177743557`, job `151283078163`: SUCCESS; 351 tests in 0.405s.
- All nine integrated relation-policy tests and 15 relation-oracle tests passed in both.
- PR merge checkout `24b13dd32b7570a5173d8cd07d7048f23ccc1781`, parents `46ffe107036aee3b8078387722dc10f7a75d6b98` + `351b65676d360899ce35f766c178e15aa5c996b8`; Git Data API confirms.

