"""Constructive hunt for a counterexample to S3 on the zero-wall half-line (Angle D).

Zero-wall half-line: cells i <= -1, Rule 30 s(t+1,i) = s(t,i-1) XOR (s(t,i) OR s(t,i+1)),
permanent wall s(t,0) = 0.  Seed x_m = s(0,-m), m = 1..w, x_w = 1, zeros beyond.  (L1) at step
k is s(2k+1,-1) = 1.  K(W) = number of (L1) steps kept = min{k : s(2k+1,-1) = 0}.  S3 says
K(W) < infinity for every finite W.  A counterexample keeps (L1) forever; the pre-registered
detection criterion is K >= 3w + 40.

Conventions shared with forward-boundary/forward_survivor_plateau.py (driven boundary; the
zero-wall lemma makes K identical): controllable phase = steps 0..ceil(w/2)-1, N_w = number of
width-w seeds keeping all of them, M(w) = max K - 1, free(w) = max K - ceil(w/2), survivor
profile n_j = #{K >= ceil(w/2) + j}.  Seed strings are printed in spatial order, leftmost cell
first, cell -1 last (the archive's convention).  Hard-core variants: K_hc kills additionally
at even time 2k when s(2k,-4) = 1; K_hc5 also kills when s(2j,-1) = 1 at five consecutive
even times.

Parts: (A) gate against the archive's M(w), N_w for w <= 40; (i) exhaustive census over all
2^(w-1) seeds for w <= 22, bit-packed 64 seeds per uint64; (i') exhaustive census by rho-prefix
enumeration (halving-lemma bijection) for 23 <= w <= W_EXH; (ii) structured families: greedy
and beam leftward extension of the best width <= 16 rows, periodic-rho rows and their
one-defect variants; (iii) 2^20 random seeds per width 24..40 and 2^20 random rho prefixes
per width W_EXH+1..W_SAMPLE.  Every table carries the fair-coin prediction for the maximum.

usage: hunt_s3.py [W_EXH=52] [W_SAMPLE=80] [--quick]
"""
import json
import math
import sys
import time

import numpy as np

ONES = np.uint64(0xFFFFFFFFFFFFFFFF)
HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."
T0 = time.time()
FCAP = 64          # extra (L1) steps certified per pass beyond floor(w/2); survivors are re-run
CH = 1 << 16       # seeds per bit-packed chunk

# forward_survivor_plateau_w2-40.log: w -> (words past the controllable phase, M(w)).
ARCHIVE = {2: (1, 0), 3: (2, 1), 4: (1, 1), 5: (2, 3), 6: (5, 3), 7: (6, 3), 8: (5, 7), 9: (10, 6),
           10: (19, 7), 11: (20, 6), 12: (25, 13), 13: (22, 10), 14: (77, 12), 15: (70, 14),
           16: (117, 11), 17: (147, 14), 18: (237, 15), 19: (264, 13), 20: (455, 17), 21: (489, 16),
           22: (1047, 19), 23: (1008, 20), 24: (1993, 19), 25: (2043, 19), 26: (4067, 20),
           27: (4108, 20), 28: (8075, 22), 29: (8079, 23), 30: (16485, 25), 31: (16652, 26),
           32: (32647, 31), 33: (32497, 27), 34: (65711, 30), 35: (65805, 30), 36: (132031, 29),
           37: (131088, 33), 38: (261193, 33), 39: (262992, 37), 40: (524159, 35)}
ARCHIVE_ARGMAX = {10: "1101111010", 12: "110100010101", 20: "11010001010101000001",
                  40: "1101110100000110100000000000101001000001"}


def log(msg=""):
    print(msg, flush=True)


def elapsed():
    return f"{time.time() - T0:.1f}s"


def pack(bits):
    """(rows, n) uint8 with n % 64 == 0 -> (rows, n // 64) uint64; bit b of word q is column 64q + b."""
    return np.ascontiguousarray(np.packbits(bits, axis=1, bitorder="little")).view(np.uint64)


def unpack(words, n):
    return np.unpackbits(np.ascontiguousarray(words).view(np.uint8), axis=1, bitorder="little")[:, :n]


def seed_str(seed):
    """spatial order: leftmost cell first, cell -1 last."""
    return "".join("1" if b else "0" for b in seed[::-1])


def seed_from_str(s):
    return np.array([int(ch) for ch in s[::-1]], np.uint8)


def width_of(seeds):
    """(n, L) uint8 -> width (position of the last 1), 0 for the zero row."""
    n, L = seeds.shape
    pos = np.arange(1, L + 1)
    return (seeds * pos).max(axis=1)


