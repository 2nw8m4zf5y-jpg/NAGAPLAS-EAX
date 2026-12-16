from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from ncgs_semantic_revision_diff_oracle import validate_semantic_revision_diff

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "docs/ncgs/candidate/semantic-revision-diff-candidate.schema.json").read_text())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def section_hash(source, section_id):
    import ncgs_semantic_revision_diff_oracle as oracle
    return sha(oracle._extract_sections(source)[section_id])


def base_manifest(before, after, *, classification, impact, from_revision="0.3.2", to_revision="0.3.3"):
    import ncgs_semantic_revision_diff_oracle as oracle
    before_sections = oracle._extract_sections(before)
    after_sections = oracle._extract_sections(after)
    changed = sorted(k for k in set(before_sections) | set(after_sections)
                     if before_sections.get(k) != after_sections.get(k))
    items = []
    for key in changed:
        items.append({
            "section_id": key,
            "before_section_sha256": sha(before_sections[key]) if key in before_sections else None,
            "after_section_sha256": sha(after_sections[key]) if key in after_sections else None,
            "semantic_impact": impact,
            "impact_rationale_ref": "evidence://impact/" + key,
            "affected_requirement_ids": ["NCGS-REQ-" + key.replace(".", "-")] if impact != "NON_NORMATIVE" else [],
        })
    return {
        "contract_id":"NAGAPLAS-CGF-001",
        "from_revision":from_revision,
        "to_revision":to_revision,
        "predecessor_revision":from_revision,
        "declared_change_classification":classification,
        "before_source_sha256":sha(before),
        "after_source_sha256":sha(after),
        "change_record_ref":"change://CHG-001",
        "approval_decision_ref":"decision://D-001",
        "reviewer_refs":["reviewer://R-001"],
        "changed_sections":items,
        "transitive_impact_status":"INSPECTED",
        "transitive_impact_refs":["impact://graph/001"],
    }


