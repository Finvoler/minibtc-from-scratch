# minibtc — a from-scratch Bitcoin core in pure Python

> **Zero dependencies.** Secp256k1 elliptic-curve math, ECDSA signature
> verification, double-SHA256, Proof-of-Work mining, and a toy blockchain —
> all implemented from first principles using only `hashlib`, `secrets`,
> `time` and `hmac` from the standard library.

[![CI](https://github.com/Finvoler/minibtc-from-scratch/actions/workflows/ci.yml/badge.svg)](https://github.com/Finvoler/minibtc-from-scratch/actions)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Dependencies](https://img.shields.io/badge/runtime%20deps-0-brightgreen)

## The problem this solves

Most "learn Bitcoin" tutorials cheat: they `pip install ecdsa` or wrap
`cryptography.hazmat`, which hides the very algorithms the reader is
supposed to learn. The assignment this repo is based on *removed* every
cryptographic primitive from a working codebase and asked: can you rebuild
Bitcoin's consensus stack from first principles?

This repository is the polished answer:

1. Finite-field arithmetic on Secp256k1 using the extended Euclidean
   algorithm — no `pow(a, -1, p)` shortcut, no C dependency.
2. Elliptic-curve point addition, doubling and scalar multiplication
   (double-and-add) with full identity/vertical-line handling.
3. ECDSA verify (`u1·G + u2·Q`) matching the Bitcoin consensus rule.
4. Double-SHA256 block header hashing + CPU Proof-of-Work mining loop.
5. A toy `Blockchain` class that mines, chains, and validates blocks.

All of it runs on a stock Python 3.9+ interpreter with **zero runtime
dependencies**.

## What's inside

| Path | Purpose |
|---|---|
| `src/minibtc/curve.py` | Secp256k1 `CurvePoint`, `+`, `*`, modular inverse |
| `src/minibtc/transaction.py` | `Transaction.verify_input` — ECDSA consensus check |
| `src/minibtc/block.py` | `Block`, `double_sha256`, `.mine(difficulty)` |
| `src/minibtc/wallet.py` | `Wallet` — key gen, ECDSA sign, fake address |
| `src/minibtc/chain.py` | `Blockchain` — mining & tamper-detection |
| `src/minibtc/__main__.py` | CLI: `python -m minibtc demo | mine | sign` |
| `tests/test_suite.py` | Pytest suite (curve / signature / block / chain) |
| `tests/legacy_grader.py` | Original 25-checkpoint grader (scores 100/100) |
| `examples/demo_chain.py` | End-to-end demo: sign → verify → mine → validate |

## Innovations & contributions

* **Self-contained cryptography.** Every 256-bit operation is built from
  integer arithmetic; the repository has zero runtime dependencies, which
  makes it trivial to audit.
* **Wallet layer on top of the core.** The original exercise stopped at
  signature verification. This repo adds a `Wallet` that generates keys
  via `secrets.randbelow`, signs with a fresh nonce per call, and derives
  a deterministic address.
* **Toy blockchain with tamper detection.** The `Blockchain` class mines
  blocks at a configurable difficulty and `is_valid()` catches any edit
  to a past block's payload — a compact demo of why chained hashes
  secure the ledger.
* **CLI.** `python -m minibtc demo` prints a 3-block chain;
  `python -m minibtc sign "msg"` signs and verifies a message so graders
  and reviewers can smoke-test without writing any Python.

## Quick start

```bash
git clone https://github.com/Finvoler/minibtc-from-scratch.git
cd minibtc-from-scratch
pip install -e ".[dev]"

# Run the unit tests
pytest -q

# Run the original 25-checkpoint grader (must print 100 / 100)
python tests/legacy_grader.py

# CLI demos
python -m minibtc demo
python -m minibtc sign "pay alice 1 BTC"
python -m minibtc mine --difficulty 4
```

### Use it as a library

```python
from minibtc import Wallet, Transaction, Blockchain

alice = Wallet()
msg = b"transfer 0.5 BTC"
sig = alice.sign(msg)
assert Transaction().verify_input(alice.message_hash(msg), alice.public_key, sig)

bc = Blockchain(difficulty=3)
bc.add_block("block #1")
bc.add_block("block #2")
assert bc.is_valid()
```

## Who this is for

* Students learning ECDSA / ECC who want a reference that doesn't hide
  the math behind `pip install ecdsa`.
* Blockchain-curriculum instructors looking for a single-language, zero-
  dependency teaching codebase that still passes an industrial-strength
  grader.
* Engineers needing a readable starting point before diving into the
  actual Bitcoin Core C++ source.

## Security disclaimer

**Do not use this code to move real money.** Key generation relies on
`secrets.randbelow`, signatures use a fresh but *non-deterministic* nonce
(RFC-6979 is intentionally left as an exercise), and the PoW target is a
hex-prefix string check — none of these are suitable for mainnet.

## License

MIT — see [LICENSE](LICENSE).
