"""Block header, double-SHA256, and Proof-of-Work mining."""
from __future__ import annotations

import hashlib
import time


def double_sha256(content) -> str:
    """Bitcoin's double-SHA256 hash, returned as a 64-char hex string."""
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
        if verbose:
            print(f"   Mining started (target: {target}...)")
        while True:
            h = self.compute_hash()
            if h.startswith(target):
                if verbose:
                    print(f"   Block found! nonce={self.nonce} hash={h}")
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
# reference_block.py
import hashlib
import time

def double_sha256(content):
    if isinstance(content, str):
        content = content.encode('utf-8')
    return hashlib.sha256(hashlib.sha256(content).digest()).hexdigest()

class Block:
    def __init__(self, version, prev_block_hash, merkle_root, timestamp, bits, nonce=0):
        self.version = version
        self.prev_block_hash = prev_block_hash
        self.merkle_root = merkle_root
        self.timestamp = timestamp
        self.bits = bits
        self.nonce = nonce

    def compute_hash(self):
        # Simplified serialization for the benchmark
        # In real Bitcoin, this is little-endian binary packing, but string concat is fine for logic testing
        block_header = (str(self.version) + 
                        self.prev_block_hash + 
                        self.merkle_root + 
                        str(self.timestamp) + 
                        str(self.bits) + 
                        str(self.nonce))
        return double_sha256(block_header)

    def mine(self, difficulty_zeros):
        target_prefix = '0' * difficulty_zeros
        print(f"   ⛏️  Mining started (Target: {target_prefix}...)")
        
        while True:
            current_hash = self.compute_hash()
            if current_hash.startswith(target_prefix):
                print(f"   💎 Block Found! Nonce: {self.nonce}")
                print(f"      Hash: {current_hash}")
                return current_hash
            self.nonce += 1