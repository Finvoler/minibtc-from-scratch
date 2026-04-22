"""minibtc — a zero-dependency, from-scratch Bitcoin core in pure Python.

Modules
-------
* :mod:`minibtc.curve`       — Secp256k1 elliptic-curve arithmetic.
* :mod:`minibtc.transaction` — ECDSA signature verification.
* :mod:`minibtc.block`       — Block header, double-SHA256, Proof-of-Work.
* :mod:`minibtc.wallet`      — Key-pair generation, signing, WIF utilities.
* :mod:`minibtc.chain`       — Toy blockchain that mines and validates blocks.
"""
from .config import A, B, GX, GY, N, P
from .curve import CurvePoint, inv
from .transaction import Transaction
from .block import Block, double_sha256
from .wallet import Wallet
from .chain import Blockchain

__all__ = [
    "A", "B", "GX", "GY", "N", "P",
    "CurvePoint", "inv",
    "Transaction",
    "Block", "double_sha256",
    "Wallet",
    "Blockchain",
]
__version__ = "0.1.0"
