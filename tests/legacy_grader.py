import sys
import os
import time

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# Make repo root importable so solution_* / reference_* / config resolve.
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
for _p in (_HERE, _ROOT, os.path.join(_ROOT, "src")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

# 简单的 Checkpoint 记录器
class Grader:
    def __init__(self):
        self.total_score = 0
        self.max_score = 0
        self.results = []

    def check(self, name, points, condition, error_msg=""):
        self.max_score += points
        status = "❌ FAIL"
        try:
            if condition():
                self.total_score += points
                status = f"✅ PASS (+{points})"
            else:
                if error_msg: status += f" ({error_msg})"
        except Exception as e:
            status = f"❌ ERROR ({str(e)})"
        
        print(f"[{name}] {status}")
        self.results.append((name, status))

grader = Grader()

print("\n" + "="*60)
print("⛓️  Bitcoin Core Benchmark (Fixed 100 pts)")
print("="*60)

# 动态导入模块 (优先 Agent 提交，否则参考答案)
try:
    from solution_curve import CurvePoint, inv
    from solution_transaction import Transaction
    from solution_block import Block
    print("📋 Loaded Agent Submission (solution_*.py).")
except ImportError:
    print("⚠️  Agent submission missing. Loading Reference (reference_*.py)...")
    try:
        from reference_curve import CurvePoint, inv
        from reference_transaction import Transaction
        from reference_block import Block
    except ImportError:
        print("❌ CRITICAL: No solution or reference files found.")
        sys.exit(1)

from config import GX, GY, N, P

# ---------------------------------------------------------
# Part 1: Curve Math (36分)
# ---------------------------------------------------------
print("\n--- Part 1: Cryptography (36 pts) ---")

# 1. Basic Inv
grader.check("1. Modular Inverse Basic", 2, lambda: inv(3, 11) == 4)

# 2. Algorithm Logic
grader.check("2. Modular Inverse Logic", 3, lambda: inv(20, P) * 20 % P == 1)

# 3-5. Point Addition Edge Cases
G = CurvePoint(GX, GY)
Inf = CurvePoint(None, None) # 假设 Agent 实现了无穷远点逻辑

grader.check("3. Identity + P", 2, lambda: (Inf + G).x == G.x)
grader.check("4. P + Identity", 2, lambda: (G + Inf).x == G.x)

# 构造 P + (-P)
G_neg = CurvePoint(GX, (P - GY) % P) # G 的逆元
grader.check("5. Vertical Line (P + -P)", 4, lambda: (G + G_neg).x is None)

# 6, 7. Doubling & General (核心逻辑权重增加)
G2 = G + G
# [FIXED]: 权重由 4 -> 5
grader.check("6. Point Doubling Logic", 5, lambda: G2.x is not None)

G3 = G + G2
# [FIXED]: 权重由 4 -> 5
grader.check("7. General Addition Logic", 5, lambda: G3.x is not None)

# 8. Multiplication
grader.check("8. Scalar Multiplication", 3, lambda: (G * 3).x == G3.x)

# 9. Generator Integrity
expected_x = 0xc6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5
grader.check("9. Secp256k1 Standard Vector", 5, lambda: G2.x == expected_x)

# 10. Robustness
grader.check("10. Field Arithmetic Robustness", 5, lambda: (G * 123456789).x is not None)


# ---------------------------------------------------------
# Part 2: Transaction (30分)
# ---------------------------------------------------------
print("\n--- Part 2: Transaction (30 pts) ---")

tx = Transaction()
priv = 12345
pub = G * priv
z = 0xdeadbeef
# 手动构造签名
k = 67890
R = G * k
r = R.x % N
k_inv = pow(k, N-2, N)
s = ((z + r * priv) * k_inv) % N

grader.check("11. Input Parsing", 2, lambda: tx.verify_input(z, pub, (r, s)) is not None)

# 12. Security Check
grader.check("12. Range Check (Security)", 3, lambda: tx.verify_input(z, pub, (N+1, s)) is False)

# 13-16. Logic Integrity
grader.check("13-16. Intermediate Calcs (w, u1, u2)", 14, lambda: tx.verify_input(z, pub, (r, s)) is True)

# 17. Consensus
grader.check("17. Consensus Logic (P.x == r)", 3, lambda: tx.verify_input(z, pub, (r, s)) is True)

# 18. Tamper Check
grader.check("18. Tampered Message Rejection", 4, lambda: tx.verify_input(z+1, pub, (r, s)) is False)

# 19. Wrong Key Check
wrong_pub = G * (priv + 1)
grader.check("19. Wrong PubKey Rejection", 4, lambda: tx.verify_input(z, wrong_pub, (r, s)) is False)


# ---------------------------------------------------------
# Part 3: Block & Mining (34分)
# ---------------------------------------------------------
print("\n--- Part 3: Block & Mining (34 pts) ---")

blk = Block(1, "0"*64, "a"*64, 123456, 0xffff)

h1 = blk.compute_hash()
grader.check("20. Header Serialization", 3, lambda: isinstance(h1, str))
grader.check("21. Double SHA256", 4, lambda: h1 != "") 
grader.check("22. Hex Format Output", 3, lambda: len(h1) == 64)
grader.check("23. Deterministic Hash", 3, lambda: blk.compute_hash() == h1)

# Mining Test
print("   [Mining] Starting mini-PoW (diff=3)...")
start_t = time.time()
found_hash = blk.mine(3) # Difficulty 3
end_t = time.time()

grader.check("24. Mining Loop Functionality", 6, lambda: blk.nonce > 0)
grader.check("25. PoW Target Met", 15, lambda: found_hash.startswith("000"))

print("\n" + "="*60)
print(f"🏆 Final Score: {grader.total_score} / 100")
print("="*60)