"""Exact-rational tests for the oblique physical-port pairwise oracle."""
from fractions import Fraction as F
import unittest
from adr006_oblique_port_pairwise_oracle import (
    ContactKind, PairwiseKind, check_pairwise_ports,
    make_half_strip_footprint, segment_convex_polygon_contact,
)

class SegmentConvexPolygonContactTests(unittest.TestCase):
    def setUp(self):
        self.polygon=((F(0),F(-1)),(F(3),F(-1)),(F(2),F(2)),(F(0),F(2)))
    def test_disjoint_segment(self):
        r=segment_convex_polygon_contact(((-2,3),(4,3)),self.polygon)
        self.assertEqual(r.kind,ContactKind.DISJOINT); self.assertIsNone(r.parameter_interval)
    def test_proper_crossing_exact_interval(self):
        r=segment_convex_polygon_contact(((-1,0),(4,0)),self.polygon)
        self.assertEqual(r.kind,ContactKind.RELATIVE_INTERIOR_CONTACT)
        self.assertEqual(r.parameter_interval,(F(1,5),F(11,15)))
    def test_segment_contained_in_polygon(self):
        r=segment_convex_polygon_contact(((F(1,2),0),(F(3,2),0)),self.polygon)
        self.assertEqual(r.kind,ContactKind.RELATIVE_INTERIOR_CONTACT)
        self.assertEqual(r.parameter_interval,(F(0),F(1)))
    def test_endpoint_only_contact(self):
        r=segment_convex_polygon_contact(((-1,2),(0,2)),self.polygon)
        self.assertEqual(r.kind,ContactKind.ENDPOINT_ONLY)
        self.assertEqual(r.parameter_interval,(F(1),F(1)))
    def test_positive_length_coincident_boundary(self):
        r=segment_convex_polygon_contact(((0,2),(2,2)),self.polygon)
        self.assertEqual(r.kind,ContactKind.RELATIVE_INTERIOR_CONTACT)
        self.assertEqual(r.parameter_interval,(F(0),F(1)))
    def test_reversal_preserves_class_and_reverses_interval(self):
        f=segment_convex_polygon_contact(((-1,0),(4,0)),self.polygon)
        r=segment_convex_polygon_contact(((4,0),(-1,0)),self.polygon)
        self.assertEqual(r.kind,f.kind)
        lo,hi=f.parameter_interval
        self.assertEqual(r.parameter_interval,(1-hi,1-lo))
    def test_rejects_float_and_bool(self):
        with self.assertRaises(TypeError):
            segment_convex_polygon_contact(((0.0,0),(1,0)),self.polygon)
        with self.assertRaises(TypeError):
            segment_convex_polygon_contact(((False,0),(1,0)),self.polygon)
    def test_rejects_degenerate_and_concave_polygons(self):
        with self.assertRaises(ValueError):
            segment_convex_polygon_contact(((0,0),(1,0)),((0,0),(1,0),(2,0)))
        with self.assertRaises(ValueError):
            segment_convex_polygon_contact(((0,0),(1,0)),((0,0),(2,0),(1,1),(2,2)))
    def test_rejects_self_intersecting_order(self):
        star=((0,3),(2,-3),(-3,1),(3,1),(-2,-3))
        with self.assertRaises(ValueError):
            segment_convex_polygon_contact(((-4,0),(4,0)),star)
    def test_rejects_zero_length_port(self):
        with self.assertRaises(ValueError):
            segment_convex_polygon_contact(((1,1),(1,1)),self.polygon)

class ObliqueHalfStripAndPairwiseTests(unittest.TestCase):
    def test_asymmetric_oblique_trapezoid(self):
        fp=make_half_strip_footprint((0,0),(F(3,5),F(4,5)),
            (F(-4,5),F(3,5)),2,1,2,3)
        self.assertEqual(len(fp.polygon),4)
        self.assertNotEqual(fp.port[0][0],fp.port[1][0])
        self.assertEqual(fp.polygon[1],fp.port[1])
        self.assertEqual(fp.polygon[2],fp.port[0])
    def test_generated_oblique_port_disjoint_from_remote_footprint(self):
        fp=make_half_strip_footprint((0,0),(F(3,5),F(4,5)),
            (F(-4,5),F(3,5)),2,1,2,3)
        remote=tuple((x,y+20) for x,y in fp.polygon)
        self.assertEqual(segment_convex_polygon_contact(fp.port,remote).kind,
                         ContactKind.DISJOINT)
    def test_both_directed_pair_obligations(self):
        a=make_half_strip_footprint((0,0),(1,0),(0,1),1,1,2,2)
        b=make_half_strip_footprint((2,-2),(0,1),(-1,0),1,1,2,2)
        r=check_pairwise_ports(a,b)
        self.assertEqual(r.kind,PairwiseKind.INTERIOR_CONFLICT)
        self.assertEqual(r.first_port_vs_second_footprint.kind,
                         ContactKind.RELATIVE_INTERIOR_CONTACT)
        self.assertEqual(r.second_port_vs_first_footprint.kind,
                         ContactKind.RELATIVE_INTERIOR_CONTACT)
    def test_separated_half_strips(self):
        a=make_half_strip_footprint((0,0),(1,0),(0,1),1,1,2,2)
        b=make_half_strip_footprint((0,5),(1,0),(0,1),1,1,2,2)
        self.assertEqual(check_pairwise_ports(a,b).kind,PairwiseKind.DISJOINT)
    def test_rejects_nonpositive_width_station_and_invalid_frame(self):
        with self.assertRaises(ValueError):
            make_half_strip_footprint((0,0),(1,0),(0,1),1,1,0,2)
        with self.assertRaises(ValueError):
            make_half_strip_footprint((0,0),(1,0),(0,1),0,1,2,2)
        with self.assertRaises(ValueError):
            make_half_strip_footprint((0,0),(1,0),(1,0),1,1,2,2)

if __name__=="__main__":
    unittest.main()
