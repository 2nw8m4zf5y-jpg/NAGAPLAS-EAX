from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

NCVES_ROOT = Path(__file__).resolve().parents[1]
RESEARCH_ROOT = NCVES_ROOT / "research-mode" / "ncgs-rev0.3.2"
REGISTER_PATH = NCVES_ROOT / "roadmap-rev03" / "NCVES_REV03_MASTER_TEST_REGISTER_v0.3.2.json"
UPPER = re.compile(r"\b(MUST NOT|MUST|SHALL NOT|SHALL|SHOULD NOT|SHOULD|MAY|OPTIONAL|REQUIRED)\b")
LOWER_MODAL = re.compile(r"\b(must not|must|shall not|shall|should not|should|may)\b", re.IGNORECASE)


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


class NCGSResearchIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atom = load_json(RESEARCH_ROOT / "NCGS_REV0.3.2_REQUIREMENT_ATOMIZATION_v0.3.json")
        cls.trace = load_json(RESEARCH_ROOT / "NCGS_REV0.3.2_CLAUSE_TRACEABILITY_v0.2.json")
        cls.crosswalk = load_json(RESEARCH_ROOT / "NCGS_REV0.3.2_CANDIDATE_DISPOSITION_CROSSWALK_v0.1.json")
        cls.index = load_json(RESEARCH_ROOT / "NCGS_REV0.3.2_RESEARCH_ARTIFACT_INDEX_v0.1.json")
        cls.gaps = load_json(RESEARCH_ROOT / "NCGS_REV0.3.2_CONFORMANCE_GAP_MATRIX_v0.1.json")
        cls.register = load_json(REGISTER_PATH)

    def test_exact_source_pin_is_preserved(self):
        expected = {
            "repository": "2nw8m4zf5y-jpg/Documents",
            "path": "contracts/canonical/NCGS_Contract_Governance_Standard_Rev0.3.2.md",
            "revision": "0.3.2",
            "commit_sha": "ecbdbd8784aa63882b3ae900c39596fce8a330b3",
            "blob_sha": "2eab2b84e087d60aba96e736aa000d7ae119d95d",
        }
        self.assertEqual(self.atom["source_baseline"], expected)
        self.assertEqual(self.trace["source"], {
            "repository": expected["repository"], "path": expected["path"],
            "ref": "main", "commit_sha": expected["commit_sha"],
            "blob_sha": expected["blob_sha"], "revision": expected["revision"],
        })

    def test_all_candidate_and_atom_ids_remain_mapped_to_frozen_register(self):
        candidates = self.atom["candidates"]
        self.assertEqual(len(candidates), 138)
        atoms = [a["atom_id"] for c in candidates for a in c["atoms"]]
        self.assertEqual(len(atoms), 283)
        self.assertEqual(len(set(atoms)), 283)
        tests = {t["test_id"]: t for t in self.register["tests"]}
        for candidate in candidates:
            self.assertIn(candidate["test_id"], tests)
            self.assertEqual(
                set(candidate["atom_ids"]),
                set(tests[candidate["test_id"]]["related_requirement_ids"]),
            )

    def test_candidate_strength_is_not_inferred_from_lowercase_words(self):
        for candidate in self.atom["candidates"]:
            upper = UPPER.findall(candidate["exact_source_line"])
            lower = LOWER_MODAL.findall(candidate["exact_source_line"])
            expected = upper[0] if upper else (
                "UNSPECIFIED_LOWERCASE_MODAL" if lower else "UNSPECIFIED"
            )
            self.assertEqual(candidate["original_normative_strength"], expected, candidate["source_candidate_id"])
            if not upper and lower:
                self.assertTrue(candidate["ambiguity_flag"], candidate["source_candidate_id"])

    def test_atom_strength_is_source_case_sensitive(self):
        for candidate in self.atom["candidates"]:
            for atom in candidate["atoms"]:
                upper = UPPER.findall(atom["exact_source_excerpt"])
                lower = LOWER_MODAL.findall(atom["exact_source_excerpt"])
                expected = upper[0] if upper else (
                    "UNSPECIFIED_LOWERCASE_MODAL" if lower else "UNSPECIFIED"
                )
                self.assertEqual(atom["normative_strength"], expected, atom["atom_id"])
                if not upper and lower:
                    self.assertTrue(atom["ambiguity_flag"], atom["atom_id"])

    def test_nonrequirement_context_candidates_are_not_counted_as_obligations(self):
        candidates = {c["source_candidate_id"]: c for c in self.atom["candidates"]}
        for candidate_id in ("NCGS-OBL-0021", "NCGS-OBL-0123"):
            candidate = candidates[candidate_id]
            self.assertEqual(candidate["candidate_disposition"], "INFORMATIVE_OR_NONREQUIREMENT")
            self.assertTrue(all(a["atom_role"] == "CONTEXT_ONLY" for a in candidate["atoms"]))

    def test_req0004_subject_action_and_condition_are_corrected(self):
        candidate = next(c for c in self.atom["candidates"] if c["source_candidate_id"] == "NCGS-OBL-0001")
        atom = next(a for a in candidate["atoms"] if a["atom_id"] == "NCGS-REQ-0004")
        self.assertEqual(atom["normative_subject"], "approval and activation")
        self.assertEqual(atom["action"], "be inferred")
        self.assertEqual(atom["conditions"], ["required external records are absent, invalid or unverifiable"])
        self.assertEqual(atom["normative_strength"], "MUST NOT")

    def test_traceability_marks_evidence_paths_as_planned_not_materialized(self):
        self.assertEqual(len(self.trace["obligations"]), 138)
        self.assertTrue(all(x["evidence_path_status"] == "PLANNED_NOT_MATERIALIZED" for x in self.trace["obligations"]))
        self.assertTrue(all(x["status"] == "NOT EXECUTED" for x in self.trace["obligations"]))

    def test_all_22_acceptance_criteria_are_mapped_and_owner_blockers_are_explicit(self):
        criteria = self.gaps["acceptance_criteria"]
        self.assertEqual(len(criteria), 22)
        by_id = {x["criterion_id"]: x for x in criteria}
        self.assertEqual(by_id["NCGS-AC-022"]["engineering_status"], "BLOCKED_BY_SCOPE_CONFLICT")
        self.assertEqual(by_id["NCGS-AC-018"]["engineering_status"], "BLOCKED_BY_OWNER_DECISION")
        self.assertEqual(self.gaps["source_state"]["current_lifecycle_state"], "UNKNOWN / NOT VERIFIED")
        self.assertEqual(self.gaps["normative_mode"], "OFF")

    def test_all_current_research_outputs_are_inside_authorized_root(self):
        for artifact in self.index["current_artifacts"]:
            self.assertTrue(artifact["path"].startswith("ncves/research-mode/ncgs-rev0.3.2/"))
        self.assertEqual(self.index["authority"]["owner_decision"], "ODR-NCVES-004")
        self.assertEqual(self.index["authority"]["normative_mode"], "OFF")
        self.assertEqual(self.index["review_status"], "PENDING_INDEPENDENT_AUDITOR")


if __name__ == "__main__":
    unittest.main()
