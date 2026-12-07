"""Right-seed margin, the exact (PT2) instrument (PREREGISTRATION-RIGHT-SEED-MARGIN.md).

For every right seed y on cells 1..WIDTH the right half-line i >= 1 is run with the pin
s(t,0) = t mod 2 as its left neighbour, rho_k(y) = s(2k,1) is read off, column -1 is forced
(l_t = 1 at odd t, 1 - rho_k at t = 2k) and the left half-plane is reconstructed by
left-permutivity, col_(m+1)[t] = col_m[t+1] XOR (col_m[t] OR col_(m-1)[t]).  The time-0 row
xhat_m(y) = col_m[0] is the unique left row keeping the pin against y; its zero runs are the
pin-survival margin of every finite two-sided configuration with right part y.  Seeds are
bit-packed 64 per uint64 word.  Gates G1-G3 stop the run; hypotheses Z1, Z1', Z2, Z3 and the
kill anatomy are printed and recorded in JSON.

usage: right_seed_margin.py [M=4096] [WIDTH=16] [out.json]
"""
import json
import sys
import time

import numpy as np

ONES = np.uint64(0xFFFFFFFFFFFFFFFF)
ZERO = np.uint64(0)
PREFIXES = [256, 512, 1024, 2048, 4096, 8192]
HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."
P1 = HERE + "/.."

# RESULTS-REALIZABLE-RUN.md section 7, joint run (c=2, c=3) by n.
JOINT = {13: (3, 3), 14: (4, 5), 15: (4, 3), 16: (3, 3), 17: (4, 3), 18: (4, 4), 19: (4, 4),
         20: (4, 4), 21: (6, 6), 22: (4, 4), 23: (6, 4), 24: (4, 5), 25: (4, 6), 26: (4, 5),
         27: (5, 5), 28: (5, 5), 29: (4, 5), 30: (5, 5), 31: (5, 5), 32: (7, 5), 33: (6, 6),
         34: (6, 5), 35: (5, 5), 36: (5, 6), 37: (5, 5), 38: (5, 5), 39: (6, 5), 40: (5, 7),
         41: (6, 6)}


def pack(bits):
    """(rows, n) uint8, n % 64 == 0 -> (rows, n // 64) uint64; bit b of word w is column 64w + b."""
    return np.ascontiguousarray(np.packbits(bits, axis=1, bitorder="little")).view(np.uint64)


def unpack(words, n):
    return np.unpackbits(np.ascontiguousarray(words).view(np.uint8), axis=1, bitorder="little")[:, :n]


def right_traces(seed_words, T):
    """seed_words[j] = packed s(0, j+1).  Returns r with r[t] = packed s(t, 1), t < T."""
    width, NW = seed_words.shape
    Wc = width + T + 2
    row = np.zeros((Wc, NW), np.uint64)
    row[:width] = seed_words
    r = np.empty((T, NW), np.uint64)
    left = np.empty((Wc, NW), np.uint64)
    for t in range(T):
        r[t] = row[0]
        n = width + t + 1
        left[0] = ONES if (t & 1) else ZERO
        left[1:n] = row[:n - 1]
        row[:n] = left[:n] ^ (row[:n] | row[1:n + 1])
    return r