def simulate(seeds, Tmax, ret_even=0):
    """seeds: (n, Ls) uint8, seeds[i, m-1] = s(0,-m).  Zero-wall Rule 30 on cells -1..-(Tmax+1),
    exact for the wall trace through time Tmax.  Returns dict with int32 arrays K, Khc, Khc5 of
    length n (value kcap = (Tmax+1)//2 means alive through Tmax) and, if ret_even > 0, the
    even-time wall values s(2j,-1), j < ret_even, as (ret_even, n) uint8."""
    n, Ls = seeds.shape
    n64 = max(64, (n + 63) // 64 * 64)
    NW = n64 // 64
    N = max(Tmax + 1, 6)
    kcap = (Tmax + 1) // 2
    K = np.full(n64, kcap, np.int32)
    Khc = K.copy()
    Khc5 = K.copy()
    ev = np.zeros((ret_even, NW), np.uint64) if ret_even else None
    if n == 0:
        return dict(K=K[:0], Khc=Khc[:0], Khc5=Khc5[:0], even=np.zeros((ret_even, 0), np.uint8))
    sb = np.zeros((Ls, n64), np.uint8)
    sb[:, :n] = seeds.T
    words = pack(sb)
    row = np.zeros((N + 2, NW), np.uint64)
    L0 = min(Ls, N)
    row[1:L0 + 1] = words[:L0]
    alive = np.full(NW, ONES, np.uint64)
    ahc = alive.copy()
    ahc5 = alive.copy()
    hist = []

    def record(target, nd, k):
        if nd.any():
            target[np.flatnonzero(unpack(nd[None, :], n64)[0])] = k

    for t in range(Tmax + 1):
        c = row[1]
        if t % 2 == 0:
            k = t // 2
            if ret_even and k < ret_even:
                ev[k] = c
            bad = ahc & row[4]
            record(Khc, bad, k)
            ahc &= ~row[4]
            bad = ahc5 & row[4]
            record(Khc5, bad, k)
            ahc5 &= ~row[4]
            hist.append(c.copy())
            if len(hist) > 5:
                hist.pop(0)
            if len(hist) == 5:
                five = hist[0] & hist[1] & hist[2] & hist[3] & hist[4]
                bad = ahc5 & five
                record(Khc5, bad, k)
                ahc5 &= ~five
        else:
            k = (t - 1) // 2
            bad = alive & ~c
            record(K, bad, k)
            alive &= c
            bad = ahc & ~c
            record(Khc, bad, k)
            ahc &= c
            bad = ahc5 & ~c
            record(Khc5, bad, k)
            ahc5 &= c
            if not alive.any():
                break
        if t == Tmax:
            break
        M = min(Tmax - t, N)
        row[1:M + 1] = row[2:M + 2] ^ (row[1:M + 1] | row[0:M])
    out = dict(K=K[:n], Khc=Khc[:n], Khc5=Khc5[:n])
    if ret_even:
        out["even"] = unpack(ev, n64)[:, :n]
    return out


def trace_single(seed, T):
    """c_t = s(t,-1), t = 0..T, for one seed (uint8 vector), zero wall."""
    N = T + 1
    row = np.zeros(N + 2, np.uint8)
    L0 = min(len(seed), N)
    row[1:L0 + 1] = seed[:L0]
    c = np.empty(T + 1, np.uint8)
    for t in range(T + 1):
        c[t] = row[1]
        M = T - t
        if M >= 1:
            row[1:M + 1] = row[2:M + 2] ^ (row[1:M + 1] | row[0:M])
    return c


def rho_word(seed, kmax):
    c = trace_single(seed, 2 * kmax)
    return "".join(str(1 - int(b)) for b in c[0::2][:kmax + 1])


def reconstruct(rho_bits, w):
    """rho_bits: (n, Kp) uint8, Kp >= ceil(w/2).  Left-permutivity reconstruction on the zero wall
    from the (L1)-trace c_(2j) = 1 - rho_j, c_(2j+1) = 1: returns seeds (n, w) uint8 with
    seeds[i, m-1] = col_(-m)[0]."""
    n, Kp = rho_bits.shape
    n64 = max(64, (n + 63) // 64 * 64)
    NW = n64 // 64
    rb = np.zeros((Kp, n64), np.uint8)
    rb[:, :n] = rho_bits.T
    rw = pack(rb)
    T = w
    c = np.empty((T, NW), np.uint64)
    c[1::2] = ONES
    c[0::2] = ~rw[:(T + 1) // 2]
    prev = np.zeros((T, NW), np.uint64)
    cur = c
    W = np.empty((w, NW), np.uint64)
    W[0] = cur[0]
    for m in range(2, w + 1):
        nxt = cur[1:] ^ (cur[:-1] | prev[:len(cur) - 1])
        prev, cur = cur, nxt
        W[m - 1] = cur[0]
    return unpack(W, n64)[:, :n].T.copy()


def coin_tail(N, f):
    """P(max of N iid Geom(1/2) free phases >= f), P(F >= f) = 2^-f."""
    if f <= 0:
        return 1.0
    return -math.expm1(N * math.log1p(-(2.0 ** -f)))


def coin_stats(N, obs):
    emax = sum(coin_tail(N, f) for f in range(1, 400))
    return emax, coin_tail(N, obs), 1.0 - coin_tail(N, obs + 1)


class Acc:
    """Per-width accumulator: histograms of K, K_hc, K_hc5; the seeds with the largest K; the forced
    rho tails of the survivors at the deep free levels (j >= j0), to count distinct continuations."""

    def __init__(self, w, keep=64):
        self.w = w
        self.keep = keep
        self.cw = (w + 1) // 2
        self.j0 = max(0, self.cw - 1 - 14)
        self.hist = np.zeros(1, np.int64)
        self.hist_hc = np.zeros(1, np.int64)
        self.hist_hc5 = np.zeros(1, np.int64)
        self.top = []          # (K, seed uint8) with K >= Kmax - 1, at most keep
        self.kmax = -1
        self.capped = []       # seeds alive at the cap
        self.count = 0
        self.best_hc = (-1, None)
        self.best_hc5 = (-1, None)
        self.deep = []         # (K, rho bits rho_0..rho_(K-1)) for survivors with K >= cw + j0

    def add(self, seeds, res, kcap):
        K = res["K"]
        self.count += len(K)
        if "even" in res and len(K):
            idx = np.flatnonzero(K >= self.cw + self.j0)
            if len(idx) and len(self.deep) < (1 << 18):
                ev = res["even"][:, idx]          # s(2j,-1), rho_j = 1 - that
                for c, i in enumerate(idx):
                    self.deep.append((int(K[i]), (1 - ev[:int(K[i]), c]).astype(np.uint8).tobytes()))
        for name, arr in (("hist", K), ("hist_hc", res["Khc"]), ("hist_hc5", res["Khc5"])):
            h = np.bincount(arr, minlength=len(getattr(self, name)))
            old = getattr(self, name)
            if len(h) > len(old):
                old = np.concatenate([old, np.zeros(len(h) - len(old), np.int64)])
            old[:len(h)] += h
            setattr(self, name, old)
        if len(K) == 0:
            return
        km = int(K.max())
        if km >= self.kmax - 1:
            for i in np.flatnonzero(K >= max(km, self.kmax) - 1):
                if K[i] >= kcap:
                    self.capped.append(seeds[i].copy())
                self.top.append((int(K[i]), seeds[i].copy()))
            self.kmax = max(self.kmax, km)
            self.top = [p for p in self.top if p[0] >= self.kmax - 1]
            self.top.sort(key=lambda p: -p[0])
            self.top = self.top[:self.keep]
        for name, arr in (("best_hc", res["Khc"]), ("best_hc5", res["Khc5"])):
            j = int(arr.argmax())
            if arr[j] > getattr(self, name)[0]:
                setattr(self, name, (int(arr[j]), seeds[j].copy()))

    def profile(self):
        cw = (self.w + 1) // 2
        cum = np.cumsum(self.hist[::-1])[::-1]     # cum[k] = #{K >= k}
        prof = [int(cum[k]) for k in range(cw, len(cum))]
        while prof and prof[-1] == 0:
            prof.pop()
        return prof + [0]

    def n_w(self):
        cw = (self.w + 1) // 2
        return int(self.hist[cw:].sum())

    def tails(self):
        """per deep level j >= j0: (j, n_j, distinct forced tails rho_cw..rho_(cw+j-1) among the survivors)."""
        out = []
        if not self.deep:
            return out
        kmax = max(k for k, _ in self.deep)
        for j in range(self.j0, kmax - self.cw + 1):
            surv = [b for k, b in self.deep if k >= self.cw + j]
            distinct = len(set(b[self.cw:self.cw + j] for b in surv))
            out.append((j, len(surv), distinct))
        return out


def summarize_width(acc, label, extra=""):
    w = acc.w
    cw = (w + 1) // 2
    Nw = acc.n_w()
    free = acc.kmax - cw
    prof = acc.profile()
    emax, p_ge, p_le = coin_stats(max(Nw, 1), free)
    fhc = int(acc.best_hc[0]) - cw
    fhc5 = int(acc.best_hc5[0]) - cw
    plateau = prof[-2] if len(prof) >= 2 else 0
    top = [s for k, s in acc.top if k == acc.kmax]
    rhos = sorted(set(rho_word(s, acc.kmax + 1)[cw:] for s in top[:64]))
    line = (f"w={w:3d} | seeds={acc.count:10d} N_w={Nw:9d} | M(w)={acc.kmax - 1:3d} free={free:3d} "
            f"K-w={acc.kmax - w:4d} | coin E[max free]={emax:5.2f} P(>=obs)={p_ge:.3g} P(<=obs)={p_le:.3g} "
            f"| plateau={plateau} distinct tails={len(rhos)} | free_hc={fhc} free_hc5={fhc5} | argmax={seed_str(top[0]) if top else '-'}{extra}")
    log(line)
    log(f"      profile {prof}")
    tl = acc.tails()
    if tl:
        log(f"      deep levels j: n_j / distinct forced tails: " + " ".join(f"{j}:{n}/{d}" for j, n, d in tl))
        if len(prof) >= 2 and tl[-1][1] != prof[-2]:
            log(f"      WARNING deep-level count {tl[-1][1]} != plateau {prof[-2]}")
    rec = dict(w=w, label=label, seeds=acc.count, N_w=Nw, M=acc.kmax - 1, Kmax=acc.kmax, free=free,
               K_minus_w=acc.kmax - w, coin_Emax=emax, coin_P_ge=p_ge, coin_P_le=p_le,
               plateau=plateau, distinct_tails=len(rhos), tails=rhos[:8], free_hc=fhc, free_hc5=fhc5,
               argmax=[seed_str(s) for s in top[:8]], argmax_rho=[rho_word(s, acc.kmax + 1) for s in top[:4]],
               profile=prof, hist=acc.hist.tolist(), capped=[seed_str(s) for s in acc.capped],
               deep_levels=tl)
    return rec


def recheck_capped(acc):
    """Any seed alive at the pass cap is re-run with the 3w+40 horizon and beyond."""
    found = []
    for s in acc.capped:
        w = acc.w
        T2 = 2 * (3 * w + 40) + 200
        res = simulate(s[None, :], T2)
        K = int(res["K"][0])
        kcap = (T2 + 1) // 2
        log(f"  CAPPED seed at w={w}: {seed_str(s)} re-run to t={T2}: K={K}{' (STILL ALIVE)' if K >= kcap else ''}")
        found.append((w, seed_str(s), K, K >= kcap))
    return found


def gate_archive(w, acc):
    Nw, M = acc.n_w(), acc.kmax - 1
    ok = w not in ARCHIVE or ARCHIVE[w] == (Nw, M)
    if not ok:
        log(f"GATE FAIL at w={w}: (N_w, M) = ({Nw}, {M}) vs archive {ARCHIVE[w]}")
    return ok


# ---------------------------------------------------------------- (i) all seeds, w <= 22
def census_all(w):
    acc = Acc(w)
    Tmax = w + 2 * FCAP + 2
    kcap = (Tmax + 1) // 2
    total = 1 << (w - 1)
    for start in range(0, total, CH):
        idx = np.arange(start, min(start + CH, total), dtype=np.uint64)
        seeds = np.zeros((len(idx), w), np.uint8)
        for m in range(w - 1):
            seeds[:, m] = (idx >> np.uint64(m)) & np.uint64(1)
        seeds[:, w - 1] = 1
        res = simulate(seeds, Tmax, ret_even=kcap)
        acc.add(seeds, res, kcap)
    return acc


# ---------------------------------------------------------------- (i') rho-prefix census
def rho_prefixes(start, count, Kp):
    idx = np.arange(start, start + count, dtype=np.uint64)
    rho = np.zeros((count, Kp), np.uint8)
    for j in range(Kp):
        rho[:, j] = (idx >> np.uint64(j)) & np.uint64(1)
    return rho


def width_seeds_from_rho(rho, w):
    """rho: (n, Kp) with Kp = ceil(w/2).  Returns (seeds, rho) restricted to W_w = 1; for odd w the
    last rho symbol is forced (coefficient 1 in W_w) rather than filtered."""
    Kp = (w + 1) // 2
    if w % 2 == 1:
        rho = rho.copy()
        rho[:, Kp - 1] = 0
        seeds = reconstruct(rho, w)
        rho[:, Kp - 1] = 1 - seeds[:, w - 1]
        seeds = reconstruct(rho, w)
        assert (seeds[:, w - 1] == 1).all()
        return seeds, rho
    seeds = reconstruct(rho, w)
    sel = seeds[:, w - 1] == 1
    return seeds[sel], rho[sel]


def census_rho(w, sample=0, rng=None):
    """Exhaustive over all rho prefixes (sample=0) or over `sample` random prefixes."""
    acc = Acc(w)
    Kp = (w + 1) // 2
    Tmax = w + 2 * FCAP + 2
    kcap = (Tmax + 1) // 2
    enum_bits = Kp - 1 if w % 2 == 1 else Kp
    total = sample if sample else (1 << enum_bits)
    checked = 0
    for start in range(0, total, CH):
        count = min(CH, total - start)
        if sample:
            rho = rng.integers(0, 2, size=(count, Kp), dtype=np.uint8)
        else:
            rho = rho_prefixes(start, count, enum_bits)
            if w % 2 == 1:
                rho = np.concatenate([rho, np.zeros((count, 1), np.uint8)], axis=1)
        seeds, rho = width_seeds_from_rho(rho, w)
        if len(seeds) == 0:
            continue
        res = simulate(seeds, Tmax, ret_even=kcap)
        # gates: the reconstructed seed keeps (L1) through time w-1 and its even trace is 1 - rho
        assert (res["K"] >= w // 2).all(), (w, int(res["K"].min()))
        ev = res["even"][: (w + 1) // 2]           # s(2j,-1) for 2j <= w-1
        assert (ev == (1 - rho[:, : (w + 1) // 2]).T).all(), w
        checked += len(seeds)
        acc.add(seeds, res, kcap)
    acc.checked = checked
    return acc


# ---------------------------------------------------------------- (ii) structured families
def beam_search(start, B, Lmax, label, verbose_every=8):
    """start: (n, L0) uint8 partial seeds.  At each length append 0 or 1, keep the B seeds with the
    largest K (ties: appended 0 first).  Returns per-length records."""
    beam = start
    recs = []
    for L in range(beam.shape[1] + 1, Lmax + 1):
        n = len(beam)
        cand = np.zeros((2 * n, L), np.uint8)
        cand[:n, :L - 1] = beam
        cand[n:, :L - 1] = beam
        cand[n:, L - 1] = 1
        Tmax = L + 2 * FCAP + 2
        res = simulate(cand, Tmax)
        Kc = res["K"]
        order = np.argsort(-Kc, kind="stable")[:B]
        beam, Kb = cand[order], Kc[order]
        wd = width_of(beam)
        cw = (wd + 1) // 2
        free = Kb - cw
        j = int(np.argmax(Kb))
        jf = int(np.argmax(free))
        rec = dict(L=L, Kmax=int(Kb[j]), w=int(wd[j]), free=int(free[j]), K_minus_w=int(Kb[j] - wd[j]),
                   max_free=int(free[jf]), max_free_w=int(wd[jf]), max_free_K=int(Kb[jf]),
                   argmax=seed_str(beam[j][:wd[j]]) if wd[j] else "0", capped=int((Kb >= (Tmax + 1) // 2).sum()))
        recs.append(rec)
        if L % verbose_every == 0 or L == Lmax:
            log(f"  {label} L={L:3d}: max K={rec['Kmax']} at w={rec['w']} (free={rec['free']}, K-w={rec['K_minus_w']}); "
                f"max free in beam={rec['max_free']} at w={rec['max_free_w']} (K={rec['max_free_K']}); capped={rec['capped']}")
    return recs, beam, Kb


def periodic_family(pmax, Wper, defect_positions=None, label="periodic"):
    seqs, tags = [], []
    Kp = (Wper + 1) // 2
    for p in range(1, pmax + 1):
        for u in range(1 << p):
            base = np.array([(u >> (j % p)) & 1 for j in range(Kp)], np.uint8)
            if defect_positions is None:
                seqs.append(base)
                tags.append((p, u, -1))
            else:
                for d in defect_positions:
                    b = base.copy()
                    b[d] ^= 1
                    seqs.append(b)
                    tags.append((p, u, d))
    rho = np.array(seqs, np.uint8)
    xhat = reconstruct(rho, Wper)
    best = dict(free=-99, K_minus_w=-9999, Kmax=-1)
    hist_free = np.zeros(200, np.int64)
    trials = 0
    per_seq_best = np.full(len(seqs), -99, np.int32)
    for w in range(2, Wper + 1):
        sel = np.flatnonzero(xhat[:, w - 1] == 1)
        if len(sel) == 0:
            continue
        seeds = xhat[sel, :w]
        Tmax = w + 2 * FCAP + 2
        res = simulate(seeds, Tmax)
        K = res["K"]
        cw = (w + 1) // 2
        free = K - cw
        trials += len(K)
        hist_free += np.bincount(np.clip(free, 0, 199), minlength=200)
        np.maximum.at(per_seq_best, sel, free)
        j = int(np.argmax(K))
        if free[j] > best["free"] or (free[j] == best["free"] and K[j] - w > best["K_minus_w"]):
            best = dict(free=int(free[j]), K_minus_w=int(K[j] - w), Kmax=int(K[j]), w=w, tag=tags[sel[j]],
                        seed=seed_str(seeds[j]), rho=rho_word(seeds[j], int(K[j]) + 1))
        jj = int(np.argmax(K - w))
        if K[jj] - w > best["K_minus_w"]:
            best["K_minus_w"] = int(K[jj] - w)
            best["K_minus_w_at"] = dict(w=w, tag=tags[sel[jj]], seed=seed_str(seeds[jj]), K=int(K[jj]))
        if (K >= (Tmax + 1) // 2).any():
            log(f"  {label}: CAPPED seed at w={w}: {seed_str(seeds[int(np.argmax(K))])}")
    emax, p_ge, _ = coin_stats(trials, best["free"])
    log(f"  {label}: {len(seqs)} rho sequences, {trials} truncated seeds (w <= {Wper}); max free={best['free']} at w={best['w']} "
        f"tag(p,u,defect)={best['tag']} K={best['Kmax']}; coin E[max free | {trials} trials]={emax:.2f} P(>=obs)={p_ge:.3g}; "
        f"max K-w={best['K_minus_w']}")
    log(f"      argmax seed {best['seed']}")
    log(f"      its rho word {best['rho']}")
    tail = [int(hist_free[f:].sum()) for f in range(0, 40)]
    log(f"      #{{free >= f}}, f=0..: {tail}")
    return dict(label=label, n_seqs=len(seqs), trials=trials, best=best, coin_Emax=emax, coin_P_ge=p_ge,
                tail=tail, per_seq_best_hist=np.bincount(np.clip(per_seq_best, 0, 199)).tolist())


# ---------------------------------------------------------------- main
def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    quick = "--quick" in sys.argv
    only_exh = "--only-exh" in sys.argv       # extension run: gates + (i') on W_START..W_EXH only
    W_EXH = int(args[0]) if args else 52
    W_SAMPLE = int(args[1]) if len(args) > 1 else 80
    W_START = int(args[2]) if len(args) > 2 else 23
    if quick:
        W_EXH, W_SAMPLE = 30, 36
    rng = np.random.default_rng(20260916)
    rec = dict(W_EXH=W_EXH, W_SAMPLE=W_SAMPLE, FCAP=FCAP, quick=quick, widths={}, sampled={}, families={})
    log(f"hunt_s3: zero-wall (L1) counterexample hunt; W_EXH={W_EXH} W_SAMPLE={W_SAMPLE} FCAP={FCAP} quick={quick} only_exh={only_exh}")

    # (A) gates: archive argmax strings read in spatial order reproduce M(w); trace_single agrees with simulate
    log("\n(A) gates")
    for w, s in ARCHIVE_ARGMAX.items():
        seed = seed_from_str(s)
        K = int(simulate(seed[None, :], w + 2 * FCAP + 2)["K"][0])
        c = trace_single(seed, 2 * K + 3)
        Ks = int(np.argmin(c[1::2])) if (c[1::2] == 0).any() else -1
        ok = (K == ARCHIVE[w][1] + 1) and (Ks == K)
        log(f"  archive argmax w={w} {s}: K={K} (M+1={ARCHIVE[w][1] + 1}), trace_single K={Ks}: {'PASS' if ok else 'FAIL'}")
        if not ok:
            sys.exit(2)
    # left-permutivity round trip: random rho prefixes -> seeds -> even trace equals 1 - rho
    for w in (9, 16, 25, 40):
        rho = rng.integers(0, 2, size=(1000, (w + 1) // 2), dtype=np.uint8)
        seeds = reconstruct(rho, w)
        res = simulate(seeds, w + 10, ret_even=(w + 1) // 2)
        ok = (res["even"] == (1 - rho).T).all() and (res["K"] >= w // 2).all()
        log(f"  reconstruct/simulate round trip w={w} on 1000 random rho prefixes: {'PASS' if ok else 'FAIL'}")
        if not ok:
            sys.exit(2)
    log(f"  gates done {elapsed()}")

    if only_exh:
        found = []
        for w in range(W_START, W_EXH + 1):
            acc = census_rho(w)
            r = summarize_width(acc, "rho-exhaustive", extra=f" | {elapsed()}")
            found += recheck_capped(acc)
            if not gate_archive(w, acc):
                sys.exit(2)
            rec["widths"][w] = r
        rec["found"] = found
        out = HERE + f"/counterexample-hunt_record_exh{W_START}-{W_EXH}.json"
        json.dump(rec, open(out, "w"), indent=1, default=int)
        log(f"done in {elapsed()}; record {out}")
        return

    # (i) exhaustive over all 2^(w-1) seeds, w <= 22
    log("\n(i) exhaustive over all 2^(w-1) seeds of width w, bit-packed 64 per uint64 (zero wall)")
    log("    columns: N_w = seeds past the controllable phase (steps 0..ceil(w/2)-1); M(w) = max K - 1; "
        "free = max K - ceil(w/2); coin = N_w independent fair coins after the controllable phase")
    found = []
    wmax_i = 22 if not quick else 16
    for w in range(2, wmax_i + 1):
        acc = census_all(w)
        r = summarize_width(acc, "all-seeds")
        found += recheck_capped(acc)
        if not gate_archive(w, acc):
            sys.exit(2)
        rec["widths"][w] = r
    log(f"  (i) done {elapsed()}; archive gate PASS for w <= {min(wmax_i, 40)}")

    # (i') exhaustive by rho prefixes, 23 <= w <= W_EXH (cross-checked against (i) at w <= 22 first)
    log("\n(i') exhaustive over width-w seeds past the controllable phase by rho-prefix enumeration "
        "(halving-lemma bijection); cross-check with (i) at w = 12, 17, 22, then w = 23..W_EXH")
    for w in ((12, 17, 22) if not quick else (12, 16)):
        acc = census_rho(w)
        ref = rec["widths"][w]
        ok = acc.n_w() == ref["N_w"] and acc.kmax - 1 == ref["M"] and acc.profile() == ref["profile"]
        log(f"  cross-check w={w}: N_w={acc.n_w()} M={acc.kmax - 1} profile match with (i): {'PASS' if ok else 'FAIL'}")
        if not ok:
            sys.exit(2)
    for w in range(wmax_i + 1, W_EXH + 1):
        acc = census_rho(w)
        r = summarize_width(acc, "rho-exhaustive", extra=f" | {elapsed()}")
        found += recheck_capped(acc)
        if not gate_archive(w, acc):
            sys.exit(2)
        rec["widths"][w] = r
    log(f"  (i') done {elapsed()}; archive gate PASS for w <= 40")

    # (ii) structured families
    log("\n(ii) structured families")
    rows16 = []
    for w in range(1, 17):
        total = 1 << (w - 1)
        idx = np.arange(total, dtype=np.uint64)
        seeds = np.zeros((total, 16), np.uint8)
        for m in range(w - 1):
            seeds[:, m] = (idx >> np.uint64(m)) & np.uint64(1)
        seeds[:, w - 1] = 1
        rows16.append(seeds)
    rows16 = np.concatenate(rows16)
    res16 = simulate(rows16, 16 + 2 * FCAP + 2)
    K16 = res16["K"]
    order = np.argsort(-K16, kind="stable")
    log(f"  all {len(rows16)} rows of width <= 16: max K={int(K16.max())} at {seed_str(rows16[order[0]][:width_of(rows16[order[0]][None])[0]])}; "
        f"K >= 10: {int((K16 >= 10).sum())} rows")
    LMAX = 128 if not quick else 48
    # greedy (B = 1) from each of the 64 best rows, tie -> append 0
    log(f"  greedy leftward extension (B=1) of the 64 best width<=16 rows to length {LMAX}")
    greedy = []
    for i in order[:64]:
        recs, _, _ = beam_search(rows16[i][None, :], 1, LMAX, "greedy", verbose_every=10 ** 9)
        best = max(recs, key=lambda r: (r["free"], r["K_minus_w"]))
        last = recs[-1]
        greedy.append(dict(start=seed_str(rows16[i][:width_of(rows16[i][None])[0]]), K16=int(K16[i]),
                           best_free=best["free"], best_free_at=best["w"], best_K=best["Kmax"],
                           final_K=last["Kmax"], final_w=last["w"], final_free=last["free"], final_K_minus_w=last["K_minus_w"],
                           path_free=[r["free"] for r in recs]))
    gb = max(greedy, key=lambda g: g["best_free"])
    log(f"    greedy: best free along any path = {gb['best_free']} at w={gb['best_free_at']} (start {gb['start']}, K={gb['best_K']}); "
        f"final (L={LMAX}) K-w over paths: max {max(g['final_K_minus_w'] for g in greedy)}, "
        f"free at L={LMAX}: max {max(g['final_free'] for g in greedy)} median {int(np.median([g['final_free'] for g in greedy]))}")
    log(f"    greedy free(w) along the best path: {gb['path_free']}")
    rec["families"]["greedy"] = greedy
    # beam
    B = 65536 if not quick else 1024
    log(f"  beam search B={B} from all rows of width <= 16 to length {LMAX}")
    recs, beam, Kb = beam_search(rows16, B, LMAX, "beam")
    bf = max(recs, key=lambda r: (r["max_free"], r["Kmax"]))
    log(f"    beam: max free over all lengths = {bf['max_free']} at w={bf['max_free_w']} (K={bf['max_free_K']}); "
        f"max K-w = {max(r['K_minus_w'] for r in recs)}; free per length: {[r['max_free'] for r in recs]}")
    rec["families"]["beam"] = dict(B=B, LMAX=LMAX, recs=recs)
    # periodic rho and one-defect periodic rho
    log("  periodic-rho rows: xhat reconstructed from rho = u^inf, truncated at every w with xhat_w = 1")
    rec["families"]["periodic"] = periodic_family(14 if not quick else 8, 300 if not quick else 120)
    log("  one-defect periodic rows: rho = u^inf with one symbol flipped at position d < 50")
    rec["families"]["periodic_defect"] = periodic_family(7 if not quick else 5, 200 if not quick else 100,
                                                          defect_positions=range(0, 50 if not quick else 20), label="periodic+defect")
    log(f"  (ii) done {elapsed()}")

    # (iii) random seeds 24..40 and random rho prefixes W_EXH+1..W_SAMPLE
    NS = 1 << 20 if not quick else 1 << 16
    log(f"\n(iii) random seeds: {NS} uniform seeds per width (x_w = 1); every step is a coin for a uniform seed")
    for w in range(24, 41, 1 if not quick else 4):
        acc = Acc(w)
        Tmax = w + 2 * FCAP + 2
        for start in range(0, NS, CH):
            seeds = rng.integers(0, 2, size=(CH, w), dtype=np.uint8)
            seeds[:, w - 1] = 1
            res = simulate(seeds, Tmax)
            acc.add(seeds, res, (Tmax + 1) // 2)
        cw = (w + 1) // 2
        emax_all = sum(coin_tail(NS, k) for k in range(1, 400))
        log(f"  w={w:2d}: max K={acc.kmax} (coin E[max K | {NS} seeds]={emax_all:.2f}); survivors of the controllable phase "
            f"N={acc.n_w()} (coin {NS / 2 ** cw:.1f}); max free={acc.kmax - cw}; #K>=k: {[int(acc.hist[k:].sum()) for k in range(0, acc.kmax + 1)]}")
        rec["sampled"][f"seeds{w}"] = dict(w=w, n=NS, Kmax=acc.kmax, N_w=acc.n_w(), free=acc.kmax - cw, coin_Emax_K=emax_all,
                                         hist=acc.hist.tolist())
        found += recheck_capped(acc)
    log(f"\n(iii') random rho prefixes: 2^20 per width w = {W_EXH + 1}..{W_SAMPLE}; uniform on the seeds past the "
        "controllable phase; tests the per-seed free-phase law at every width to depth ~20")
    for w in range(W_EXH + 1, W_SAMPLE + 1):
        acc = census_rho(w, sample=NS, rng=rng)
        r = summarize_width(acc, "rho-sampled", extra=f" | {elapsed()}")
        found += recheck_capped(acc)
        rec["sampled"][f"rho{w}"] = r
    deep_ws = (64, 80, 96, 128) if not quick else (40,)
    NS2 = NS * 4
    log(f"\n(iii'') deeper random rho samples: {NS2} prefixes per width w in {deep_ws}")
    for w in deep_ws:
        acc = census_rho(w, sample=NS2, rng=rng)
        r = summarize_width(acc, "rho-sampled-deep", extra=f" | {elapsed()}")
        found += recheck_capped(acc)
        rec["sampled"][f"rhodeep{w}"] = r

    # verdict
    log("\nVERDICT")
    Wt = rec["widths"]
    ws = sorted(Wt)
    log("  w, free(w), coin E[max free|N_w], P(coin max >= observed), K_max - w, plateau size:")
    log("  " + " ".join(f"{w}:{Wt[w]['free']}/{Wt[w]['coin_Emax']:.1f}/{Wt[w]['coin_P_ge']:.2f}/{Wt[w]['K_minus_w']}/{Wt[w]['plateau']}" for w in ws))
    allrows = [(Wt[w]["Kmax"], w, Wt[w]["argmax"][0]) for w in ws]
    allrows += [(rec["sampled"][k]["Kmax"], rec["sampled"][k]["w"], rec["sampled"][k].get("argmax", ["-"])[0]) for k in rec["sampled"]]
    kw = max(allrows, key=lambda r: r[0] - r[1])
    log(f"  largest K - w over every seed tested: {kw[0] - kw[1]} (K={kw[0]}, w={kw[1]}, seed {kw[2]}); "
        f"criterion K >= 3w + 40 needs K - w >= {2 * kw[1] + 40} at that width")
    log(f"  seeds alive at any pass cap: {len(found)}; still alive after the 3w+40 re-run: {sum(1 for f in found if f[3])}")
    below = [w for w in ws if w >= 24 and Wt[w]["coin_P_ge"] > 0.5]
    above = [w for w in ws if w >= 24 and Wt[w]["coin_P_ge"] < 0.05]
    log(f"  widths >= 24 where the observed max free is at or below the coin median: {below}")
    log(f"  widths >= 24 where the observed max free exceeds the coin model at P < 0.05: {above}")
    fit_ws = [w for w in ws if w >= 30]
    if len(fit_ws) >= 4:
        xs = np.array(fit_ws, float)
        sl_obs = np.polyfit(xs, [Wt[w]["free"] for w in fit_ws], 1)
        sl_coin = np.polyfit(xs, [Wt[w]["coin_Emax"] for w in fit_ws], 1)
        sl_kw = np.polyfit(xs, [Wt[w]["K_minus_w"] for w in fit_ws], 1)
        log(f"  linear fits on w = {fit_ws[0]}..{fit_ws[-1]}: free(w) = {sl_obs[0]:.3f} w {sl_obs[1]:+.2f}; "
            f"coin E[max free] = {sl_coin[0]:.3f} w {sl_coin[1]:+.2f}; K_max - w = {sl_kw[0]:.3f} w {sl_kw[1]:+.2f}")
        rec["fits"] = dict(range=[fit_ws[0], fit_ws[-1]], free=sl_obs.tolist(), coin=sl_coin.tolist(), K_minus_w=sl_kw.tolist())
    samp = sorted(((v["w"], v) for k, v in rec["sampled"].items() if k.startswith("rho")), key=lambda p: p[0])
    if samp:
        log("  sampled widths: w, free, coin E[max free | sample survivors], P(coin max >= observed), K_max - w:")
        log("  " + " ".join(f"{w}:{v['free']}/{v['coin_Emax']:.1f}/{v['coin_P_ge']:.2f}/{v['K_minus_w']}" for w, v in samp))
    verdict = "counterexample-found" if any(f[3] for f in found) else "no-counterexample"
    log(f"  STATUS: {verdict}")
    rec["found"] = found
    rec["verdict"] = verdict
    out = HERE + ("/counterexample-hunt_record_quick.json" if quick else "/counterexample-hunt_record.json")
    json.dump(rec, open(out, "w"), indent=1, default=int)
    log(f"done in {elapsed()}; record {out}")


if __name__ == "__main__":
    main()
