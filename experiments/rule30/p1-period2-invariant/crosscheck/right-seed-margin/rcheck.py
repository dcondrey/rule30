"""Independent right-seed margin instrument, written from the definitions only.

Rule 30: s(t+1,i) = s(t,i-1) XOR (s(t,i) OR s(t,i+1)).  Centre pinned: s(t,0) = t mod 2.
Right seed y on cells 1..16 (bit j of the seed integer is s(0, j+1)), zeros beyond.
rho_k(y) = s(2k, 1).  Column -1: l_t = 1 for odd t, l_(2k) = 1 - rho_k.
Left-permutive reconstruction: col_0[t] = t mod 2, col_1[t] = l_t,
col_(m+1)[t] = col_m[t+1] XOR (col_m[t] OR col_(m-1)[t]);  xhat_m = col_m[0].
Z = longest zero run in xhat_1..xhat_M (earliest wins), a = index of the 1 before it
(0 if the run starts at m = 1), p = index of the 1 after it (-1 if the run reaches M),
Z_tail = M minus the position of the last 1 (M if none).
"""

import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.abspath(os.path.join(HERE, "..", ".."))
TOP_JSON = os.path.join(P1, "forward-boundary", "right_seed_margin.json")
OUT_JSON = os.path.join(HERE, "rcheck.json")

SEED_BITS = 16
N_SEEDS = 1 << SEED_BITS

GATE_N = 100
GATE_RNG_SEED = 20260916
GATE_A_MAX = 400
GATE_M = 1024

M_ALL = 512
M_TOP = 4096


def seed_row(seed):
    row = np.zeros(SEED_BITS, dtype=np.uint8)
    for j in range(SEED_BITS):
        row[j] = (seed >> j) & 1
    return row


def right_column1(seed, T):
    """s(t, 1) for t = 0..T. The right half-line i >= 1 is a growing uint8 row;
    the pin t mod 2 is the scalar left neighbour of cell 1 and is never updated."""
    row = seed_row(seed)
    col1 = np.zeros(T + 1, dtype=np.uint8)
    col1[0] = row[0]
    for t in range(T):
        ext = np.zeros(row.shape[0] + 3, dtype=np.uint8)
        ext[0] = t & 1
        ext[1:-2] = row
        row = ext[:-2] ^ (ext[1:-1] | ext[2:])
        col1[t + 1] = row[0]
    return col1


def column_minus_one(seed, M):
    """l_t for t = 0..M-1."""
    K = (M - 1) // 2
    col1 = right_column1(seed, 2 * K)
    l = np.ones(M, dtype=np.uint8)
    for k in range(K + 1):
        l[2 * k] = 1 - col1[2 * k]
    return l


def reconstruct_xhat(l, M):
    """xhat_1..xhat_M in an array indexed 1..M (index 0 unused)."""
    col_prev = np.array([t & 1 for t in range(M)], dtype=np.uint8)
    col = l.copy()
    xhat = np.zeros(M + 1, dtype=np.uint8)
    xhat[1] = col[0]
    for m in range(1, M):
        n = col.shape[0] - 1
        nxt = col[1:] ^ (col[:-1] | col_prev[:n])
        col_prev, col = col, nxt
        xhat[m + 1] = col[0]
    return xhat


def xhat_of_seed(seed, M):
    return reconstruct_xhat(column_minus_one(seed, M), M)


def zero_run_stats(xhat, M):
    """(Z, a, p) for xhat_1..xhat_M; earliest longest run wins."""
    bits = xhat.tolist()
    best_len = 0
    best_start = 0
    run_start = 0
    for m in range(1, M + 1):
        if bits[m] == 0:
            if run_start == 0:
                run_start = m
        elif run_start:
            L = m - run_start
            if L > best_len:
                best_len, best_start = L, run_start
            run_start = 0
    if run_start:
        L = M + 1 - run_start
        if L > best_len:
            best_len, best_start = L, run_start
    if best_len == 0:
        return 0, 0, 1
    a = best_start - 1
    end = best_start + best_len
    p = end if end <= M else -1
    return best_len, a, p


def zero_tail(xhat, M):
    bits = xhat.tolist()
    for m in range(M, 0, -1):
        if bits[m] == 1:
            return M - m
    return M


