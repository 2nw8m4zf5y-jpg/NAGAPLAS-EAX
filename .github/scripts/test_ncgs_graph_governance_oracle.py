import copy
import unittest

from ncgs_graph_governance_oracle import (
    validate_graph_governance,
    analyze_lifecycle_impact,
    activation_or_release_blocked,
)


def edge(relation_id, relation_type, target_id, target_revision="1.0.0",
         source_req="REQ-A", target_req="REQ-B", dependency_type="OPTIONAL_RELATIONSHIP"):
    return {"relation_id":relation_id,"relation_type":relation_type,
            "target_id":target_id,"target_revision":target_revision,
            "source_requirement_id":source_req,"target_requirement_id":target_req,
            "dependency_type":dependency_type,"rationale":"linked requirements",
            "owner":"owner","exit_condition":"target condition satisfied"}


def record(contract_id, relations=(), revision="1.0.0", state="ACTIVE"):
    return {"contract_id":contract_id,"revision":revision,"lifecycle_state":state,
            "relations":list(relations)}


class GraphGovernanceTests(unittest.TestCase):
    def setUp(self):
        self.a=("CONTRACT-A","1.0.0")
        self.b=("CONTRACT-B","1.0.0")
        self.c=("CONTRACT-C","1.0.0")
        self.records=[record("CONTRACT-A",[edge("ab","IMPLEMENTS","CONTRACT-B")]),
                      record("CONTRACT-B"),record("CONTRACT-C")]
        self.req={self.a:{"REQ-A"},self.b:{"REQ-B"},self.c:{"REQ-C"}}
        self.states={self.a:"ACTIVE",self.b:"ACTIVE",self.c:"ACTIVE"}

    def test_supersession_cycle_is_detected(self):
        self.records=[
            record("CONTRACT-A",[edge("ab","SUPERSEDES","CONTRACT-B")]),
            record("CONTRACT-B",[edge("ba","SUPERSEDES","CONTRACT-A",source_req="REQ-B",target_req="REQ-A")])
        ]
        errors=validate_graph_governance(self.records,self.req)
        self.assertTrue(any(x.startswith("SUPERSESSION_CYCLE:") for x in errors))

    def test_supersession_self_loop_is_detected(self):
        self.records=[record("CONTRACT-A",[edge("aa","SUPERSEDES","CONTRACT-A",source_req="REQ-A",target_req="REQ-A")])]
        errors=validate_graph_governance(self.records,self.req)
        self.assertIn("SUPERSESSION_CYCLE:CONTRACT-A@1.0.0",errors)

    def test_supersession_cycle_report_excludes_downstream_tail_nodes(self):
        self.records=[
            record("CONTRACT-A",[edge("ab","SUPERSEDES","CONTRACT-B")]),
            record("CONTRACT-B",[edge("ba","SUPERSEDES","CONTRACT-A",source_req="REQ-B",target_req="REQ-A"),
                                 edge("bc","SUPERSEDES","CONTRACT-C",source_req="REQ-B",target_req="REQ-C")]),
            record("CONTRACT-C")
        ]
        errors=validate_graph_governance(self.records,self.req)
        cycle=[x for x in errors if x.startswith("SUPERSESSION_CYCLE:")]
        self.assertEqual(cycle,["SUPERSESSION_CYCLE:CONTRACT-A@1.0.0,CONTRACT-B@1.0.0"])

    def test_non_supersession_cycle_is_not_flagged_as_supersession_cycle(self):
        self.records=[
            record("CONTRACT-A",[edge("ab","IMPLEMENTS","CONTRACT-B")]),
            record("CONTRACT-B",[edge("ba","IMPLEMENTS","CONTRACT-A",source_req="REQ-B",target_req="REQ-A")])
        ]
        errors=validate_graph_governance(self.records,self.req)
        self.assertFalse(any(x.startswith("SUPERSESSION_CYCLE:") for x in errors))

    def test_reciprocity_is_only_enforced_for_explicit_policy_types(self):
        self.records=[record("CONTRACT-A",[edge("ab","INTERFACES_WITH","CONTRACT-B")]),record("CONTRACT-B")]
        self.assertEqual(validate_graph_governance(self.records,self.req),[])
        errors=validate_graph_governance(self.records,self.req,reciprocal_relation_types={"INTERFACES_WITH"})
        self.assertIn("NON_RECIPROCAL_RELATION:ab",errors)

    def test_reciprocal_edge_with_reversed_requirement_endpoints_passes(self):
        self.records=[
            record("CONTRACT-A",[edge("ab","INTERFACES_WITH","CONTRACT-B",source_req="REQ-A",target_req="REQ-B")]),
            record("CONTRACT-B",[edge("ba","INTERFACES_WITH","CONTRACT-A",source_req="REQ-B",target_req="REQ-A")])
        ]
        errors=validate_graph_governance(self.records,self.req,reciprocal_relation_types={"INTERFACES_WITH"})
        self.assertFalse(any(x.startswith("NON_RECIPROCAL_RELATION:") for x in errors))

    def test_hard_prerequisite_target_must_be_active(self):
        self.records=[record("CONTRACT-A",[edge("ab","IMPLEMENTS","CONTRACT-B",dependency_type="HARD_PREREQUISITE")]),
                      record("CONTRACT-B",state="DRAFT")]
        states={self.a:"ACTIVE",self.b:"DRAFT"}
        errors=validate_graph_governance(self.records,self.req,lifecycle_states=states)
        self.assertTrue(any(x.startswith("UNRESOLVED_HARD_PREREQUISITE:") for x in errors))

    def test_owner_approved_bootstrap_edge_resolves_nonactive_hard_prerequisite(self):
        self.records=[record("CONTRACT-A",[edge("ab","IMPLEMENTS","CONTRACT-B",dependency_type="HARD_PREREQUISITE")]),
                      record("CONTRACT-B",state="PROPOSED")]
        states={self.a:"ACTIVE",self.b:"PROPOSED"}
        approved={(self.a,self.b,"ab")}
        errors=validate_graph_governance(self.records,self.req,lifecycle_states=states,
                                          approved_bootstrap_edges=approved)
        self.assertFalse(any(x.startswith("UNRESOLVED_HARD_PREREQUISITE:") for x in errors))

    def test_withdrawn_target_creates_blocking_conflict_for_active_dependent(self):
        conflicts=analyze_lifecycle_impact(self.b,"WITHDRAWN",self.records,self.states)
        self.assertEqual(len(conflicts),1)
        self.assertEqual(conflicts[0]["severity"],"BLOCKING")
        self.assertEqual(conflicts[0]["affected_requirement_id"],"REQ-A")
        self.assertTrue(activation_or_release_blocked(conflicts))

    def test_withdrawn_target_excludes_non_normative_informs_link(self):
        records=[record("CONTRACT-A",[edge("ab","INFORMS","CONTRACT-B")]),record("CONTRACT-B")]
        self.assertEqual(analyze_lifecycle_impact(self.b,"WITHDRAWN",records,self.states),[])

    def test_superseded_target_blocks_unmigrated_active_dependent(self):
        conflicts=analyze_lifecycle_impact(self.b,"SUPERSEDED",self.records,self.states,successor_node=self.c)
        self.assertEqual(len(conflicts),1)
        self.assertEqual(conflicts[0]["severity"],"BLOCKING")

    def test_superseded_target_allows_explicit_approved_compatible_migration(self):
        migrations={(self.a,self.b,self.c)}
        conflicts=analyze_lifecycle_impact(self.b,"SUPERSEDED",self.records,self.states,
                                           approved_migrations=migrations,successor_node=self.c)
        self.assertEqual(conflicts,[])

    def test_superseded_successor_must_be_active(self):
        migrations={(self.a,self.b,self.c)}
        states=dict(self.states)
        states[self.c]="APPROVED"
        conflicts=analyze_lifecycle_impact(self.b,"SUPERSEDED",self.records,states,
                                           approved_migrations=migrations,successor_node=self.c)
        self.assertEqual(conflicts[0]["severity"],"BLOCKING")
        self.assertEqual(conflicts[0]["reason"],"SUPERSEDED_SUCCESSOR_NOT_ACTIVE")

    def test_deprecated_target_requires_migration_path(self):
        conflicts=analyze_lifecycle_impact(self.b,"DEPRECATED",self.records,self.states,
                                           sunset_date="2027-01-01",as_of="2026-12-14")
        self.assertEqual(conflicts[0]["severity"],"BLOCKING")
        self.assertEqual(conflicts[0]["reason"],"NO_APPROVED_MIGRATION_PATH")

    def test_deprecated_with_approved_path_is_migration_required_before_sunset(self):
        migrations={(self.a,self.b,self.c)}
        conflicts=analyze_lifecycle_impact(self.b,"DEPRECATED",self.records,self.states,
                                           approved_migrations=migrations,successor_node=self.c,
                                           sunset_date="2027-01-01",as_of="2026-12-14")
        self.assertEqual(conflicts[0]["severity"],"MIGRATION_REQUIRED")
        self.assertFalse(activation_or_release_blocked(conflicts))

    def test_deprecated_becomes_blocking_at_sunset(self):
        migrations={(self.a,self.b,self.c)}
        conflicts=analyze_lifecycle_impact(self.b,"DEPRECATED",self.records,self.states,
                                           approved_migrations=migrations,successor_node=self.c,
                                           sunset_date="2027-01-01",as_of="2027-01-01")
        self.assertEqual(conflicts[0]["severity"],"BLOCKING")
        self.assertTrue(activation_or_release_blocked(conflicts))

    def test_missing_sunset_or_asof_date_fails_closed(self):
        migrations={(self.a,self.b,self.c)}
        conflicts=analyze_lifecycle_impact(self.b,"DEPRECATED",self.records,self.states,
                                           approved_migrations=migrations,successor_node=self.c)
        self.assertEqual(conflicts[0]["severity"],"BLOCKING")
        self.assertEqual(conflicts[0]["reason"],"SUNSET_OR_AS_OF_DATE_UNDEFINED")

    def test_lifecycle_impact_analysis_never_mutates_contract_state(self):
        before=copy.deepcopy(self.records)
        analyze_lifecycle_impact(self.b,"WITHDRAWN",self.records,self.states)
        self.assertEqual(self.records,before)

    def test_unsupported_lifecycle_impact_state_fails_closed(self):
        with self.assertRaises(ValueError):
            analyze_lifecycle_impact(self.b,"ACTIVE",self.records,self.states)

    def test_blocking_conflict_blocks_activation_or_release(self):
        self.assertTrue(activation_or_release_blocked([{"severity":"BLOCKING","status":"OPEN"}]))
        self.assertFalse(activation_or_release_blocked([{"severity":"MIGRATION_REQUIRED","status":"OPEN"}]))
        self.assertFalse(activation_or_release_blocked([{"severity":"BLOCKING","status":"RESOLVED"}]))


if __name__=="__main__":
    unittest.main(verbosity=2)
