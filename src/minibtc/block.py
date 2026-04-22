"""Block header, double-SHA256, and Proof-of-Work mining."""
from __future__ import annotations

import hashlib
import time


def double_sha256(content) -> str:
    """Bitcoin double-SHA256 hash, returned as a 64-char hex string."""
    if isinstance(content, str):
        content = content.encode("utf-8")
    return hashlib.sha256(hashlib.sha256(content).digest()).hexdigest()


class Block:
    __slots__ = ("version", "prev_block_hash", "merkle_root", "timestamp", "bits", "nonce")

    def __init__(
        self,
        version: int,
        prev_block_hash: str,
        merkle_root: str,
        timestamp: int | None = None,
        bits: int = 0xFFFF,
        nonce: int = 0,
    ) -> None:
        self.version = version
        self.prev_block_hash = prev_block_hash
        self.merkle_root = merkle_root
        self.timestamp = timestamp if timestamp is not None else int(time.time())
        self.bits = bits
        self.nonce = nonce

    def compute_hash(self) -> str:
        header = (
            str(self.version)
            + self.prev_block_hash
            + self.merkle_root
            + str(self.timestamp)
            + str(self.bits)
            + str(self.nonce)
        )
        return double_sha256(header)

    def mine(self, difficulty_zeros: int, verbose: bool = True) -> str:
        target = "0" * difficulty_zeros
        while True:
            h = self.compute_hash()
            if h.startswith(target):
                return h
            self.nonce += 1

    def to_dict(self) -> dict:
        return {
            "version": self.version,
            "prev_block_hash": self.prev_block_hash,
            "merkle_root": self.merkle_root,
            "timestamp": self.timestamp,
            "bits": self.bits,
            "nonce": self.nonce,
            "hash": self.compute_hash(),
        }
