"""Exact multiquadratic field arithmetic over rational radicands.

The field Q(sqrt(d1),...,sqrt(dr)) is represented in its rational basis of
square-root monomials. The constructor detects square-class dependencies by
exact rational-square tests, so dependent radicands reduce to existing basis
monomials without integer factorization. Exact sign is decided recursively
through quadratic extensions. Degree caps fail closed.
"""
from dataclasses import dataclass
from fractions import Fraction
from math import isqrt


class AlgebraicResourceLimitError(ValueError):
    """The requested exact multiquadratic field exceeds its declared cap."""


def _q(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("multiquadratic coefficients must be exact integers or Fractions")
    return Fraction(value)


def _sqrt_fraction_if_square(value):
    value = Fraction(value)
    if value < 0:
        return None
    n = isqrt(value.numerator)
    d = isqrt(value.denominator)
    if n * n != value.numerator or d * d != value.denominator:
        return None
    return Fraction(n, d)


def _sign_rational(value):
    return (value > 0) - (value < 0)


def _solve_square(matrix, rhs):
    n = len(rhs)
    a = [[_q(value) for value in matrix[i]] + [_q(rhs[i])]
         for i in range(n)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if a[r][col] != 0), None)
        if pivot is None:
            return None
        a[col], a[pivot] = a[pivot], a[col]
        divisor = a[col][col]
        a[col] = [value / divisor for value in a[col]]
        for r in range(n):
            if r == col:
                continue
            factor = a[r][col]
            if factor:
                a[r] = [a[r][j] - factor * a[col][j]
                        for j in range(n + 1)]
    return tuple(a[i][-1] for i in range(n))


class MultiQuadraticField:
    """A finite compositum of independent positive rational square classes."""

    def __init__(self, radicands, max_generators=8):
        if (not isinstance(max_generators, int) or isinstance(max_generators, bool)
                or max_generators < 0):
            raise ValueError("max_generators must be a nonnegative integer")
        self.max_generators = max_generators
        generators = []
        resolutions = []
        for raw in radicands:
            value = _q(raw)
            if value <= 0:
                raise ValueError("radicands must be positive")
            resolution = self._resolve_against(value, generators)
            if resolution is None:
                if len(generators) >= max_generators:
                    raise AlgebraicResourceLimitError(
                        "multiquadratic degree cap exceeded; return NOT CERTIFIED"
                    )
                generators.append(value)
                resolution = (Fraction(1), 1 << (len(generators) - 1))
            resolutions.append((value, resolution))
        self.generators = tuple(generators)
        self.degree = 1 << len(self.generators)
        self._resolutions = dict(resolutions)

    @staticmethod
    def _resolve_against(value, generators):
        for mask in range(1 << len(generators)):
            product = Fraction(1)
            for index, generator in enumerate(generators):
                if mask & (1 << index):
                    product *= generator
            factor = _sqrt_fraction_if_square(value / product)
            if factor is not None:
                return factor, mask
        return None

    def _resolve(self, radicand):
        value = _q(radicand)
        if value <= 0:
            raise ValueError("radicands must be positive")
        if value in self._resolutions:
            return self._resolutions[value]
        resolution = self._resolve_against(value, self.generators)
        if resolution is None:
            raise ValueError("radicand is outside this declared field")
        return resolution

    def rational(self, value):
        coefficients = [Fraction(0)] * self.degree
        coefficients[0] = _q(value)
        return MultiQuadraticElement(self, tuple(coefficients))

    def sqrt(self, radicand):
        factor, mask = self._resolve(radicand)
        coefficients = [Fraction(0)] * self.degree
        coefficients[mask] = factor
        return MultiQuadraticElement(self, tuple(coefficients))

    def from_quadratic_surd(self, value):
        if not hasattr(value, "rational") or not hasattr(value, "radical") or not hasattr(value, "radicand"):
            raise TypeError("expected a pair-local quadratic-surd value")
        return (self.rational(_q(value.rational))
                + self.sqrt(_q(value.radicand)) * _q(value.radical))

    def element(self, coefficients):
        if len(coefficients) != self.degree:
            raise ValueError("coefficient vector has the wrong field degree")
        return MultiQuadraticElement(
            self, tuple(_q(value) for value in coefficients)
        )


