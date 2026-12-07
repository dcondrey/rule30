"""Independent sampled check of the relay-buffer theorem (0111 drive).

Absorbed process: v_0 = z; v_(k+1) = G(v_k) if v_k even, else 90 + 128 (G(v_k) XOR q(v_k)).
F(z) = number of odd v_k before v enters a closed zero-safe set (lift(S20) or a pumped C_j).
Claim: N(P^m z) = 0 for every m >= F(z), where N counts zero-phase ones of the actual row.
Here F is computed with this file's own code, and P^m z is simulated directly for
m = 0..F+3, with entry recognised by stripping leading P blocks (P.A is closed zero-safe
when A is) and testing the remainder against S20 or C_j at every stripping depth.
Writes relay_buffer_check.json.
"""
import json, random, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "safe-invariant"))
from pumped_check import C

S20 = np.load(HERE.parent / "safe-invariant" / "safe_L20.npy")
CM = [(13 + 7 * j, set(C(j))) for j in range(4)]
PINT = 50


def G(y):
    for c in (0, 1, 1, 1):
        y = ((y << 1) | c) ^ (y | (y >> 1))
    return y


def q(y):
    return 5 if y % 16 == 9 else 7 if y % 32 == 17 else 4 if (y % 16 == 15 and y & 48) else 6


def certified(row):
    r = row
    while True:
        if S20[r & 0xFFFFF] or any((r & ((1 << L) - 1)) in s for L, s in CM):
            return True
        if r & 127 != PINT:
            return False
        r >>= 7


def F_of(z, T=2000):
    v, f = z, 0
    for _ in range(T):
        if certified(v):
            return f
        if v & 1:
            f += 1
            v = 90 + 128 * (G(v) ^ q(v))
        else:
            v = G(v)
    return None


def N_of(y, T=3000):
    n = 0
    for _ in range(T):
        if certified(y):
            return n
        n += y & 1
        y = G(y)
    return None


def main():
    rng = random.Random(7)
    zs = [rng.getrandbits(24) for _ in range(3000)] + list(range(64))
    bad, maxF, rows = [], 0, 0
    for z in zs:
        F = F_of(z)
        assert F is not None, z
        maxF = max(maxF, F)
        for m in range(F + 4):
            y = z
            for _ in range(m):
                y = 50 + 128 * y
            n = N_of(y)
            rows += 1
            if n is None or (m >= F and n != 0):
                bad.append((z, m, F, n))
    out = dict(seeds=len(zs), rows_simulated=rows, max_F=maxF, failures=bad[:10], n_failures=len(bad))
    print(json.dumps(out))
    (HERE / "relay_buffer_check.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