class SemanticRevisionDiffTests(unittest.TestCase):
    def setUp(self):
        self.before = b"# Contract\n\n## 1. Scope\nOld scope.\n\n## 2. Rules\nSame.\n"
        self.after = b"# Contract\n\n## 1. Scope\nNew incompatible scope.\n\n## 2. Rules\nSame.\n"
        self.minor_after = b"# Contract\n\n## 1. Scope\nOptional backward-compatible addition.\n\n## 2. Rules\nSame.\n"
        self.patch_after = b"# Contract\n\n## 1. Scope\nScope wording clarified without semantic change.\n\n## 2. Rules\nSame.\n"

    def test_valid_major_change_requires_migration_consumer_tests_and_owner_approval(self):
        manifest = base_manifest(self.before,self.after,classification="MAJOR",impact="BREAKING",
                                 from_revision="0.3.2",to_revision="1.0.0")
        manifest.update({"migration_strategy_ref":"migration://M-001","consumer_inventory_ref":"inventory://C-001",
                         "regression_test_refs":["test://T-001"],"compatibility_test_refs":["test://T-002"],
                         "owner_approval_ref":"owner-decision://OD-001"})
        self.assertEqual(validate_semantic_revision_diff(self.before,self.after,manifest),())

    def test_valid_minor_change_requires_compatibility_impact_and_tests(self):
        manifest = base_manifest(self.before,self.minor_after,classification="MINOR",impact="BACKWARD_COMPATIBLE",
                                 from_revision="0.3.2",to_revision="0.4.0")
        manifest.update({"compatibility_impact_ref":"compatibility://C-001","compatibility_test_refs":["test://T-002"]})
        self.assertEqual(validate_semantic_revision_diff(self.before,self.minor_after,manifest),())

    def test_valid_patch_change_requires_explicit_no_semantic_change_review(self):
        manifest = base_manifest(self.before,self.patch_after,classification="PATCH",impact="NON_NORMATIVE")
        manifest["editorial_no_semantic_change_ref"]="review://editorial-001"
        self.assertEqual(validate_semantic_revision_diff(self.before,self.patch_after,manifest),())

    def test_breaking_impact_cannot_be_declared_patch(self):
        manifest=base_manifest(self.before,self.after,classification="PATCH",impact="BREAKING",
                               from_revision="0.3.2",to_revision="0.3.3")
        manifest.update({"migration_strategy_ref":"m","consumer_inventory_ref":"c","regression_test_refs":["r"],
                         "compatibility_test_refs":["c"],"owner_approval_ref":"o"})
        self.assertIn("DECLARED_CHANGE_CLASSIFICATION_DOES_NOT_MATCH_IMPACT",
                      validate_semantic_revision_diff(self.before,self.after,manifest))

    def test_backward_compatible_impact_cannot_be_declared_patch(self):
        manifest=base_manifest(self.before,self.minor_after,classification="PATCH",impact="BACKWARD_COMPATIBLE")
        manifest["editorial_no_semantic_change_ref"]="review://r"
        self.assertIn("DECLARED_CHANGE_CLASSIFICATION_DOES_NOT_MATCH_IMPACT",
                      validate_semantic_revision_diff(self.before,self.minor_after,manifest))

    def test_non_normative_change_cannot_be_declared_minor(self):
        manifest=base_manifest(self.before,self.patch_after,classification="MINOR",impact="NON_NORMATIVE")
        manifest.update({"compatibility_impact_ref":"c","compatibility_test_refs":["t"]})
        self.assertIn("DECLARED_CHANGE_CLASSIFICATION_DOES_NOT_MATCH_IMPACT",
                      validate_semantic_revision_diff(self.before,self.patch_after,manifest))

    def test_missing_changed_section_is_rejected(self):
        manifest=base_manifest(self.before,self.after,classification="MAJOR",impact="BREAKING",
                               from_revision="0.3.2",to_revision="1.0.0")
        manifest.update({"migration_strategy_ref":"m","consumer_inventory_ref":"c","regression_test_refs":["r"],
                         "compatibility_test_refs":["c"],"owner_approval_ref":"o"})
        manifest["changed_sections"]=[]
        self.assertIn("CHANGED_SECTIONS_REQUIRED",validate_semantic_revision_diff(self.before,self.after,manifest))

    def test_unlisted_source_section_change_is_rejected(self):
        manifest=base_manifest(self.before,self.after,classification="MAJOR",impact="BREAKING",
                               from_revision="0.3.2",to_revision="1.0.0")
        manifest.update({"migration_strategy_ref":"m","consumer_inventory_ref":"c","regression_test_refs":["r"],
                         "compatibility_test_refs":["c"],"owner_approval_ref":"o"})
        manifest["changed_sections"].pop()
        self.assertTrue(any(x.startswith("UNDECLARED_CHANGED_SECTION:") for x in
                            validate_semantic_revision_diff(self.before,self.after,manifest)))

    def test_unchanged_or_invented_section_cannot_be_listed_as_changed(self):
        manifest=base_manifest(self.before,self.after,classification="MAJOR",impact="BREAKING",
                               from_revision="0.3.2",to_revision="1.0.0")
        manifest.update({"migration_strategy_ref":"m","consumer_inventory_ref":"c","regression_test_refs":["r"],
                         "compatibility_test_refs":["c"],"owner_approval_ref":"o"})
        manifest["changed_sections"].append({
            "section_id":"2","before_section_sha256":section_hash(self.before,"2"),
            "after_section_sha256":section_hash(self.after,"2"),"semantic_impact":"BREAKING",
            "impact_rationale_ref":"evidence://extra","affected_requirement_ids":["REQ-2"]})
        self.assertIn("DECLARED_SECTION_UNCHANGED_OR_UNKNOWN:2",
                      validate_semantic_revision_diff(self.before,self.after,manifest))

    def test_source_hash_mismatch_is_rejected(self):
        manifest=base_manifest(self.before,self.after,classification="MAJOR",impact="BREAKING",
                               from_revision="0.3.2",to_revision="1.0.0")
        manifest.update({"migration_strategy_ref":"m","consumer_inventory_ref":"c","regression_test_refs":["r"],
                         "compatibility_test_refs":["c"],"owner_approval_ref":"o"})
        manifest["before_source_sha256"]="0"*64
        self.assertIn("BEFORE_SOURCE_SHA256_MISMATCH",
                      validate_semantic_revision_diff(self.before,self.after,manifest))

    def test_section_hash_mismatch_is_rejected(self):
        manifest=base_manifest(self.before,self.after,classification="MAJOR",impact="BREAKING",
                               from_revision="0.3.2",to_revision="1.0.0")
        manifest.update({"migration_strategy_ref":"m","consumer_inventory_ref":"c","regression_test_refs":["r"],
                         "compatibility_test_refs":["c"],"owner_approval_ref":"o"})
        manifest["changed_sections"][0]["after_section_sha256"]="f"*64
        self.assertTrue(any(x.startswith("AFTER_SECTION_SHA256_MISMATCH:") for x in
                            validate_semantic_revision_diff(self.before,self.after,manifest)))

    def test_unknown_semantic_impact_fails_closed(self):
        manifest=base_manifest(self.before,self.after,classification="PATCH",impact="UNKNOWN")
        manifest["editorial_no_semantic_change_ref"]="review://r"
        self.assertTrue(any(x.startswith("SEMANTIC_IMPACT_UNRESOLVED:") for x in
                            validate_semantic_revision_diff(self.before,self.after,manifest)))

    def test_breaking_change_missing_migration_or_owner_approval_fails(self):
        manifest=base_manifest(self.before,self.after,classification="MAJOR",impact="BREAKING",
                               from_revision="0.3.2",to_revision="1.0.0")
        errors=validate_semantic_revision_diff(self.before,self.after,manifest)
        self.assertIn("MIGRATION_STRATEGY_REF_REQUIRED",errors)
        self.assertIn("CONSUMER_INVENTORY_REF_REQUIRED",errors)
        self.assertIn("OWNER_APPROVAL_REF_REQUIRED",errors)
        self.assertIn("REGRESSION_TEST_REFS_REQUIRED",errors)
        self.assertIn("COMPATIBILITY_TEST_REFS_REQUIRED",errors)

    def test_version_increment_must_match_derived_impact(self):
        manifest=base_manifest(self.before,self.after,classification="MAJOR",impact="BREAKING",
                               from_revision="0.3.2",to_revision="0.4.0")
        manifest.update({"migration_strategy_ref":"m","consumer_inventory_ref":"c","regression_test_refs":["r"],
                         "compatibility_test_refs":["c"],"owner_approval_ref":"o"})
        self.assertIn("VERSION_INCREMENT_DOES_NOT_MATCH_SEMANTIC_IMPACT",
                      validate_semantic_revision_diff(self.before,self.after,manifest))

    def test_predecessor_must_match_source_revision(self):
        manifest=base_manifest(self.before,self.after,classification="MAJOR",impact="BREAKING",
                               from_revision="0.3.2",to_revision="1.0.0")
        manifest.update({"migration_strategy_ref":"m","consumer_inventory_ref":"c","regression_test_refs":["r"],
                         "compatibility_test_refs":["c"],"owner_approval_ref":"o"})
        manifest["predecessor_revision"]="0.3.1"
        self.assertIn("PREDECESSOR_REVISION_MISMATCH",
                      validate_semantic_revision_diff(self.before,self.after,manifest))

    def test_duplicate_section_identifiers_are_rejected(self):
        before=b"## 1. Scope\nA\n## 1. Duplicate\nB\n"
        with self.assertRaisesRegex(ValueError,"DUPLICATE_SECTION_ID:1"):
            import ncgs_semantic_revision_diff_oracle as oracle
            oracle._extract_sections(before)

    def test_markdown_heading_inside_fenced_code_is_not_a_section(self):
        fence=bytes([96])*3
        before=b"## 1. Scope\nA\n"+fence+b"md\n## 9. Not a clause\n"+fence+b"\n"
        after=b"## 1. Scope\nB\n"+fence+b"md\n## 9. Not a clause\n"+fence+b"\n"
        manifest=base_manifest(before,after,classification="PATCH",impact="NON_NORMATIVE")
        manifest["editorial_no_semantic_change_ref"]="review://r"
        self.assertEqual(validate_semantic_revision_diff(before,after,manifest),())

    def test_preamble_changes_are_not_omitted_from_actual_diff(self):
        before=b"# Contract old title\n\n## 1. Scope\nA\n"
        after=b"# Contract new title\n\n## 1. Scope\nA\n"
        manifest=base_manifest(before,after,classification="PATCH",impact="NON_NORMATIVE")
        manifest["editorial_no_semantic_change_ref"]="review://r"
        self.assertEqual(manifest["changed_sections"][0]["section_id"],"__preamble__")
        self.assertEqual(validate_semantic_revision_diff(before,after,manifest),())

    def test_schema_is_valid_and_rejects_unknown_fields(self):
        manifest=base_manifest(self.before,self.patch_after,classification="PATCH",impact="NON_NORMATIVE")
        manifest["editorial_no_semantic_change_ref"]="review://r"
        self.assertEqual(list(Draft202012Validator(SCHEMA).iter_errors(manifest)),[])
        manifest["unrecognized"]=True
        self.assertTrue(list(Draft202012Validator(SCHEMA).iter_errors(manifest)))
        manifest.pop("unrecognized")
        manifest["to_revision"]="0.3."
        self.assertTrue(list(Draft202012Validator(SCHEMA).iter_errors(manifest)))


    def test_unhashable_semantic_impact_fails_closed(self):
        manifest=base_manifest(self.before,self.after,classification="PATCH",impact="NON_NORMATIVE")
        manifest["changed_sections"][0]["semantic_impact"]=["BREAKING"]
        errors=validate_semantic_revision_diff(self.before,self.after,manifest)
        self.assertTrue(any(x.startswith("SEMANTIC_IMPACT_INVALID:") for x in errors))

    def test_unhashable_change_classification_fails_closed(self):
        manifest=base_manifest(self.before,self.after,classification="PATCH",impact="NON_NORMATIVE")
        manifest["declared_change_classification"]=["PATCH"]
        errors=validate_semantic_revision_diff(self.before,self.after,manifest)
        self.assertIn("DECLARED_CHANGE_CLASSIFICATION_INVALID",errors)

    def test_unhashable_transitive_impact_status_fails_closed(self):
        manifest=base_manifest(self.before,self.after,classification="PATCH",impact="NON_NORMATIVE")
        manifest["transitive_impact_status"]=["INSPECTED"]
        errors=validate_semantic_revision_diff(self.before,self.after,manifest)
        self.assertIn("TRANSITIVE_IMPACT_STATUS_INVALID",errors)


    def test_breaking_impact_dominates_mixed_change_set(self):
        mixed_after=b"# Contract\n\n## 1. Scope\nBreaking scope change.\n\n## 2. Rules\nBackward-compatible addition.\n"
        manifest=base_manifest(self.before,mixed_after,classification="MAJOR",impact="BREAKING",
                               from_revision="0.3.2",to_revision="1.0.0")
        manifest["changed_sections"][1]["semantic_impact"]="BACKWARD_COMPATIBLE"
        manifest.update({"migration_strategy_ref":"m","consumer_inventory_ref":"c",
                         "regression_test_refs":["r"],"compatibility_test_refs":["c"],"owner_approval_ref":"o"})
        self.assertEqual(validate_semantic_revision_diff(self.before,mixed_after,manifest),())


    def test_parser_covers_exact_pinned_current_canonical_source_snapshot(self):
        manifest_path=ROOT / "docs/ncgs/source/revisions/Rev0.3.2-canonical-main/source-manifest.json"
        source_manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
        snapshot_path=ROOT / source_manifest["source_snapshot_path"]
        source=snapshot_path.read_bytes()
        git_blob_sha=hashlib.sha1(b"blob "+str(len(source)).encode()+bytes([0])+source).hexdigest()
        self.assertEqual(git_blob_sha,source_manifest["source_snapshot_blob_sha"])
        import ncgs_semantic_revision_diff_oracle as oracle
        sections=oracle._extract_sections(source)
        self.assertIn("13.1",sections)
        self.assertIn("14.1",sections)
        self.assertIn("24.6",sections)

if __name__ == "__main__":
    unittest.main(verbosity=2)
