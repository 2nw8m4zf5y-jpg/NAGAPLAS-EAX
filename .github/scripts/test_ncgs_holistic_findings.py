import subprocess
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = ROOT / "docs" / "ncgs" / "source" / "schemas"
REVISION_DIR = ROOT / "docs" / "ncgs" / "source" / "revisions" / "Rev0.3.2-candidate-02"


def load_schema(name):
    return json.loads((SCHEMA_DIR / name).read_text(encoding="utf-8"))


def schema_at(schema_name, pointer):
    node = load_schema(schema_name)
    for part in pointer:
        node = node[part]
    return node


class NCGSHolisticFindingTests(unittest.TestCase):
    def test_f005_nested_unknown_property_counterexamples_are_accepted(self):
        # These are deliberate counterexamples against strict nested-object closure.
        # A passing assertion means the current schema accepts the probe property;
        # it does NOT mean that the schema policy is conformant.
        cases = [
            ("baseline-manifest.schema.json", ("properties", "contracts", "items"),
             {"contract_id": "NAGAPLAS-CGF-001", "revision": "0.3.2",
              "lifecycle_state": "PROPOSED", "spec_hash": "a" * 64,
              "meta_hash": "b" * 64, "transition_head": None}),
            ("contract-record.schema.json", ("properties", "ai_provenance"),
             {"provider": "OpenAI", "model_version": "GPT-6",
              "prompt_hash": "a" * 64, "tool_calls": []}),
            ("contract-record.schema.json", ("properties", "ai_provenance", "properties",
             "tool_calls", "items"),
             {"call_id": "call-1", "tool_name": "validator",
              "timestamp": "2026-12-13T10:00:00Z", "arguments_hash": "a" * 64,
              "result_hash": "b" * 64, "outcome": "SUCCESS"}),
            ("contract-record.schema.json", ("properties", "relations", "items"),
             {"relation_id": "rel-1", "relation_type": "GOVERNS",
              "target_id": "NAGAPLAS-PRODUCT-120", "target_revision": "0.1.0",
              "rationale": "scope relation", "owner": "owner"}),
            ("delegation-record.schema.json", ("properties", "scope", "items"),
             {"contract_id": "NAGAPLAS-CGF-001", "requirement_ids": ["NCGS-AC-001"]}),
            ("delegation-record.schema.json", ("properties", "signature"),
             {"algorithm": "Ed25519", "key_id": "key-1", "value": "signature"}),
            ("evidence-bundle.schema.json", ("properties", "source_identity"),
             {"repository": "owner/repo", "commit_sha": "a" * 40}),
            ("evidence-bundle.schema.json", ("properties", "execution"),
             {"command": "python -m unittest", "exit_code": 0,
              "stdout_ref": "artifact://stdout", "stderr_ref": "artifact://stderr",
              "environment": "CI"}),
            ("evidence-bundle.schema.json", ("properties", "artifact_refs", "items"),
             {"artifact_id": "artifact-1", "uri": "artifact://test",
              "sha256": "a" * 64, "media_type": "text/plain"}),
            ("human-review-attestation.schema.json", ("properties", "checklist_results", "items"),
             {"check_id": "CHK-001", "result": "PASS", "notes": "checked"}),
            ("human-review-attestation.schema.json", ("properties", "signature"),
             {"algorithm": "Ed25519", "key_id": "key-1", "value": "signature"}),
        ]
        for schema_name, pointer, fixture in cases:
            with self.subTest(schema=schema_name, pointer=pointer):
                sub_schema = schema_at(schema_name, pointer)
                self.assertEqual(sub_schema.get("type"), "object")
                self.assertNotIn("additionalProperties", sub_schema)
                probe = dict(fixture, __audit_unknown_field__="accepted-by-default")
                self.assertTrue(Draft202012Validator(sub_schema).is_valid(probe))

    def test_relation_schema_cannot_encode_all_normative_edge_fields(self):
        relation = schema_at("contract-record.schema.json", ("properties", "relations", "items"))
        declared = set(relation.get("properties", {}))
        self.assertNotIn("source_requirement_id", declared)
        self.assertNotIn("target_requirement_id", declared)
        self.assertNotIn("exit_condition", declared)

    def test_f013_bootstrap_cycle_under_final_baseline_interpretation(self):
        # Conditional finite-state model: if AC-022 "baseline validation" means
        # the same final manifest that AC-018 requires to contain an APPROVED
        # event, neither criterion can pass while the contract is PROPOSED.
        # This exposes an underspecified interpretation; it is not proof that
        # every possible provisional-baseline interpretation deadlocks.
        states = {"PROPOSED", "APPROVED"}
        reachable = {"PROPOSED"}
        changed = True
        while changed:
            changed = False
            for state in tuple(reachable):
                if state == "PROPOSED":
                    ac018_pass = state == "APPROVED"
                    ac022_pass = state == "APPROVED"
                    if ac018_pass and ac022_pass and "APPROVED" not in reachable:
                        reachable.add("APPROVED")
                        changed = True
        self.assertEqual(reachable, {"PROPOSED"})
        self.assertIn("APPROVED", states)

    def test_approval_decision_schema_is_absent_from_current_seven_schema_package(self):
        self.assertEqual(len(list(SCHEMA_DIR.glob("*.schema.json"))), 7)
        self.assertFalse((SCHEMA_DIR / "approval-decision.schema.json").exists())

    def test_rev032_source_snapshot_matches_git_blob_sha(self):
        manifest = json.loads((REVISION_DIR / "source-manifest.json").read_text(encoding="utf-8"))
        entry = next(item for item in manifest["files"]
                     if item["path"].endswith("NCGS_Contract_Governance_Standard_Rev0.3.2.md"))
        source_path = REVISION_DIR / "NCGS_Contract_Governance_Standard_Rev0.3.2.md"
        git_blob_sha = subprocess.check_output(
            ["git", "hash-object", "--no-filters", str(source_path)], text=True
        ).strip()
        self.assertEqual(git_blob_sha, entry["sha"])
        self.assertEqual(entry["sha"], manifest["source_contract_blob_sha"])

    def test_rev032_section_27_heading_matches_revision_identity(self):
        text = (REVISION_DIR / "NCGS_Contract_Governance_Standard_Rev0.3.2.md").read_text(encoding="utf-8")
        self.assertIn("## 27. Rev0.3.2 revision identity and external lifecycle record", text)
        self.assertIn("| Revision | 0.3.2 |", text)

    def test_rev032_contains_document_control_reconciliation(self):
        text = (REVISION_DIR / "NCGS_Contract_Governance_Standard_Rev0.3.2.md").read_text(encoding="utf-8")
        self.assertIn("29.1 Amendment to §9", text)
        self.assertIn("reviewer assignments", text)
        self.assertIn("MUST NOT be embedded as mutable fields in normative Markdown", text)


if __name__ == "__main__":
    unittest.main()
