"""Exact arithmetic in one pair-local real quadratic field Q(sqrt(d)).

Binary64 endpoint coordinates are first interpreted as their exact dyadic
rational values. Direction normalization is then performed symbolically:
no floating-point subtraction, norm, square root, or epsilon is used.

This is a pair-local research primitive. It intentionally rejects operations
between distinct non-rational quadratic fields; the coupled multi-pair
compositum requires the separate algebraic backend specification.
"""
from dataclasses import dataclass
from fractions import Fraction
from math import isfinite, isqrt


def _q(value):
    if isinstance(value, bool):
        raise TypeError("boolean is not an exact coordinate")
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, float):
        if not isfinite(value):
            raise ValueError("endpoint coordinates must be finite")
        return Fraction.from_float(value)
    raise TypeError("coordinates must be integers, Fractions, or finite binary64 floats")


def _sqrt_fraction_if_square(value):
    value = Fraction(value)
    if value < 0:
        return None
    numerator_root = isqrt(value.numerator)
    denominator_root = isqrt(value.denominator)
    if numerator_root * numerator_root != value.numerator:
        return None
    if denominator_root * denominator_root != value.denominator:
        return None
    return Fraction(numerator_root, denominator_root)


@dataclass(frozen=True)
class QuadraticSurd:
    """The exact real number rational + radical*sqrt(radicand)."""

    rational: Fraction
    radical: Fraction = Fraction(0)
    radicand: Fraction = Fraction(1)

    def __post_init__(self):
        rational = _q(self.rational)
        radical = _q(self.radical)
        radicand = _q(self.radicand)
        if radical == 0:
            object.__setattr__(self, "rational", rational)
            object.__setattr__(self, "radical", Fraction(0))
            object.__setattr__(self, "radicand", Fraction(1))
            return
        if radicand <= 0:
            raise ValueError("a nonzero radical requires a positive radicand")
        root = _sqrt_fraction_if_square(radicand)
        if root is not None:
            rational += radical * root
            radical = Fraction(0)
            radicand = Fraction(1)
        object.__setattr__(self, "rational", rational)
        object.__setattr__(self, "radical", radical)
        object.__setattr__(self, "radicand", radicand)

    @classmethod
    def from_rational(cls, value):
        return cls(_q(value))

    @classmethod
    def ratio_over_sqrt(cls, numerator, denominator):
        """Return numerator/sqrt(denominator) in Q(sqrt(denominator))."""
        numerator, denominator = _q(numerator), _q(denominator)
        if denominator <= 0:
            raise ValueError("denominator under square root must be positive")
        return cls(Fraction(0), numerator / denominator, denominator)

    def _coerce_same_field(self, other):
        if isinstance(other, QuadraticSurd):
            if other.radical == 0:
                return other
            if self.radical == 0:
                return other
            if self.radicand != other.radicand:
                raise ValueError("operation across distinct quadratic fields is unsupported")
            return other
        return QuadraticSurd.from_rational(other)

    def __add__(self, other):
        other = self._coerce_same_field(other)
        if self.radical == 0:
            return QuadraticSurd(self.rational + other.rational,
                                 other.radical, other.radicand)
        if other.radical == 0:
            return QuadraticSurd(self.rational + other.rational,
                                 self.radical, self.radicand)
        return QuadraticSurd(self.rational + other.rational,
                             self.radical + other.radical, self.radicand)

    __radd__ = __add__

    def __neg__(self):
        return QuadraticSurd(-self.rational, -self.radical, self.radicand)

    def __sub__(self, other):
        return self + (-other if isinstance(other, QuadraticSurd) else -_q(other))

    def __rsub__(self, other):
        return (-self) + other

    def __mul__(self, other):
        other = self._coerce_same_field(other)
        if self.radical == 0:
            return QuadraticSurd(self.rational * other.rational,
                                 self.rational * other.radical,
                                 other.radicand)
        if other.radical == 0:
            return QuadraticSurd(self.rational * other.rational,
                                 self.radical * other.rational,
                                 self.radicand)
        d = self.radicand
        return QuadraticSurd(
            self.rational * other.rational + self.radical * other.radical * d,
            self.rational * other.radical + self.radical * other.rational,
            d,
        )

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = self._coerce_same_field(other)
        if other.radical == 0:
            if other.rational == 0:
                raise ZeroDivisionError("division by zero")
            return QuadraticSurd(self.rational / other.rational,
                                 self.radical / other.rational,
                                 self.radicand)
        d = other.radicand
        norm = other.rational * other.rational - other.radical * other.radical * d
        if norm == 0:
            raise ZeroDivisionError("quadratic denominator has zero norm")
        rational = (self.rational * other.rational
                    - self.radical * other.radical * d) / norm
        radical = (self.radical * other.rational
                   - self.rational * other.radical) / norm
        return QuadraticSurd(rational, radical, d)

    def __rtruediv__(self, other):
        return QuadraticSurd.from_rational(other) / self

    def sign(self):
        """Return -1, 0, or +1 using rational comparisons only."""
        a, b, d = self.rational, self.radical, self.radicand
        if b == 0:
            return (a > 0) - (a < 0)
        if a == 0:
            return (b > 0) - (b < 0)
        if (a > 0 and b > 0) or (a < 0 and b < 0):
            return 1 if a > 0 else -1
        comparison = a * a - b * b * d
        if comparison == 0:
            return 0
        if a > 0 and b < 0:
            return 1 if comparison > 0 else -1
        return 1 if comparison < 0 else -1

    def __lt__(self, other):
        return (self - other).sign() < 0

    def __le__(self, other):
        return (self - other).sign() <= 0

    def __gt__(self, other):
        return (self - other).sign() > 0

    def __ge__(self, other):
        return (self - other).sign() >= 0


def exact_unit_pair_from_endpoints(first_start, first_end,
                                   second_start, second_end):
    """Return exact (dot, cross) of two normalized endpoint directions.

    Each endpoint coordinate is interpreted as its exact represented value.
    Differences and squared lengths are formed as Fractions before any
    normalization. The returned coefficients satisfy c*c + sigma*sigma = 1
    exactly and belong to one pair-local quadratic field.
    """
    points = tuple(tuple(_q(value) for value in point) for point in (
        first_start, first_end, second_start, second_end
    ))
    if any(len(point) != 2 for point in points):
        raise ValueError("each endpoint must contain exactly two coordinates")
    a0, a1, b0, b1 = points
    ax, ay = a1[0] - a0[0], a1[1] - a0[1]
    bx, by = b1[0] - b0[0], b1[1] - b0[1]
    qa, qb = ax * ax + ay * ay, bx * bx + by * by
    if qa <= 0 or qb <= 0:
        raise ValueError("direction endpoints must be distinct")
    denominator = qa * qb
    dot_numerator = ax * bx + ay * by
    cross_numerator = ax * by - ay * bx
    cosine = QuadraticSurd.ratio_over_sqrt(dot_numerator, denominator)
    sine = QuadraticSurd.ratio_over_sqrt(cross_numerator, denominator)
    unit_norm = cosine * cosine + sine * sine
    if unit_norm.radical != 0 or unit_norm.rational != 1:
        raise ArithmeticError("exact unit-pair identity failed")
    return cosine, sine
