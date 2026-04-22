"""ECDSA signature verification over Secp256k1."""
from __future__ import annotations

from .config import GX, GY, N
from .curve import CurvePoint, inv


class Transaction:
    """Verifies ECDSA ``(r, s)`` signatures against a public key and hash."""

    def verify_input(self, z: int, public_key_point: CurvePoint, signature: tuple[int, int]) -> bool:
        r, s = signature

        if not (1 <= r < N and 1 <= s < N):
            return False

        w = inv(s, N)
        u1 = (z * w) % N
        u2 = (r * w) % N

        G = CurvePoint(GX, GY)
        P_point = (G * u1) + (public_key_point * u2)

        if P_point.is_infinity():
            return False
        return (P_point.x % N) == r
# reference_transaction.py
from config import N, GX, GY
# Note: In a real project we would import CurvePoint from logic, 
# but here we assume the passed public_key_point handles the math.
# To ensure standalone functionality, we assume standard G is available globally or passed in.
# For simplicity in this benchmark, we implement the math using the point objects.

class Transaction:
    def verify_input(self, z, public_key_point, signature):
        r, s = signature
        
        # ECDSA Verification Algorithm
        # 1. Check if r and s are in [1, N-1]
        if not (1 <= r < N and 1 <= s < N):
            return False
            
        # 2. Calculate w = s^-1 mod N
        # We need the 'inv' function. In a full import structure, we'd import it.
        # For this reference snippet, we assume 'inv' logic is available via the point or util.
        # Here we do a quick local inversion for safety if not provided.
        def local_inv(a, n):
            return pow(a, n-2, n) # Fermat's Little Theorem (slower but works for Prime N)
            
        w = local_inv(s, N)
        
        # 3. Calculate u1 = z * w mod N, u2 = r * w mod N
        u1 = (z * w) % N
        u2 = (r * w) % N
        
        # 4. Calculate P = u1*G + u2*Q
        # We need the Generator Point G. 
        # Since we can't easily import CurvePoint here without circular deps in this snippet,
        # we rely on the passed public_key_point class to handle __add__ and __mul__
        
        # Create a G point using the class of the public key
        PointClass = public_key_point.__class__ 
        G = PointClass(GX, GY)
        
        P = (G * u1) + (public_key_point * u2)
        
        # 5. Check if P.x == r
        if P.x is None: # Point at infinity
            return False
            
        return (P.x % N) == r