"""Compare the P1 H_0, P3 G/B0/C0/H and P2 R 2-adic Rule 30 machines.

Writes machines.json beside this file. Sections:
  identities   - C1 exact identities, checked on random 2-adic samples mod 2^N
  cycles       - C2 cycle types and orbit-tree canonical hashes of G, B0, C0 mod 2^m
  theta        - C3 Theta = Phi^-1 Psi_0 on small finite integers (eventual-zero test)
  apzero       - C4 first-zero indices of the AP-zero samples over all x < 2^L (measurement)
  digits       - D1 which singleton cells the two bits of digit_(h-1)(B^(h+1+e)(0)) are
"""
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def G(x):
    return x ^ ((x << 1) | (x << 2))


def B0(x):
    return G(x) ^ 1


def C0(x):
    return G(x) ^ (3 - 2 * (x & 1))


def H0(x):  # P1 signature map, c = 0
    return (x >> 1) ^ (x | (x << 1))


def Hc(x, c):
    return H0(x) ^ (c * (1 - (x & 1)))


def H(x):  # P3 core
    return (x >> 2) ^ ((x >> 1) | x)


def R(E):  # P2 right-front map, written from its coordinate definition
    out, j = 0, 0
    L = E.bit_length() + 3
    for j in range(L):
        ej = (E >> j) & 1
        e1 = (E >> (j - 1)) & 1 if j >= 1 else 0
        e2 = (E >> (j - 2)) & 1 if j >= 2 else 0
        out |= (ej ^ (e1 | e2)) << j
    return out


# ---------------------------------------------------------------- C1 identities
def identities(N=96, samples=4000, seed=20260929):
    rng = random.Random(seed)
    M = (1 << N) - 1
    keep = (1 << (N - 8)) - 1  # compare only bits unaffected by truncation of the input
    fails = Counter()
    for _ in range(samples):
        x = rng.getrandbits(N)
        s = x >> 1
        checks = {
            "R==G": (R(x) & keep) == (G(x) & keep),
            "H0==sigma.G": (H0(x) & keep) == ((G(x) >> 1) & keep),
            "H==sigma.H0": (H(x) & keep) == ((H0(x) >> 1) & keep),
            "H==sigma^2.G": (H(x) & keep) == ((G(x) >> 2) & keep),
            "H0(x)=A0(x>>1) if even, C0(x>>1) if odd":
                (H0(x) & keep) == (((G(s) if x & 1 == 0 else C0(s)) & M) & keep),
            "H1(x)=B0(x>>1) if even, C0(x>>1) if odd":
                (Hc(x, 1) & keep) == (((B0(s) if x & 1 == 0 else C0(s)) & M) & keep),
            "C0.F==F.B0": ((C0(2 * x + (x & 1))) & keep) == ((2 * B0(x) + (B0(x) & 1)) & keep),
            "G(2z)==2G(z)": (G(2 * x) & keep) == ((2 * G(x)) & keep),
            "G(1+2z)==1+2C0(z)": (G(1 + 2 * x) & keep) == ((1 + 2 * C0(x)) & keep),
        }
        for k, v in checks.items():
            if not v:
                fails[k] += 1
    # singleton relation, exact on finite integers
    sing_fail = 0
    g, b = 1, 0
    for t in range(0, 400):
        if g != 1 + 2 * (t % 2) + 4 * b:
            sing_fail += 1
        g, b = G(g), B0(b)
    names = ["R==G", "H0==sigma.G", "H==sigma.H0", "H==sigma^2.G",
             "H0(x)=A0(x>>1) if even, C0(x>>1) if odd",
             "H1(x)=B0(x>>1) if even, C0(x>>1) if odd", "C0.F==F.B0",
             "G(2z)==2G(z)", "G(1+2z)==1+2C0(z)"]
    return {"precision_bits": N, "compared_low_bits": N - 8, "samples": samples, "seed": seed,
            "failures": {k: fails[k] for k in names},
            "singleton_G^t(1)==1+2(t mod 2)+4 B0^t(0)_t<400_failures": sing_fail}


# ---------------------------------------------------------------- C2 cycles
def perm_table(f, m):
    x = np.arange(1 << m, dtype=np.int64)
    mask = (1 << m) - 1
    if f == "G":
        y = x ^ ((x << 1) | (x << 2))
    elif f == "B0":
        y = x ^ ((x << 1) | (x << 2)) ^ 1
    elif f == "C0":
        y = x ^ ((x << 1) | (x << 2)) ^ (3 - 2 * (x & 1))
    return (y & mask).astype(np.int64)


