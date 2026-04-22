"""End-to-end demo: generate wallet → sign → verify → mine blocks → validate chain."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from minibtc import Blockchain, Transaction, Wallet


def main() -> None:
    alice = Wallet()
    print(f"Alice addr: {alice.address}")
    msg = b"pay 1 BTC to bob"
    z = alice.message_hash(msg)
    sig = alice.sign(msg)
    ok = Transaction().verify_input(z, alice.public_key, sig)
    print(f"signature verified: {ok}")

    bc = Blockchain(difficulty=3)
    for i in range(3):
        blk = bc.add_block(f"block payload {i}")
        print(f"mined block {i+1} — nonce={blk.nonce} hash={blk.compute_hash()[:16]}...")

    print(f"chain valid: {bc.is_valid()} | length: {len(bc.chain)}")


if __name__ == "__main__":
    main()
