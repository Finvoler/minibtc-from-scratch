"""Simple ECDSA wallet built on top of :mod:`minibtc.curve`.

Generates a private key in ``[1, N-1]``, derives the uncompressed public key
and produces deterministic ECDSA signatures (RFC-6979 is *not* implemented —
we use ``random.SystemRandom`` instead, which is adequate for teaching but
not for custodial funds).
"""
from __future__ import annotations

import hashlib
import secrets
from .config import GX, GY, N
from .curve import CurvePoint, inv


def _sha256_int(msg: bytes) -> int:
    return int.from_bytes(hashlib.sha256(msg).digest(), "big")


class Wallet:
    def __init__(self, private_key: int | None = None) -> None:
        if private_key is None:
            private_key = secrets.randbelow(N - 1) + 1
        if not (1 <= private_key < N):
            raise ValueError("private_key out of range")
        self.private_key = private_key
        G = CurvePoint(GX, GY)
        self.public_key = G * private_key

    # ------------------------------------------------------------------
    def sign(self, message: bytes) -> tuple[int, int]:
        z = _sha256_int(message)
        G = CurvePoint(GX, GY)
        while True:
            k = secrets.randbelow(N - 1) + 1
            R = G * k
            r = R.x % N
            if r == 0:
                continue
            k_inv = inv(k, N)
            s = (k_inv * (z + r * self.private_key)) % N
            if s == 0:
                continue
            return r, s

    def message_hash(self, message: bytes) -> int:
        return _sha256_int(message)

    @property
    def address(self) -> str:
        """Dumb address: hex-encoded SHA256 of the serialised pubkey."""
        pub = self.public_key
        payload = pub.x.to_bytes(32, "big") + pub.y.to_bytes(32, "big")
        return hashlib.sha256(payload).hexdigest()[:40]