def two_sided_first_pin_failure(xhat, a, seed, T):
    """Plain Rule 30, no boundary, on the finite configuration
    xhat_1..xhat_a at cells -1..-a, 0 at cell 0, the seed at cells 1..16.
    Returns the first t <= T with s(t,0) != t mod 2, or None."""
    pad = T + 4
    c0 = a + pad
    width = c0 + 1 + SEED_BITS + pad
    row = np.zeros(width, dtype=np.uint8)
    for m in range(1, a + 1):
        row[c0 - m] = xhat[m]
    row[c0 + 1 : c0 + 1 + SEED_BITS] = seed_row(seed)
    for t in range(T + 1):
        if int(row[c0]) != (t & 1):
            return t
        ext = np.zeros(width + 2, dtype=np.uint8)
        ext[1:-1] = row
        row = ext[:-2] ^ (ext[1:-1] | ext[2:])
    return None


def gate():
    rng = np.random.default_rng(GATE_RNG_SEED)
    cases = []
    n_pass = 0
    for _ in range(GATE_N):
        seed = int(rng.integers(0, N_SEEDS))
        xhat = xhat_of_seed(seed, GATE_M)
        ones = [m for m in range(1, GATE_M + 1) if xhat[m] == 1]
        candidates = [m for m in ones[:-1] if m <= GATE_A_MAX]
        if not candidates:
            cases.append({"seed": seed, "a": None, "p": None, "t_fail": None, "ok": False})
            continue
        a = candidates[int(rng.integers(0, len(candidates)))]
        p = ones[ones.index(a) + 1]
        gap = p - a - 1
        assert p == a + gap + 1
        t_fail = two_sided_first_pin_failure(xhat, a, seed, p + 8)
        ok = t_fail == p
        n_pass += ok
        cases.append({"seed": seed, "a": a, "p": p, "gap": gap, "t_fail": t_fail, "ok": bool(ok)})
    return {
        "n": GATE_N,
        "n_pass": n_pass,
        "pass": n_pass == GATE_N,
        "rng_seed": GATE_RNG_SEED,
        "a_max": GATE_A_MAX,
        "M_gate": GATE_M,
        "cases": cases,
    }


def write_out(payload):
    tmp = OUT_JSON + ".tmp"
    with open(tmp, "w") as f:
        json.dump(payload, f)
    os.replace(tmp, OUT_JSON)


def main():
    t0 = time.time()
    g = gate()
    print(f"GATE prefix-lemma {'PASS' if g['pass'] else 'FAIL'} {g['n_pass']}/{g['n']}", flush=True)
    if not g["pass"]:
        for c in g["cases"]:
            if not c["ok"]:
                print("  FAIL", c, flush=True)
        sys.exit(1)
    print(f"gate {time.time() - t0:.1f}s", flush=True)

    m512 = {}
    t1 = time.time()
    max_z = -1
    for seed in range(N_SEEDS):
        xhat = xhat_of_seed(seed, M_ALL)
        Z, a, p = zero_run_stats(xhat, M_ALL)
        m512[str(seed)] = [Z, a, p]
        if Z > max_z:
            max_z = Z
            print(f"  new max Z={Z} seed={seed:#06x} a={a} p={p}", flush=True)
        if (seed + 1) % 4096 == 0:
            print(f"  M={M_ALL} {seed + 1}/{N_SEEDS} {time.time() - t1:.0f}s", flush=True)
    print(f"M={M_ALL} done in {time.time() - t1:.0f}s, seeds={len(m512)}, max Z={max_z}", flush=True)
    write_out({"M512": m512, "M4096": {}, "gate": g})

    with open(TOP_JSON) as f:
        top = json.load(f)["top"]
    seeds_hex = [r["seed"] for r in top]
    print(f"M={M_TOP}: {len(seeds_hex)} seeds from top list", flush=True)
    m4096 = {}
    t2 = time.time()
    for sh in seeds_hex:
        seed = int(sh, 16)
        xhat = xhat_of_seed(seed, M_TOP)
        Z, a, p = zero_run_stats(xhat, M_TOP)
        zt = zero_tail(xhat, M_TOP)
        m4096[sh] = [Z, a, p, zt]
        print(f"  seed={sh} Z={Z} a={a} p={p} Z_tail={zt}", flush=True)
    print(f"M={M_TOP} done in {time.time() - t2:.0f}s", flush=True)
    write_out({"M512": m512, "M4096": m4096, "gate": g})
    print(f"wrote {OUT_JSON} total {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
