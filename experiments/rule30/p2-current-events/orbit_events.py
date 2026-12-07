"""Singleton orbit of a rule p XOR g(q,r) with event-resolved quarter-wave / sixth-wave currents.

Rows are Python integers; bit (site + OFF) is the cell at `site`. Per step the script records

  x0      centre cell
  P       quarter-wave potential  sum_(j>=1) v_j x_j,  v = 0,1,0,-1,...
  K       quarter-wave current    sum_(j>=0) v_(j+1) q_j,  q_j = 2 x_j g(x_(j+1),x_(j+2)) - c x_(j+1) x_(j+2)
  P6, K6  the same with the sixth wave 0,1,1,0,-1,-1,... (the telescoping weight for g10 = 0)
  N0..N3  number of 11 pairs (x_j x_(j+1)) at sites j >= 0 with j = r mod 4
  G0, G2  number of sites j >= 0, j = 0 or 2 mod 4, with x_j g(x_(j+1), x_(j+2)) = 1   (OR-firing for Rule 30)
  H0, H2  number of 101 triples at j >= 0, j = 0 or 2 mod 4

and accumulates, for sites -W <= j < W and dyadic time blocks [2^k, 2^(k+1)), the column counts of
x_j, of 11 at (j, j+1), of x_j g(x_(j+1), x_(j+2)) and of 101 at j. The neighbours beyond the window are
taken as zero, so the last column of the 11 table and the last two columns of the G and H tables are truncated;
analyze.py never reads them.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

RULES = {30: (1, 1), 150: (1, 0), 90: (0, 1), 210: (0, 0)}  # rule -> (g10, g11)
HERE = Path(__file__).resolve().parent


def gate(rule, q, r):
    """Bitwise g(q, r) on integers; bit j of q is x_(j), bit j of r is x_(j+1) when q = x, r = x >> 1."""
    g10, g11 = RULES[rule]
    out = r ^ (q & r)                                    # (1-q) r  without a negative integer
    if g10:
        out |= q ^ (q & r)                               # q (1-r)
    if g11:
        out |= q & r
    return out


def masks(W, off):
    """Residue masks over sites 0 <= j < W, as integers aligned with the row (bit j + off)."""
    m4 = [0] * 4
    m6 = [0] * 6
    for j in range(W):
        m4[j % 4] |= 1 << j
        m6[j % 6] |= 1 << j
    return [m << off for m in m4], [m << off for m in m6]


def run(rule, T, W, out):
    g10, g11 = RULES[rule]
    c = g11 - g10 - 1
    off = T + 8
    m4, m6 = masks(T + 8, off)
    x = 1 << off
    winmask = (1 << (2 * W)) - 1
    fields = ["x0", "P", "K", "P6", "K6", "N0", "N1", "N2", "N3", "G0", "G2", "H0", "H2"]
    series = {f: np.zeros(T, dtype=np.int32) for f in fields}
    nblk = T.bit_length()
    col = {k: np.zeros((nblk, 2 * W), dtype=np.int64) for k in ("x", "N", "G", "H")}
    win_buf = []
    blk_of = np.zeros(T, dtype=np.int16)
    for t in range(1, T):
        blk_of[t] = t.bit_length()  # block index k+1 for t in [2^k, 2^(k+1)); t = 0 -> block 0
    t0 = time.time()

    def flush(start, buf):
        if not buf:
            return
        arr = np.frombuffer(b"".join(v.to_bytes(2 * W // 8, "little") for v in buf), dtype=np.uint8)
        bits = np.unpackbits(arr.reshape(len(buf), 2 * W // 8), axis=1, bitorder="little").astype(np.int64)
        xs = bits
        x1 = np.roll(bits, -1, axis=1)
        x2 = np.roll(bits, -2, axis=1)
        x1[:, -1] = 0
        x2[:, -2:] = 0
        N = xs & x1
        gq = (1 - x1) * x2
        if g10:
            gq = gq | (x1 * (1 - x2))
        if g11:
            gq = gq | (x1 * x2)
        G = xs * gq
        H = xs * (1 - x1) * x2
        blocks = blk_of[start:start + len(buf)]
        for k in np.unique(blocks):
            sel = blocks == k
            col["x"][k] += xs[sel].sum(axis=0)
            col["N"][k] += N[sel].sum(axis=0)
            col["G"][k] += G[sel].sum(axis=0)
            col["H"][k] += H[sel].sum(axis=0)

    flush_start = 0
    for t in range(T):
        r1 = x >> 1
        r2 = x >> 2
        N = x & r1
        G = x & gate(rule, r1, r2)
        H = (x & r2) ^ (x & r2 & r1)                     # 101 triples
        n = [(N & m4[i]).bit_count() for i in range(4)]
        g0 = (G & m4[0]).bit_count()
        g2 = (G & m4[2]).bit_count()
        h0 = (H & m4[0]).bit_count()
        h2 = (H & m4[2]).bit_count()
        P = (x & m4[1]).bit_count() - (x & m4[3]).bit_count()
        K = 2 * (g0 - g2) - c * (n[1] - n[3])
        # sixth wave v = 0,1,1,0,-1,-1: P6 = sum v_j x_j, K6 = sum v_(j+1) q_j
        P6 = (x & m6[1]).bit_count() + (x & m6[2]).bit_count() - (x & m6[4]).bit_count() - (x & m6[5]).bit_count()
        K6 = 2 * ((G & m6[0]).bit_count() + (G & m6[1]).bit_count() - (G & m6[3]).bit_count() - (G & m6[4]).bit_count())
        K6 -= c * ((N & m6[1]).bit_count() + (N & m6[2]).bit_count() - (N & m6[4]).bit_count() - (N & m6[5]).bit_count())
        x0 = (x >> off) & 1
        for f, v in zip(fields, (x0, P, K, P6, K6, n[0], n[1], n[2], n[3], g0, g2, h0, h2)):
            series[f][t] = v
        win_buf.append((x >> (off - W)) & winmask)
        if len(win_buf) == 4096:
            flush(flush_start, win_buf)
            flush_start = t + 1
            win_buf = []
            if (t + 1) % (1 << 16) == 0:
                print(f"t={t+1} elapsed={time.time()-t0:.0f}s A={int(series['x0'][:t+1].sum())} "
                      f"P={P} sumK={int(series['K'][:t+1].sum())}", flush=True)
        x = (x << 1) ^ gate(rule, x, r1)
    flush(flush_start, win_buf)
    np.savez_compressed(out, T=T, W=W, rule=rule, **series, **{"col_" + k: v for k, v in col.items()})
    A = int(series["x0"].sum())
    sumK = int(series["K"].sum())
    PT = (x & m4[1]).bit_count() - (x & m4[3]).bit_count()
    summary = {"rule": rule, "T": T, "A": A, "P_T": PT, "sumK": sumK, "telescoped_ok": A == PT + sumK,
               "wall_s": round(time.time() - t0, 1)}
    if not g10:
        P6T = (x & m6[1]).bit_count() + (x & m6[2]).bit_count() - (x & m6[4]).bit_count() - (x & m6[5]).bit_count()
        summary["P6_T"] = P6T
        summary["sumK6"] = int(series["K6"].sum())
        summary["telescoped6_ok"] = A == P6T + summary["sumK6"]
        summary["quarter_form_ok"] = bool(np.all(series["x0"][:-1] == series["P"][1:] + series["K"][:-1]))
    print(json.dumps(summary), flush=True)
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("--log2T", type=int, default=20)
    ap.add_argument("--W", type=int, default=128)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = a.out or str(HERE / f"orbit_rule{a.rule}_T{1 << a.log2T}.npz")
    run(a.rule, 1 << a.log2T, a.W, out)
