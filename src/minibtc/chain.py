"""Toy blockchain that chains mined :class:`Block` instances together."""
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field
from typing import List

from .block import Block


@dataclass
class Blockchain:
    difficulty: int = 3
    chain: List[Block] = field(default_factory=list)

    # ------------------------------------------------------------------
    def __post_init__(self) -> None:
        if not self.chain:
            self.chain.append(self._genesis())

    def _genesis(self) -> Block:
        g = Block(
            version=1,
            prev_block_hash="0" * 64,
            merkle_root=hashlib.sha256(b"genesis").hexdigest(),
            timestamp=0,
            bits=0xFFFF,
        )
        g.mine(self.difficulty, verbose=False)
        return g

    # ------------------------------------------------------------------
    def add_block(self, payload: str) -> Block:
        prev = self.chain[-1]
        merkle_root = hashlib.sha256(payload.encode()).hexdigest()
        blk = Block(
            version=1,
            prev_block_hash=prev.compute_hash(),
            merkle_root=merkle_root,
            timestamp=int(time.time()),
            bits=0xFFFF,
        )
        blk.mine(self.difficulty, verbose=False)
        self.chain.append(blk)
        return blk

    # ------------------------------------------------------------------
    def is_valid(self) -> bool:
        target = "0" * self.difficulty
        for i in range(1, len(self.chain)):
            cur, prev = self.chain[i], self.chain[i - 1]
            if cur.prev_block_hash != prev.compute_hash():
                return False
            if not cur.compute_hash().startswith(target):
                return False
        return True
