"""Left-edge frame realizability inside the (L1)-reconstructed rows, at depth.

Enumerates admissible rho words of length L (set HC: no 11; set HC5: no 11, no 00000),
reconstructs E_m (even-time) and O_m (odd-time) values of column -m for m <= 2L-1 by
left-permutivity from the (L1) column, then tests whether the settled left-edge frame of a
finite seed can sit at edge position e.

Settled frame (reset chain D_d(t+1) = D_{d-2} XOR (D_{d-1} OR D_d), D_0 = 1): for t >= 14
(D_0..D_10)(t) = (1, 1, 0, c, 1, c, c, 0, d, 1, c XOR d), c = D_3(t), d = D_8(t).
A finite seed of width w has D_j(t) = s(t, -(w+t)+j), so its row at time t carries this frame
at cells -(w+t) .. -(w+t)+10 and zeros beyond -(w+t). Gate G1 checks the frame by direct
simulation of the zero-wall system on random finite seeds.

Also: forbidden even-row patterns of length 6 per position (which position-dependent
constraints on the reconstructed rows persist), and the aligned-pair maxima to depth.
Usage: uv run --no-project --with numpy python density-rigidity_frames.py [CSET] [L]
"""
import sys
import numpy as np

CSET = sys.argv[1] if len(sys.argv) > 1 else "HC5"
L = int(sys.argv[2]) if len(sys.argv) > 2 else 30
rng = np.random.default_rng(20260916)


def admissible_words(n, cset):
    words = np.zeros((1, 0), dtype=np.uint8)
    for _ in range(n):
        w0 = np.concatenate([words, np.zeros((len(words), 1), np.uint8)], axis=1)
        w1 = np.concatenate([words, np.ones((len(words), 1), np.uint8)], axis=1)
        k = w0.shape[1]
        ok0 = np.ones(len(w0), bool)
        ok1 = np.ones(len(w1), bool)
        if k >= 2:
            ok1 &= w1[:, -2] == 0                       # no 11
        if cset == "HC5" and k >= 5:
            ok0 &= np.any(w0[:, -5:], axis=1)           # no 00000
        words = np.concatenate([w0[ok0], w1[ok1]], axis=0)
    return words


rho = admissible_words(L, CSET)
N = len(rho)
T = 2 * L
M = 2 * L - 1
print(f"# frames: CSET={CSET} L={L} admissible words={N} depth M={M}")

E = np.zeros((M + 1, N), np.uint8)
O = np.zeros((M + 1, N), np.uint8)
prev2 = np.zeros((T, N), np.uint8)           # column 0
prev1 = np.zeros((T, N), np.uint8)           # column -1
prev1[0::2, :] = 1 - rho.T
prev1[1::2, :] = 1
E[1], O[1] = prev1[0], prev1[1]
for m in range(2, M + 1):
    tmax = T - m + 1
    cur = np.zeros((T, N), np.uint8)
    cur[:tmax] = prev1[1:tmax + 1] ^ (prev1[:tmax] | prev2[:tmax])
    E[m], O[m] = cur[0], cur[1]
    prev2, prev1 = prev1, cur
del prev1, prev2, cur

# ---- G1: the settled frame by direct simulation of the zero-wall half-line ------------------
def zero_wall_run(seed, tsteps):
    w = len(seed)
    width = w + tsteps + 2
    row = np.zeros(width + 1, np.uint8)      # index i <-> cell -(width - i); last index = wall cell 0
    row[width - w:width] = seed[::-1]         # seed[j] = s(0, -(j+1))
    rows = [row.copy()]
    for _ in range(tsteps):
        nxt = np.zeros_like(row)
        left = np.concatenate([[0], row[:-1]])
        right = np.concatenate([row[1:], [0]])
        nxt = left ^ (row | right)
        nxt[-1] = 0
        row = nxt
        rows.append(row.copy())
    return np.array(rows), width


g1_fail = 0
g1_checked = 0
for trial in range(300):
    w = int(rng.integers(1, 31))
    seed = rng.integers(0, 2, size=w).astype(np.uint8)
    seed[w - 1] = 1                            # leftmost 1 at -w
    rows, width = zero_wall_run(seed, 80)
    for t in range(14, 81):
        edge = width - (w + t)                 # index of cell -(w+t)
        D = [int(rows[t, edge + j]) for j in range(11)]
        c, d = D[3], D[8]
        frame = [1, 1, 0, c, 1, c, c, 0, d, 1, c ^ d]
        beyond = int(rows[t, :edge].sum())
        g1_checked += 1
        if D != frame or beyond != 0:
            g1_fail += 1
    # alternation of D_3 and period 4 of D_8 at t >= 14
    d3 = [int(rows[t, width - (w + t) + 3]) for t in range(14, 81)]
    d8 = [int(rows[t, width - (w + t) + 8]) for t in range(14, 81)]
    if any(d3[i] == d3[i + 1] for i in range(len(d3) - 1)) or any(d8[i] == d8[i + 2] for i in range(len(d8) - 2)):
        g1_fail += 1
print(f"G1 settled-frame gate: {g1_checked} (seed,t) checks, failures={g1_fail} -> {'PASS' if g1_fail == 0 else 'FAIL'}")

