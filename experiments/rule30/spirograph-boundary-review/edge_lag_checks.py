"""Two-edge claims of the third report: lag-p first-disagreement depths from each edge, the edge integer maps, and
the two-edge identity. L_t(j) = X_t(j - t), R_t(j) = X_t(t - j).
Usage: uv run python -I edge_lag_checks.py
"""
import random

T = 32768
LAGS = [1 << k for k in range(11)]
FRONT_TIMES = (4096, 8192, 16384, 32768)
N = T + max(LAGS) + 1
mask = (1 << (2 * N + 1)) - 1
keep = {t + p for t in FRONT_TIMES for p in [0] + LAGS}
rows = {}
row = 1 << N
for t in range(max(keep) + 1):
    if t in keep:
        rows[t] = row
    row = ((row << 1) ^ (row | (row >> 1))) & mask


def d_left(t, p):
    x = (rows[t] >> (N - t)) ^ (rows[t + p] >> (N - t - p))
    return (x & -x).bit_length() - 1


def d_right(t, p):
    x = (rows[t] << p) ^ rows[t + p]
    return N + t + p - (x.bit_length() - 1)


print("p | D_R(32768, p) | D_L(32768, p)")
for p in LAGS:
    print(p, d_right(T, p), d_left(T, p))
print("D_R(t, p) constant over t in", FRONT_TIMES, ":", all(len({d_right(t, p) for t in FRONT_TIMES}) == 1 for p in LAGS))
print("D_L(t, 16) / t:", [(t, d_left(t, 16), round(d_left(t, 16) / t, 4)) for t in FRONT_TIMES])
print("D_L(t, p) nondecreasing over those t:", all(d_left(a, p) <= d_left(b, p) for p in LAGS for a, b in zip(FRONT_TIMES, FRONT_TIMES[1:])))


def psi(a):
    return (a << 2) ^ ((a << 1) | a)


def phi(a):
    return a ^ ((a << 1) | (a << 2))


def rev(a, n):
    return int(format(a, f"0{n}b")[::-1], 2)


a = b = 1
ok_center = ok_rev = True
for t in range(2048):
    ok_center &= ((a >> t) & 1) == ((b >> t) & 1)
    ok_rev &= rev(a, 2 * t + 1) == b and a < (1 << (2 * t + 1))
    a, b = psi(a), phi(b & ((1 << (2 * t + 1)) - 1))
print("bit_t(Psi^t(1)) = bit_t(Phi^t(1)) and rows reversed, t < 2048:", ok_center and ok_rev)

# Two-edge identity E_L(t, t+x, p) XOR E_R(t, t-x, p) = X_{t+p}(x-p) XOR X_{t+p}(x+p), on stored rows.
rng = random.Random(20261205)


def cell(t, x):
    return (rows[t] >> (N + x)) & 1


bad = 0
for _ in range(20000):
    t = rng.choice(FRONT_TIMES)
    p = rng.choice(LAGS)
    x = rng.randint(-t, t)
    el = cell(t, x) ^ cell(t + p, x - p)
    er = cell(t, x) ^ cell(t + p, x + p)
    bad += (el ^ er) != (cell(t + p, x - p) ^ cell(t + p, x + p))
print("two-edge identity, 20000 random (t, x, p), failures:", bad)


# Fourth report: lag-p disagreement field e = s XOR s'. Exhaustive local checks of its update formula and of the
# unit-speed advance of the rightmost left disagreement q when e(0) = 0.
def r30(a, b, c):
    return a ^ (b | c)


bad = 0
for v in range(64):
    a, b, c, ea, eb, ec = ((v >> i) & 1 for i in range(6))
    direct = r30(a, b, c) ^ r30(a ^ ea, b ^ eb, c ^ ec)
    formula = ea ^ ((1 ^ c) & eb) ^ ((1 ^ b) & ec) ^ (eb & ec)
    bad += direct != formula
print("disagreement update formula, all 64 local cases, failures:", bad)

cases = bad = 0
for q in (-2, -3, -4, -5):
    xs = list(range(q - 1, 2))  # cells q-1 .. 1
    for sv in range(1 << len(xs)):
        s = {x: (sv >> i) & 1 for i, x in enumerate(xs)}
        for e_left in (0, 1):
            for e_right in (0, 1):
                e = {x: 0 for x in xs}
                e[q - 1], e[q], e[1] = e_left, 1, e_right
                nxt = {x: r30(s[x - 1], s[x], s[x + 1]) ^ r30(s[x - 1] ^ e[x - 1], s[x] ^ e[x], s[x + 1] ^ e[x + 1]) for x in range(q, 0)}
                cases += 1
                bad += not (nxt[q + 1] == 1 and all(nxt[x] == 0 for x in range(q + 2, 0)))
print("q(t) <= -2 and e_t(0) = 0 give q(t+1) = q(t)+1, q = -2..-5 exhaustive, (cases, failures):", (cases, bad))