def reconstruct(rho_words, M):
    """rho_words[k] = packed rho_k, k < (M+1)//2.  Returns x with x[m-1] = packed xhat_m, m <= M."""
    T = M
    NW = rho_words.shape[1]
    l = np.empty((T, NW), np.uint64)
    l[1::2] = ONES
    l[0::2] = ~rho_words[:(T + 1) // 2]
    pin = np.zeros((T, NW), np.uint64)
    pin[1::2] = ONES
    prev, cur = pin, l
    x = np.empty((M, NW), np.uint64)
    x[0] = cur[0]
    for m in range(1, M):
        nxt = cur[1:] ^ (cur[:-1] | prev[:len(cur) - 1])
        prev, cur = cur, nxt
        x[m] = cur[0]
    return x


def row_runs(bits_row, M):
    """ones positions (1-based) and, per prefix length M', (Z, a, p): longest zero run, the
    position of the 1 before it (0 for a leading run), the 1 after it (None for a tail run)."""
    ones = np.flatnonzero(bits_row) + 1
    out = {}
    for Mp in PREFIXES:
        if Mp > M:
            continue
        o = ones[ones <= Mp]
        if len(o) == 0:
            out[Mp] = (Mp, 0, None)
            continue
        best, a, p = int(o[0] - 1), 0, int(o[0])
        gaps = np.diff(o) - 1
        if len(gaps) and gaps.max() > best:
            i = int(gaps.argmax())
            best, a, p = int(gaps[i]), int(o[i]), int(o[i + 1])
        tail = int(Mp - o[-1])
        if tail > best:
            best, a, p = tail, int(o[-1]), None
        out[Mp] = (best, a, p)
    return ones, out


def run_set(x_words, S, M, want_best=False):
    """Per-seed run statistics for S seeds whose reconstructed rows are packed in x_words."""
    bits = unpack(x_words, S).T  # (S, M)
    Z = np.zeros(S, np.int32)
    A = np.zeros(S, np.int32)
    P = np.full(S, -1, np.int32)
    TAIL = np.zeros(S, np.int32)
    ZP = {Mp: np.zeros(S, np.int32) for Mp in PREFIXES if Mp <= M}
    best2 = np.zeros(128, np.int32)
    best3 = np.zeros(128, np.int32)
    for s in range(S):
        ones, out = row_runs(bits[s], M)
        Z[s], A[s], p = out[M]
        P[s] = -1 if p is None else p
        TAIL[s] = M - (ones[-1] if len(ones) else 0)
        for Mp, (z, _, _) in out.items():
            ZP[Mp][s] = z
        if want_best and len(ones) > 1:
            o = ones
            gaps = o[1:] - o[:-1] - 1
            mask = o[:-1] < 128
            np.maximum.at(best2, o[:-1][mask], gaps[mask])
            adj = np.zeros(len(o) - 1, bool)
            adj[1:] = (o[1:-1] - o[:-2]) == 1
            np.maximum.at(best3, o[:-1][mask & adj], gaps[mask & adj])
    return dict(Z=Z, A=A, P=P, TAIL=TAIL, ZP=ZP, best2=best2, best3=best3, bits=bits if want_best else None)


def parry_sampler(forbidden, order, K, N, rng):
    """N words of length K from the Parry (maximal entropy) measure of the SFT avoiding
    `forbidden`, states = allowed words of length `order`."""
    def ok(w):
        return not any(f in w for f in forbidden)
    states = [format(i, f"0{order}b") for i in range(1 << order)]
    states = [s for s in states if ok(s)]
    idx = {s: i for i, s in enumerate(states)}
    n = len(states)
    Amat = np.zeros((n, n))
    for s in states:
        for b in "01":
            if ok(s + b):
                Amat[idx[s], idx[s[1:] + b]] = 1
    vals, vecs = np.linalg.eig(Amat)
    i = int(np.argmax(vals.real))
    lam = vals[i].real
    v = np.abs(vecs[:, i].real)
    vals_l, vecs_l = np.linalg.eig(Amat.T)
    u = np.abs(vecs_l[:, int(np.argmax(vals_l.real))].real)
    Pm = Amat * v[None, :] / (lam * v[:, None])
    pi = u * v / (u * v).sum()
    cum = np.cumsum(Pm, axis=1)
    succ = np.full((n, 2), -1, np.int64)
    for s in states:
        for b in "01":
            if ok(s + b):
                succ[idx[s], int(b)] = idx[s[1:] + b]
    st = rng.choice(n, size=N, p=pi)
    out = np.empty((K + order, N), np.uint8)
    state_bits = np.array([[int(ch) for ch in s] for s in states], np.uint8)
    out[:order] = state_bits[st].T
    for k in range(K):
        r = rng.random(N)
        nxt = (r[:, None] > cum[st]).sum(axis=1)
        nxt = np.minimum(nxt, n - 1)
        # the chosen next state determines the emitted bit
        b = (succ[st, 1] == nxt).astype(np.uint8)
        out[order + k] = b
        st = nxt
    return out[order:], lam


def step_plain(cells):
    left = np.concatenate(([0], cells[:-1]))
    right = np.concatenate((cells[1:], [0]))
    return (left ^ (cells | right)).astype(np.uint8)


def forward_pin_failure(left_row, right_row, tmax):
    """Plain two-sided Rule 30 from the finite configuration (left_row at -1..-a, 0, right_row at
    1..w); first t with s(t,0) != t mod 2, or None if none through tmax."""
    a, w = len(left_row), len(right_row)
    c0 = a + tmax + 2
    cells = np.zeros(c0 + 1 + w + tmax + 2, np.uint8)
    cells[c0 - a:c0] = left_row[::-1]
    cells[c0 + 1:c0 + 1 + w] = right_row
    for t in range(tmax + 1):
        if cells[c0] != (t & 1):
            return t
        cells = step_plain(cells)
    return None


def left_plane(rho_bits, mmax, tmax):
    """plane[t][m] = s(t,-m), m = 0..mmax, t = 0..tmax, from a single rho word."""
    T = tmax + mmax + 1
    K = (T + 1) // 2
    assert len(rho_bits) >= K
    l = np.ones(T, np.uint8)
    l[0::2] = 1 - rho_bits[:K]
    pin = np.zeros(T, np.uint8)
    pin[1::2] = 1
    cols = [pin, l]
    for m in range(1, mmax):
        cur, prev = cols[-1], cols[-2]
        cols.append(cur[1:] ^ (cur[:-1] | prev[:len(cur) - 1]))
    plane = np.zeros((tmax + 1, mmax + 1), np.uint8)
    for m, c in enumerate(cols):
        plane[:, m] = c[:tmax + 1]
    return plane


def hexseed(s, width):
    return format(s, f"0{(width + 3) // 4}x")


def seed_bits(s, width):
    return np.array([(s >> j) & 1 for j in range(width)], np.uint8)


def main():
    M = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
    WIDTH = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    OUT = sys.argv[3] if len(sys.argv) > 3 else HERE + "/right_seed_margin.json"
    N = 1 << WIDTH
    CH = min(N, 8192)
    K = (M + 1) // 2
    rec = {"M": M, "WIDTH": WIDTH}
    t0 = time.time()
    print(f"right-seed margin: WIDTH={WIDTH} N={N} M={M} K={K}")

    # 1. traces and reconstructions, chunked
    r_all = np.empty((M, N // 64), np.uint64)
    x_all = np.empty((M, N // 64), np.uint64)
    for c in range(N // CH):
        seeds = np.arange(c * CH, (c + 1) * CH)
        sbits = ((seeds[None, :] >> np.arange(WIDTH)[:, None]) & 1).astype(np.uint8)
        r = right_traces(pack(sbits), M)
        x = reconstruct(r[0::2], M)
        r_all[:, c * CH // 64:(c + 1) * CH // 64] = r
        x_all[:, c * CH // 64:(c + 1) * CH // 64] = x
        print(f"  chunk {c}: {time.time() - t0:.1f}s")
    rho_bits = unpack(r_all[0::2], N).T  # (N, K)
    stats = run_set(x_all, N, M, want_best=True)
    print(f"traces, reconstruction, runs: {time.time() - t0:.1f}s")

    # 2. gates
    lang = json.load(open(P1 + "/uc/r1-hardcore/r_exact_language_m60.json"))
    counts = lang["counts"]
    g1 = []
    for m in range(1, (WIDTH + 1) // 2 + 1):
        d = len(np.unique(rho_bits[:, :m], axis=0))
        g1.append((m, d, counts[m - 1]))
    packed_rho = np.packbits(rho_bits, axis=1)
    _, first = np.unique(packed_rho, axis=0, return_index=True)
    first = np.sort(first)
    distinct = len(first)
    words60 = set(lang["words_last_length"])
    bad60 = 0
    for s in first:
        if "".join(map(str, rho_bits[s, :60])) not in words60:
            bad60 += 1
    g1_pass = all(d == c for _, d, c in g1) and bad60 == 0
    print(f"G1 distinct rho prefixes vs |R_m|: {g1}; distinct rho words (K={K}): {distinct}; "
          f"length-60 prefixes outside R_60: {bad60}: {'PASS' if g1_pass else 'FAIL'}")
    rec["G1"] = dict(prefix_counts=g1, distinct=distinct, bad60=bad60, passed=g1_pass)

    rng = np.random.default_rng(20260916)
    g2_fail = 0
    g2_n = 0
    for s in rng.choice(N, size=200, replace=False):
        ones = np.flatnonzero(stats["bits"][s]) + 1
        cand = np.flatnonzero((ones[:-1] <= 2000))
        if len(cand) == 0:
            continue
        i = int(rng.choice(cand))
        a, p = int(ones[i]), int(ones[i + 1])
        gap = p - a - 1
        t = forward_pin_failure(stats["bits"][s][:a].astype(np.uint8), seed_bits(int(s), WIDTH), a + gap + 3)
        g2_n += 1
        if t != a + gap + 1:
            g2_fail += 1
            print(f"  G2 mismatch seed {hexseed(int(s), WIDTH)} a={a} gap={gap}: failure at {t}, expected {a + gap + 1}")
    g2_pass = g2_fail == 0 and g2_n >= 150
    print(f"G2 prefix lemma by plain forward Rule 30: {g2_n} configurations, {g2_fail} mismatches: "
          f"{'PASS' if g2_pass else 'FAIL'}")
    rec["G2"] = dict(n=g2_n, mismatches=g2_fail, passed=g2_pass)

    vac = "".join(map(str, rho_bits[0, :96]))
    logged = None
    for line in open(HERE + "/driven_vacuum_trace.log"):
        if line.startswith("first 96:"):
            logged = line.split()[-1].strip()
    g3_pass = logged is not None and vac == logged
    print(f"G3 vacuum trace first 96 = logged: {'PASS' if g3_pass else 'FAIL'} ({vac[:40]}...)")
    rec["G3"] = dict(passed=g3_pass)
    if not (g1_pass and g2_pass and g3_pass):
        print("GATE FAILURE: stopping before any statistic")
        json.dump(rec, open(OUT, "w"), indent=1)
        sys.exit(1)
    print(f"gates: {time.time() - t0:.1f}s")

    # 3. nulls
    nulls = {}
    NN = N
    nb = {"N1": rng.integers(0, 2, size=(K, NN), dtype=np.uint8)}
    nb["N2"], lam2 = parry_sampler(["11"], 1, K, NN, rng)
    nb["N3"], lam3 = parry_sampler(["11", "00000"], 4, K, NN, rng)
    print(f"null entropies: N2 log2 lambda = {np.log2(lam2):.4f}, N3 = {np.log2(lam3):.4f}; "
          f"densities {nb['N1'].mean():.3f} {nb['N2'].mean():.3f} {nb['N3'].mean():.3f}")
    for name, bits in nb.items():
        xw = np.empty((M, NN // 64), np.uint64)
        for c in range(NN // CH):
            xw[:, c * CH // 64:(c + 1) * CH // 64] = reconstruct(pack(bits[:, c * CH:(c + 1) * CH]), M)
        nulls[name] = run_set(xw, NN, M)
        print(f"  null {name}: {time.time() - t0:.1f}s")

    # 4. Z1: maximum and scaling
    Zd = stats["Z"][first]
    def pct(v, q):
        return float(np.percentile(v, q))
    print("\nZ1  longest zero run of xhat_1..xhat_M' (max / p99 / p90 / median), by prefix M'")
    print(f"{'Mp':>6} {'seeds(all)':>22} {'seeds(distinct)':>22} {'N1':>22} {'N2':>22} {'N3':>22}")
    scaling = {}
    for Mp in [p for p in PREFIXES if p <= M]:
        row = []
        for v in (stats["ZP"][Mp], stats["ZP"][Mp][first], nulls["N1"]["ZP"][Mp], nulls["N2"]["ZP"][Mp], nulls["N3"]["ZP"][Mp]):
            row.append(f"{int(v.max()):3d} {pct(v, 99):5.1f} {pct(v, 90):5.1f} {pct(v, 50):5.1f}")
        scaling[Mp] = row
        print(f"{Mp:6d} " + " ".join(f"{c:>22}" for c in row))
    zmax = int(Zd.max())
    bound = 2 * int(np.log2(M)) + 8
    growth = [int(stats["ZP"][b][first].max()) - int(stats["ZP"][a][first].max())
              for a, b in zip(PREFIXES, PREFIXES[1:]) if b <= M]
    z1 = zmax <= bound and max(growth, default=0) <= 3
    print(f"Z1: max Z over distinct rho = {zmax} against bound {bound}; growth per doubling {growth}: "
          f"{'HOLDS' if z1 else 'KILL FIRED'}")
    print(f"    max Z_tail over all seeds = {int(stats['TAIL'].max())} (a counterexample has Z_tail = M - m0)")
    rec["Z1"] = dict(zmax=zmax, bound=bound, growth=growth, holds=z1, scaling=scaling,
                     max_tail=int(stats["TAIL"].max()))
    hist_d = np.bincount(Zd, minlength=64)[:64].tolist()
    rec["hist"] = {"distinct": hist_d, **{k: np.bincount(v["Z"], minlength=64)[:64].tolist() for k, v in nulls.items()}}

    # Z1': R against N3 at the same sample size
    n3 = nulls["N3"]["Z"][:distinct]
    dmax, d99 = zmax - int(n3.max()), pct(Zd, 99) - pct(n3, 99)
    z1p = not (dmax >= 5 and d99 >= 5)
    print(f"Z1': distinct-rho max {zmax} vs N3[:{distinct}] max {int(n3.max())} (diff {dmax:+d}); "
          f"p99 {pct(Zd, 99):.1f} vs {pct(n3, 99):.1f} (diff {d99:+.1f}): {'HOLDS' if z1p else 'KILL FIRED'}")
    rec["Z1p"] = dict(dmax=dmax, d99=d99, holds=z1p)

    # 5. Z2: suffix cylinders among the 50 deepest distinct runs
    def windows(st, idxs, rb):
        ws = []
        for s in idxs:
            z, a = int(st["Z"][s]), int(st["A"][s])
            k0, k1 = (a + 1) // 2, (a + z - 1) // 2
            ws.append("".join(map(str, rb[s, k0:k1 + 1])))
        return ws
    order = first[np.lexsort((stats["A"][first], -stats["Z"][first]))]
    top50 = order[:50]
    w50 = windows(stats, top50, rho_bits)
    n3order = np.lexsort((nulls["N3"]["A"], -nulls["N3"]["Z"]))[:50]
    w50n = windows(nulls["N3"], n3order, nb["N3"].T)
    z2 = len(set(w50)) <= 25
    print(f"Z2: distinct pinned rho windows among the 50 deepest distinct runs: {len(set(w50))} "
          f"(N3: {len(set(w50n))}); Z range {int(stats['Z'][top50].min())}..{int(stats['Z'][top50].max())}: "
          f"{'HOLDS' if z2 else 'KILL FIRED' if len(set(w50)) >= 40 else 'INDETERMINATE'}")
    rec["Z2"] = dict(distinct_windows=len(set(w50)), null_distinct_windows=len(set(w50n)))

    # 6. Z3: reconciliation with the joint run of RESULTS-REALIZABLE-RUN.md section 7
    print("\nZ3  n : z_n(2)=max gap after 2n+3 | z_n(3)=max gap after 2n+4 with 11 | floor((z+3)/2) | joint j_n (doc)")
    z3 = True
    z3rows = []
    for n in range(13, 42):
        z2_, z3_ = int(stats["best2"][2 * n + 3]), int(stats["best3"][2 * n + 4])
        f2, f3 = (z2_ + 3) // 2, (z3_ + 3) // 2
        j2, j3 = JOINT[n]
        ok = f2 <= j2 + 1 and f3 <= j3 + 1
        z3 &= ok
        z3rows.append((n, z2_, z3_, f2, f3, j2, j3))
        print(f"  {n:2d} : {z2_:3d} | {z3_:3d} | {f2:2d} {f3:2d} | {j2} {j3} {'' if ok else '  <-- VIOLATION'}")
    print(f"Z3: floor((z+3)/2) <= j + 1 at every (n, c): {'HOLDS' if z3 else 'KILL FIRED'}")
    rec["Z3"] = dict(rows=z3rows, holds=z3)
    print("    max gap after a 1 at position m (any seed), m = 1..100:")
    print("    " + " ".join(f"{int(stats['best2'][m])}" for m in range(1, 101)))

    # 7. kill anatomy
    forbidden = lang["forbidden"]
    print("\nAnatomy of the ten deepest distinct runs")
    print("  seed  |   a    z    p  parity | end symbol: k, delivered rho_k, demanded; demanded prefix hard-core? avoids forbidden factors <= 60?")
    anat = []
    for s in order[:10]:
        z, a, p = int(stats["Z"][s]), int(stats["A"][s]), int(stats["P"][s])
        s = int(s)
        row = dict(seed=hexseed(s, WIDTH), a=a, z=z, p=p)
        if p < 0:
            line = f"  {hexseed(s, WIDTH)} | {a:5d} {z:3d}  tail"
        elif p % 2 == 1:
            k = (p - 1) // 2
            deliv = int(rho_bits[s, k])
            dem = 1 - deliv
            prefix = "".join(map(str, rho_bits[s, :k])) + str(dem)
            hc = "11" not in prefix[-2:]
            win = prefix[-60:]
            avoid = not any(f in win for f in forbidden)
            decided = "in R (decided)" if (avoid and len(prefix) <= 60) else ("not excluded by factors <= 60" if avoid else "excluded")
            line = (f"  {hexseed(s, WIDTH)} | {a:5d} {z:3d} {p:5d}   odd  | k={k} delivered {deliv} demanded {dem}; "
                    f"hard-core {hc}; {decided}")
            row.update(k=k, delivered=deliv, demanded=dem, hard_core=hc, verdict=decided)
        else:
            k = (p - 2) // 2
            line = f"  {hexseed(s, WIDTH)} | {a:5d} {z:3d} {p:5d}  even  | condition C_{k} = 0 (left-side, no rho symbol at stake)"
            row.update(k=k)
        print(line)
        anat.append(row)
    rec["anatomy"] = anat

    def parity_split(st, idxs, zmin=10):
        Zs, Ps = st["Z"][idxs], st["P"][idxs]
        m = (Zs >= zmin) & (Ps > 0)
        odd = int((Ps[m] % 2 == 1).sum())
        return odd, int(m.sum())
    po, pn = parity_split(stats, first)
    no, nn = parity_split(nulls["N3"], np.arange(NN))
    print(f"run ends of the longest run, z >= 10: odd (rho symbol refused) {po} of {pn} distinct seeds "
          f"({po / max(pn, 1):.3f}); N3: {no} of {nn} ({no / max(nn, 1):.3f})")
    rec["parity"] = dict(seeds=(po, pn), N3=(no, nn))

    for s in order[:3]:
        s = int(s)
        z, a = int(stats["Z"][s]), int(stats["A"][s])
        tmax = z // 2 + 2
        if tmax + a + z + 5 > 2 * K:
            print(f"\n  zero triangle of seed {hexseed(s, WIDTH)} (a={a}, z={z}) skipped: beyond the stored rho")
            continue
        plane = left_plane(rho_bits[s], a + z + 3, tmax)
        print(f"\n  zero triangle over the run of seed {hexseed(s, WIDTH)} (a={a}, z={z}); columns -{a - 1}..-{a + z + 2}, rows t = 0..{tmax}")
        for t in range(tmax + 1):
            print("    t=%3d " % t + "".join("#" if plane[t, m] else "." for m in range(a - 1, a + z + 3)))

    print(f"\ntop 30 distinct runs (seed a z p): " + " ".join(
        f"{hexseed(int(s), WIDTH)}:{int(stats['A'][s])}:{int(stats['Z'][s])}:{int(stats['P'][s])}" for s in order[:30]))
    rec["top"] = [dict(seed=hexseed(int(s), WIDTH), a=int(stats["A"][s]), z=int(stats["Z"][s]), p=int(stats["P"][s]))
                  for s in order[:200]]
    rec["per_seed"] = dict(index="seed integer, bit j = s(0, j+1)", Z=stats["Z"].tolist(), A=stats["A"].tolist(),
                           P=stats["P"].tolist(), TAIL=stats["TAIL"].tolist(),
                           Z512=stats["ZP"][512].tolist() if 512 in stats["ZP"] else None,
                           distinct_first=first.tolist())

    # 8. Z1 kill follow-up: any distinct seed above the bound is re-run at 2M
    over = [int(s) for s in first if stats["Z"][s] > bound]
    if over:
        print(f"\nZ1 follow-up: {len(over)} seeds above {bound}, re-run at M={2 * M}")
        over = over[:64]
        sb = ((np.array(over)[None, :] >> np.arange(WIDTH)[:, None]) & 1).astype(np.uint8)
        sb = np.concatenate([sb, np.zeros((WIDTH, 64 - len(over)), np.uint8)], axis=1)
        r2 = right_traces(pack(sb), 2 * M)
        x2 = reconstruct(r2[0::2], 2 * M)
        st2 = run_set(x2, len(over), 2 * M)
        for i, s in enumerate(over):
            print(f"  {hexseed(s, WIDTH)}: Z({M})={int(stats['Z'][s])} tail={int(stats['TAIL'][s])} -> "
                  f"Z({2 * M})={int(st2['Z'][i])} tail={int(st2['TAIL'][i])}")
        rec["followup"] = [(hexseed(s, WIDTH), int(stats["Z"][s]), int(st2["Z"][i]), int(st2["TAIL"][i])) for i, s in enumerate(over)]
    json.dump(rec, open(OUT, "w"), indent=1)
    print(f"\ndone in {time.time() - t0:.1f}s; record {OUT}")


if __name__ == "__main__":
    main()
