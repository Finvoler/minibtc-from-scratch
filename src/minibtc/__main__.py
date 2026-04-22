"""Tiny CLI: ``python -m minibtc demo | mine | sign``."""
from __future__ import annotations

import argparse
import sys

from . import Blockchain, Wallet


def _demo() -> None:
    bc = Blockchain(difficulty=3)
    for msg in ("alice pays bob 1", "bob pays carol 0.5", "carol stakes 0.25"):
        bc.add_block(msg)
    for i, blk in enumerate(bc.chain):
        print(f"#{i} {blk.compute_hash()[:20]}...  prev={blk.prev_block_hash[:10]}...  nonce={blk.nonce}")
    print(f"chain valid: {bc.is_valid()}")


def _mine(difficulty: int) -> None:
    bc = Blockchain(difficulty=difficulty)
    blk = bc.add_block("hello")
    print(blk.to_dict())


def _sign(message: str) -> None:
    w = Wallet()
    z = w.message_hash(message.encode())
    sig = w.sign(message.encode())
    from .transaction import Transaction
    ok = Transaction().verify_input(z, w.public_key, sig)
    print(f"address  : {w.address}")
    print(f"signature: {sig}")
    print(f"verified : {ok}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="minibtc")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo")
    m = sub.add_parser("mine")
    m.add_argument("--difficulty", type=int, default=3)
    s = sub.add_parser("sign")
    s.add_argument("message")
    args = ap.parse_args(argv)

    if args.cmd == "demo":
        _demo()
    elif args.cmd == "mine":
        _mine(args.difficulty)
    elif args.cmd == "sign":
        _sign(args.message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
