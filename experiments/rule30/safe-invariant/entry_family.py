"""Entry census of every width-W right seed into lift(S20) union the pumped family C_0..C_M (0111 drive).

A seed's L-prefix at a time 4k in a closed zero-safe set proves x_1(4k') = 0 for every k' >= k
for that seed, whatever the tail; so each entering seed has a proof of zero-phase settling.
C_m = P^m Q_A H_A or P^m Q_B H_B (pumped_check.py), window 13 + 7m, matched bit-sliced; S20 by
table lookup on the unpacked 20-prefix. Bit-sliced over seeds (seed_cells of
../periodic-orbits/census_bitsliced.py), chunked over lanes, a chunk stops once all its seeds
entered. Usage: entry_family.py W T [workers]. Writes entry_family_W<W>.json with the full
non-entering list, entry-time maxima, and per-certificate first-entry counts.
"""
import json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "periodic-orbits"))
from census_bitsliced import seed_cells

U = np.uint64; ALL = U(0xFFFFFFFFFFFFFFFF); ZERO = U(0)
M = 6
P, QA, QB = "0100110", "01010110", "00100101"
DRIVE = (0, 1, 1, 1)
CHUNK = 16384


def matches(cur, core):
    acc = np.full(cur.shape[1], ALL, dtype=U)
    for i, ch in enumerate(core):
        acc &= cur[i] if ch == "1" else ~cur[i]
    return acc


def family_mask(cur):
    """Per-lane bitmask of seeds whose prefix lies in some C_m, and of which m (first match)."""
    hit = np.zeros(cur.shape[1], dtype=U)
    per_m = []
    for m in range(M + 1):
        n = 8 + 7 * m
        a, b, c, d, e = (cur[n + i] for i in range(5))
        ga = ~a & (b | (~c & ~d))
        gb = (~a | (b & c & e)) & ~(c & d & ~b)
        h = (matches(cur, P * m + QA) & ga) | (matches(cur, P * m + QB) & gb)
        per_m.append(h)
        hit |= h
    return hit, per_m


def bits_of(x):
    return np.unpackbits(x.view(np.uint8), bitorder="little").astype(bool)


def run_chunk(args):
    W, T, lo, hi = args
    S = np.load(HERE / "safe_L20.npy")
    cells, lanes = seed_cells(W, lo, hi)
    rows = (T + W) // 2 + 13 + 7 * M + 40
    cur = np.zeros((rows, lanes), dtype=U)
    for i, a in enumerate(cells):
        cur[i] = a
    n = lanes * 64
    entry = np.full(n, -1, dtype=np.int64)
    kind = np.full(n, -1, dtype=np.int8)        # 0 = S20, 1+m = C_m
    w20 = (1 << np.arange(20)).astype(np.int64)
    for t in range(T):
        if t % 4 == 0:
            todo = entry < 0
            if not todo.any():
                break
            pre = np.unpackbits(cur[0:20].view(np.uint8).reshape(20, lanes, 8), axis=2,
                                bitorder="little").reshape(20, n)
            idx = (pre.astype(np.int64) * w20[:, None]).sum(axis=0)
            s_hit = S[idx]
            _, per_m = family_mask(cur)
            fam = np.full(n, -1, dtype=np.int8)
            for m in range(M, -1, -1):
                fam[bits_of(per_m[m])] = 1 + m
            new_s = todo & s_hit
            new_f = todo & ~s_hit & (fam >= 0)
            entry[new_s | new_f] = t
            kind[new_s] = 0
            kind[new_f] = fam[new_f]
        h = min(W + t + 1, rows - 2)
        left = np.empty((h, lanes), dtype=U)
        left[0] = ALL if DRIVE[t % 4] else ZERO
        left[1:h] = cur[0:h - 1]
        cur[0:h] = left ^ (cur[0:h] | cur[1:h + 1])
    seeds = np.arange(lo * 64, lo * 64 + n, dtype=np.int64)
    keep = seeds < (1 << W)
    entry, kind, seeds = entry[keep], kind[keep], seeds[keep]
    never = seeds[entry < 0]
    ent = entry[entry >= 0]
    counts = {int(k): int((kind == k).sum()) for k in np.unique(kind) if k >= 0}
    maxima = {int(k): int(entry[kind == k].max()) for k in counts}
    arg = int(seeds[entry.argmax()]) if len(ent) else -1
    return dict(never=[int(s) for s in never], latest=int(ent.max()) if len(ent) else -1, argmax=arg,
                counts=counts, maxima=maxima)


def main():
    W, T = int(sys.argv[1]), int(sys.argv[2])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    total = max(1, (1 << W) // 64)
    jobs = [(W, T, lo, min(lo + CHUNK, total)) for lo in range(0, total, CHUNK)]
    t0 = time.time()
    with Pool(workers) as pool:
        parts = pool.map(run_chunk, jobs, chunksize=1)
    never = sorted(s for p in parts for s in p["never"])
    counts, maxima = {}, {}
    for p in parts:
        for k, v in p["counts"].items():
            counts[k] = counts.get(k, 0) + v
            maxima[k] = max(maxima.get(k, -1), p["maxima"][k])
    best = max(parts, key=lambda p: p["latest"])
    name = lambda k: "S20" if k == 0 else f"C_{k - 1}"
    out = dict(W=W, T=T, seeds=1 << W, M=M, never_entered=len(never), never_list=never,
               latest_entry=best["latest"], argmax=best["argmax"],
               first_entry_counts={name(k): counts[k] for k in sorted(counts)},
               latest_entry_by_certificate={name(k): maxima[k] for k in sorted(maxima)},
               seconds=round(time.time() - t0, 1))
    print(json.dumps({k: v for k, v in out.items() if k != "never_list"}), flush=True)
    (HERE / f"entry_family_W{W}.json").write_text(json.dumps(out) + "\n")


if __name__ == "__main__":
    main()
