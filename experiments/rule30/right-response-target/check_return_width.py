"""Check the width law of the 0111-driven right half-line: with U_b(y) = ((y << 1) | b) ^ (y | (y >> 1)) and
G = U_1 U_1 U_1 U_0, lambda(U_b(y)) = lambda(y) + 1 for every y > 0, G(y) mod 2 = 1_H(y) with
H = {y : y mod 32 in {8, 16, 24}}, and every first return to H takes at least two blocks and adds at least eight cells.
Usage: check_return_width.py [Y K]; writes return_width_checks.json."""
import json, sys

Y = int(sys.argv[1]) if len(sys.argv) > 1 else 1 << 16
K = int(sys.argv[2]) if len(sys.argv) > 2 else 40
U = lambda b, y: ((y << 1) | b) ^ (y | (y >> 1))
G = lambda y: U(1, U(1, U(1, U(0, y))))
H = lambda y: y % 32 in (8, 16, 24)
lam = lambda y: y.bit_length()
width_ok = all(lam(U(b, y)) == lam(y) + 1 for y in range(1, Y) for b in (0, 1))
trigger_ok = all((G(y) & 1) == H(y) for y in range(Y))
returns, min_tau = 0, None
for y in range(1, 1 << 12):
    if not H(y): continue
    h, z, k = y, y, 0
    for _ in range(1, K):
        z = G(z); k += 1
        if H(z):
            assert lam(z) == lam(h) + 4 * k and k >= 2
            returns += 1; min_tau = k if min_tau is None else min(min_tau, k)
            h, k = z, 0
res = dict(Y=Y, K=K, width_law_holds=width_ok, trigger_identity_holds=trigger_ok, returns_checked=returns, min_return_blocks=min_tau)
assert width_ok and trigger_ok and min_tau >= 2
json.dump(res, open("return_width_checks.json", "w"), indent=1)
print(json.dumps(res))
