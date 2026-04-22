"""Pytest unit tests for curve, transaction, block and chain."""
from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from minibtc import Block, Blockchain, CurvePoint, Transaction, Wallet
from minibtc.config import GX, GY, N, P
from minibtc.curve import inv


# ---------------------------------------------------------------------
# Curve
# ---------------------------------------------------------------------
class TestCurve:
    def test_inv_basic(self) -> None:
        assert inv(3, 11) == 4

    def test_inv_big_prime(self) -> None:
        a = 0xdeadbeefcafebabe
        assert inv(a, P) * a % P == 1

    def test_identity(self) -> None:
        G = CurvePoint(GX, GY)
        O = CurvePoint(None, None)
        assert (G + O).x == G.x
        assert (O + G).y == G.y

    def test_negation_vertical(self) -> None:
        G = CurvePoint(GX, GY)
        minus_G = CurvePoint(GX, (P - GY) % P)
        assert (G + minus_G).is_infinity()

    def test_doubling_standard_vector(self) -> None:
        """G + G on Secp256k1 must equal the published 2G coordinate."""
        G = CurvePoint(GX, GY)
        expected_x = 0xc6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5
        assert (G + G).x == expected_x

    def test_scalar_mult_consistency(self) -> None:
        G = CurvePoint(GX, GY)
        assert (G * 3).x == (G + G + G).x


# ---------------------------------------------------------------------
# Transaction / ECDSA
# ---------------------------------------------------------------------
class TestTransaction:
    def setup_method(self) -> None:
        self.tx = Transaction()
        self.w = Wallet(private_key=12345)

    def test_valid_signature(self) -> None:
        msg = b"hello world"
        z = self.w.message_hash(msg)
        sig = self.w.sign(msg)
        assert self.tx.verify_input(z, self.w.public_key, sig) is True

    def test_tampered_message_rejected(self) -> None:
        msg = b"hello"
        z = self.w.message_hash(msg)
        sig = self.w.sign(msg)
        assert self.tx.verify_input(z + 1, self.w.public_key, sig) is False

    def test_wrong_pubkey_rejected(self) -> None:
        msg = b"x"
        sig = self.w.sign(msg)
        z = self.w.message_hash(msg)
        other = Wallet(private_key=98765)
        assert self.tx.verify_input(z, other.public_key, sig) is False

    def test_out_of_range_signature_rejected(self) -> None:
        assert self.tx.verify_input(0xabc, self.w.public_key, (N + 1, 1)) is False


# ---------------------------------------------------------------------
# Block / PoW
# ---------------------------------------------------------------------
class TestBlock:
    def test_deterministic_hash(self) -> None:
        b = Block(1, "0" * 64, "a" * 64, timestamp=42, bits=0xFFFF, nonce=7)
        assert b.compute_hash() == b.compute_hash()
        assert len(b.compute_hash()) == 64

    def test_pow_finds_target(self) -> None:
        b = Block(1, "0" * 64, "a" * 64, timestamp=42, bits=0xFFFF)
        h = b.mine(3, verbose=False)
        assert h.startswith("000")

    def test_chain_integrity(self) -> None:
        bc = Blockchain(difficulty=2)
        bc.add_block("tx1")
        bc.add_block("tx2")
        assert bc.is_valid()
        # tamper
        bc.chain[1].merkle_root = "evil"
        assert bc.is_valid() is False
