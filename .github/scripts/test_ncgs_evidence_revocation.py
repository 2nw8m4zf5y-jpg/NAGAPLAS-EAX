import copy
import unittest

from ncgs_evidence_revocation_oracle import (
    derive_evidence_validity,
    evidence_gate_status,
    recompute_requirement_verification,
)

AS_OF = "2026-12-14T12:00:00Z"
REQUIREMENT = "NCGS-AC-019"


def evidence(evidence_id, result="PASS", requirement=REQUIREMENT):
    return {
        "evidence_id": evidence_id,
        "requirement_id": requirement,
        "result": result,
        "artifact_refs": [{
            "artifact_id": f"artifact-{evidence_id}",
            "sha256": evidence_id.encode().hex().ljust(64, "0")[:64]
        }]
    }


def revoke(evidence_id, effective_from="2026-12-14T11:00:00Z"):
    return {
        "revocation_id": f"REV-{evidence_id}",
        "target_type": "EVIDENCE",
        "target_id": evidence_id,
        "effective_from": effective_from
    }


def sufficient_pass(record):
    return record.get("result") == "PASS"


class EvidenceRevocationRecomputationTests(unittest.TestCase):
    def test_active_revocation_marks_derived_state_revoked(self):
        derived = derive_evidence_validity([evidence("E1")], [revoke("E1")], AS_OF)
        self.assertEqual(derived[0]["derived_status"], "REVOKED")

    def test_future_effective_revocation_does_not_apply_early(self):
        derived = derive_evidence_validity(
            [evidence("E1")], [revoke("E1", "2026-12-14T13:00:00Z")], AS_OF
        )
        self.assertEqual(derived[0]["derived_status"], "VALID")

    def test_historical_result_and_artifact_reference_are_preserved(self):
        original = evidence("E1", result="PASS")
        before = copy.deepcopy(original)
        derived = derive_evidence_validity([original], [revoke("E1")], AS_OF)
        self.assertEqual(original, before)
        self.assertEqual(derived[0]["historical_result"], "PASS")
        self.assertEqual(derived[0]["record"], before)
        self.assertEqual(derived[0]["derived_status"], "REVOKED")

    def test_remaining_sufficient_evidence_keeps_requirement_verified(self):
        derived = derive_evidence_validity(
            [evidence("E1"), evidence("E2")], [revoke("E1")], AS_OF
        )
        state = recompute_requirement_verification(REQUIREMENT, derived, sufficient_pass)
        self.assertEqual(state["verification"], "VERIFIED")
        self.assertEqual(state["sufficient_evidence_ids"], ("E2",))

    def test_no_remaining_sufficient_evidence_sets_unverified(self):
        derived = derive_evidence_validity([evidence("E1")], [revoke("E1")], AS_OF)
        state = recompute_requirement_verification(REQUIREMENT, derived, sufficient_pass)
        self.assertEqual(state["verification"], "UNVERIFIED")
        self.assertEqual(state["sufficient_evidence_ids"], ())

    def test_failed_remaining_evidence_is_not_sufficient(self):
        derived = derive_evidence_validity([evidence("E1", result="FAIL")], [], AS_OF)
        state = recompute_requirement_verification(REQUIREMENT, derived, sufficient_pass)
        self.assertEqual(state["verification"], "UNVERIFIED")

    def test_gate_blocks_when_required_requirement_becomes_unverified(self):
        gate = evidence_gate_status([REQUIREMENT], {REQUIREMENT: "UNVERIFIED"})
        self.assertEqual(gate["status"], "BLOCKED")
        self.assertEqual(gate["unverified_requirements"], (REQUIREMENT,))

    def test_gate_reports_evidence_sufficient_when_all_dependencies_verified(self):
        gate = evidence_gate_status(
            [REQUIREMENT, "NCGS-AC-020"],
            {REQUIREMENT: "VERIFIED", "NCGS-AC-020": "VERIFIED"}
        )
        self.assertEqual(gate["status"], "EVIDENCE_SUFFICIENT")

    def test_new_replacement_evidence_can_restore_requirement_verification(self):
        derived = derive_evidence_validity(
            [evidence("E1"), evidence("E2")], [revoke("E1")], AS_OF
        )
        state = recompute_requirement_verification(REQUIREMENT, derived, sufficient_pass)
        self.assertEqual(state["verification"], "VERIFIED")
        self.assertEqual(state["sufficient_evidence_ids"], ("E2",))
        self.assertEqual({x["evidence_id"] for x in derived}, {"E1", "E2"})

    def test_revocation_of_unknown_evidence_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "REVOCATION_TARGET_NOT_FOUND"):
            derive_evidence_validity([evidence("E1")], [revoke("E404")], AS_OF)

    def test_duplicate_evidence_ids_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "DUPLICATE_EVIDENCE_ID"):
            derive_evidence_validity([evidence("E1"), evidence("E1")], [], AS_OF)

    def test_malformed_effective_from_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "INVALID_DATETIME"):
            derive_evidence_validity([evidence("E1")], [revoke("E1", "not-a-date")], AS_OF)

    def test_timezone_naive_as_of_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "TIMEZONE_REQUIRED"):
            derive_evidence_validity([evidence("E1")], [], "2026-12-14T12:00:00")

    def test_delegation_revocation_does_not_revoke_evidence(self):
        revocation = {
            "revocation_id": "REV-DEL-1",
            "target_type": "DELEGATION",
            "target_id": "DEL-1",
            "effective_from": "2026-12-14T11:00:00Z"
        }
        derived = derive_evidence_validity([evidence("E1")], [revocation], AS_OF)
        self.assertEqual(derived[0]["derived_status"], "VALID")


if __name__ == "__main__":
    unittest.main(verbosity=2)
