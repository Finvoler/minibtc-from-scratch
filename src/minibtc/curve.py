"""Secp256k1 elliptic-curve arithmetic.

All operations run in the prime field :math:`\\mathbb{F}_P` with the curve
:math:`y^2 = x^3 + A x + B` (A = 0, B = 7) defined by Bitcoin's Secp256k1
standard. The module exposes:

* :func:`inv`  — modular multiplicative inverse via extended Euclidean.
* :class:`CurvePoint` — affine point with ``+`` and scalar ``*``.
"""
from .config import A, P


def inv(a: int, n: int) -> int:
    """Modular multiplicative inverse of ``a`` modulo ``n``.

    Implemented with the extended Euclidean algorithm so it works for the
    256-bit field order used by Secp256k1.
    """
    if a == 0:
        return 0
    lm, hm = 1, 0
    low, high = a % n, n
    while low > 1:
        r = high // low
        nm, new = hm - lm * r, high - low * r
        lm, low, hm, high = nm, new, lm, low
    return lm % n


class CurvePoint:
    """Affine point ``(x, y)`` on Secp256k1. ``(None, None)`` is the identity."""

    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def is_infinity(self) -> bool:
        return self.x is None

    def __eq__(self, other: object) -> bool:
        return isinstance(other, CurvePoint) and self.x == other.x and self.y == other.y

    def __repr__(self) -> str:
        return "Infinity" if self.is_infinity() else f"CurvePoint(x={hex(self.x)}, y={hex(self.y)})"

    def __add__(self, other: "CurvePoint") -> "CurvePoint":
        if self.x is None:
            return other
        if other.x is None:
            return self
        if self.x == other.x and self.y == other.y:
            slope = (3 * self.x ** 2 + A) * inv(2 * self.y, P) % P
        elif self.x == other.x:
            return CurvePoint(None, None)
        else:
            slope = (other.y - self.y) * inv(other.x - self.x, P) % P
        x_new = (slope ** 2 - self.x - other.x) % P
        y_new = (slope * (self.x - x_new) - self.y) % P
        return CurvePoint(x_new, y_new)

    def __mul__(self, coefficient: int) -> "CurvePoint":
        coef = coefficient
        current = self
        result = CurvePoint(None, None)
        while coef:
            if coef & 1:
                result += current
            current += current
            coef >>= 1
        return result

    __rmul__ = __mul__
# reference_curve.py
from config import P, N, A, B

def inv(a, n):
    # Extended Euclidean Algorithm
    if a == 0:
        return 0
    lm, hm = 1, 0
    low, high = a % n, n
    while low > 1:
        r = high // low
        nm, new = hm - lm * r, high - low * r
        lm, low, hm, high = nm, new, lm, low
    return lm % n

class CurvePoint:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        # 0. Handle Identity (Point at Infinity)
        if self.x is None: return other
        if other.x is None: return self

        # 1. Point Doubling (P + P)
        if self.x == other.x and self.y == other.y:
            # Slope lambda = (3x^2 + a) / 2y
            slope = (3 * self.x**2 + A) * inv(2 * self.y, P) % P
        # 2. Vertical Line (P + -P = Infinity)
        elif self.x == other.x:
            return CurvePoint(None, None)
        # 3. General Addition (P + Q)
        else:
            # Slope lambda = (y2 - y1) / (x2 - x1)
            slope = (other.y - self.y) * inv(other.x - self.x, P) % P

        # Calculate new coordinates
        x_new = (slope**2 - self.x - other.x) % P
        y_new = (slope * (self.x - x_new) - self.y) % P

        return CurvePoint(x_new, y_new)

    def __mul__(self, coefficient):
        coef = coefficient
        current = self
        result = CurvePoint(None, None)
        while coef:
            if coef & 1:
                result += current
            current += current
            coef >>= 1
        return result