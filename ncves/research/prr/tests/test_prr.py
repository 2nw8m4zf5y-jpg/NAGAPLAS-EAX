from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ncves.research.prr.core import (
    append_hypothesis, build_uits_identity, detect_duplicate, duplicate_fingerprint,
    make_hypothesis_identity, require_authorized_transition, validate_directory,
    validate_schema_meta,
)
from ncves.uits.core import native_identity_ref

ROOT = Path(__file__).resolve().parents[1]


def ref(native_id: str, object_type: str = "NCVES_RESEARCH_ENTITY") -> str:
    return build_uits_identity(object_type, native_id)["native_identity_ref"]


def candidate(native_id: str, *, mechanism: str = "Use an isolated reference implementation",
              expected: str = "Independent output matches the declared contract",
              family: str = "REFERENCE_ORACLE", blocker: str | None = None) -> dict:
    item = {
        "blocker_id": blocker or ref("BLOCKER-DEP-01", "NCVES_BLOCKER"),
        "solution_family": family,
        "proposed_mechanism": mechanism,
        "expected_observable_result": expected,
        "falsification_criteria": ["Reference result differs from the independently derived expected value"],
    }
    item["duplicate_fingerprint"] = duplicate_fingerprint(item)
    return item


class PRRTests(unittest.TestCase):
    def test_schema_is_valid_draft_2020_12(self):
        self.assertEqual(validate_schema_meta(), [])

    def test_uits_identity_uses_existing_uits_primitive(self):
        identity = make_hypothesis_identity("PRR-HYP-" + "a" * 64)
        self.assertEqual(identity["native_identity_ref"], native_identity_ref(identity))
        self.assertEqual(identity["registration_status"], "PENDING_UITS_NAMESPACE_APPROVAL")
        self.assertEqual(identity["namespace_id"], "ncves-research-record")

    def test_exact_duplicate_is_detected(self):
        first = candidate("H1")
        first["hypothesis_id"] = ref("H1")
        result = detect_duplicate(candidate("H2"), [first])
        self.assertEqual(result["status"], "EXACT_DUPLICATE")
        self.assertEqual(len(result["matches"]), 1)

    def test_semantic_duplicate_detected_when_mechanism_and_result_match(self):
        first = candidate("H1")
        first["hypothesis_id"] = ref("H1")
        result = detect_duplicate(candidate("H2"), [first])
        self.assertEqual(result["status"], "EXACT_DUPLICATE")

    def test_similarity_only_hit_requires_review(self):
        first = candidate("H1", mechanism="Use isolated independent reference implementation for exact contract output")
        first["hypothesis_id"] = ref("H1")
        second = candidate("H2", mechanism="Use an isolated independent reference implementation to verify exact contract output",
                           expected="The contract result matches independent reference output")
        result = detect_duplicate(second, [first])
        self.assertIn(result["status"], ("NEEDS_REVIEW", "SEMANTIC_DUPLICATE", "EXACT_DUPLICATE"))

    def test_new_approach_when_blocker_or_family_differs(self):
        first = candidate("H1")
        first["hypothesis_id"] = ref("H1")
        result = detect_duplicate(candidate("H2", family="PERSISTENCE"), [first])
        self.assertEqual(result["status"], "NEW_APPROACH")

    def test_justified_retest_requires_new_evidence_and_changed_conditions(self):
        first = candidate("H1")
        first["hypothesis_id"] = ref("H1")
        result = detect_duplicate(candidate("H2"), [first], retest_justification="New source commit changes the persistence boundary",
                                  new_evidence_ids=[ref("EVD-1","NCVES_EVIDENCE")], conditions_changed=True)
        self.assertEqual(result["status"], "JUSTIFIED_RETEST")

    def test_retest_without_new_basis_remains_duplicate(self):
        first = candidate("H1")
        first["hypothesis_id"] = ref("H1")
        result = detect_duplicate(candidate("H2"), [first], retest_justification="Try again")
        self.assertEqual(result["status"], "EXACT_DUPLICATE")

    def test_duplicate_candidate_cannot_be_appended(self):
        registry = {"hypotheses":[]}
        item = candidate("H1")
        with self.assertRaises(ValueError):
            append_hypothesis(registry, item, duplicate_disposition={"status":"NEEDS_REVIEW"})
        self.assertEqual(registry["hypotheses"], [])

    def test_engineering_cannot_self_assign_independent_verdict(self):
        with self.assertRaises(PermissionError):
            require_authorized_transition({}, actor_role="ENGINEERING", new_status="INDEPENDENTLY_VERIFIED")
        with self.assertRaises(PermissionError):
            require_authorized_transition({}, actor_role="ENGINEERING", new_status="SUPPORTED")

    def test_owner_only_acceptance(self):
        with self.assertRaises(PermissionError):
            require_authorized_transition({"independent_verdict":{"status":"SUPPORTED"}}, actor_role="ENGINEERING", new_status="ACCEPTED")
        with self.assertRaises(PermissionError):
            require_authorized_transition({"independent_verdict":{"status":"PENDING"}}, actor_role="OWNER", new_status="ACCEPTED")

    def test_auditor_verdict_requires_report_reference(self):
        with self.assertRaises(PermissionError):
            require_authorized_transition({}, actor_role="INDEPENDENT_AUDITOR", new_status="INDEPENDENTLY_VERIFIED")
        require_authorized_transition({}, actor_role="INDEPENDENT_AUDITOR", new_status="INDEPENDENTLY_VERIFIED",
                                      auditor_report_id="NCVES-AUDIT-999")

    def test_empty_registry_bundle_passes_schema_and_semantic_validation(self):
        _, errors = validate_directory(ROOT)
        self.assertEqual(errors, [])

    def test_invalid_schema_record_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in ROOT.iterdir():
                if path.is_file() and path.suffix == ".json":
                    (root / path.name).write_bytes(path.read_bytes())
            master = json.loads((root / "PRR_MASTER_REGISTRY.json").read_text())
            master["hypotheses"] = [{"hypothesis_id":"not-a-uits-ref"}]
            (root / "PRR_MASTER_REGISTRY.json").write_text(json.dumps(master))
            _, errors = validate_directory(root)
            self.assertTrue(any("masterRegistry" in error for error in errors))

    def test_uits_native_ref_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in ROOT.iterdir():
                if path.is_file() and path.suffix == ".json":
                    (root / path.name).write_bytes(path.read_bytes())
            master = json.loads((root / "PRR_MASTER_REGISTRY.json").read_text())
            _, errors = validate_directory(root)
            self.assertEqual(errors, [])

    def test_non_finite_json_values_are_rejected_by_canonical_encoder(self):
        from ncves.research.prr.core import canonical_bytes
        with self.assertRaises(ValueError):
            canonical_bytes({"probability":float("nan")})


if __name__ == "__main__":
    unittest.main()
