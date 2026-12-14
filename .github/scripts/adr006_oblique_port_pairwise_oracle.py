"""Exact-rational oblique physical-port / convex-footprint pairwise oracle."""
from dataclasses import dataclass
from enum import Enum
from fractions import Fraction
from typing import Optional, Tuple

Point = Tuple[Fraction, Fraction]

def _exact(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("coordinates must be exact integers or Fraction values")
    return Fraction(value)

def _vec(a, b):
    return (a[0]-b[0], a[1]-b[1])

def _cross(a, b):
    return a[0]*b[1]-a[1]*b[0]

def _dot(a, b):
    return a[0]*b[0]+a[1]*b[1]

def _area2(poly):
    return sum(_cross(poly[i], poly[(i+1)%len(poly)]) for i in range(len(poly)))

def _normalize_strict_convex(vertices):
    poly=tuple((_exact(p[0]),_exact(p[1])) for p in vertices)
    if len(poly)<3 or len(set(poly))!=len(poly):
        raise ValueError("polygon requires at least three distinct vertices")
    area=_area2(poly)
    if area==0:
        raise ValueError("polygon area must be nonzero")
    if area<0:
        poly=tuple(reversed(poly))
    # Every non-edge vertex must lie strictly left of every directed edge.
    for i,start in enumerate(poly):
        edge=_vec(poly[(i+1)%len(poly)],start)
        for j,candidate in enumerate(poly):
            if j in (i,(i+1)%len(poly)):
                continue
            if _cross(edge,_vec(candidate,start))<=0:
                raise ValueError("polygon must be simple and strictly convex")
    return poly

@dataclass(frozen=True)
class HalfStripFootprint:
    polygon: Tuple[Point,...]
    port: Tuple[Point,Point]

def make_half_strip_footprint(origin,tangent,normal,h_left,h_right,
                              station_left,station_right):
    origin=(_exact(origin[0]),_exact(origin[1]))
    u=(_exact(tangent[0]),_exact(tangent[1]))
    n=(_exact(normal[0]),_exact(normal[1]))
    hL,hR=_exact(h_left),_exact(h_right)
    sL,sR=_exact(station_left),_exact(station_right)
    if min(hL,hR,sL,sR)<=0:
        raise ValueError("half-thicknesses and side stations must be positive")
    if (_dot(u,u)!=1 or _dot(n,n)!=1 or _dot(u,n)!=0 or _cross(u,n)!=1):
        raise ValueError("tangent/normal must be an exact right-handed orthonormal pair")
    def affine_point(base,us,ns):
        return (base[0]+u[0]*us+n[0]*ns,base[1]+u[1]*us+n[1]*ns)
    lower_node=affine_point(origin,0,-hR)
    lower_port=affine_point(origin,sR,-hR)
    upper_port=affine_point(origin,sL,hL)
    upper_node=affine_point(origin,0,hL)
    poly=_normalize_strict_convex((lower_node,lower_port,upper_port,upper_node))
    return HalfStripFootprint(poly,(upper_port,lower_port))

class ContactKind(str,Enum):
    DISJOINT="DISJOINT"
    ENDPOINT_ONLY="ENDPOINT_ONLY"
    RELATIVE_INTERIOR_CONTACT="RELATIVE_INTERIOR_CONTACT"

@dataclass(frozen=True)
class ContactResult:
    kind: ContactKind
    parameter_interval: Optional[Tuple[Fraction,Fraction]]

def segment_convex_polygon_contact(port,polygon):
    p0=(_exact(port[0][0]),_exact(port[0][1]))
    p1=(_exact(port[1][0]),_exact(port[1][1]))
    if p0==p1:
        raise ValueError("port segment must have positive length")
    poly=_normalize_strict_convex(polygon)
    direction=_vec(p1,p0)
    lower,upper=Fraction(0),Fraction(1)
    for i,start in enumerate(poly):
        edge=_vec(poly[(i+1)%len(poly)],start)
        alpha=_cross(edge,_vec(p0,start))
        beta=_cross(edge,direction)
        # Closed interior condition: alpha + beta*t >= 0.
        if beta==0:
            if alpha<0:
                return ContactResult(ContactKind.DISJOINT,None)
            continue
        root=-alpha/beta
        if beta>0:
            lower=max(lower,root)
        else:
            upper=min(upper,root)
        if lower>upper:
            return ContactResult(ContactKind.DISJOINT,None)
    if upper<=0 or lower>=1:
        return ContactResult(ContactKind.ENDPOINT_ONLY,(lower,upper))
    return ContactResult(ContactKind.RELATIVE_INTERIOR_CONTACT,(lower,upper))

class PairwiseKind(str,Enum):
    DISJOINT="DISJOINT"
    ENDPOINT_CONTACT_REQUIRES_POLICY="ENDPOINT_CONTACT_REQUIRES_POLICY"
    INTERIOR_CONFLICT="INTERIOR_CONFLICT"

@dataclass(frozen=True)
class PairwisePortResult:
    kind: PairwiseKind
    first_port_vs_second_footprint: ContactResult
    second_port_vs_first_footprint: ContactResult

def check_pairwise_ports(first,second):
    a=segment_convex_polygon_contact(first.port,second.polygon)
    b=segment_convex_polygon_contact(second.port,first.polygon)
    if (a.kind==ContactKind.RELATIVE_INTERIOR_CONTACT or
            b.kind==ContactKind.RELATIVE_INTERIOR_CONTACT):
        kind=PairwiseKind.INTERIOR_CONFLICT
    elif a.kind==ContactKind.ENDPOINT_ONLY or b.kind==ContactKind.ENDPOINT_ONLY:
        kind=PairwiseKind.ENDPOINT_CONTACT_REQUIRES_POLICY
    else:
        kind=PairwiseKind.DISJOINT
    return PairwisePortResult(kind,a,b)