def cycle_labels(p):
    n = len(p)
    lab = np.full(n, -1, dtype=np.int64)
    lens = []
    pl = p.tolist()
    labl = lab.tolist()
    c = 0
    for s in range(n):
        if labl[s] >= 0:
            continue
        L = 0
        x = s
        while labl[x] < 0:
            labl[x] = c
            x = pl[x]
            L += 1
        lens.append(L)
        c += 1
    return np.array(labl, dtype=np.int64), lens


def orbit_tree(fname, mmax):
    """Per level: cycle type, bijectivity, and AHU canonical hash of the orbit tree truncated at m."""
    levels = []
    labs, lens = [], []
    for m in range(1, mmax + 1):
        p = perm_table(fname, m)
        assert len(np.unique(p)) == len(p), f"{fname} not a permutation mod 2^{m}"
        lab, ln = cycle_labels(p)
        labs.append(lab)
        lens.append(ln)
    # parent of level-m cycle (m>=2) = label at level m-1 of any element mod 2^(m-1)
    parents = [None]
    for m in range(2, mmax + 1):
        lab = labs[m - 1]
        ncyc = len(lens[m - 1])
        rep = np.full(ncyc, -1, dtype=np.int64)
        idx = np.arange(len(lab))
        rep[lab[::-1]] = idx[::-1]  # some representative
        par = labs[m - 2][rep & ((1 << (m - 1)) - 1)]
        parents.append(par)
    out = []
    # canonical hash bottom-up for each truncation depth D
    for D in range(1, mmax + 1):
        canon = [hashlib.sha256(b"leaf").hexdigest()[:16]] * len(lens[D - 1])
        for m in range(D, 1, -1):
            kids = {}
            for ci, pa in enumerate(parents[m - 1].tolist()):
                kids.setdefault(pa, []).append(canon[ci])
            canon = [hashlib.sha256(("(" + ",".join(sorted(kids.get(i, []))) + ")").encode()).hexdigest()[:16]
                     for i in range(len(lens[m - 2]))]
        root = hashlib.sha256(("R(" + ",".join(sorted(canon)) + ")").encode()).hexdigest()[:16]
        ct = Counter(lens[D - 1])
        out.append({"m": D, "cycles": len(lens[D - 1]),
                    "cycle_type": {str(k): v for k, v in sorted(ct.items())},
                    "orbit_tree_hash": root})
    return out


# ---------------------------------------------------------------- C3 Theta
def psi0_bits(x, n):
    bits = []
    for _ in range(n):
        bits.append(x & 1)
        x = H0(x)
    return bits


def phi_digits(z, n):
    d = []
    for _ in range(n):
        d.append(z & 3)
        z = H(z)
    return d


def phi_inverse(digits):
    """Unique z mod 4^m with digit_k(Phi(z)) = digits[k], k<m (H^k z mod 4 reads bits <= 2k+1)."""
    z = 0
    for k, dk in enumerate(digits):
        found = [v for v in range(4) if phi_digits(z | (v << (2 * k)), k + 1)[k] == dk]
        assert len(found) == 1
        z |= found[0] << (2 * k)
    return z


