"""Independent verification tests for coupled EPC LP proof bundles."""
import copy
import unittest
from fractions import Fraction as F
from types import SimpleNamespace

from adr006_epc_active_piece_oracle import enumerate_active_pieces
from adr006_epc_coupled_reference_solver import (
    FEASIBLE, STRICT_INFEASIBLE, solve_coupled_reference,
)
from adr006_epc_lp_certificate_verifier import verify_coupled_certificate


def _piece(lower, upper, intercept=0, slope=0):
    return SimpleNamespace(
        lower=F(lower), upper=F(upper),
        intercept=F(intercept), slope=F(slope),
    )


class CoupledLPCertificateTests(unittest.TestCase):
    def _feasible_problem(self):
        pieces = enumerate_active_pieces(
            F(-1), F(0), F(1, 4), F(1, 3), F(1, 5), F(2, 7), F(1)
        )
        pairs = (("a", "b", pieces), ("b", "a", pieces))
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(3, 4), "v": F(0)}
        return pairs, edges, external

    def _multi_piece_problem(self):
        pieces = (_piece(0, F(1, 2)), _piece(F(1, 2), 1))
        pairs = (("a", "b", pieces), ("b", "a", pieces))
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(3, 4), "v": F(3, 4)}
        return pairs, edges, external

    def test_feasible_problem_has_independently_verified_primal_dual_bundle(self):
        pairs, edges, external = self._feasible_problem()
        result = solve_coupled_reference(pairs, edges, external)
        self.assertEqual(result["status"], FEASIBLE)
        self.assertTrue(verify_coupled_certificate(pairs, edges, external, result))
        bundle = result["certificate_bundle"]
        self.assertEqual(bundle["assignment_count"], 1)
        self.assertEqual(bundle["assignments"][0]["status"], "OPTIMAL")
        self.assertEqual(bundle["assignments"][0]["certificate"]["kind"],
                         "DUAL_OPTIMALITY")

    def test_multi_piece_bundle_contains_dual_and_farkas_proofs(self):
        pairs, edges, external = self._multi_piece_problem()
        result = solve_coupled_reference(pairs, edges, external)
        self.assertTrue(verify_coupled_certificate(pairs, edges, external, result))
        records = result["certificate_bundle"]["assignments"]
        self.assertEqual(len(records), 4)
        self.assertEqual(sum(r["status"] == "OPTIMAL" for r in records), 1)
        self.assertEqual(sum(r["status"] == "INFEASIBLE" for r in records), 3)
        for record in records:
            expected = ("DUAL_OPTIMALITY" if record["status"] == "OPTIMAL"
                        else "FARKAS_INFEASIBILITY")
            self.assertEqual(record["certificate"]["kind"], expected)

    def test_dual_multiplier_tampering_is_rejected(self):
        pairs, edges, external = self._feasible_problem()
        result = solve_coupled_reference(pairs, edges, external)
        damaged = copy.deepcopy(result)
        entry = damaged["certificate_bundle"]["assignments"][0]["certificate"]["multipliers"][0]
        entry["value"] = ["999", "1"]
        self.assertFalse(verify_coupled_certificate(pairs, edges, external, damaged))

    def test_farkas_tampering_and_missing_assignment_are_rejected(self):
        pairs, edges, external = self._multi_piece_problem()
        result = solve_coupled_reference(pairs, edges, external)
        damaged_farkas = copy.deepcopy(result)
        record = next(r for r in damaged_farkas["certificate_bundle"]["assignments"]
                      if r["status"] == "INFEASIBLE")
        record["certificate"]["multipliers"][0]["value"] = ["0", "1"]
        self.assertFalse(verify_coupled_certificate(
            pairs, edges, external, damaged_farkas
        ))
        damaged_missing = copy.deepcopy(result)
        damaged_missing["certificate_bundle"]["assignments"].pop()
        self.assertFalse(verify_coupled_certificate(
            pairs, edges, external, damaged_missing
        ))

    def test_zero_slack_optimum_has_valid_dual_but_is_not_strictly_feasible(self):
        pieces = (_piece(0, 1, intercept=1, slope=0),)
        pairs = (("a", "b", pieces), ("b", "a", pieces))
        edges = (("a", "u", F(1)), ("b", "v", F(1)))
        external = {"u": F(0), "v": F(0)}
        result = solve_coupled_reference(pairs, edges, external)
        self.assertEqual(result["status"], STRICT_INFEASIBLE)
        self.assertEqual(result["delta"], F(0))
        self.assertTrue(verify_coupled_certificate(pairs, edges, external, result))

    def test_four_station_multi_pair_certificate_verifies_independently(self):
        stations = ("a", "b", "c", "d")
        externals = ("u", "v", "w", "x")
        external = {
            "u": F(1, 8), "v": F(1, 4),
            "w": F(1, 8), "x": F(3, 8),
        }
        functions = {
            ("a", "b"): (F(1, 32), F(1, 8)),
            ("b", "a"): (F(1, 16), F(1, 16)),
            ("b", "c"): (F(1, 64), F(3, 16)),
            ("c", "b"): (F(1, 32), F(1, 8)),
            ("c", "d"): (F(1, 16), F(1, 8)),
            ("d", "c"): (F(1, 64), F(1, 4)),
        }
        pairs = tuple(
            (i, j, (_piece(0, 1, intercept, slope),))
            for (i, j), (intercept, slope) in functions.items()
        )
        edges = tuple(
            (station, external_id, F(1))
            for station, external_id in zip(stations, externals)
        )
        result = solve_coupled_reference(pairs, edges, external)
        self.assertEqual(result["status"], FEASIBLE)
        self.assertTrue(verify_coupled_certificate(pairs, edges, external, result))
        self.assertEqual(result["certificate_bundle"]["variable_count"], 5)


if __name__ == "__main__":
    unittest.main()