# ---- frame realizability in the reconstructed rows ------------------------------------------
def frame_counts(R, e):
    out = {}
    for c in (0, 1):
        for d in (0, 1):
            frame = [1, 1, 0, c, 1, c, c, 0, d, 1, c ^ d]
            ok = np.ones(N, bool)
            for off, v in enumerate(frame):
                ok &= R[e - off] == v
            n = int(ok.sum())
            z = -1
            if n:
                z = 0
                alive = ok.copy()
                for zz in range(1, M - e + 1):
                    alive &= R[e + zz] == 0
                    if not alive.any():
                        break
                    z = zz
            out[(c, d)] = (n, z)
    return out


print("# settled 11-cell frame (D_0..D_10) at edge position e: count of admissible windows realizing it,")
print("#   and the longest zero run beyond the edge among them (limit 2L-1-e); '-' = not realizable")
print("#   even rows E (edge at even time)            | odd rows O (edge at odd time)")
print("#   e   (c,d)=00      01      10      11       |  00      01      10      11")
never_even, never_odd = [], []
for e in range(11, M + 1):
    fe = frame_counts(E, e)
    fo = frame_counts(O, e)
    def fmt(v):
        n, z = v
        return f"{n:5d}/{z:<2d}" if n else "    -   "
    line = f"  {e:3d}  " + " ".join(fmt(fe[k]) for k in ((0, 0), (0, 1), (1, 0), (1, 1)))
    line += "  |  " + " ".join(fmt(fo[k]) for k in ((0, 0), (0, 1), (1, 0), (1, 1)))
    print(line)
    if all(fe[k][0] == 0 for k in fe):
        never_even.append(e)
    if all(fo[k][0] == 0 for k in fo):
        never_odd.append(e)
print(f"# positions with NO even-row frame for any (c,d): {never_even}")
print(f"# positions with NO odd-row frame for any (c,d): {never_odd}")
print()

# ---- aligned-pair maxima and even-row mass to depth ------------------------------------------
print("# aligned pairs E_{2j-1}+E_{2j}: max over admissible windows, j = 1..")
print("  " + " ".join(f"P{j}={int((E[2*j-1].astype(int) + E[2*j]).max())}" for j in range(1, M // 2 + 1)))
print()

# ---- widths killed by the per-time frame test with phase consistency -------------------------
# A width-w seed has its edge at e = w + t at time t; D_3(t) = c0 at even t, 1-c0 at odd t;
# D_8(t) = d0, c0^d0, 1^d0, 1^c0^d0 for t = 14 mod 4, 15, 16, 17. Require the frame plus
# min(Z, M-e) zeros beyond the edge, at every t in [14, M-w], for some phase (c0, d0).
Z = 3
print(f"# widths w whose settled frame (with phases) is unrealizable at some t in [14, {M}-w], Z={Z} zeros beyond")


def frame_ok(R, e, c, d, zneed):
    frame = [1, 1, 0, c, 1, c, c, 0, d, 1, c ^ d]
    ok = np.ones(N, bool)
    for off, v in enumerate(frame):
        ok &= R[e - off] == v
    for zz in range(1, zneed + 1):
        ok &= R[e + zz] == 0
    return bool(ok.any())


killed, survived = [], []
for w in range(1, M - 14 + 1):
    alive_phase = False
    for c0 in (0, 1):
        for d0 in (0, 1):
            good = True
            for t in range(14, M - w + 1):
                e = w + t
                r = (t - 14) % 4
                c = c0 if t % 2 == 0 else 1 - c0
                d = (d0, c0 ^ d0, 1 ^ d0, 1 ^ c0 ^ d0)[r]
                R = E if t % 2 == 0 else O
                if not frame_ok(R, e, c, d, min(Z, M - e)):
                    good = False
                    break
            if good:
                alive_phase = True
    (survived if alive_phase else killed).append(w)
print(f"  killed widths: {killed}")
print(f"  not killed (frame realizable at every t in range for some phase): {survived}")
print()

# ---- forbidden 6-patterns per position in even rows ------------------------------------------
print("# even rows: number of 6-bit patterns (E_m..E_{m+5}) that never occur, per start m")
print("#   (window fully determined for m+5 <= M; 64 patterns possible)")
cnts = []
for m in range(1, M - 5 + 1):
    code = np.zeros(N, np.int64)
    for off in range(6):
        code = code * 2 + E[m + off]
    cnts.append(64 - len(np.unique(code)))
print("  m      : " + " ".join(f"{m:2d}" for m in range(1, M - 5 + 1)))
print("  missing: " + " ".join(f"{c:2d}" for c in cnts))
print("# odd rows: same")
cnts = []
for m in range(1, M - 5 + 1):
    code = np.zeros(N, np.int64)
    for off in range(6):
        code = code * 2 + O[m + off]
    cnts.append(64 - len(np.unique(code)))
print("  m      : " + " ".join(f"{m:2d}" for m in range(1, M - 5 + 1)))
print("  missing: " + " ".join(f"{c:2d}" for c in cnts))
print()

# ---- longest zero run of the reconstructed even row beyond a 1, per admissible window ---------
print("# longest zero run E_{a+1..a+z} = 0 with E_a = 1, over admissible windows, a + z <= M:")
best = 0
best_w = None
for a in range(1, M):
    ok = E[a] == 1
    alive = ok.copy()
    for z in range(1, M - a + 1):
        alive &= E[a + z] == 0
        if not alive.any():
            break
        if z > best:
            best = z
            best_w = (a, "".join(str(int(x)) for x in rho[np.nonzero(alive)[0][0], :]))
print(f"  max zero run inside depth {M}: {best} (after E_a=1 at a={best_w[0]}, rho={best_w[1]})")
print("DONE")
