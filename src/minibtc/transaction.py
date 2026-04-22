"""ECDSA signature verification over Secp256k1."""
from __future__ import annotations

from .config import GX, GY, N
from .curve import CurvePoint, inv


class Transaction:
    """Verifies ECDSA (r, s) signatures against a public key and hash."""

    def verify_input(self, z: int, public_key_point: CurvePoint, signature: tuple) -> bool:
        r, s = signature

        if not (1 <= r < N and 1 <= s < N):
            return False

        w = inv(s, N)
        u1 = (z * w) % N
        u2 = (r * w) % N

        G = CurvePoint(GX, GY)
        P_point = (G * u1) + (public_key_point * u2)

        if P_point.is_infinity():
            return False
        return (P_point.x % N) == r
