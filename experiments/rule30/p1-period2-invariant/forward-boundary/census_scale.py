"""Streaming right-seed margin census for large widths (PREREGISTRATION-RIGHT-SEED-MARGIN.md
objects, no nulls, no gates: those are established at width 16).  Per chunk of 8192 seeds:
driven traces, reconstruction, longest zero run Z and tail run per seed (vectorised), a 64-bit
hash of the trace for distinctness, a running histogram and the 200 deepest seeds.  Memory is
per chunk only.  Reports the maximum against the fair-coin line log2(N_distinct * M).

usage: census_scale.py WIDTH [M=4096]
"""
import json
import sys
import time

import numpy as np

HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."
sys.path.insert(0, HERE)
from right_seed_margin import pack, reconstruct, right_traces, unpack  # noqa: E402


def zero_runs(bits):
    """bits: (S, M) uint8. Returns (Z, tail) per row: longest zero run and the run ending at M."""
    S, M = bits.shape
    P = np.ones((S, M + 2), np.uint8)
    P[:, 1:-1] = bits
    idx = np.flatnonzero(P.ravel())
    gaps = np.diff(idx) - 1
    rows = idx[:-1] // (M + 2)
    starts = np.flatnonzero(np.concatenate(([True], rows[1:] != rows[:-1])))
    Z = np.maximum.reduceat(gaps, starts)
    cols = idx % (M + 2)
    real = (cols >= 1) & (cols <= M)  # exclude the sentinel columns 0 and M+1
    last_one = np.zeros(S, np.int64)
    np.maximum.at(last_one, idx[real] // (M + 2), cols[real])
    tail = M - last_one
    return Z.astype(np.int32), tail.astype(np.int32)


def merge(W, M, P):
    """Merge the P part files into the final report and JSON."""
    N = 1 << W
    hist = np.zeros(M + 1, np.int64)
    top, max_tail, max_tail_seed, hashes, secs = [], 0, -1, [], 0.0
    for i in range(P):
        d = json.load(open(HERE + f"/census_scale_w{W}_M{M}_part{i}.json"))
        hist += np.array(d["hist"], np.int64)
        top.extend(tuple(t) for t in d["top"])
        if d["max_tail"] > max_tail:
            max_tail, max_tail_seed = d["max_tail"], d["max_tail_seed"]
        secs += d["seconds"]
        hp = HERE + f"/census_scale_w{W}_M{M}_part{i}.npy"
        if W <= 26:
            hashes.append(np.load(hp))
    top.sort(reverse=True)
    top = top[:200]
    distinct = int(len(np.unique(np.concatenate(hashes)))) if hashes else None
    line = np.log2((distinct if distinct else N) * M)
    zmax = top[0][0]
    cum = np.cumsum(hist)
    def pct(q):
        return int(np.searchsorted(cum, q * N))
    print(f"\nWIDTH={W} M={M}: distinct traces {distinct if distinct else 'not counted'} of {N}; max Z {zmax} "
          f"(fair-coin line log2(N M) = {line:.1f}); median {pct(0.5)} p90 {pct(0.9)} p99 {pct(0.99)}; "
          f"max tail run {max_tail} (seed {max_tail_seed:x}); seeds with Z >= line+3: {int(hist[int(line) + 3:].sum())}; "
          f"CPU {secs / 3600:.2f} h over {P} parts")
    print("deepest 12 (Z, seed hex, tail): " + " ".join(f"{z}:{s:x}:{t}" for z, s, t in top[:12]))
    json.dump(dict(WIDTH=W, M=M, N=N, distinct=distinct, zmax=zmax, line=float(line), hist=hist.tolist(),
                   top=top, max_tail=max_tail, max_tail_seed=max_tail_seed, cpu_seconds=secs, parts=P),
              open(HERE + f"/census_scale_w{W}_M{M}.json", "w"))


def main():
    W = int(sys.argv[1])
    M = int(sys.argv[2]) if len(sys.argv) > 2 else 4096
    if len(sys.argv) > 3 and sys.argv[3] == "merge":
        merge(W, M, int(sys.argv[4]))
        return
    part = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    P = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    N, CH = 1 << W, 8192
    K = (M + 1) // 2
    rng = np.random.default_rng(7)
    mult = rng.integers(1, 2**63, size=(K + 63) // 64, dtype=np.int64).astype(np.uint64) | np.uint64(1)
    t0 = time.time()
    hist = np.zeros(M + 1, np.int64)
    top = []  # (Z, seed, tail)
    max_tail, max_tail_seed = 0, -1
    my_chunks = list(range(part, N // CH, P))
    hashes = np.empty(len(my_chunks) * CH, np.uint64)
    print(f"census WIDTH={W} N={N} M={M} part {part}/{P}: {len(my_chunks)} chunks")
    for ci, c in enumerate(my_chunks):
        seeds = np.arange(c * CH, (c + 1) * CH)
        sbits = ((seeds[None, :] >> np.arange(W)[:, None]) & 1).astype(np.uint8)
        r = right_traces(pack(sbits), M)
        x = reconstruct(r[0::2], M)
        bits = unpack(x, CH).T
        Z, tail = zero_runs(bits)
        hist += np.bincount(Z, minlength=M + 1)
        rho_words = unpack(r[0::2], CH).T  # (CH, K) bits
        packed = np.packbits(rho_words, axis=1, bitorder="little")
        pad = (-packed.shape[1]) % 8
        packed = np.concatenate([packed, np.zeros((CH, pad), np.uint8)], axis=1).view(np.uint64)
        hashes[ci * CH:(ci + 1) * CH] = (packed * mult[None, :packed.shape[1]]).sum(axis=1, dtype=np.uint64)
        i = int(tail.argmax())
        if tail[i] > max_tail:
            max_tail, max_tail_seed = int(tail[i]), int(seeds[i])
        order = np.argsort(-Z)[:200]
        top.extend((int(Z[j]), int(seeds[j]), int(tail[j])) for j in order)
        top.sort(reverse=True)
        top = top[:200]
        if ci % 16 == 0 or ci == len(my_chunks) - 1:
            print(f"  chunk {ci + 1}/{len(my_chunks)}: {time.time() - t0:.0f}s, max Z so far {top[0][0]}, max tail {max_tail}", flush=True)
    if W <= 26:
        np.save(HERE + f"/census_scale_w{W}_M{M}_part{part}.npy", hashes)
    json.dump(dict(WIDTH=W, M=M, part=part, P=P, hist=hist.tolist(), top=top, max_tail=max_tail,
                   max_tail_seed=max_tail_seed, seconds=time.time() - t0),
              open(HERE + f"/census_scale_w{W}_M{M}_part{part}.json", "w"))
    if P == 1:
        merge(W, M, 1)
    print(f"part done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
