"""Checks for experiments/rule30/joint-history/RESULTS.md: (1) the weight-one Rota-Baxter identity
R(A)*R(B) = R(A*R(B) + R(A)*B + A*B) for the support algebra (A*B the parity-counted bitwise-OR convolution, R the
index increment, + symmetric difference) on every pair of subsets of {0..K-1}, and associativity of the induced
product on subsets of {0..2}; (2) the singleton and the seed {0, 1} differ exactly on D_t = {t+1} (t even),
{t, t+1} (t odd), so their centres and left halves agree for all t checked; (3) three finite seeds with centre
prefix 010101010 whose XOR has one initial left one and breaks the prefix. Usage: check_support_algebra_and_controls.py [K T];
writes support_algebra_and_controls.json."""
import json, sys

K = int(sys.argv[1]) if len(sys.argv) > 1 else 6
T = int(sys.argv[2]) if len(sys.argv) > 2 else 300


def conv(A, B):
    c = {}
    for a in A:
        for b in B:
            c[a | b] = c.get(a | b, 0) ^ 1
    return frozenset(z for z, v in c.items() if v)


def R(A): return frozenset(a + 1 for a in A)


def sd(*s):
    out = frozenset()
    for x in s: out ^= x
    return out


def circ(A, B): return sd(conv(A, R(B)), conv(R(A), B), conv(A, B))


subs = [frozenset(i for i in range(K) if m >> i & 1) for m in range(1 << K)]
rb_fail = sum(conv(R(A), R(B)) != R(circ(A, B)) for A in subs for B in subs)
s3 = [frozenset(i for i in range(3) if m >> i & 1) for m in range(8)]
assoc_fail = sum(circ(circ(A, B), C) != circ(A, circ(B, C)) for A in s3 for B in s3 for C in s3)


def step(row, W):
    return [(row[i - 1] ^ (row[i] | row[i + 1])) if 0 < i < 2 * W else 0 for i in range(2 * W + 1)]


W = T + 5
x = [0] * (2 * W + 1); y = [0] * (2 * W + 1); x[W] = y[W] = y[W + 1] = 1
obs_ok = True
for t in range(T):
    d = {i - W for i in range(2 * W + 1) if x[i] != y[i]}
    if d != ({t + 1} if t % 2 == 0 else {t, t + 1}): obs_ok = False; break
    x, y = step(x, W), step(y, W)


def centre(ones, n, W=60):
    row = [0] * (2 * W + 1)
    for p in ones: row[W + p] = 1
    out = []
    for _ in range(n): out.append(row[W]); row = step(row, W)
    return "".join(map(str, out))


A, B, C = {-7, -1}, {-7, -5, -3, -2, 1}, {-5, -3, -2, 1, 2, 3, 4}
Z = A ^ B ^ C
res = dict(K=K, T=T, rota_baxter_pairs=len(subs) ** 2, rota_baxter_failures=rb_fail, associativity_triples=512, associativity_failures=assoc_fail,
           observability_formula_holds_to=T if obs_ok else None, affine_prefixes=[centre(s, 9) for s in (A, B, C)], affine_xor=sorted(Z),
           affine_xor_left_ones=sum(1 for p in Z if p < 0), affine_xor_centre=centre(Z, 12))
assert rb_fail == 0 and assoc_fail == 0 and obs_ok and res["affine_prefixes"] == ["010101010"] * 3 and res["affine_xor_centre"].startswith("01001")
json.dump(res, open("support_algebra_and_controls.json", "w"), indent=1)
print(json.dumps(res))