@dataclass(frozen=True, eq=False)
class MultiQuadraticElement:
    field: MultiQuadraticField
    coefficients: tuple[Fraction, ...]

    def __post_init__(self):
        if len(self.coefficients) != self.field.degree:
            raise ValueError("coefficient vector has the wrong field degree")
        object.__setattr__(self, "coefficients",
                           tuple(_q(value) for value in self.coefficients))

    def _coerce(self, other):
        if isinstance(other, MultiQuadraticElement):
            if self.field.generators != other.field.generators:
                raise ValueError("operation across distinct field bases is unsupported")
            return other
        return self.field.rational(other)

    def __add__(self, other):
        other = self._coerce(other)
        return self.field.element(
            tuple(a + b for a, b in zip(self.coefficients, other.coefficients))
        )

    __radd__ = __add__

    def __neg__(self):
        return self.field.element(tuple(-value for value in self.coefficients))

    def __sub__(self, other):
        return self + (-other if isinstance(other, MultiQuadraticElement)
                       else -_q(other))

    def __rsub__(self, other):
        return (-self) + other

    def _multiply_coefficients(self, other):
        result = [Fraction(0)] * self.field.degree
        generators = self.field.generators
        for left_mask, left_value in enumerate(self.coefficients):
            if not left_value:
                continue
            for right_mask, right_value in enumerate(other):
                if not right_value:
                    continue
                common = left_mask & right_mask
                factor = Fraction(1)
                bit = 0
                while common:
                    if common & 1:
                        factor *= generators[bit]
                    common >>= 1
                    bit += 1
                result[left_mask ^ right_mask] += left_value * right_value * factor
        return tuple(result)

    def __mul__(self, other):
        other = self._coerce(other)
        return self.field.element(self._multiply_coefficients(other.coefficients))

    __rmul__ = __mul__

    def inverse(self):
        if all(value == 0 for value in self.coefficients):
            raise ZeroDivisionError("zero has no field inverse")
        degree = self.field.degree
        columns = []
        for index in range(degree):
            basis = [Fraction(0)] * degree
            basis[index] = Fraction(1)
            columns.append(self._multiply_coefficients(tuple(basis)))
        matrix = [
            [columns[column][row] for column in range(degree)]
            for row in range(degree)
        ]
        rhs = [Fraction(0)] * degree
        rhs[0] = Fraction(1)
        solution = _solve_square(matrix, rhs)
        if solution is None:
            raise ArithmeticError("nonzero field element had singular multiplication map")
        return self.field.element(solution)

    def __truediv__(self, other):
        other = self._coerce(other)
        if all(value == 0 for value in other.coefficients):
            raise ZeroDivisionError("division by zero")
        if all(value == 0 for value in other.coefficients[1:]):
            return self.field.element(tuple(
                value / other.coefficients[0] for value in self.coefficients
            ))
        return self * other.inverse()

    def __rtruediv__(self, other):
        return self.field.rational(other) / self

    def _sign_at_depth(self, coefficients, depth):
        if depth == 0:
            return _sign_rational(coefficients[0])
        half = 1 << (depth - 1)
        a_coefficients = coefficients[:half]
        b_coefficients = coefficients[half:2 * half]
        sign_a = self._sign_at_depth(a_coefficients, depth - 1)
        sign_b = self._sign_at_depth(b_coefficients, depth - 1)
        if sign_a == 0:
            return sign_b
        if sign_b == 0:
            return sign_a
        if sign_a == sign_b:
            return sign_a

        a_full = [Fraction(0)] * self.field.degree
        b_full = [Fraction(0)] * self.field.degree
        a_full[:half] = a_coefficients
        b_full[:half] = b_coefficients
        a = self.field.element(a_full)
        b = self.field.element(b_full)
        radicand = self.field.generators[depth - 1]
        comparison = a * a - (b * b) * radicand
        sign_comparison = self._sign_at_depth(
            comparison.coefficients[:half], depth - 1
        )
        return sign_comparison if sign_a > 0 else -sign_comparison

    def sign(self):
        return self._sign_at_depth(self.coefficients, len(self.field.generators))

    def __eq__(self, other):
        if isinstance(other, MultiQuadraticElement):
            if self.field.generators == other.field.generators:
                return self.coefficients == other.coefficients
            self_is_rational = all(value == 0 for value in self.coefficients[1:])
            other_is_rational = all(value == 0 for value in other.coefficients[1:])
            if self_is_rational and other_is_rational:
                return self.coefficients[0] == other.coefficients[0]
            raise ValueError("equality across distinct non-rational field bases is unsupported")
        try:
            rational = _q(other)
        except (TypeError, ValueError):
            return False
        return (all(value == 0 for value in self.coefficients[1:]) and
                self.coefficients[0] == rational)

    def __hash__(self):
        if all(value == 0 for value in self.coefficients[1:]):
            return hash(self.coefficients[0])
        return hash((self.field.generators, self.coefficients))

    def _compare(self, other):
        return (self - other).sign()

    def __lt__(self, other):
        return self._compare(other) < 0

    def __le__(self, other):
        return self._compare(other) <= 0

    def __gt__(self, other):
        return self._compare(other) > 0

    def __ge__(self, other):
        return self._compare(other) >= 0