def theta_block(xs, nbits=160):
    rows = []
    for x in xs:
        b = psi0_bits(x, nbits)
        digs = [b[2 * k] + 2 * b[2 * k + 1] for k in range(nbits // 2)]
        z = phi_inverse(digs)
        zbits = format(z, "0%db" % nbits)[::-1]  # low bit first
        # conjugacy check at this precision: Theta(H0^2 x) == H(Theta x) on low bits
        b2 = psi0_bits(H0(H0(x)), nbits - 2)
        d2 = [b2[2 * k] + 2 * b2[2 * k + 1] for k in range((nbits - 2) // 2)]
        z2 = phi_inverse(d2)
        mk = (1 << (nbits - 4)) - 1
        rows.append({"x": x, "theta_low_bits": zbits[:64],
                     "ones_in_top_half_of_160_bits": zbits[80:].count("1"),
                     "conjugacy_ok_low_156_bits": (z2 & mk) == (H(z) & mk)})
    return rows


def comoving_diagonal(L=10, T=60):
    """H_0^t(x) == E(t) >> (t+1), E(0)=2x, E(t+1)=G(E(t)) with bits <= t+1 cleared."""
    bad = 0
    for x in range(1 << L):
        E, y = 2 * x, x
        for t in range(T):
            if y != E >> (t + 1):
                bad += 1
                break
            E = G(E) & ~((1 << (t + 2)) - 1)
            y = H0(y)
    return {"L": L, "T": T, "failures": bad}


# ---------------------------------------------------------------- C4 AP-zero measurement
def apzero_scan(L, pmax, horizon):
    worst = {}
    for p in range(2, pmax + 1):
        for r in range(p):
            worst[(p, r)] = (0, None)
    unresolved = []
    for x in range(1 << L):
        tr = psi0_bits(x, horizon)
        for p in range(2, pmax + 1):
            for r in range(p):
                m = next((m for m in range(0, (horizon - r + p - 1) // p) if tr[m * p + r] == 0), None)
                if m is None:
                    unresolved.append([x, p, r])
                    continue
                if m > worst[(p, r)][0]:
                    worst[(p, r)] = (m, x)
    return {"L": L, "pmax": pmax, "horizon": horizon,
            "max_first_zero_m": {f"{p},{r}": v[0] for (p, r), v in worst.items()},
            "argmax_x": {f"{p},{r}": v[1] for (p, r), v in worst.items()},
            "unresolved": unresolved}


def a3_truncations(Rmax):
    """(A3): a=(0110010)^inf truncated to N=2R+2 cells, nearest cell = bit 0."""
    rows = []
    pat = "0110010"
    for Rr in range(0, Rmax + 1):
        N = 2 * Rr + 2
        bits = (pat * (N // 7 + 2))[:N]
        a = sum(int(c) << i for i, c in enumerate(bits))
        tr = psi0_bits(a, N + 40)
        first0_odd = next(j for j in range(10 ** 6) if tr[2 * j + 1] == 0) if 0 in tr[1::2] else None
        rows.append({"R": Rr, "bitlen": a.bit_length(), "first_zero_j_on_odd_progression": first0_odd})
    return rows


# ---------------------------------------------------------------- D1 digit cells
def row_engine(T):
    """Independent singleton Rule 30 rows as dict position->bit, rule s'(i)=s(i-1)^(s(i)|s(i+1))."""
    rows = [{0: 1}]
    for t in range(T):
        cur = rows[-1]
        nxt = {}
        for i in range(-t - 1, t + 2):
            a, b, c = cur.get(i - 1, 0), cur.get(i, 0), cur.get(i + 1, 0)
            nxt[i] = a ^ (b | c)
        rows.append(nxt)
    return rows


def digit_cells(hmax):
    T = 2 * hmax + 4
    rows = row_engine(T)
    cand = [-2, -1, 1, 2]
    res = {0: Counter(), 1: Counter()}
    center_ok = 0
    Bpow = [0]
    for _ in range(hmax + 3):
        Bpow.append(B0(Bpow[-1]))
    for h in range(1, hmax + 1):
        for e in (0, 1):
            y = Bpow[h + 1 + e]
            for _ in range(h - 1):
                y = H(y)
            d = y & 3
            n = 2 * h + e
            if ((d >> e) & 1) == rows[n][0]:
                center_ok += 1
            other = (d >> (1 - e)) & 1
            for pos in cand:
                for dt in (0,):
                    if other == rows[n][pos]:
                        res[e][pos] += 1
    return {"hmax": hmax, "center_bit_matches": center_ok, "of": 2 * hmax,
            "other_bit_matches_by_position": {str(e): {str(k): v for k, v in res[e].items()} for e in (0, 1)}}


def main():
    mmax = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    out = {"identities": identities()}
    print("identities", out["identities"], flush=True)
    out["cycles"] = {}
    for f in ("G", "B0", "C0"):
        out["cycles"][f] = orbit_tree(f, mmax)
        print(f, "done", flush=True)
    out["cycle_type_equal_as_plain_permutations"] = {
        f"{a}~{b}": [m + 1 for m in range(mmax)
                     if out["cycles"][a][m]["cycle_type"] == out["cycles"][b][m]["cycle_type"]]
        for a, b in (("G", "B0"), ("G", "C0"), ("B0", "C0"))}
    # B0 zero-orbit period controls
    per = []
    for m in range(1, 11):
        mask = (1 << (2 * m)) - 1
        x, t = B0(0) & mask, 1
        while x != 0:
            x, t = B0(x) & mask, t + 1
        per.append(t)
    out["B0_zero_orbit_period_mod_4^m_m1to10"] = per
    out["comoving_diagonal"] = comoving_diagonal()
    out["theta"] = theta_block([1, 2, 3, 5, 6, 7, 11, 13])
    out["apzero"] = apzero_scan(L=14, pmax=5, horizon=400)
    out["a3"] = a3_truncations(40)
    out["digits"] = digit_cells(300)
    (HERE / "machines.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print("wrote machines.json")


if __name__ == "__main__":
    main()
